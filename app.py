"""Animal Rescues in London: a story, an interactive map and an ArcGIS Pro gallery.

Runs on Streamlit Community Cloud. Uses public London Fire Brigade records.
"""
from html import escape
from pathlib import Path

import pandas as pd
import plotly.express as px
import pydeck as pdk
import streamlit as st

from arcgis_gallery import show_gallery
from data_utils import SOURCE, load_csv, prepare_data
from story import show_story

st.set_page_config(
    page_title="Animal Rescues in London",
    page_icon="🐾",
    layout="wide",
)

# Colours come from .streamlit/config.toml. This only adjusts spacing and the
# two custom pieces of HTML (the big number and the bars).
st.markdown("""
<style>
.block-container { padding-top:4rem; padding-bottom:2rem; max-width:1600px; }
.page-title { font-size:2rem; font-weight:600; line-height:1.2; margin:0; color:#F4F1EA; }
.page-sub { font-size:1rem; margin:.25rem 0 .5rem; color:#C3CBD3; }
.big { font-size:3.6rem; line-height:1; font-weight:600; color:#FFB454; }
.big-note { font-size:1rem; color:#C3CBD3; margin:.5rem 0 1.4rem; line-height:1.45; }
.bar-row { display:flex; justify-content:space-between; font-size:.95rem; color:#F4F1EA; }
.bar { height:8px; margin:5px 0 13px; border-radius:2px; min-width:2px; }
.dim { opacity:.35; }
.hero { font-size:clamp(2.2rem,4.6vw,4rem); line-height:1.08; font-weight:700; letter-spacing:-.02em; color:#F4F1EA; margin:2.5rem 0 1rem; text-wrap:balance; }
.hero span { color:#FFB454; }
.lead { font-size:1.3rem; line-height:1.5; color:#C3CBD3; margin-bottom:1rem; }
[data-testid="stHeading"] h2 { margin-top:2.5rem; }
/* Map credits: required by OpenStreetMap and CARTO, so restyled, not hidden. */
.mapboxgl-ctrl.mapboxgl-ctrl-attrib, .maplibregl-ctrl.maplibregl-ctrl-attrib { background:rgba(17,24,31,.8) !important; color:#9AA5B1 !important; font-size:11px; }
.mapboxgl-ctrl-attrib a, .maplibregl-ctrl-attrib a { color:#9AA5B1 !important; }
</style>
""", unsafe_allow_html=True)

st.markdown(
    '<div class="page-title">Animal Rescues in London</div>'
    '<div class="page-sub">By Angelos Panagiotou</div>',
    unsafe_allow_html=True,
)

# Two views in one app. A link ending in ?view=arcgis opens the second one.
VIEWS = {"story": "Story and map", "arcgis": "ArcGIS Pro maps"}
asked = st.query_params.get("view", "story")
view = st.radio(
    "View", list(VIEWS.values()),
    index=list(VIEWS).index(asked) if asked in VIEWS else 0,
    horizontal=True, label_visibility="collapsed", key="view",
)
if view == VIEWS["arcgis"]:
    show_gallery()
    st.stop()

# ---------------------------------------------------------------- settings
DATAFILE = Path(__file__).parent / "data" / "animal_rescues.csv"
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
COLORS = {
    "Cat": "#FFB454", "Bird": "#6FD3E8", "Dog": "#F4F1EA",
    "Fox": "#FF7A59", "Deer": "#B9A7F2", "Other": "#7C8896",
}
# The 32 London boroughs plus the City of London. The source data also has a
# few incidents outside London and some with no borough recorded. Those stay in
# the incident counts but are not counted as boroughs.
LONDON_BOROUGHS = {
    "Barking And Dagenham", "Barnet", "Bexley", "Brent", "Bromley", "Camden",
    "City Of London", "Croydon", "Ealing", "Enfield", "Greenwich", "Hackney",
    "Hammersmith And Fulham", "Haringey", "Harrow", "Havering", "Hillingdon",
    "Hounslow", "Islington", "Kensington And Chelsea", "Kingston Upon Thames",
    "Lambeth", "Lewisham", "Merton", "Newham", "Redbridge",
    "Richmond Upon Thames", "Southwark", "Sutton", "Tower Hamlets",
    "Waltham Forest", "Wandsworth", "Westminster",
}


def nice(name: str) -> str:
    """Kensington And Chelsea becomes Kensington and Chelsea."""
    for word in ("And", "Of", "Upon"):
        name = name.replace(f" {word} ", f" {word.lower()} ")
    return name


@st.cache_data(show_spinner=False)
def get_data(raw: bytes) -> pd.DataFrame:
    data = prepare_data(load_csv(raw))
    # The published dataset mixes upper and lower case for the same name.
    for field in ("animal", "borough"):
        data[field] = data[field].astype("string").str.strip().str.casefold().str.title()
    data["group"] = data["animal"].where(data["animal"].isin(list(COLORS)), "Other")
    data["month"] = data["incident_date"].dt.month
    return data


if not DATAFILE.exists():
    st.error("The file data/animal_rescues.csv is missing.")
    st.stop()
all_df = get_data(DATAFILE.read_bytes())

show_story(all_df, nice)

# ------------------------------------------------------------ explore the map
st.divider()
st.header("Explore the map", anchor="explore-the-map")

first_year, last_year = int(all_df["year"].min()), int(all_df["year"].max())
last_month = all_df["incident_date"].max().to_period("M")

# ----------------------------------------------------------------- filters
# Changing the number in the widget keys puts every filter back to its default.
if "reset_count" not in st.session_state:
    st.session_state["reset_count"] = 0


def reset_filters():
    st.session_state["reset_count"] += 1


n = st.session_state["reset_count"]

animal = st.radio("Animal", ["All animals"] + list(COLORS), horizontal=True, key=f"animal_{n}")
year_col, borough_col, reset_col = st.columns([2, 2, 1], gap="large", vertical_alignment="bottom")
with year_col:
    years = st.slider("Years", first_year, last_year, (2025, 2025), key=f"years_{n}")
with borough_col:
    boroughs = st.multiselect(
        "Borough", sorted(LONDON_BOROUGHS), format_func=nice,
        placeholder="All boroughs", key=f"boroughs_{n}",
    )
with reset_col:
    st.button("Reset filters", on_click=reset_filters, use_container_width=True)

map_col, side_col = st.columns([2.7, 1], gap="large")

with map_col:
    map_box = st.container()  # the map is drawn here once the months are known
    start, end = st.select_slider(
        "Months", options=MONTHS, value=("Jan", "Dec"), key=f"months_{n}",
    )
with side_col:
    layer_name = st.radio(
        "Show on the map", ["Each rescue", "Density"], horizontal=True, key=f"layer_{n}",
    )

period = str(years[0]) if years[0] == years[1] else f"{years[0]} to {years[1]}"
if (start, end) != ("Jan", "Dec"):
    months_text = start if start == end else f"{start} to {end}"
    period = f"{months_text}, {period}"

# area: years and boroughs. in_months: also the months. shown: also the animal.
area = all_df[all_df["year"].between(*years)]
if boroughs:
    area = area[area["borough"].isin(boroughs)]
in_months = area[area["month"].between(MONTHS.index(start) + 1, MONTHS.index(end) + 1)]
shown = in_months if animal == "All animals" else in_months[in_months["group"] == animal]
trend_df = area if animal == "All animals" else area[area["group"] == animal]

# --------------------------------------------------------------------- map
with map_box:
    points = shown.dropna(subset=["latitude", "longitude"]).copy()
    if points.empty:
        st.info("No rescues match these filters.")
    else:
        points["kind"] = points["animal"].astype(str)
        points["place"] = points["borough"].map(nice).astype(str)
        points["day"] = points["incident_date"].dt.strftime("%d %b %Y")
        points["rgb"] = points["group"].map(
            {name: [int(hx[i:i + 2], 16) for i in (1, 3, 5)] for name, hx in COLORS.items()}
        )
        if layer_name == "Density":
            layer = pdk.Layer(
                "HexagonLayer", data=points[["longitude", "latitude"]],
                get_position="[longitude, latitude]", radius=900, coverage=0.92,
                extruded=False, opacity=0.6,
                color_range=[[62, 52, 40], [104, 78, 46], [148, 106, 54],
                             [192, 134, 62], [228, 158, 70], [255, 196, 110]],
            )
            tooltip = False
        else:
            layer = pdk.Layer(
                "ScatterplotLayer",
                data=points[["longitude", "latitude", "rgb", "kind", "place", "day"]],
                get_position="[longitude, latitude]", get_fill_color="rgb",
                get_radius=90, radius_min_pixels=3, radius_max_pixels=9,
                pickable=True, auto_highlight=True, opacity=0.85,
            )
            tooltip = {
                "html": "<b>{kind}</b><br>{day}<br>{place}<br>Approximate location",
                "style": {"backgroundColor": "#F4F1EA", "color": "#11181F",
                          "borderRadius": "4px", "fontSize": "13px"},
            }
        st.pydeck_chart(
            pdk.Deck(
                layers=[layer],
                # The mouse wheel scrolls the page. Zoom with the + and - buttons.
                views=[pdk.View(type="MapView", controller={"scrollZoom": False})],
                initial_view_state=pdk.ViewState(latitude=51.49, longitude=-0.11, zoom=9.3),
                map_style="https://basemaps.cartocdn.com/gl/dark-matter-gl-style/style.json",
                tooltip=tooltip,
            ),
            height=600,
        )

# ------------------------------------------------------- number and bars
with side_col:
    in_london = shown.loc[shown["borough"].isin(LONDON_BOROUGHS), "borough"].nunique()
    what = "rescues" if animal == "All animals" else f"rescues ({animal.lower()})"
    where = "1 borough" if in_london == 1 else f"{in_london} boroughs"
    html = (f'<div class="big">{len(shown):,}</div>'
            f'<div class="big-note">{escape(what)} in {where}<br>{escape(period)}</div>')
    counts = in_months["group"].value_counts()
    largest = max(int(counts.max()) if len(counts) else 0, 1)
    for name, color in COLORS.items():
        count = int(counts.get(name, 0))
        dim = "" if animal in ("All animals", name) else " dim"
        html += (f'<div class="{dim.strip()}"><div class="bar-row"><span>{name}</span>'
                 f'<span>{count:,}</span></div><div class="bar" '
                 f'style="width:{count / largest * 100:.1f}%;background:{color}"></div></div>')
    st.markdown(html, unsafe_allow_html=True)
    if layer_name == "Density":
        st.caption("Lighter cells have more rescues.")

# ------------------------------------------------------------------- trend
by_month = trend_df.groupby(trend_df["incident_date"].dt.to_period("M")).size()
# Keep months with no rescues as zero, but stop at the last month in the data.
end_month = min(pd.Period(f"{years[1]}-12", freq="M"), last_month)
by_month = by_month.reindex(
    pd.period_range(f"{years[0]}-01", end_month, freq="M"), fill_value=0
)
if by_month.sum() > 0:
    peak = by_month.idxmax()
    st.subheader(f"Busiest month: {peak.strftime('%B %Y')}, {int(by_month.max()):,} rescues")
    trend = pd.DataFrame({"Month": by_month.index.to_timestamp(), "Rescues": by_month.to_numpy()})
    fig = px.line(trend, x="Month", y="Rescues", markers=len(trend) <= 36)
    fig.update_traces(line_color="#FFB454", line_width=2.5,
                      hovertemplate="%{x|%B %Y}<br>%{y:,} rescues<extra></extra>")
    fig.update_layout(
        height=270, margin=dict(l=48, r=16, t=10, b=36),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#C3CBD3", size=13),
        xaxis=dict(title=None, showgrid=False,
                   **({"dtick": "M1", "tickformat": "%b"} if years[0] == years[1] else {})),
        yaxis=dict(title=None, gridcolor="#2A3541", zeroline=False, rangemode="tozero"),
    )
    st.plotly_chart(fig, use_container_width=True, theme=None,
                    config={"displayModeBar": False})
    note = "The month slider doesn't change this chart."
    if years[1] == last_month.year and last_month.month < 12:
        note += f" The data stops in {last_month.strftime('%B %Y')}."
    st.caption(note)

with st.expander("See the records or download them"):
    table = shown[["incident_date", "animal", "borough", "latitude", "longitude"]]
    st.dataframe(table.head(1000), use_container_width=True, hide_index=True)
    st.download_button(
        "Download as CSV", data=table.to_csv(index=False).encode("utf-8-sig"),
        file_name="animal_rescues_filtered.csv", mime="text/csv",
    )

st.caption(
    "Each dot is one call-out, not one animal. More than half of the locations are rounded to "
    "about 100 metres. "
    "Data: London Fire Brigade and Greater London Authority, Open Government Licence v3.0. "
    "Basemap: OpenStreetMap contributors and CARTO."
)
st.link_button("Original dataset", SOURCE)

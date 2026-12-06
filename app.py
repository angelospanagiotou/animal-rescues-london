"""Animal Rescues in London — public, interactive GIS portfolio dashboard.

Designed for Streamlit Community Cloud. Uses public LFB incident records.
"""
from hashlib import sha1
from html import escape
from pathlib import Path

import pandas as pd
import pydeck as pdk
import plotly.express as px
import streamlit as st

from data_utils import SOURCE, load_csv, prepare_data

st.set_page_config(
    page_title="Animal Rescues in London | Interactive GIS Dashboard",
    page_icon="🐾",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Typography and UI styling: presentation only; no custom front-end dependency.
st.markdown("""
<style>
/* Modern Urban / V5 — compact header, accessible contrast, consistent rhythm. */
:root { --ink:#233C38; --muted:#596E62; --line:#E0E8E3; --accent:#638D59; --teal:#307F77; }
[data-testid="stAppViewContainer"] { background:#F5F7F5; }
[data-testid="stHeader"] { background:rgba(245,247,245,.94); }
[data-testid="stSidebar"] { background:#EFF3F0; border-right:1px solid #DDE5E0; }
[data-testid="stSidebar"] .stMarkdown p { color:#50675C; }
[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p { color:#53695D !important; }
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p { color:#324B40 !important; font-weight:600; }
[data-testid="stSidebar"] [data-baseweb="select"] > div { background:#FFFFFF; border-color:#CFDAD2; }
[data-testid="stSidebar"] h3 { font-size:1.03rem; letter-spacing:-.02em; color:#2B4539; }
.block-container { padding-top:.95rem; padding-bottom:2.0rem; max-width:1510px; }
h1,h2,h3 { letter-spacing:-.026em; color:#203A35; }
h3 { font-size:1.12rem !important; font-weight:690 !important; }
/* Shorter hero gives the map more room above the fold. */
.hero { position:relative; overflow:hidden; background:linear-gradient(112deg,#FFFFFF 0%,#FFFFFF 66%,#F2F7F1 100%);
        border:1px solid #E1E9E1; border-radius:17px;
        padding:15px 26px 17px; margin-bottom:9px; }
.hero::before { content:""; position:absolute; top:0; left:0; width:4px; height:100%; background:#789B6D; }
.hero .eyebrow { color:#628867; font-size:.70rem; text-transform:uppercase;
                 letter-spacing:.15em; font-weight:760; margin-bottom:6px; }
.hero h1 { font-size:1.95rem; font-weight:750; color:#203A35; margin:0 0 5px; line-height:1.16; }
.hero p { color:#50675B; font-size:.92rem; margin:0; max-width:920px; line-height:1.48; }
/* Compact KPIs: one consistent height and tighter vertical rhythm. */
[data-testid="stMetric"] { background:#FFFFFF; border:1px solid #E1E8E2; border-radius:14px;
                            padding:13px 17px; min-height:96px; box-shadow:0 2px 6px rgba(27,55,44,.023); }
[data-testid="stMetricLabel"] { font-size:.82rem; color:#51675B; }
[data-testid="stMetricValue"] {font-size:1.7rem; font-weight:720; color:#213A35; }
[data-testid="stVerticalBlockBorderWrapper"] { border-radius:16px; }
[data-testid="stVerticalBlockBorderWrapper"] > div { border-color:#DEE6DF !important; }
[data-baseweb="tag"] { background-color:#E4EEDB !important; color:#315B3D !important; }
[data-baseweb="tag"] * { color:#315B3D !important; }
[data-testid="stSidebar"] [data-testid="stBaseButton-secondary"] { border-color:#D6E0D3; color:#456646; }
[data-testid="stSidebar"] [data-testid="stBaseButton-secondary"]:hover { border-color:#8EAC83; }
.legend-grid { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:11px 15px; padding-top:5px; }
.legend-item { display:flex; align-items:center; min-width:0; gap:7px; font-size:.79rem; color:#455D54; }
.legend-item .swatch {width:9px;height:9px;border-radius:4px;flex-shrink:0;}
.legend-item .name {white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
.legend-item .count {font-variant-numeric:tabular-nums; color:#566D61; margin-left:auto;}
.section-note { font-size:.82rem; color:#566B60; line-height:1.5; }
.pill { display:inline-block; padding:5px 11px; border:1px solid #D9E7D7;
        border-radius:30px; font-size:.76rem; font-weight:650; color:#527B53; background:#F0F6EF; }
.selected-incident { padding:12px 15px; border-left:3px solid #719944;
                     border-radius:7px; background:#F2F7EE; color:#2E4B41; font-size:.89rem; }
.trend-note { font-size:.83rem; color:#53695D; margin-top:-1px; margin-bottom:2px; }
.trend-note strong { color:#2C5E57; font-weight:670; }
/* Guardrails for viewers whose browser/Streamlit has Dark mode selected.
   Our cards, hero and charts are designed for a light background, so make
   foreground and interactive widgets explicit instead of relying on theme vars. */
[data-testid="stAppViewContainer"] { color:#233C38 !important; }
[data-testid="stAppViewContainer"] [data-testid="stHeading"] h1,
[data-testid="stAppViewContainer"] [data-testid="stHeading"] h2,
[data-testid="stAppViewContainer"] [data-testid="stHeading"] h3,
[data-testid="stAppViewContainer"] [data-testid="stHeading"] h4,
[data-testid="stAppViewContainer"] [data-testid="stHeading"] h5,
[data-testid="stAppViewContainer"] [data-testid="stHeading"] h6,
[data-testid="stAppViewContainer"] [data-testid="stMarkdownContainer"] h1,
[data-testid="stAppViewContainer"] [data-testid="stMarkdownContainer"] h2,
[data-testid="stAppViewContainer"] [data-testid="stMarkdownContainer"] h3 { color:#233C38 !important; }
[data-testid="stAppViewContainer"] [data-testid="stCaptionContainer"],
[data-testid="stAppViewContainer"] [data-testid="stCaptionContainer"] p,
[data-testid="stAppViewContainer"] [data-testid="stCaptionContainer"] span,
[data-testid="stAppViewContainer"] .stMarkdown > p,
[data-testid="stAppViewContainer"] [data-testid="stMarkdownContainer"] > p {
  color:#53695D !important;
}
[data-testid="stSidebar"] [data-baseweb="select"] > div {
  background:#FFFFFF !important; color:#233C38 !important;
  border:1px solid #CFDAD2 !important;
}
[data-testid="stSidebar"] [data-baseweb="select"] [role="combobox"],
[data-testid="stSidebar"] [data-baseweb="select"] input,
[data-testid="stSidebar"] [data-baseweb="select"] [data-testid="stMarkdownContainer"],
[data-testid="stSidebar"] [data-baseweb="select"] span {
  color:#233C38 !important;
}
[data-testid="stSidebar"] [data-baseweb="select"] svg {
  color:#233C38 !important; fill:#233C38 !important;
}
[data-testid="stSidebar"] [data-testid="stBaseButton-secondary"],
[data-testid="stSidebar"] [data-testid="stLinkButton"] a {
  background:#FFFFFF !important; color:#315B3D !important;
  border-color:#D6E0D3 !important;
}
[data-testid="stSidebar"] [data-testid="stBaseButton-secondary"] p,
[data-testid="stSidebar"] [data-testid="stLinkButton"] p {
  color:#315B3D !important;
}
[data-testid="stVerticalBlockBorderWrapper"] > div {
  border-color:#DEE6DF !important;
}
[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary p,
[data-testid="stExpander"] [data-testid="stMarkdownContainer"] p {
  color:#324B40 !important;
}
/* On narrow screens retain reading order and avoid oversized headings. */
@media (max-width:900px) { .hero {padding:15px 18px;} .hero h1 {font-size:1.65rem;} [data-testid="stMetric"] {min-height:88px;} }
</style>
""", unsafe_allow_html=True)

DATAFILE = Path(__file__).parent / "data" / "animal_rescues.csv"

# The 32 London boroughs plus the City of London. The source data also contains
# a few incidents outside London and some with no borough recorded; those stay
# in the incident counts but are not counted as boroughs.
LONDON_BOROUGHS = {
    "Barking And Dagenham", "Barnet", "Bexley", "Brent", "Bromley", "Camden",
    "City Of London", "Croydon", "Ealing", "Enfield", "Greenwich", "Hackney",
    "Hammersmith And Fulham", "Haringey", "Harrow", "Havering", "Hillingdon",
    "Hounslow", "Islington", "Kensington And Chelsea", "Kingston Upon Thames",
    "Lambeth", "Lewisham", "Merton", "Newham", "Redbridge",
    "Richmond Upon Thames", "Southwark", "Sutton", "Tower Hamlets",
    "Waltham Forest", "Wandsworth", "Westminster",
}

@st.cache_data(show_spinner=False)
def get_data(raw: bytes) -> pd.DataFrame:
    data = prepare_data(load_csv(raw))
    # The published dataset has inconsistent case; reconcile identical names.
    for field in ("animal", "borough"):
        data[field] = (
            data[field].astype("string").str.strip().str.casefold().str.title()
            .fillna("Unknown" if field == "animal" else "Not Recorded")
        )
    return data

if DATAFILE.exists():
    raw_csv = DATAFILE.read_bytes()
else:
    st.warning("The project's data/animal_rescues.csv is missing.")
    upload = st.file_uploader("Upload the animal rescue incidents CSV", type=["csv"])
    if upload is None:
        st.link_button("Get the original dataset", SOURCE)
        st.stop()
    raw_csv = upload.getvalue()

try:
    all_df = get_data(raw_csv)
except Exception as exc:
    st.error(f"Could not load incident data: {exc}")
    st.stop()

year_values = sorted(int(y) for y in all_df["year"].dropna().unique())
if not year_values:
    st.error("No valid incident years were found in this dataset.")
    st.stop()

default_year = 2025 if 2025 in year_values else year_values[-1]
all_animal = sorted(str(a) for a in all_df["animal"].dropna().unique())
all_boroughs = sorted(str(b) for b in all_df["borough"].dropna().unique())

# Use an empty multiselect to mean ALL records: avoids dozens of chips by default.
def reset_filters():
    st.session_state["filter_years"] = (default_year, default_year)
    st.session_state["filter_animals"] = []
    st.session_state["filter_boroughs"] = []

with st.sidebar:
    st.markdown("### Explore the data")
    st.caption("Filter rescue records by year, animal category and borough.")
    years = st.slider(
        "Year range", min_value=year_values[0], max_value=year_values[-1],
        value=(default_year, default_year), key="filter_years"
    )
    animals = st.multiselect(
        "Animal type", options=all_animal, default=[],
        placeholder="All animal types", key="filter_animals"
    )
    boroughs = st.multiselect(
        "London borough", options=all_boroughs, default=[],
        placeholder="All London boroughs", key="filter_boroughs"
    )
    st.caption("Empty selection = all categories.")
    st.button("Reset filters", on_click=reset_filters, use_container_width=True)
    st.divider()
    st.caption("Data · London Fire Brigade / Greater London Authority")
    st.link_button("View the original dataset", SOURCE, use_container_width=True)

mask = all_df["year"].between(*years)
if animals:
    mask &= all_df["animal"].isin(animals)
if boroughs:
    mask &= all_df["borough"].isin(boroughs)
base = all_df.loc[mask].copy()

st.markdown("""
<div class="hero">
  <div class="eyebrow">Greater London &nbsp; / &nbsp; Urban data atlas &nbsp; / &nbsp; 01</div>
  <h1>Animal Rescues in London</h1>
  <p>Explore where animal rescues happen, how incidents change over time, and which animal categories are most often recorded.</p>
</div>
""", unsafe_allow_html=True)

if base.empty:
    st.info("No incidents match the selected filters. Select a different year, animal type or borough.")
    st.stop()

# High-frequency categories get individual slices; low-frequency categories
# are grouped as Other animals, rather than a 25+ item scrollable legend.
counts = base["animal"].value_counts()
leading_animals = counts.head(6).index.tolist()
other_animals = [name for name in counts.index if name not in leading_animals]
grouped_counts = [(name, int(counts[name])) for name in leading_animals]
if other_animals:
    grouped_counts.append(("Other animals", int(counts.loc[other_animals].sum())))

PALETTE = {
    "Cat": "#557C99", "Bird": "#9AB64E", "Dog": "#307F77",
    "Fox": "#D58E59", "Deer": "#8B82AE", "Horse": "#BA996C",
    "Squirrel": "#B7748D", "Other animals": "#9EACA5",
}
EXTRA_COLORS = ["#719A5E", "#759EAE", "#B29266", "#8E81B6", "#B66F73", "#5C9482", "#967E69"]
chart_colors = {name: PALETTE.get(name, EXTRA_COLORS[i % len(EXTRA_COLORS)])
                for i, (name, _) in enumerate(grouped_counts)}

st.markdown("<span class='pill'>Selected period: " + escape(str(years[0])) +
            ("" if years[0] == years[1] else "–" + escape(str(years[1]))) + "</span>",
            unsafe_allow_html=True)

# A keyed selection is retained during interaction, but reset whenever the sidebar
# context changes to avoid interpreting a stale slice index as another animal.
selection_key_inputs = repr((years, tuple(sorted(animals)), tuple(sorted(boroughs)))).encode()
selection_hash = sha1(selection_key_inputs).hexdigest()[:10]
if "chart_reset_counter" not in st.session_state:
    st.session_state["chart_reset_counter"] = 0
chart_key = f"donut_{selection_hash}_{st.session_state['chart_reset_counter']}"

metrics_placeholder = st.container()
map_col, chart_col = st.columns([1.88, 1], gap="small")

with chart_col:
    with st.container(border=True):
        st.subheader("Rescues by animal type")
        st.caption("Select a category to filter the entire dashboard.")
        echarts_spec = {
            "tooltip": {"trigger": "item", "formatter": "{b}: {c} incidents ({d}%)"},
            "color": [chart_colors[name] for name, _ in grouped_counts],
            "series": [{
                "name": "Animal rescues", "type": "pie", "radius": ["50%", "79%"],
                "center": ["50%", "49%"], "selectedMode": "single", "selectedOffset": 9,
                "data": [{"name": name, "value": value} for name, value in grouped_counts],
                "label": {"show": False},
                "emphasis": {"scale": True, "scaleSize": 5},
                "itemStyle": {"borderWidth": 3, "borderColor": "#FFFFFF"},
            }],
        }
        event = st.echarts_chart(
            echarts_spec, key=chart_key, on_select="rerun", height=275,
            alt="Donut chart showing animal rescue incident counts by type. Select a slice to filter the map."
        )
        chart_names = [name for name, _ in grouped_counts]
        try:
            indices = [
                idx for selected_group in event.selection.selected
                if selected_group.get("series_index") == 0
                for idx in selected_group.get("data_indices", [])
            ]
        except (AttributeError, KeyError, TypeError):
            indices = []
        selected_name = chart_names[indices[0]] if indices and 0 <= indices[0] < len(chart_names) else None
        legend = "<div class='legend-grid'>"
        for name, count in grouped_counts:
            legend += ("<div class='legend-item'>"
                       f"<span class='swatch' style='background:{chart_colors[name]}'></span>"
                       f"<span class='name' title='{escape(name)}'>{escape(name)}</span>"
                       f"<span class='count'>{count:,}</span></div>")
        legend += "</div>"
        st.markdown(legend, unsafe_allow_html=True)
        if selected_name:
            st.caption(f"**Showing: {selected_name}** · Click the selected slice again, or clear the chart selection.")
            def clear_chart_selection():
                st.session_state["chart_reset_counter"] += 1
            st.button("Clear chart selection", use_container_width=True,
                      on_click=clear_chart_selection)
        else:
            st.caption("Click any slice to update the map, KPIs and lower charts.")

if selected_name == "Other animals":
    filtered = base.loc[base["animal"].isin(other_animals)].copy()
elif selected_name:
    filtered = base.loc[base["animal"].eq(selected_name)].copy()
else:
    filtered = base

with metrics_placeholder:
    a, b, c, d = st.columns(4, gap="small")
    a.metric("Rescue incidents", f"{len(filtered):,}")
    london_only = filtered.loc[filtered["borough"].isin(LONDON_BOROUGHS), "borough"]
    b.metric("Boroughs represented", f"{london_only.nunique():,}")
    top_type = filtered["animal"].value_counts().index[0] if not filtered.empty else "—"
    c.metric("Most frequent animal", top_type)
    coord_pct = filtered["latitude"].notna().mean() if not filtered.empty else float("nan")
    d.metric("Records mapped", f"{coord_pct:.1%}" if pd.notna(coord_pct) else "—")

with map_col:
    with st.container(border=True):
        st.subheader("Where did rescues occur?")
        st.caption("Incident locations · color-coded by animal · hover or select a point")
        points = filtered.dropna(subset=["latitude", "longitude"]).copy()
        if points.empty:
            st.info("No usable coordinates exist for the selected incidents.")
        else:
            if len(points) > 12000:
                points = points.sample(12000, random_state=42)
                st.caption("Displaying a reproducible 12,000-point sample; all records are included in the indicators.")
            points["map_group"] = points["animal"].where(points["animal"].isin(leading_animals), "Other animals")
            points["marker_color"] = points["map_group"].map(chart_colors).fillna("#8495A8")
            points["date_label"] = points["incident_date"].dt.strftime("%d %b %Y").fillna("Not recorded")
            # Deck.gl accepts RGB triples and supports picking/hover details.
            # Do not expose source-record identifiers or precise addresses.
            points["point_rgb"] = points["marker_color"].apply(
                lambda hx: [int(hx[pos:pos + 2], 16) for pos in (1, 3, 5)]
            )
            map_fields = ["latitude", "longitude", "point_rgb", "animal", "borough", "date_label"]
            # The map key changes when the sidebar/donut context changes, so an
            # old point selection cannot be misinterpreted as a new record.
            map_context = repr((years, tuple(sorted(animals)), tuple(sorted(boroughs)), selected_name)).encode()
            map_key = "incident_map_" + sha1(map_context).hexdigest()[:12]
            layer = pdk.Layer(
                "ScatterplotLayer", data=points[map_fields], id="incidents",
                get_position="[longitude, latitude]", get_fill_color="point_rgb",
                get_radius=90, radius_min_pixels=3.5, radius_max_pixels=9,
                pickable=True, auto_highlight=True, opacity=0.82,
            )
            deck = pdk.Deck(
                layers=[layer],
                initial_view_state=pdk.ViewState(
                    latitude=51.5074, longitude=-0.1278, zoom=9.1, pitch=0,
                ),
                # Always use the light CARTO Positron basemap. The app uses a
                # light custom design regardless of the visitor's theme.
                map_style="https://basemaps.cartocdn.com/gl/positron-gl-style/style.json",
                tooltip={
                    "html": (
                        "<div style='font-weight:700;font-size:13px'>{animal}</div>"
                        "<div style='margin-top:5px'>Date: {date_label}</div>"
                        "<div>Borough: {borough}</div>"
                        "<div style='opacity:.78;margin-top:5px'>Approximate location</div>"
                    ),
                    "style": {
                        "backgroundColor": "#182434", "color": "#fff",
                        "borderRadius": "8px", "fontSize": "12px", "padding": "10px 12px",
                    },
                },
            )
            map_event = st.pydeck_chart(
                deck, key=map_key, on_select="rerun",
                selection_mode="single-object", height=590,
            )
            st.caption("Hover for details · Click a point to inspect its record.")
            try:
                map_selection = map_event.selection.objects.get("incidents", [])
            except (AttributeError, KeyError, TypeError):
                map_selection = []
            if map_selection:
                selected_point = map_selection[0]
                animal_label = escape(str(selected_point.get("animal", "Unknown")))
                date_label = escape(str(selected_point.get("date_label", "Not recorded")))
                borough_label = escape(str(selected_point.get("borough", "Not recorded")))
                st.markdown(
                    f'<div class="selected-incident"><strong>Selected incident</strong> &nbsp;·&nbsp; '
                    f'{animal_label} &nbsp;·&nbsp; {date_label} &nbsp;·&nbsp; '
                    f'{borough_label}<br><span style="color:#718379;font-size:.80rem">'
                    f'Location is approximate; not an incident address.</span></div>',
                    unsafe_allow_html=True,
                )
        st.caption("Locations are approximate where rounded British National Grid coordinates were used. Points represent incidents, not individual animals.")

# Use the full content width for the only remaining lower visualization.
# This avoids the uneven empty right-hand column from the removed borough chart.
with st.container(border=True):
    st.subheader("Rescue incidents over time")
    st.caption("Monthly recorded incidents · updates with the filters and chart selection")
    monthly = filtered.dropna(subset=["incident_date"]).copy()
    if monthly.empty:
        st.info("No usable dates are available for this selection.")
    else:
        by_month = monthly.groupby(monthly["incident_date"].dt.to_period("M")).size()
        # Show explicit zeroes for months with no incidents rather than joining
        # disjoint periods with a line. Include the whole selected year range.
        # Stop at the last month in the dataset, so months that have not been
        # published yet are not drawn as zero.
        last_data_month = all_df["incident_date"].max().to_period("M")
        end_month = min(pd.Period(f"{years[1]}-12", freq="M"), last_data_month)
        full_period = pd.period_range(start=f"{years[0]}-01", end=end_month, freq="M")
        by_month = by_month.reindex(full_period, fill_value=0)
        trend = pd.DataFrame({
            "Month": by_month.index.to_timestamp(),
            "Incidents": by_month.to_numpy(dtype=int),
        })
        peak = trend.loc[trend["Incidents"].idxmax()]
        st.markdown(
            f'<div class="trend-note"><strong>Peak month:</strong> '
            f'{escape(peak["Month"].strftime("%B %Y"))} &nbsp;·&nbsp; '
            f'{int(peak["Incidents"]):,} recorded incidents</div>',
            unsafe_allow_html=True,
        )
        fig = px.line(trend, x="Month", y="Incidents", markers=True)
        fig.update_traces(
            line_color="#307F77", marker_color="#307F77", line_width=3,
            marker_size=6, fill="tozeroy", fillcolor="rgba(48,127,119,.075)",
            hovertemplate="%{x|%B %Y}<br>%{y:,} incidents<extra></extra>",
        )
        fig.update_layout(
            margin=dict(l=56, r=28, t=16, b=58), height=335,
            xaxis_title=None, yaxis_title="Incidents",
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#40584E"),
            hoverlabel=dict(bgcolor="#FFFFFF", font_color="#233C38", bordercolor="#DEE6DF"),
            xaxis=dict(
                showgrid=False, automargin=True, tickfont=dict(size=11),
                tickformat="%b" if years[0] == years[1] else "%b %Y",
                tickangle=0,
                **({"dtick": "M1"} if years[0] == years[1] else {}),
            ),
            yaxis=dict(gridcolor="#E7EBE7", zeroline=False, automargin=True, rangemode="tozero"),
        )
        st.plotly_chart(fig, use_container_width=True, theme=None,
                        config={"displaylogo": False, "responsive": True})

with st.expander("Explore the incident records · Download CSV"):
    columns = ["incident_date", "year", "animal", "borough", "latitude", "longitude"]
    st.dataframe(filtered[columns].head(1000), use_container_width=True, hide_index=True)
    st.download_button(
        "Download filtered incidents (CSV)",
        data=filtered[columns].to_csv(index=False).encode("utf-8-sig"),
        file_name="animal_rescues_filtered.csv", mime="text/csv"
    )

st.divider()
st.markdown("**About this dataset and dashboard**")
st.markdown(
    "This independent interactive GIS dashboard uses London Fire Brigade incident records "
    "made available through the London Datastore. It was developed following an Esri "
    "*The Power of Where: Communicating with Maps* exercise, without depending on the "
    "temporary MOOC account or Esri training layers. **Counts refer to recorded incidents**, "
    "not individual animals. Geographic differences may reflect reporting practices and "
    "should not be interpreted as a measure of animal welfare risk without further evidence."
)
st.caption(
    "Data: London Fire Brigade / Greater London Authority · Open Government Licence v3.0 · "
    "Map tiles © OpenStreetMap contributors / CARTO"
)
st.link_button("Original dataset and licence", SOURCE)

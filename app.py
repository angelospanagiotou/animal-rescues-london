"""Animal Rescues in London — public, interactive GIS portfolio dashboard.

Designed for Streamlit Community Cloud. Uses public LFB incident records.
"""
from hashlib import sha1
from html import escape
from pathlib import Path

import pandas as pd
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
:root { --ink:#142238; --muted:#627185; --line:#E4EAF1; --teal:#0D9488; }
[data-testid="stAppViewContainer"] { background: #F7F9FC; }
[data-testid="stSidebar"] { background: #EEF3F8; }
[data-testid="stSidebar"] .stMarkdown p { color: #53637A; }
.block-container { padding-top: 1.3rem; padding-bottom: 2rem; max-width: 1580px; }
h1, h2, h3 { letter-spacing: -.025em; color: #142238; }
h3 { font-size: 1.23rem !important; }
.hero { background: linear-gradient(110deg,#142238 0%,#1B3555 70%,#1A5760 100%);
        border-radius: 17px; color: #FFFFFF; padding: 27px 34px 29px; margin-bottom: 17px;
        box-shadow:0 12px 30px rgba(20,34,56,.08); }
.hero .eyebrow {color:#81E6D9; font-size:.72rem; text-transform:uppercase; font-weight:750;
                 letter-spacing:.145em; margin-bottom:8px;}
.hero h1 {color:#FFFFFF; font-size:2.35rem; margin:0 0 7px; line-height:1.13;}
.hero p {color:#D9E7F0; font-size:.98rem; margin:0; max-width:720px;}
[data-testid="stMetric"] { background:#FFFFFF; border:1px solid #E5EAF1; border-radius:13px;
                             padding:15px 19px; box-shadow:0 2px 8px rgba(20,34,56,.025); }
[data-testid="stMetricLabel"] {font-size:.84rem; color:#65748A;}
[data-testid="stMetricValue"] {font-size:1.74rem; font-weight:650; color:#142238;}
[data-testid="stVerticalBlockBorderWrapper"] { border-radius:14px; }
.legend-grid { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:8px 14px; }
.legend-item {display:flex; align-items:center; min-width:0; gap:7px; font-size:.81rem; color:#34455D;}
.legend-item .swatch {width:9px;height:9px;border-radius:3px;flex-shrink:0;}
.legend-item .name {white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
.legend-item .count {font-variant-numeric:tabular-nums; color:#718096; margin-left:auto;}
.section-note {font-size:.83rem;color:#6D7B8C;line-height:1.55;}
.pill { display:inline-block; padding:4px 11px; border-radius:40px;
        font-weight:600; font-size:.78rem; color:#10635F; background:#DFF5F0; }
</style>
""", unsafe_allow_html=True)

DATAFILE = Path(__file__).parent / "data" / "animal_rescues.csv"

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
    st.caption("Change the filters to explore incidents across Greater London.")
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
    st.caption("Leave a category empty to include **all** options.")
    st.button("Reset filters", on_click=reset_filters, use_container_width=True)
    st.divider()
    st.caption("Source: London Fire Brigade / Greater London Authority")
    st.link_button("View the original dataset", SOURCE, use_container_width=True)

mask = all_df["year"].between(*years)
if animals:
    mask &= all_df["animal"].isin(animals)
if boroughs:
    mask &= all_df["borough"].isin(boroughs)
base = all_df.loc[mask].copy()

st.markdown("""
<div class="hero">
  <div class="eyebrow">Interactive GIS · London Fire Brigade</div>
  <h1>Animal Rescues in London</h1>
  <p>Explore where and when animal rescue incidents were recorded, and how patterns differ across animal types and boroughs.</p>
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
    "Cat": "#7138B8", "Bird": "#2E7CBF", "Dog": "#18A35B",
    "Fox": "#E47D35", "Deer": "#149E9B", "Horse": "#C49B1D",
    "Squirrel": "#D65E92", "Other animals": "#8495A8",
}
EXTRA_COLORS = ["#7756C2", "#24A0C2", "#C47154", "#0D9488", "#A8559B", "#57759E", "#B28D41"]
chart_colors = {name: PALETTE.get(name, EXTRA_COLORS[i % len(EXTRA_COLORS)])
                for i, (name, _) in enumerate(grouped_counts)}

st.markdown("<span class='pill'>Selected period: " + escape(str(years[0])) +
            ("" if years[0] == years[1] else "–" + escape(str(years[1]))) + "</span>",
            unsafe_allow_html=True)
st.write("")

# A keyed selection is retained during interaction, but reset whenever the sidebar
# context changes to avoid interpreting a stale slice index as another animal.
selection_key_inputs = repr((years, tuple(sorted(animals)), tuple(sorted(boroughs)))).encode()
selection_hash = sha1(selection_key_inputs).hexdigest()[:10]
if "chart_reset_counter" not in st.session_state:
    st.session_state["chart_reset_counter"] = 0
chart_key = f"donut_{selection_hash}_{st.session_state['chart_reset_counter']}"

metrics_placeholder = st.container()
map_col, chart_col = st.columns([1.7, 1], gap="large")

with chart_col:
    with st.container(border=True):
        st.subheader("Rescues by animal type")
        st.caption("Select a slice to filter the map and the statistics.")
        echarts_spec = {
            "tooltip": {"trigger": "item", "formatter": "{b}: {c} incidents ({d}%)"},
            "color": [chart_colors[name] for name, _ in grouped_counts],
            "series": [{
                "name": "Animal rescues", "type": "pie", "radius": ["47%", "81%"],
                "center": ["50%", "49%"], "selectedMode": "single", "selectedOffset": 9,
                "data": [{"name": name, "value": value} for name, value in grouped_counts],
                "label": {"show": False},
                "emphasis": {"scale": True, "scaleSize": 5},
                "itemStyle": {"borderWidth": 2, "borderColor": "#FFFFFF"},
            }],
        }
        event = st.echarts_chart(
            echarts_spec, key=chart_key, on_select="rerun", height=305,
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
    b.metric("Boroughs represented", f"{filtered['borough'].nunique():,}")
    top_type = filtered["animal"].value_counts().index[0] if not filtered.empty else "—"
    c.metric("Most frequent animal", top_type)
    coord_pct = filtered["latitude"].notna().mean() if not filtered.empty else float("nan")
    d.metric("Records mapped", f"{coord_pct:.0%}" if pd.notna(coord_pct) else "—")

with map_col:
    with st.container(border=True):
        st.subheader("Where did rescues occur?")
        st.caption("Incident locations · coloured by animal category · zoom and pan to explore")
        points = filtered.dropna(subset=["latitude", "longitude"]).copy()
        if points.empty:
            st.info("No usable coordinates exist for the selected incidents.")
        else:
            if len(points) > 12000:
                points = points.sample(12000, random_state=42)
                st.caption("Displaying a reproducible 12,000-point sample; all records are included in the indicators.")
            points["map_group"] = points["animal"].where(points["animal"].isin(leading_animals), "Other animals")
            points["marker_color"] = points["map_group"].map(chart_colors).fillna("#8495A8")
            st.map(
                points[["latitude", "longitude", "marker_color"]],
                latitude="latitude", longitude="longitude", color="marker_color",
                size=13, zoom=9, height=510,
            )
        st.caption("Locations are approximate where rounded British National Grid coordinates were used. Points represent incidents, not individual animals.")

left_bottom, right_bottom = st.columns([1.7, 1], gap="large")
with left_bottom:
    with st.container(border=True):
        st.subheader("Rescue incidents over time")
        monthly = filtered.dropna(subset=["incident_date"]).copy()
        if monthly.empty:
            st.info("No usable dates are available for this selection.")
        else:
            trend = monthly.groupby(monthly["incident_date"].dt.to_period("M")).size().rename("Incidents").reset_index()
            trend["Month"] = trend["incident_date"].dt.to_timestamp()
            fig = px.line(trend, x="Month", y="Incidents", markers=True)
            fig.update_traces(
                line_color="#177F95", marker_color="#177F95",
                line_width=3, marker_size=6,
                hovertemplate="%{x|%B %Y}<br>%{y:,} incidents<extra></extra>",
            )
            # Reserve enough space for month labels; the previous 5-pixel
            # bottom margin clipped the dates in the deployed dashboard.
            fig.update_layout(
                margin=dict(l=48, r=18, t=18, b=62), height=370,
                xaxis_title=None, yaxis_title="Incidents",
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#34455D"),
                xaxis=dict(
                    showgrid=False, automargin=True, tickfont=dict(size=11),
                    tickformat="%b" if years[0] == years[1] else "%b %Y",
                    tickangle=0,
                    **({"dtick": "M1"} if years[0] == years[1] else {}),
                ),
                yaxis=dict(gridcolor="#E5ECF3", zeroline=False, automargin=True),
            )
            st.plotly_chart(fig, use_container_width=True, theme=None)
with right_bottom:
    with st.container(border=True):
        st.subheader("Borough comparison")
        st.caption("Top 10 boroughs by recorded incident count")
        ranking = filtered["borough"].value_counts().head(10).rename_axis("Borough").reset_index(name="Incidents")
        ranking = ranking.sort_values("Incidents")
        fig = px.bar(
            ranking, y="Borough", x="Incidents", orientation="h",
            text="Incidents",
        )
        fig.update_traces(
            marker_color="#11998F", textposition="outside", textfont_size=11,
            cliponaxis=False,
            hovertemplate="%{y}<br>%{x:,} incidents<extra></extra>",
        )
        # The previous zero-pixel left margin hid borough names entirely.
        fig.update_layout(
            margin=dict(l=164, r=42, t=15, b=52), height=390,
            yaxis_title=None, xaxis_title="Incidents",
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#34455D"),
            xaxis=dict(gridcolor="#E5ECF3", zeroline=False,
                       range=[0, max(1, int(ranking["Incidents"].max())) * 1.22],
                       automargin=True, tickfont=dict(size=11)),
            yaxis=dict(showgrid=False, automargin=True, tickfont=dict(size=11)),
        )
        st.plotly_chart(fig, use_container_width=True, theme=None)

with st.expander("Explore the incident records · Download CSV"):
    columns = ["incident_date", "year", "animal", "borough", "latitude", "longitude"]
    st.dataframe(filtered[columns].head(1000), use_container_width=True, hide_index=True)
    st.download_button(
        "Download filtered incidents (CSV)",
        data=filtered[columns].to_csv(index=False).encode("utf-8-sig"),
        file_name="animal_rescues_filtered.csv", mime="text/csv"
    )

st.divider()
st.markdown("**About this dashboard**")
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

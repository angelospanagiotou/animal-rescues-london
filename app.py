"""Portfolio-ready Streamlit application built from the public LFB animal rescue dataset."""
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st
from data_utils import load_csv, prepare_data, SOURCE

st.set_page_config(page_title='Animal Rescues in London | GIS Dashboard', page_icon='🐾', layout='wide')
st.markdown('''<style>
.block-container {padding-top:1.75rem;padding-bottom:2rem;}
[data-testid="stMetric"] {border:1px solid rgba(128,128,128,.22);border-radius:11px;padding:13px 15px;}
</style>''', unsafe_allow_html=True)

st.title('Animal Rescues in London')
st.caption('Interactive spatial exploration • London Fire Brigade incidents • Independent portfolio project')

DATAFILE = Path(__file__).parent / 'data' / 'animal_rescues.csv'

@st.cache_data(show_spinner=False)
def get_data(raw):
    return prepare_data(load_csv(raw))

if DATAFILE.exists():
    source = DATAFILE.read_bytes()
else:
    st.warning('The source dataset has not yet been added. Upload it below to preview the application. For public deployment, place the CSV at data/animal_rescues.csv.')
    uploaded = st.file_uploader('Upload the London Fire Brigade animal rescue CSV', type=['csv'])
    if uploaded is None:
        st.markdown(f'[Get the official source dataset]({SOURCE})')
        st.stop()
    source = uploaded.getvalue()

try:
    with st.spinner('Loading incidents…'):
        all_df = get_data(source)
        # Merge inconsistent capitalization in the published source (e.g. Cat/cat, BARNET/Barnet).
        for field in ('animal', 'borough'):
            all_df[field] = all_df[field].astype('string').str.strip().str.casefold().str.title()
except Exception as exc:
    st.error('Could not load the CSV: ' + str(exc))
    st.stop()

has_years = all_df['year'].dropna()
if has_years.empty:
    st.error('No valid years detected in the source dataset.')
    st.stop()

available_years = sorted(int(y) for y in has_years.unique())
default_year = 2025 if 2025 in available_years else available_years[-1]
all_animal = sorted(str(a) for a in all_df['animal'].unique())
all_boroughs = sorted(str(b) for b in all_df['borough'].unique())

with st.sidebar:
    st.header('Explore the data')
    years = st.slider('Year range', min_value=available_years[0], max_value=available_years[-1], value=(default_year, default_year))
    animals = st.multiselect('Animal type', all_animal, default=all_animal, placeholder='Select animal types')
    boroughs = st.multiselect('London borough', all_boroughs, default=all_boroughs, placeholder='Select boroughs')
    st.divider()
    st.caption('Changes to these filters update all figures and the map.')
    st.markdown(f'[Original data: London Datastore]({SOURCE})')

base_filtered = all_df.loc[all_df['year'].between(years[0], years[1]) & all_df['animal'].isin(animals) & all_df['borough'].isin(boroughs)].copy()
if base_filtered.empty:
    st.info('No incidents match the current filters. Adjust the year, animal, or borough selection.')
    st.stop()

# ECharts supports native pie slice selection; this selection drives all other visualizations.
# Place the metrics container before the two columns so its metrics appear above the map.
metrics_container = st.container()
left, right = st.columns([1.8, 1], gap='large')
colors = px.colors.qualitative.Alphabet + px.colors.qualitative.Dark24
animal_colors = {animal: colors[i % len(colors)] for i, animal in enumerate(all_animal)}

with right:
    st.subheader('Rescues by animal type')
    animal_counts = base_filtered['animal'].value_counts().rename_axis('Animal').reset_index(name='Incidents')
    chart_names = animal_counts['Animal'].tolist()
    spec = {
        'tooltip': {'trigger': 'item', 'formatter': '{b}: {c} incidents ({d}%)'},
        'color': [animal_colors[name] for name in chart_names],
        'series': [{
            'name': 'Animal rescues',
            'type': 'pie',
            'radius': ['43%', '71%'],
            'center': ['50%', '45%'],
            'selectedMode': 'single',
            'selectedOffset': 9,
            'data': [{'name': row.Animal, 'value': int(row.Incidents)} for row in animal_counts.itertuples(index=False)],
            'label': {'show': False},
            'emphasis': {'scale': True},
            'itemStyle': {'borderWidth': 1, 'borderColor': '#ffffff'},
        }],
        'legend': {'type': 'scroll', 'orient': 'horizontal', 'bottom': 0, 'left': 'center', 'top': '85%'},
    }
    selection = st.echarts_chart(spec, key='animal_donut_crossfilter', on_select='rerun', height=480)
    selected_indices = [
        i for group in selection.selection.selected
        if group['series_index'] == 0
        for i in group['data_indices']
    ]
    chosen_animal = chart_names[selected_indices[0]] if selected_indices and 0 <= selected_indices[0] < len(chart_names) else None
    if chosen_animal:
        st.caption(f'Filtering the map and all statistics by **{chosen_animal}**. Double-click the chart to clear.')
    else:
        st.caption('Click a **slice** to filter the map and statistics. Double-click to clear. The legend only changes chart visibility.')

filtered = base_filtered.loc[base_filtered['animal'].eq(chosen_animal)].copy() if chosen_animal else base_filtered

with metrics_container:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric('Rescue incidents', f'{len(filtered):,}')
    c2.metric('Boroughs represented', f'{filtered["borough"].nunique():,}')
    top_type = filtered['animal'].value_counts().index[0] if not filtered.empty else '—'
    c3.metric('Most frequent animal type', top_type)
    c4.metric('Incidents with map coordinates', f'{filtered["latitude"].notna().mean():.0%}' if not filtered.empty else '—')

with left:
    st.subheader('Where did animal rescues occur?')
    points = filtered.dropna(subset=['latitude','longitude']).copy()
    if len(points):
        max_points = 12000
        if len(points) > max_points:
            points = points.sample(max_points, random_state=42)
            st.caption(f'Map displays a reproducible sample of {max_points:,} points; charts use all filtered records.')
        points['marker_color'] = points['animal'].map(animal_colors)
        st.map(points[['latitude','longitude','marker_color']], latitude='latitude', longitude='longitude', color='marker_color', size=14, zoom=9, height=500)
    else:
        st.info('No coordinates are available for the selected incidents.')
    st.caption('Markers represent incident locations. Where original latitude/longitude was missing, approximate locations were derived from the source’s rounded British National Grid coordinates (roughly 100-metre precision). These are not exact incident addresses or counts of animals.')

below_left, below_right = st.columns([1.8, 1], gap='large')
with below_left:
    st.subheader('Rescue incidents over time')
    monthly = filtered.dropna(subset=['incident_date']).copy()
    if not monthly.empty:
        trend = monthly.groupby(monthly['incident_date'].dt.to_period('M')).size().rename('Incidents').reset_index()
        trend['Month'] = trend['incident_date'].dt.to_timestamp()
        fig_line = px.line(trend, x='Month', y='Incidents', markers=True)
        fig_line.update_traces(line_color='#0096b8', marker_color='#0096b8')
        fig_line.update_layout(margin=dict(l=0,r=10,t=12,b=10), height=350, xaxis_title=None, yaxis_title='Incidents')
        st.plotly_chart(fig_line, use_container_width=True)
    else:
        st.info('The dataset does not contain usable incident dates for a monthly series.')
with below_right:
    st.subheader('Borough comparison')
    top_boroughs = filtered['borough'].value_counts().head(12).rename_axis('Borough').reset_index(name='Incidents')
    fig_bar = px.bar(top_boroughs.sort_values('Incidents'), y='Borough', x='Incidents', orientation='h')
    fig_bar.update_traces(marker_color='#24a59a')
    fig_bar.update_layout(margin=dict(l=0,r=5,t=10,b=5), height=350, yaxis_title=None, xaxis_title='Incidents')
    st.plotly_chart(fig_bar, use_container_width=True)

with st.expander('Explore records and download filtered data'):
    display_cols = [col for col in ['incident_date','year','animal','borough','latitude','longitude'] if col in filtered.columns]
    st.dataframe(filtered[display_cols].head(1000), use_container_width=True, hide_index=True)
    st.download_button('Download filtered incident data (CSV)', data=filtered[display_cols].to_csv(index=False).encode('utf-8-sig'), file_name='animal_rescues_filtered.csv', mime='text/csv')

st.divider()
st.markdown('**About this dashboard**  \nThis independent portfolio application uses public London Fire Brigade records to demonstrate spatial data communication. Developed following an Esri MOOC exercise, but without relying on its temporary ArcGIS account or training layers. Counts refer to recorded incidents (not individual animals). Apparent geographic patterns may be affected by reporting practices and should not be interpreted as animal welfare risk without further evidence.')
st.caption('Source: London Fire Brigade / Greater London Authority, London Datastore • Open Government Licence v3.0 • Base map tiles provided by Streamlit map services.')
st.link_button('View the official dataset', SOURCE)

# Animal Rescues in London

**An interactive GIS dashboard of London Fire Brigade animal-rescue incidents.**

[**Open the live dashboard**](https://animal-rescues-london.streamlit.app/) · [**Original dataset**](https://data.london.gov.uk/dataset/animal-rescue-incidents-attended-by-lfb-2ogkn)

Explore where animal rescues were recorded across Greater London, how incident counts change over time, and which animal categories occur most frequently. The interface uses a restrained, map-first *Modern Urban* design.

## What the dashboard does

- **Interactive incident map:** explore coloured incident points; hover or click for animal category, date and London borough. Locations are approximate where rounded grid coordinates were used.
- **Cross-filtering donut chart:** select an animal category to update the map, KPIs and monthly trend. Lower-frequency categories are combined under *Other animals*.
- **Sidebar filters:** filter by year range, animal category and borough; reset to restore the initial view.
- **KPIs:** filtered incident count, boroughs represented, most frequent animal, and percentage of records with valid map coordinates.
- **Monthly trend:** view recorded incidents by month across the selected period, including months with zero recorded incidents.
- **Data access:** inspect a subset of the filtered records and download the full filtered selection as CSV.

The **Borough comparison bar chart was removed** in the later design to keep the layout uncluttered. The monthly trend now spans the full content width beneath the map and donut chart.

## Data and preparation

**Source:** London Fire Brigade animal-rescue incident records, published through the Greater London Authority's London Datastore.

The dataset used for this project contains **14,484 incident records spanning 2009–2026**; the most recent year may be incomplete. The default dashboard view is 2025 (1,414 incidents in the prepared file). These figures describe **incidents**, not the number of animals rescued.

The prepared file, `data/animal_rescues.csv`, includes date, year, animal category, borough, latitude and longitude. Preparation included:

1. Converting incident dates from the downloaded Excel workbook into standard dates.
2. Standardising inconsistent capitalisation in animal and borough labels.
3. Where original latitude/longitude was absent, transforming rounded British National Grid eastings/northings from **EPSG:27700** into **EPSG:4326**.
4. Omitting detailed addresses and source incident identifiers from the portfolio CSV.

**Spatial precision:** Positions derived from rounded grid coordinates are approximate (roughly 100-metre precision in the source grid); do not treat them as exact incident addresses. The map uses a reproducible 12,000-point sample if more than 12,000 points match, but KPI and chart counts use all matching records.

## Tools

- **Python** and **pandas** — preparation, filtering, aggregation
- **Streamlit** — dashboard and application state
- **PyDeck / deck.gl** — interactive spatial point map and pop-ups
- **Apache ECharts (via Streamlit)** — interactive donut and cross-filtering
- **Plotly** — monthly trend chart
- **GitHub + Streamlit Community Cloud** — source hosting and deployment

## Run locally

Requires an appropriate version of Python and the dependencies listed in `requirements.txt`.

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The application reads `data/animal_rescues.csv`. If the file is absent, it provides a CSV upload option.

## Deployment

Streamlit Community Cloud deploys the `main` branch of this repository, with **`app.py`** as the entry point. Commits to the branch trigger an app update. Keep a backup of this repository and its prepared data; free hosting is subject to provider availability and policies.

## Interpretation and limitations

- Geographic distributions show *recorded rescue incidents*, not animal-welfare risk or neighbourhood-level need. Reporting practices and rescue activity may affect patterns.
- Borough totals are absolute incident counts, not rates adjusted for population, area or other exposures.
- The current implementation does not include the ArcGIS exercise's polygon overlay or map-click-to-filter behaviour. Selecting map points displays details; selecting a donut slice filters the dashboard.
- This project was developed as an independent implementation following the Esri **The Power of Where: Communicating with Maps** MOOC exercise. It is **not** a direct export of the original Esri ArcGIS Dashboard and does not rely on its temporary training account or layers.

## Attribution

Incident data: **London Fire Brigade / Greater London Authority**, via [London Datastore](https://data.london.gov.uk/dataset/animal-rescue-incidents-attended-by-lfb-2ogkn). The public source identifies **Open Government Licence v3.0**; consult the original dataset page for the applicable terms and attribution requirements.

Basemap: **© OpenStreetMap contributors / CARTO**.

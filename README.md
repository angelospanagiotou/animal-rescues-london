# Animal Rescues in London — Interactive GIS Dashboard

An independent, interactive portfolio dashboard using the original London Fire Brigade animal-rescue incident dataset, developed following an Esri *The Power of Where: Communicating with Maps* exercise. It does **not** rely on the temporary MOOC ArcGIS account.

## Data: verified against the supplied source file

- Source: London Fire Brigade animal rescue incidents, accessed via London Datastore.
- Original supplied file: `Animal Rescue incidents attended by LFB from Jan 2009.csv.xlsx` (an **Excel** workbook, despite the filename containing `.csv`).
- Included prepared file: `data/animal_rescues.csv`, converted from the user's uploaded workbook.
- Records: **14,484**, spanning **2009–2026** (latest year may be incomplete).
- Columns kept: incident date, year, animal category, borough, latitude, longitude.
- The original workbook stores dates as Excel numeric serials, which were converted to ISO dates.
- Where Latitude/Longitude was missing, coordinates were derived from the workbook's `Easting_rounded` and `Northing_rounded` using EPSG:27700 → EPSG:4326. These represent **approximate locations**, not exact incident addresses. Original detailed address/identifiers were excluded from the prepared dataset.
- The counts represent **incidents**, not individual animals or a measure of demand/risk.

Original source and attribution: London Fire Brigade / Greater London Authority, London Datastore — https://data.london.gov.uk/dataset/animal-rescue-incidents-attended-by-lfb-2ogkn. Check license and update terms before publishing; the public source is described as Open Government Licence v3.0.

## Features

- Filter incident records by **year range**, **animal type**, and **London borough**.
- Map incident locations with colors by animal type; a reproducible sample is displayed if more than 12,000 records match, while all filtered records are used for statistics.
- Pie chart of incidents by animal type; monthly time series; borough comparison bar chart.
- Indicators for number of incidents, boroughs, most common animal category, and percentage with valid map coordinates.
- CSV download of filtered data.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy to Streamlit Community Cloud

1. Create a GitHub repository, e.g. `animal-rescues-london`.
2. Upload everything in this folder, **including** `.streamlit/config.toml` and `data/animal_rescues.csv`.
3. Go to https://share.streamlit.io/ and sign in with GitHub.
4. Choose **Create app**, select the repo and its main branch, and set the entry point to `app.py`.
5. Deploy. Test the `*.streamlit.app` link in a logged-out browser window. Free hosted apps can sleep or be suspended subject to provider policy; keep the repo backed up.

## Relation to the ArcGIS exercise

This is a new implementation, not a byte-for-byte export of the original Esri Dashboard. It does not contain the Esri training-layer dependency, borough polygon boundary overlays, or map-click cross-filtering. Spatial markers are approximate for records with rounded BNG coordinates, and chart figures may differ from screenshots that show data subsets or filters.

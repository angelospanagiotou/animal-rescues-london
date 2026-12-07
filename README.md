# Animal Rescues in London

An interactive map of animal rescues attended by the London Fire Brigade, 2009 to 2026.

[**Open the live app**](https://animal-rescues-london.streamlit.app/) · [**ArcGIS Pro maps**](https://animal-rescues-london.streamlit.app/?view=arcgis) · [**Original dataset**](https://data.london.gov.uk/dataset/animal-rescue-incidents-attended-by-lfb-2ogkn)

The live app is on free hosting and can take up to a minute to wake up.

## What is in the app

**Interactive map**

- Choose an animal, a range of years, the months and one or more boroughs.
- Switch the map between single rescues and density.
- See the number of rescues, the count for each animal and the busiest month.
- Download the filtered records as CSV.

**ArcGIS Pro maps**

Five maps from the Esri course *The Power of Where: Communicating with Maps*, including a simplified flood simulation:

![3D flood simulation of Springfield, Oregon, made in ArcGIS Pro](images/flood_simulation.jpg)

## Data

Source: London Fire Brigade records, published on the London Datastore by the Greater London Authority.

The file has 14,484 incidents from January 2009 to October 2026. The app opens on 2025, with 1,414 incidents.

How the data was prepared (`data/animal_rescues.csv`):

1. Dates from the Excel workbook were turned into standard dates.
2. Animal and borough names were given the same capitalisation.
3. Where latitude and longitude were missing, the rounded British National Grid coordinates (EPSG:27700) were converted to latitude and longitude (EPSG:4326).
4. Addresses and incident numbers were left out.

## Limits

- Each point is one incident, not one animal.
- Points that come from rounded grid coordinates are only accurate to about 100 metres.
- Borough totals are counts. They are not adjusted for population or area.
- More recorded rescues in an area does not mean animals are at higher risk there.
- The Esri course used a different extract of the data, so the counts in its dashboard are lower.

## Files

| File | What it does |
| --- | --- |
| `app.py` | The page, filters, map and charts |
| `arcgis_gallery.py` | The ArcGIS Pro maps view |
| `data_utils.py` | Reads and cleans the CSV |
| `data/` | The prepared data |
| `images/` | Images of the ArcGIS maps |
| `.streamlit/config.toml` | Colours and font |

Tools: Python, pandas, Streamlit, PyDeck and Plotly. The second view shows work made in ArcGIS Pro and ArcGIS Dashboards.

## Run it on your computer

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Credits

Incident data: London Fire Brigade and Greater London Authority, Open Government Licence v3.0. Basemap: OpenStreetMap contributors and CARTO. ArcGIS maps: credits are shown with each image.

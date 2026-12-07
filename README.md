# Animal Rescues in London

A data story and interactive map of animal rescues attended by the London Fire Brigade, 2009 to 2026.

[**Open the story and map**](https://angelospanagiotou.github.io/animal-rescues-london/) · [**Streamlit app**](https://animal-rescues-london.streamlit.app/) · [**ArcGIS Pro maps**](https://animal-rescues-london.streamlit.app/?view=arcgis) · [**Original dataset**](https://data.london.gov.uk/dataset/animal-rescue-incidents-attended-by-lfb-2ogkn)

The Streamlit app is on free hosting and can be slow to start. The first link is a plain web page with the same story and a lighter map.

## What I found

- The number was steady until 2019, between 539 and 620 rescues a year. In 2025 it was 1,414.
- Cats went from 269 in 2019 to 871 in 2025. They are 74% of the increase.
- Cat rescues went up in every borough except Kingston upon Thames and the City of London.
- Rescues of cats from height went from 98 to 446. Of those 446, 301 were recorded at a house or a flat.
- Barnet had the most rescues in 2023 to 2025 but is number 15 of 32 per resident.

I don't know why it happened. The records don't cover that.

## What is in the app

**Story**

The findings above with charts, and two dot maps that compare 2019 and 2025.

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

How the data was prepared (`clean_data.py`):

1. Animal and borough names were given the same capitalisation.
2. More than half of the records had no latitude and longitude. Their rounded British National Grid coordinates (EPSG:27700) were converted to latitude and longitude (EPSG:4326).
3. Street names, property numbers and incident numbers were left out.

Population: mid-2025 estimates from the Office for National Statistics, via [citypopulation.de](https://www.citypopulation.de/php/uk-greaterlondon.php).

## Limits

- Each point is one incident, not one animal.
- Points that come from rounded grid coordinates are only accurate to about 100 metres.
- Borough totals on the map are counts. The story also compares boroughs per 10,000 residents.
- More recorded rescues in an area does not mean animals are at higher risk there.
- The Esri course used a different extract of the data, so the counts in its dashboard are lower.

## Files

| File | What it does |
| --- | --- |
| `app.py` | The page, the filters and the interactive map |
| `index.html`, `rescues.js` | The web page version, on GitHub Pages |
| `story.py` | The story and its charts |
| `arcgis_gallery.py` | The ArcGIS Pro maps view |
| `clean_data.py` | Makes the CSV from the original workbook |
| `data_utils.py` | Reads the CSV |
| `data/` | The prepared data and the borough populations |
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

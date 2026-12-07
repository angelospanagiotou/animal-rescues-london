"""The second view of the app: maps made in ArcGIS during an Esri course."""
from pathlib import Path

import streamlit as st

IMAGES = Path(__file__).parent / "images"

# image file, title, text, credit
MAPS = [
    (
        "flood_simulation.jpg",
        "Where could heavy rain flood Springfield, Oregon?",
        "Heavy rain simulated in ArcGIS Pro, on top of terrain, buildings and trees. The darker "
        "the blue, the deeper the water. It's a simplified exercise, so not a real forecast.",
        "Map data: OpenStreetMap contributors, Microsoft, Esri and others, listed on the image.",
    ),
    (
        "esri_dashboard.png",
        "Animal rescues, the ArcGIS version",
        "This is where the project started, in ArcGIS Dashboards. My licence ran until 9 December, "
        "so I rebuilt it in Python to keep it. The course used a smaller set of the data, which is "
        "why the 2025 total here is about 1,000 and mine is 1,414. The dots on the map are all "
        "years, the charts are only 2025.",
        "Data: London Fire Brigade, Greater London Authority. Basemap: Esri and others.",
    ),
    (
        "burlington_3d.jpg",
        "Downtown Burlington, Ontario, in 3D",
        "I started from flat building outlines and displayed them in 3D. Then I used the textured "
        "models that came with the course, on satellite imagery and terrain.",
        "Imagery: Esri, Vantor, Airbus DS and others, listed on the image.",
    ),
    (
        "london_tube_foot_traffic.png",
        "Where are the busiest Tube stations?",
        "People entering each station from 1 to 7 June. King's Cross, Liverpool Street, London "
        "Bridge and Waterloo are all in the top group. The page layout is mine too.",
        "Basemap: Esri UK, Esri, TomTom, Garmin and others, listed on the map.",
    ),
    (
        "london_population_chart.png",
        "How Haringey's population changed, 1801 to 2021",
        "In ArcGIS Pro you click on a borough and get this chart. Haringey had about 300,000 people "
        "in 1931 and about 200,000 in 1981. It started growing again after 1991.",
        "Population data from the course. Basemap: Esri and others.",
    ),
]


def show_gallery():
    st.write(
        "I made these for the Esri course *The Power of Where: Communicating with Maps*, which I "
        "finished in December 2026. They are images because the licence was only for the course."
    )
    for file, title, text, credit in MAPS:
        # The Tube map is tall, so it gets a narrower column than the others.
        widths = [1.2, 1] if "tube" in file else [2, 1]
        picture, words = st.columns(widths, gap="large")
        with picture:
            st.image(str(IMAGES / file))
        with words:
            st.subheader(title)
            st.write(text)
            st.caption(credit)
        st.divider()

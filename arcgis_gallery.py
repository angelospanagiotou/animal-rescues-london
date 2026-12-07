"""The second view of the app: maps made in ArcGIS during an Esri course."""
from pathlib import Path

import streamlit as st

IMAGES = Path(__file__).parent / "images"

# image file, title, text, credit
MAPS = [
    (
        "flood_simulation.jpg",
        "Where could heavy rain flood Springfield, Oregon?",
        "A 3D flood simulation in ArcGIS Pro with terrain, buildings and trees. "
        "Darker blue means deeper water. The scenario is simplified and is not a real forecast.",
        "Map data: OpenStreetMap contributors, Microsoft, Esri and others, listed on the image.",
    ),
    (
        "esri_dashboard.png",
        "The first version of the animal rescues dashboard",
        "Made in ArcGIS Dashboards. My course licence was ending, so I rebuilt the idea in "
        "Python. The map here shows all years in the course data, and the charts show 2025. "
        "The course used a different extract of the data, so its counts are lower than in "
        "the interactive map.",
        "Data: London Fire Brigade, Greater London Authority. Basemap: Esri and others.",
    ),
    (
        "burlington_3d.jpg",
        "Downtown Burlington, Ontario, in 3D",
        "I displayed building footprints in 3D, then set up a scene with textured building "
        "models on satellite imagery and terrain. The building models came with the course.",
        "Imagery: Esri, Vantor, Airbus DS and others, listed on the image.",
    ),
    (
        "london_tube_foot_traffic.png",
        "Where are the busiest Tube stations?",
        "Station entries over one week in June. Larger circles mean more people entering. "
        "I also made the print layout, with legend, scale bar and north arrow.",
        "Basemap: Esri UK, Esri, TomTom, Garmin and others, listed on the map.",
    ),
    (
        "london_population_chart.png",
        "How Haringey's population changed, 1801 to 2021",
        "Clicking a borough opens a pop-up with its population history. Haringey peaked at "
        "about 300,000 people in 1931, fell to about 200,000 by 1981 and has grown again "
        "since 1991. The map and its pop-up are shown side by side here.",
        "Population data from the course. Basemap: Esri and others.",
    ),
]


def show_gallery():
    st.write(
        "Exercises from the Esri course *The Power of Where: Communicating with Maps* "
        "(certificate, December 2026). These are images, because the course licence was temporary."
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

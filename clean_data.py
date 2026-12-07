"""Turn the London Fire Brigade workbook into data/animal_rescues.csv.

Run once, on your own computer, when there is a new workbook:
    python -m pip install pandas openpyxl pyproj
    python clean_data.py "Animal Rescue incidents attended by LFB from Jan 2009.xlsx"
"""
import sys

import pandas as pd
from pyproj import Transformer

df = pd.read_excel(sys.argv[1])

# 1. The same animal or borough is sometimes written in different cases
#    ("cat" and "Cat", "CROYDON" and "Croydon").
for column in ["AnimalGroupParent", "Borough"]:
    df[column] = df[column].str.strip().str.title()
df["Borough"] = df["Borough"].fillna("Not Recorded")

# 2. More than half of the rows have no latitude and longitude, and a few have 0.
#    They do have British National Grid coordinates rounded to the nearest
#    100 metres, so those are converted (EPSG:27700 to EPSG:4326).
missing = df["Latitude"].isna() | (df["Latitude"] == 0)
to_lat_lon = Transformer.from_crs("EPSG:27700", "EPSG:4326", always_xy=True)
longitude, latitude = to_lat_lon.transform(
    df.loc[missing, "Easting_rounded"].to_numpy(),
    df.loc[missing, "Northing_rounded"].to_numpy(),
)
df.loc[missing, "Longitude"] = longitude
df.loc[missing, "Latitude"] = latitude

# 3. Keep only the columns the app needs. Street names, property numbers and
#    incident numbers are left out.
df = df.rename(columns={
    "SpecialServiceTypeCategory": "RescueType",
    "PropertyCategory": "PlaceType",
    "IncidentNotionalCost(£)": "NotionalCost",
})
columns = ["DateTimeOfCall", "CalYear", "AnimalGroupParent", "Borough",
           "Latitude", "Longitude", "RescueType", "PlaceType", "NotionalCost"]
df[columns].round({"Latitude": 6, "Longitude": 6}).to_csv(
    "data/animal_rescues.csv", index=False)

print(f"{len(df):,} incidents saved. {missing.sum():,} locations came from rounded coordinates.")

"""Help for when the CSV file doesnt read well into QGIS"""



import pandas as pd

import geopandas as gpd

from shapely.geometry import Point



# Load the CSV file into a DataFrame

csv_file = 'C:/<WORKDIR>/2024-12-06_Kommuneplan-SU-omrader/resultat.csv'

df = pd.read_csv(csv_file, delimiter=';')

print(df)



# Ensure the CSV has 'x' and 'y' columns

if 'x' not in df.columns or 'y' not in df.columns:

    raise ValueError("CSV file must contain 'x' and 'y' columns")



# Convert 'x' and 'y' columns to float by replacing commas with dots

df['x'] = df['x'].str.replace(',', '.').astype(float)

df['y'] = df['y'].str.replace(',', '.').astype(float)



# Create a GeoDataFrame

geometry = [Point(xy) for xy in zip(df['x'], df['y'])]

gdf = gpd.GeoDataFrame(df, geometry=geometry)



# Set the coordinate reference system (CRS) to EPSG:25832

gdf.set_crs(epsg=25832, inplace=True)



# Save the GeoDataFrame to a Shapefile

shp_file = 'C:/<WORKDIR>/2024-12-06_Kommuneplan-SU-omrader/python-shape/resultat.shp'

gdf.to_file(shp_file)



print(f"Shapefile saved to {shp_file}")
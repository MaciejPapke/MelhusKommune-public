import geopandas as gpd
from shapely.geometry import Point, LineString, Polygon
import tkinter as tk
from tkinter import filedialog, messagebox

def read_shapefile():
    # Open file dialog to select a shapefile
    shapefile_path = filedialog.askopenfilename(filetypes=[("Shapefiles", "*.shp")])
    if not shapefile_path:
        return

    # Read the shapefile into a GeoDataFrame
    gdf = gpd.read_file(shapefile_path)

    # Print the CRS
    print("Coordinate Reference System (CRS):")
    print(gdf.crs)

    # Iterate through each feature in the GeoDataFrame
    for index, row in gdf.iterrows():
        # Print the feature's geometry type
        print(f"\nFeature {index + 1}:")
        print(f"Geometry Type: {row.geometry.geom_type}")
        
        # Print the coordinates
        if row.geometry.geom_type == 'Point':
            print(f"Coordinates: {row.geometry.coords[0]}")
        elif row.geometry.geom_type in ['LineString', 'LinearRing']:
            print("Coordinates:")
            for coord in row.geometry.coords:
                print(coord)
        elif row.geometry.geom_type == 'Polygon':
            print("Exterior Coordinates:")
            for coord in row.geometry.exterior.coords:
                print(coord)
            print("Interior Coordinates:")
            for interior in row.geometry.interiors:
                for coord in interior.coords:
                    print(coord)
        elif row.geometry.geom_type == 'MultiPoint':
            print("Coordinates:")
            for point in row.geometry:
                print(point.coords[0])
        elif row.geometry.geom_type == 'MultiLineString':
            print("Coordinates:")
            for line in row.geometry:
                for coord in line.coords:
                    print(coord)
        elif row.geometry.geom_type == 'MultiPolygon':
            print("Coordinates:")
            for polygon in row.geometry:
                print("Exterior Coordinates:")
                for coord in polygon.exterior.coords:
                    print(coord)
                print("Interior Coordinates:")
                for interior in polygon.interiors:
                    for coord in interior.coords:
                        print(coord)
        else:
            print("Unsupported geometry type")

    # Print the elements (attributes)
    print("\nAttributes:")
    print(gdf.columns)
    print(gdf.head())

# Create the main window
root = tk.Tk()
root.title("Shapefile Reader")

# Create a button to open the file dialog
btn_open = tk.Button(root, text="Open Shapefile", command=read_shapefile)
btn_open.pack(pady=20)

# Run the Tkinter event loop
root.mainloop()
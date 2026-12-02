import geopandas as gpd
import tkinter as tk
from tkinter import filedialog

def shapefile_to_geopandas_dataframe():
    root = tk.Tk()
    root.withdraw()  # Hide the root window
    shapefile_path = filedialog.askopenfilename(
        title="Select Shapefile",
        filetypes=[("Shapefiles", "*.shp")]
    )
    if not shapefile_path:
        print("No shapefile selected.")
        exit()
    gdf = gpd.read_file(shapefile_path)
    return gdf

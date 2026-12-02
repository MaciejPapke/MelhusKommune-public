import geopandas as gpd
from pyproj import CRS, Transformer
from shapely.geometry import shape, Point, LineString, Polygon
import tkinter as tk
from tkinter import filedialog, messagebox
from module.sosilogikk import read_sosi_file, sosi_to_geodataframe

def get_geodataframe_from_sosi(sosi_file_path):
    sosi_data, all_attributes, enhet_scale, sosi_index, (min_n, min_e, max_n, max_e) = read_sosi_file(sosi_file_path)
    sosifile_dataframe, (overall_min_n, overall_min_e, overall_max_n, overall_max_e) = sosi_to_geodataframe(sosi_data, all_attributes, enhet_scale)
    return sosifile_dataframe


def convert_sosi_to_shapefile():
    sosi_file_path = filedialog.askopenfilename(filetypes=[("SOSI files", "*.sos")])
    if not sosi_file_path:
        return
    shapefile_path = filedialog.asksaveasfilename(defaultextension=".shp", filetypes=[("Shapefiles", "*.shp")])
    if not shapefile_path:
        return
    sosifile_dataframe = get_geodataframe_from_sosi(sosi_file_path)
    sosifile_dataframe.set_crs(epsg=5110, inplace=True)
    target_crs = CRS.from_epsg(25832)
    sosifile_dataframe = sosifile_dataframe.to_crs(target_crs.to_string())
    sosifile_dataframe.to_file(shapefile_path, driver='ESRI Shapefile')
    messagebox.showinfo("Conversion Complete", "SOSI file converted to Shapefile successfully at: " + shapefile_path)
    

# Create the main window
root = tk.Tk()
root.title("SOSI to Shapefile Converter")

# Create a button to open the file dialog and convert the file
btn_convert = tk.Button(root, text="Convert SOSI to Shapefile", command=convert_sosi_to_shapefile)
btn_convert.pack(pady=20)

# Run the Tkinter event loop
root.mainloop()
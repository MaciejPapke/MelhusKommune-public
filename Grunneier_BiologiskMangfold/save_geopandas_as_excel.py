import tkinter as tk
from tkinter import filedialog

def save_geopandas_as_excel(geopadnas_dataframe):
    root = tk.Tk()
    root.withdraw()  # Hide the root window
    excel_file_path = filedialog.asksaveasfilename(
        title="Save as Excel",
        defaultextension=".xlsx",
        filetypes=[("Excel files", "*.xlsx")]
    )
    if not excel_file_path:
        print("No output file selected.")
        exit()
    geopadnas_dataframe.to_excel(excel_file_path, index=False)
    print(f"Shapefile saved as Excel file at: {excel_file_path}")
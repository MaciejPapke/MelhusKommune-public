import geopandas as gpd

import pandas as pd

from tkinter import filedialog, Tk



# Constants for file paths and common column name

EIENDOM_SHAPEFILE = "C:\\<WORKDIR>\\2024-12-12_Grunneier_BiologiskMangfold\\2_Eiendom-shape\\5028_Eiendom_DekTeig_FLATE.shp"

EXCEL_FILE = "C:\\<WORKDIR>\\2024-12-12_Grunneier_BiologiskMangfold\\4_Excel-kombinert\\1_excel_combined.xlsx"

COMMON_COLUMN_NAME_SHAPEFILE_TO_COMBINE_1 = "GNR       "

COMMON_COLUMN_NAME_SHAPEFILE_TO_COMBINE_2 = "BNR       "

COMMON_COLUMN_NAME_EXCEL = "Gnr/Bnr"

GRUNNEIERLAG_COLUMN = "Grunneierlag"  # Adjust this if the column name is different



def combine_shapefile_with_excel():

    # Read the shapefile

    gdf = gpd.read_file(EIENDOM_SHAPEFILE)

    gdf[COMMON_COLUMN_NAME_EXCEL] = gdf[COMMON_COLUMN_NAME_SHAPEFILE_TO_COMBINE_1].astype(str).str.strip() + '/' + gdf[COMMON_COLUMN_NAME_SHAPEFILE_TO_COMBINE_2].astype(str).str.strip()

    

    # Read the Excel file

    df = pd.read_excel(EXCEL_FILE)

    

    # Merge the shapefile and Excel dataframes on the common column

    merged_gdf = gdf.merge(df, on=COMMON_COLUMN_NAME_EXCEL)

    

    print("Number of rows in shapefile:", len(gdf))

    print("Number of rows in Excel file:", len(df))

    print("Shapefile columns:", gdf.columns)

    print("Excel columns:", df.columns)

    print("Merged columns:", merged_gdf.columns)

    print("Number of rows in merged:", len(merged_gdf))

    

    # Prompt the user to select the output folder for the new shapefiles

    root = Tk()

    root.withdraw()  # Hide the root window

    output_folder = filedialog.askdirectory(title="Select Folder to Save New Shapefiles")

    if not output_folder:

        print("No folder selected. Exiting.")

        return

    

    # Create a separate shapefile for each unique Grunneierlag

    unique_grunneierlag = merged_gdf[GRUNNEIERLAG_COLUMN].unique()

    for grunneierlag in unique_grunneierlag:

        filtered_gdf = merged_gdf[merged_gdf[GRUNNEIERLAG_COLUMN] == grunneierlag]

        

        # Save the filtered GeoDataFrame as a new shapefile

        output_shapefile_path = f"{output_folder}/{grunneierlag}_filtered_shapefile.shp"

        filtered_gdf.to_file(output_shapefile_path)

        print(f"Filtered shapefile for {grunneierlag} saved to: {output_shapefile_path}")

        

        # Save the filtered GeoDataFrame to an Excel file

        output_excel_path = f"{output_folder}/{grunneierlag}_filtered_shapefile.xlsx"

        with pd.ExcelWriter(output_excel_path) as writer:

            filtered_gdf.to_excel(writer, sheet_name='Filtered Data', index=False)

        print(f"Filtered Excel file for {grunneierlag} saved to: {output_excel_path}")



if __name__ == "__main__":

    combine_shapefile_with_excel()
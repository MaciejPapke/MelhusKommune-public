from save_geopandas_as_excel import save_geopandas_as_excel
from shapefile_to_geopandas_dataframe import shapefile_to_geopandas_dataframe

if __name__ == "__main__":
    gdf = shapefile_to_geopandas_dataframe()
    save_geopandas_as_excel(gdf)
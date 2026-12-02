import json

import re

import geopandas as gpd

from datetime import datetime

import os





dronebilder_js_file_path = 'C:/<WORKDIR>/_GitRepositories/MelhusKommune/WideroeArkivet_Mockup/5028WideroeDrone.js'

dronebilder_output_dir = 'C:/<WORKDIR>/_GitRepositories/MelhusKommune/WideroeArkivet_Mockup/Koder/GooglePhotosAPI_Dronebilder/export'

dronebilder_properties = ['geometry', 'Dato', 'Produktark', 'Bilde']



fargebilder_js_file_path = 'C:/<WORKDIR>/_GitRepositories/MelhusKommune/WideroeArkivet_Mockup/5028Wideroe.js'

fargebilder_output_path = 'C:/<WORKDIR>/_GitRepositories/MelhusKommune/WideroeArkivet_Mockup/Koder/GooglePhotosAPI_Dronebilder/export/Fargebilder.shp'

fargebilder_properties = ['geometry', 'Kilde', 'Motiv', 'Produktark', 'Bilde']



svarthvitbilder_js_file_path = 'C:/<WORKDIR>/_GitRepositories/MelhusKommune/WideroeArkivet_Mockup/5028WideroeBW.js'

svarthvitbilder_output_path = 'C:/<WORKDIR>/_GitRepositories/MelhusKommune/WideroeArkivet_Mockup/Koder/GooglePhotosAPI_Dronebilder/export/Svarthvitbilder.shp'

svarthvitbilder_properties = ['geometry', 'Kilde', 'Motiv', 'Fotodato', 'Produktark', 'Bilde']



gamleskolebilder_js_file_path = 'C:/<WORKDIR>/_GitRepositories/MelhusKommune/WideroeArkivet_Mockup/5028WideroeGamleSkole.js'

gamleskolebilder_output_path = 'C:/<WORKDIR>/_GitRepositories/MelhusKommune/WideroeArkivet_Mockup/Koder/GooglePhotosAPI_Dronebilder/export/Gamleskolebilder.shp'

gamleskolebilder_properties = ['geometry', 'Kilde', 'Motiv', 'Bilde']



jernbanebilder_js_file_path = 'C:/<WORKDIR>/_GitRepositories/MelhusKommune/WideroeArkivet_Mockup/5028WideroeJernbane.js'

jernbanebilder_output_path = 'C:/<WORKDIR>/_GitRepositories/MelhusKommune/WideroeArkivet_Mockup/Koder/GooglePhotosAPI_Dronebilder/export/Jernbanebilder.shp'

jernbanebilder_properties = ['geometry', 'Kilde', 'Motiv', 'Bilde']



tredmodeller_js_file_path = 'C:/<WORKDIR>/_GitRepositories/MelhusKommune/WideroeArkivet_Mockup/5028WideroeG.js'

tredmodeller_output_path = 'C:/<WORKDIR>/_GitRepositories/MelhusKommune/WideroeArkivet_Mockup/Koder/GooglePhotosAPI_Dronebilder/export/3dmodeller.shp'

tredmodeller_properties = ['geometry', "Planidentifikasjon", "Lenken"]





def extract_google_url_id(html_link):

    urls = re.findall(r'https://photos.app.goo.gl/([^\'" >]+)', html_link)

    if urls:

        return urls[0]

    # urls = re.findall(r'https://photos.google.com/lr/album/([^\'" >]+)', html_link)

    # if urls:

    #     return urls[0]

    return None





def extract_url_from_href(html_link):

    urls = re.findall(r'href="([^\'" >]+)', html_link)

    if urls:

        if "https://" not in urls[0]:

            url = "https://geodata.melhus.kommune.no/" + urls[0]   

        else:

            url = urls[0]

        return url.split('/')[-1]

    return None





def extract_url_from_src(html_link):

    urls = re.findall(r'src="([^\'" >]+)', html_link)

    if urls:

        url = urls[0].split('/')[-2] + "/" + urls[0].split('/')[-1]

        return url

    return None





def extract_year_from_date(date_str):

    try:

        # Convert from DD.MM.YYYY to datetime

        date_obj = datetime.strptime(date_str, '%d.%m.%Y')

        return date_obj.year

    except:

        return None





def js_to_shp(js_file_path, output_dir, list_of_properties_to_export):

    # Create output directory if it doesn't exist

    os.makedirs(output_dir, exist_ok=True)

    

    with open(js_file_path, 'r', encoding='utf-8') as file:

        geojson_data = json.load(file)

    

    gdf = gpd.GeoDataFrame.from_features(geojson_data)

    gdf = gdf.set_crs("EPSG:4326", allow_override=True)

    gdf = gdf.to_crs("EPSG:25832")

    

    # Extract Google URL IDs and product sheet URLs

    gdf['Bilde'] = gdf['360\u00b0 bilde'].apply(extract_google_url_id)

    gdf['Produktark'] = gdf['Dronebilder produktark'].apply(extract_url_from_href)

    

    # Extract year from date and create a new column

    gdf['Year'] = gdf['Dato'].apply(extract_year_from_date)

    

    # Group by year and create separate shapefiles

    for year, year_group in gdf.groupby('Year'):

        if year is not None:

            # Create output path for this year

            output_path = os.path.join(output_dir, f'Dronebilder.shp')

            

            # Select only the required properties

            year_gdf = year_group[list_of_properties_to_export]

            

            # Save to shapefile

            year_gdf.to_file(output_path)

            print(f'Created shapefile for year {year}: {output_path}')





# Process the drone images file

js_to_shp(dronebilder_js_file_path, dronebilder_output_dir, dronebilder_properties)

"""js_to_shp(fargebilder_js_file_path, fargebilder_output_path, fargebilder_properties)

js_to_shp(svarthvitbilder_js_file_path, svarthvitbilder_output_path, svarthvitbilder_properties)

js_to_shp(gamleskolebilder_js_file_path, gamleskolebilder_output_path, gamleskolebilder_properties)

js_to_shp(jernbanebilder_js_file_path, jernbanebilder_output_path, jernbanebilder_properties)

js_to_shp(tredmodeller_js_file_path, tredmodeller_output_path, tredmodeller_properties)"""
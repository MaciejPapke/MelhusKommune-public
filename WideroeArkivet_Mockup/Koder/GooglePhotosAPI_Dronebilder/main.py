"""Hoved script som tar alle bildene i FILE_DIRECTORY_IMAGES, gir nytt navn med dato til dem, 

oppdaterer Google Photos-biblioteket vårt og oppdaterer GeoJSON-filen vår som står på geodata.melhus.kommune.no serveren."""



import json

import os

from PIL import Image

from PIL.ExifTags import TAGS, GPSTAGS

import utilities

from datetime import datetime

from pathlib import Path

from geojson_to_shape import *

from share_links import SHARE_LINKS

from utilities import get_image_paths_in_directory



FILE_NAME = '5028WideroeDrone.js'

FILE_DIRECTORY = 'C:/<WORKDIR>/_GitRepositories/MelhusKommune/WideroeArkivet_Mockup'

FILE_DIRECTORY_IMAGES = '<NETWORK_DRIVE>/Temadata/3d_Melhus/Dronebilder/AutomatiskDronebilder/google_photos_library'





def code_updater(file_name, file_directory, file_directory_images):

    # First rename the files

    utilities.rename_files(file_directory_images)

    # Get existing share links before processing

    existing_share_links = SHARE_LINKS

    print(f"Found {len(existing_share_links)} existing share links")

    

    # Get image paths after renaming

    images = get_image_paths_in_directory(file_directory_images)



    image_creation_dates = []

    image_gps_coordinates = []

    filtered_images = []

    #print(os.getcwd())

    for image in images:

        creation_date_str = utilities.get_creation_date(image)

        creation_date = datetime.strptime(creation_date_str, '%Y-%m-%d')  # convert string to datetime

        

        # Skip 2024 images completely

        if creation_date.year == 2025:

            print(f'Skipping 2025 image: {image.name}')

            continue

            

        # Only process 2025+ images

        if creation_date.year == 2024:

            filtered_images.append(image)

            formatted_date = creation_date.strftime('%d.%m.%Y')  # format the date

            image_creation_dates.append(formatted_date)

            gps_info = utilities.get_geotagging(image)

            latitude = utilities.DegreeMinuteSecond_to_DecimalDegree(gps_info['GPSLatitude'])

            longitude = utilities.DegreeMinuteSecond_to_DecimalDegree(gps_info['GPSLongitude'])

            # If the latitude or longitude is in the southern or western hemisphere, respectively, make it negative

            if gps_info['GPSLatitudeRef'] == 'S':

                latitude = -latitude

            if gps_info['GPSLongitudeRef'] == 'W':

                longitude = -longitude

            image_gps_coordinates.append((longitude, latitude))

    # Initialize an empty GeoJSON structure

    geojson_data = {

        'type': 'FeatureCollection',

        'features': []

    }

    for i, image in enumerate(filtered_images):

        # Use existing share link if available, otherwise use "URL to be added manually"

        if image.name in existing_share_links and existing_share_links[image.name]:

            image_GooglePhotosURL_string = f"<a href=\"{existing_share_links[image.name]}\" target=\"_blank\">Vis bilde</a>"

        else:

            image_GooglePhotosURL_string = "URL to be added manually"

        

        # Create a new feature for each image

        feature = {

            'type': 'Feature',

            'geometry': {

                'type': 'Point',

                'coordinates': image_gps_coordinates[i]

            },

            'properties': {

                'Dato': image_creation_dates[i],

                "Dronebilder produktark": "<a href=\"https://geodata.melhus.kommune.no/bilder/Produktark/GEODATA-FRA-MELHUS-KOMMUNE-PRODUKTARK-DRONE.pdf\" target=\"_blank\">Vis produktark</a>",

                "360° bilde": image_GooglePhotosURL_string

            }

        }

        # Append the feature to the features list

        geojson_data['features'].append(feature)

    # Convert the updated GeoJSON back to a string

    updated_data = json.dumps(geojson_data, indent=4)

    new_file_name = file_name

    os.chdir(file_directory)

    with open(new_file_name, 'w') as file:

        print("Writing to file")

        file.write(updated_data)

        print("Done writing to file: " + file_directory + '/' + new_file_name)





code_updater(FILE_NAME , FILE_DIRECTORY, FILE_DIRECTORY_IMAGES)

js_to_shp(os.path.join(FILE_DIRECTORY, FILE_NAME), "C:/<WORKDIR>/_GitRepositories/MelhusKommune/WideroeArkivet_Mockup/Koder/GooglePhotosAPI_Dronebilder/export", dronebilder_properties)
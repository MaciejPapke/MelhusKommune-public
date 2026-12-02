"""Koden skal oppdatere en GeoJSON-fil med informasjon om EXIF data fra bildefil (dato, GPS-koordinater). 

Det utvikles en helt ny kodefile FILE_NAME+updated.js som inneholder alle bilder som stor i FILE_DIRECTORY_IMAGES 

så det er VIKTIG å bruke det i filmappe som har alle bilder som du vil ha i GeoJSON-filen og at bildene har koordinater og dato i EXIF data."""





import json

import os

from PIL import Image

from PIL.ExifTags import TAGS, GPSTAGS

import utilities

from datetime import datetime





# DEFINING VARIABLES

#FILE_NAME1 = '5028Wideroe.js'

#FILE_NAME2 = '5028WideroeBW.js'

FILE_NAME = '5028WideroeDrone.js'

FILE_DIRECTORY = 'C:\<WORKDIR>\programmering\City_Planning_GitRepo\City_Planning\WideroeArkivet_Mockup'

FILE_DIRECTORY_IMAGES = 'C:\\<WORKDIR>\\programmering\\City_Planning_GitRepo\\City_Planning\\WideroeArkivet_Mockup\\bilder\\Dronebilder\\kopier-for-kodebruk'

URL_FILE = 'C:\\<WORKDIR>\\programmering\\City_Planning_GitRepo\\City_Planning\\WideroeArkivet_Mockup\\bilder\\Dronebilder\\google_photos_url.txt'



# Definere funksjonen

def code_updater(file_name, file_directory, file_directory_images, url_file):

    os.chdir(file_directory)

    images = utilities.get_image_files(file_directory_images)

    image_creation_dates = []

    image_gps_coordinates = []

    image_GooglePhotosURL = []



    with open(url_file, 'r') as f:

        image_GooglePhotosURL = [line.strip() for line in f]

    print(image_GooglePhotosURL)

    for image in images:

        creation_date_str = utilities.get_creation_date(image)

        creation_date = datetime.strptime(creation_date_str, '%Y-%m-%d')  # convert string to datetime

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

        image_GooglePhotosURL.append("1")

    # Initialize an empty GeoJSON structure

    geojson_data = {

        'type': 'FeatureCollection',

        'features': []

    }

    for i in range(len(images)):

        image_GooglePhotosURL_string = f"<a href=\"{image_GooglePhotosURL[i]}\" target=\"_blank\">Åpne 360° Bilde</a>"

        # Create a new feature for each image

        feature = {

            'type': 'Feature',

            'geometry': {

                'type': 'Point',

                'coordinates': image_gps_coordinates[i]

            },

            'properties': {

                'Dato': image_creation_dates[i],

                "Dronebilder produktark": "<a href=\"bilder/Produktark/GEODATA-FRA-MELHUS-KOMMUNE-PRODUKTARK-DRONE.pdf\" target=\"_blank\">Åpne PDF</a>",

                "360° bilde": image_GooglePhotosURL_string

            }

        }

        # Append the feature to the features list

        geojson_data['features'].append(feature)

    # Convert the updated GeoJSON back to a string

    updated_data = json.dumps(geojson_data, indent=4)

    file_name_without_ext, ext = os.path.splitext(file_name)

    new_file_name = f"{file_name_without_ext}_updated{ext}"

    with open(new_file_name, 'w') as file:

        file.write(updated_data)





# Bruk funksjonen

code_updater(FILE_NAME , FILE_DIRECTORY, FILE_DIRECTORY_IMAGES, URL_FILE)





# Arkiv

"""def code_updater(file_name, file_directory, file_directory_images):

    os.chdir(file_directory)

    with open(file_name, 'r') as file:

        data = file.read()

    json_data = json.loads(data)

    count = 0

    images = utilities.get_image_files(file_directory_images)

    image_creation_dates = []

    image_gps_coordinates = []

    for image in images:

        creation_date_str = utilities.get_creation_date(image)

        creation_date = datetime.strptime(creation_date_str, '%Y-%m-%d')  # convert string to datetime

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

    print(images)

    print(image_creation_dates)

    print(image_gps_coordinates)

    for feature in json_data['features']:

        old_properties = feature['properties']

        # Create a new properties dictionary and add "Dato" first

        new_properties = {'Dato': image_creation_dates[count]}  # replace with the actual date

        # Add the rest of the properties

        new_properties.update(old_properties)

        # Replace the old properties with the new properties

        feature['properties']['Dato'] = image_creation_dates[count]

        # Update the coordinates

        feature['geometry']['coordinates'] = image_gps_coordinates[count]

        count += 1

    # Convert the updated JSON back to a string

    updated_data = json.dumps(json_data, indent=4)

    file_name_without_ext, ext = os.path.splitext(file_name)

    new_file_name = f"{file_name_without_ext}_updated{ext}"

    with open(new_file_name, 'w') as file:

        file.write(updated_data)"""
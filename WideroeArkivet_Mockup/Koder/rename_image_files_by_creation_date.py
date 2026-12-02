"""Denne koden renamer filer i en mappe til å starte med opprettelsesdatoen for filen."""





import os

from PIL import Image

from PIL.ExifTags import TAGS, GPSTAGS

import utilities



DIRECTORY = "<NETWORK_DRIVE>\\Temadata\\3d_Melhus\\Dronebilder\\AutomatiskDronebilder\\google_photos_library"



def rename_files(directory):

    image_files = utilities.get_image_files(directory)

    for image in image_files:

        date = None

        date = utilities.get_creation_date(image)

        if date:

            directory, filename = os.path.split(image)

            base, ext = os.path.splitext(filename)

            # If the filename does not start with the date, rename it

            if not base.startswith(date):

                new_filename = f"{date}_{base}{ext}"

                new_file_path = os.path.join(directory, new_filename)

                os.rename(image, new_file_path)

        print(f"Image: {image}, Exif Data: {date}")



rename_files(DIRECTORY)
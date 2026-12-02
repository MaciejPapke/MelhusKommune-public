import os

from PIL import Image

from PIL.ExifTags import TAGS, GPSTAGS

from pathlib import Path



DIRECTORY = "<NETWORK_DRIVE>\\Temadata\\3d_Melhus\\Dronebilder\\AutomatiskDronebilder\\google_photos_library"





def get_image_files(directory):

    image_files = []

    for filename in os.listdir(directory):

        if filename.lower().endswith(('.png', '.jpg', '.jpeg')):

            image_files.append(os.path.join(directory, filename))

    return image_files





def get_creation_date(image):

    """Returns a string of the date from the exif data of an PIL Image item."""

    with Image.open(image) as image:

        info = image._getexif()

        if info:

            for tag, value in info.items():

                decoded = TAGS.get(tag, tag)

                if decoded == "DateTimeOriginal":

                    # Extract the date and format it as 'YYYY-MM-DD'

                    date = value.split()[0].replace(':', '-')

                    return date





def get_geotagging(image):

    """Returns a dictionary of the GPS data from the exif data of an PIL Image item."""

    with Image.open(image) as image:

        exif = image._getexif()

        if not exif:

            raise ValueError("No EXIF metadata found")

        geotagging = {}

        for (idx, tag) in TAGS.items():

            if tag == 'GPSInfo':

                if idx not in exif:

                    raise ValueError("No EXIF geotagging found")

                for (t, value) in GPSTAGS.items():

                    if t in exif[idx]:

                        geotagging[value] = exif[idx][t]

        return geotagging





def DegreeMinuteSecond_to_DecimalDegree(dms):

    """Converts Degrees, Minutes, Seconds format to Decimal Degrees."""

    degrees, minutes, seconds = dms

    dd = float(degrees) + float(minutes)/60 + float(seconds)/3600

    return dd





def rename_files(directory):

    image_files = get_image_files(directory)

    for image in image_files:

        date = None

        date = get_creation_date(image)

        if date:

            directory, filename = os.path.split(image)

            base, ext = os.path.splitext(filename)

            # If the filename does not start with the date, rename it

            if not base.startswith(date):

                new_filename = f"{date}_{base}{ext}"

                new_file_path = os.path.join(directory, new_filename)

                os.rename(image, new_file_path)

        print(f"Image: {image}, Exif Data: {date}")





def get_image_paths_in_directory(directory):

    image_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.bmp']

    resource_directory = Path(directory)

    image_file_paths = [p for ext in image_extensions for p in resource_directory.glob(f'*{ext}')]

    return image_file_paths


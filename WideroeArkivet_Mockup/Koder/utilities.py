import os

from PIL import Image

from PIL.ExifTags import TAGS, GPSTAGS



# DEFINING VARIABLES

DIRECTORY = "C:\\<WORKDIR>\\programmering\\City_Planning_GitRepo\\City_Planning\\WideroeArkivet_Mockup\\bilder\\Dronebilder\\kopier-for-kodebruk"



# DEFINING FUNCTIONS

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
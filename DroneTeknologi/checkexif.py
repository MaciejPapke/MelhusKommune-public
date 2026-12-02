import os
from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS
import tkinter as tk
from tkinter import filedialog

def get_exif_data(image):
    exif_data = {}
    info = image._getexif()
    if info:
        for tag, value in info.items():
            tag_name = TAGS.get(tag, tag)
            if tag_name == "GPSInfo":
                gps_data = {}
                for t in value:
                    sub_tag = GPSTAGS.get(t, t)
                    gps_data[sub_tag] = value[t]
                exif_data[tag_name] = gps_data
            else:
                exif_data[tag_name] = value
    return exif_data

def get_gps_data(exif_data):
    gps_info = exif_data.get("GPSInfo")
    if not gps_info:
        return None
    gps_data = {}
    for key in gps_info.keys():
        decode = GPSTAGS.get(key, key)
        gps_data[decode] = gps_info[key]
    return gps_data

def list_gps_data(folder_path):
    gps_data_list = []
    for filename in os.listdir(folder_path):
        if filename.lower().endswith(('.jpg', '.jpeg', '.png')):
            try:
                image_path = os.path.join(folder_path, filename)
                image = Image.open(image_path)
                exif_data = get_exif_data(image)
                gps_data = get_gps_data(exif_data)
                if gps_data:
                    gps_data_list.append((filename, gps_data))
                else:
                    gps_data_list.append((filename, "No GPS data found"))
            except Exception as e:
                gps_data_list.append((filename, f"Error reading file: {e}"))
    
    for filename, gps_data in gps_data_list:
        print(f"GPS data for {filename}: {gps_data}")

# Use tkinter to select folder
root = tk.Tk()
root.withdraw()  # Hide the root window
folder_path = filedialog.askdirectory(title="Select Folder with Pictures")

if folder_path:
    list_gps_data(folder_path)
else:
    print("No folder selected.")
    
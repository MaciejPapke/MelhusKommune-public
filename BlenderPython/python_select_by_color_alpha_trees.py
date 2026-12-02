from PIL import Image
import tkinter as tk
from tkinter import filedialog
import os

def choose_input_file():
    root = tk.Tk()
    root.withdraw()  # Hide the main window
    file_path = filedialog.askopenfilename()  # Open the file dialog
    return file_path

def choose_output_directory(output_file_name):
    root = tk.Tk()
    root.withdraw()  # Hide the main window
    directory = filedialog.askdirectory()  # Open the directory dialog
    output_path = os.path.join(directory, output_file_name)  # Join the directory with the output file name
    return output_path

def make_alpha_image(image_path, output_path):
    # Open the image file
    img = Image.open(image_path)
    # Ensure the image has an alpha channel
    if img.mode != 'RGBA':
        img = img.convert('RGBA')
    # Get the image data
    data = img.getdata()
    # Create new image data
    new_data = []
    for item in data:
        # If the alpha channel is 0 (transparent), make the pixel black
        if item[3] == 0:
            new_data.append((0, 0, 0, 255))  # Black color
        else:
            new_data.append((255, 255, 255, 255))  # White color
    # Update image data
    img.putdata(new_data)
    # Save new image
    img.save(output_path)

if __name__ == "__main__":
    IMAGE_INPUT = choose_input_file()
    input_dir, input_filename = os.path.split(IMAGE_INPUT)
    input_basename, _ = os.path.splitext(input_filename)
    if IMAGE_INPUT:  # Proceed only if a file was selected
        IMAGE_OUTPUT_NAME = f"{input_basename}_alpha.png"
        IMAGE_OUTPUT_PATH = choose_output_directory(IMAGE_OUTPUT_NAME)
        if IMAGE_OUTPUT_PATH:  # Proceed only if an output directory was selected
            make_alpha_image(IMAGE_INPUT, IMAGE_OUTPUT_PATH)
            print(f"Alpha image created at {IMAGE_OUTPUT_PATH}")
        else:
            print("No output directory selected.")
    else:
        print("No input file selected.")
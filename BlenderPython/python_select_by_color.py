from PIL import Image

import tkinter as tk

from tkinter import filedialog

from skimage import morphology, measure

import numpy as np

import os





IMAGE_INPUT = "C:\\<WORKDIR>\\3DKart\\Melhus-sentrum\\blend\\textures\\fkb.png"

IMAGE_OUTPUT_ROAD_NAME = "alpha_road.png"

IMAGE_OUTPUT_TREES_NAME = "alpha_trees.png"

COLOR_FKB_ROAD = (178, 178, 178)

COOR_FKB_TREES = (210, 230, 124)



# Increase the maximum image size

Image.MAX_IMAGE_PIXELS = None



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





def make_alpha_texture(image_path, output_path, color):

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

        # Change all selected color pixels to black

        if item[0] in list(range(color[0]-10, color[0]+10)):

            new_data.append((0, 0, 0, 255))  # Black color

        else:

            new_data.append((255, 255, 255, 255))  # White color

    # Update image data

    img.putdata(new_data)

    # Save new image

    img.save(output_path)





"""def clean_image(image_path):

    # Open the trees image

    img = Image.open(image_path)

    # Ensure the image has an alpha channel

    if img.mode != 'RGBA':

        img = img.convert('RGBA')

    # Convert the image to grayscale and then to a binary image

    img = img.convert('L')

    binary_img = np.array(img) > 128  # Change to '> 128' to consider white

    # Perform morphological closing to fill small holes

    cleaned_img = morphology.closing(binary_img, morphology.square(6))  # Increase the size of the structuring element

    # Convert the cleaned image back to an Image object

    cleaned_img = Image.fromarray((cleaned_img * 255).astype(np.uint8), 'L')

    # Save new image

    cleaned_img.save(image_path)"""



def clean_image(image_path):

    # Open the trees image

    img = Image.open(image_path)

    # Ensure the image has an alpha channel

    if img.mode != 'RGBA':

        img = img.convert('RGBA')

    # Convert the image to grayscale and then to a binary image

    img = img.convert('L')

    binary_img = np.array(img) > 128  # Change to '> 128' to consider white

    # Perform morphological closing to fill small holes

    cleaned_img = morphology.closing(binary_img, morphology.square(6))  # Increase the size of the structuring element

    # Invert the cleaned image

    inverted_img = ~cleaned_img

    # Label all connected components of the inverted image

    labels = measure.label(inverted_img, connectivity=1)

    # Get the size of each component

    component_sizes = np.bincount(labels.ravel())

    # Set a size threshold

    size_threshold = 10  # Adjust this value as needed

    # Create a mask of all components that are smaller than the size threshold

    small_components_mask = component_sizes[labels] < size_threshold

    # Replace all small components with black

    filled_img = inverted_img.copy()

    filled_img[small_components_mask] = False

    # Invert the filled image back to the original colors

    final_img = ~filled_img

    # Convert the final image back to an Image object

    final_img = Image.fromarray((final_img * 255).astype(np.uint8), 'L')

    # Save new image

    final_img.save(image_path)





IMAGE_INPUT = choose_input_file()

IMAGE_OUTPUT_ROAD = choose_output_directory(IMAGE_OUTPUT_ROAD_NAME)

IMAGE_OUTPUT_TREES = choose_output_directory(IMAGE_OUTPUT_TREES_NAME)

make_alpha_texture(IMAGE_INPUT, IMAGE_OUTPUT_ROAD, COLOR_FKB_ROAD)

make_alpha_texture(IMAGE_INPUT, IMAGE_OUTPUT_TREES, COOR_FKB_TREES)

clean_image(IMAGE_OUTPUT_TREES)

clean_image(IMAGE_OUTPUT_ROAD)
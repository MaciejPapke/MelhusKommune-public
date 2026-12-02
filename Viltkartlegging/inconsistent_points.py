import re
from collections import defaultdict
import tkinter as tk
from tkinter import filedialog
import os

def choose_files():
    root = tk.Tk()
    root.withdraw()
    filetypes = [("SOSI files", "*.sos")]
    files = filedialog.askopenfilenames(title='Choose SOSI files to analyze', filetypes=filetypes)
    return files

def parse_sosi_file(file_path):
    encodings = ['utf-8', 'ISO-8859-10', 'ISO-8859-1']
    for encoding in encodings:
        try:
            with open(file_path, 'r', encoding=encoding) as file:
                lines = file.readlines()
            break
        except UnicodeDecodeError:
            continue
    else:
        raise UnicodeDecodeError(f"Unable to decode the file {file_path} with the provided encodings.")
    elements = []
    current_element = []
    for line in lines:
        if line.startswith('.KURVE') or line.startswith('.FLATE') or line.startswith('.PUNKT'):
            if current_element:
                elements.append(current_element)
            current_element = [line]
        else:
            if current_element:
                current_element.append(line)
            else:
                elements.append([line])
    return elements

def find_inconsistent_points(elements):
    id_to_coords = defaultdict(set)
    coords_to_ids = defaultdict(set)
    inconsistent_points = []
    for element in elements:
        obj_type = element[0].strip()
        if obj_type.startswith('.PUNKT'):
            id_lokal = None
            coordinates = element[-1]
            for i, line in enumerate(element):
                if line.startswith('..ID_LOKAL'):
                    id_lokal = re.match(r'\.\.ID_LOKAL (\d+)', line).group(1)
            if id_lokal and coordinates:
                id_to_coords[id_lokal].add(coordinates)
                coords_to_ids[coordinates].add(id_lokal)
    for id_lokal, coords in id_to_coords.items():
        if len(coords) > 1:
            inconsistent_points.append((id_lokal, list(coords)))
    for coordinates, ids in coords_to_ids.items():
        if len(ids) > 1:
            inconsistent_points.append((coordinates, list(ids)))
    return inconsistent_points

def write_inconsistent_points(output_file_path, inconsistent_points):
    with open(output_file_path, 'w', encoding='ISO8859-10') as file:
        for point in inconsistent_points:
            file.write(f'{point[0]}: {", ".join(point[1])}\n')

def main():
    file_paths = choose_files()
    for file_path in file_paths:
        elements = parse_sosi_file(file_path)
        inconsistent_points = find_inconsistent_points(elements)
        if inconsistent_points:
            output_file_path = os.path.splitext(file_path)[0] + '_inconsistent_points.txt'
            write_inconsistent_points(output_file_path, inconsistent_points)

if __name__ == '__main__':
    main()
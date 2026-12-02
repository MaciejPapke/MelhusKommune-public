import re
from collections import defaultdict
import tkinter as tk
from tkinter import filedialog
import os
import shutil


def merge_duplicates(elements):
    grouped_elements = defaultdict(list)
    for element in elements:
        obj_type = element[0].strip()
        if obj_type.startswith('.PUNKT'):
            coordinates = element[-1]
            if coordinates:
                grouped_elements[coordinates].append(element)
            else:
                grouped_elements[None].append(element)
        else:
            id_lokal = None
            for line in element:
                match = re.match(r'\.\.ID_LOKAL (\d+)', line)
                if match:
                    id_lokal = match.group(1)
                    break
            if id_lokal:
                grouped_elements[id_lokal].append(element)
            else:
                grouped_elements[None].append(element)
    merged_elements = []
    for key, group in grouped_elements.items():
        if key is None:
            merged_elements.extend(group)
            continue
        # Initialize variables to store the merged properties
        merged_element = None
        arts = set()
        max_vekt = 0
        art_position = None
        vekt_position = None
        for element in group:
            for i, line in enumerate(element):
                if line.startswith('..ART '):
                    arts.add(line.strip().split(' ', 1)[1])
                    if art_position is None:
                        art_position = i
                elif line.startswith('..VEKT '):
                    vekt = int(line.strip().split(' ', 1)[1])
                    if vekt > max_vekt:
                        max_vekt = vekt
                        merged_element = element  # Keep the element with the highest VEKT
                        vekt_position = i
        # Remove ..ART and ..VEKT lines from the merged element
        merged_element = [line for line in merged_element if not line.startswith('..ART ') and not line.startswith('..VEKT ')]
        # Insert the combined ART and highest VEKT back into their original positions
        if art_position is not None:
            merged_element.insert(art_position, f'..ART {", ".join(sorted(arts))}\n')
        if vekt_position is not None:
            merged_element.insert(vekt_position, f'..VEKT {max_vekt}\n')
        merged_elements.append(merged_element)
    return merged_elements

def write_sosi_file(input_file_path, elements):
    input_dir = os.path.dirname(input_file_path)
    output_dir = os.path.join(input_dir, 'sosi_output')
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    base_name = os.path.basename(input_file_path)
    output_file_path = os.path.join(output_dir, base_name)
    shutil.copy(input_file_path, output_file_path)
    with open(output_file_path, 'w', encoding='ISO8859-10') as file:
        for element in elements:
            for line in element:
                file.write(line)
        file.write('.SLUTT\n')  # Ensure .SLUTT is at the end of the file

"""def main():
    file_paths = choose_files()
    #for file_path in file_paths:
    elements = parse_sosi_file(file_paths[0])
    merged_elements = merge_duplicates(elements)
    write_sosi_file(file_paths[0], merged_elements)

if __name__ == '__main__':
    main()"""



    
"""if 'begrenset' in base_name.lower():
    excel_data = excel_data_yes
else:
    excel_data = excel_data_no
updated_lines = []

# GATHER EXCEL DATA
for id in excel_data.keys():
    dato_value = excel_data[id][dato]
    område_value = excel_data[id][område]
    note_value = '"' + excel_data[id][note] + '"'
    #note_author_value = excel_data[id][note_author]
    note_author_value = 'Ingvar Stenberg'
    vekt_value = str(excel_data[id][vekt])
    art_value = excel_data[id][arter]
    begrenset_value = excel_data[id][begrenset]
    områdebeskrivelse_value = None
    vurdering_value = None
    if område_value in gamle_områdebeskrivelse:
        områdebeskrivelse_value = gamle_områdebeskrivelse[område_value][0]
        vurdering_value = gamle_områdebeskrivelse[område_value][1]
            
# SOSI PART
for sosi_element in sosi_elements:
    sosi_id = None
    for line in sosi_element:
        match_id_lokal = re.match(r'\.\.ID_LOKAL (\d+)', line)
        match_id = re.match(r'\.\.\.ID (\d+)', line)
        if match_id_lokal:
            sosi_id = match_id_lokal.group(1)
            break
        elif match_id:
            sosi_id = match_id.group(1)
            break
    for line in sosi_element:
        stripped_line = line.strip()
        if sosi_id and sosi_id == id:
            if re.match(r'\.\.+ART', stripped_line):
                line = re.sub(r'(\.\.+ART\s+).*', f'\\1{art_value}', line)
            elif re.match(r'\.\.+VEKT', stripped_line):
                line = re.sub(r'(\.\.+VEKT\s+).*', f'\\1{vekt_value}', line)
            elif re.match(r'\.\.+OMRÅDENAVN', stripped_line):
                line = re.sub(r'(\.\.+OMRÅDENAVN\s+).*', f'\\1"{område_value}"', line)
        updated_lines.append(line)

output_file_path = os.path.join(output_dir, f"{base_name}_updated.sos")
write_sosi_file(output_file_path, lines, updated_lines)"""




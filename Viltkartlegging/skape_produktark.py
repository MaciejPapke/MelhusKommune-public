import re
import tkinter as tk
from tkinter import filedialog
import os
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.colors import black, gray
from datetime import datetime
from PIL import Image
import pandas as pd
from take_out_omradebeskrivelse import process_excel_file


begrenset = 'Begrenset off'
område = 'OMRÅDENAVN_Område'
note_author = 'NAVN/FORFATTER'
note = 'OMRÅDEBESKRIVELSE'
vekt = 'VEKT'
dato = 'REGDATO'
arter = 'ART'

encoding_punkt_kurve = 'ISO-8859-1'
encoding_flate = 'utf-8'
encoding_output = 'utf-8'


def create_pdfs(output_dir, base_name, excel_data_yes, excel_data_no, gamle_områdebeskrivelse):
	if 'begrenset' in base_name.lower():
		excel_data = excel_data_yes
	else:
		excel_data = excel_data_no
	# PDF PART
	content = [
		"Prioritert viltområde i Melhus kommune",
		"Lokalitetsnummer: ", #id
		"Biologisk mangfoldverdi: ", #vekt
		"Sist endret: ", #dato
		"Områdebeskrivelse",
		#_____
		#_____
		"Vurdering av viltområdet",
		#_____
		#_____
		"Notat",
		#_____
		#_____
		"Kontaktperson for viltopplysninger i Melhus kommune",
		"<CONTACT_NAME> (rådgiver, skogbruk og vilt)",
		"E-post: <CONTACT_EMAIL>@melhus.kommune.no"
	]
	
	logo_path = r'\\<FILESERVER>\<SHARE>\... – Kopi\python-filer\logo.png'
	with Image.open(logo_path) as img:
		original_width, original_height = img.size
	size_multiplier = 0.13
	logo_width = original_width * size_multiplier
	logo_height = original_height * size_multiplier
	
	width, height = letter
	side_margin = 100
	right_margin = width - side_margin
	top_margin = 70
	top_line = height - top_margin - logo_height + 8
	bottom_margin = 70
	shadow_offset = 1
	font_bold = "Helvetica-Bold"
	font_normal = "Helvetica"
	font_italic = "Helvetica-Oblique"
	line_length = 80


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


		'''with open('områder.txt', 'a', encoding='utf-8') as log_file:
			log_file.write(f"{område_value}\n")'''

		if ',' in område_value:
			område_value = område_value.split(',', 1)[0]
		if 'SV' in område_value:
			område_value = område_value.split('SV', 1)[0]

		def replace_aust(match):
			word = match.group(0)
			if word.islower():
				return 'øst'
			else:
				return 'Øst'
		if not område_value.startswith('Aust'):
			område_value = re.sub(r'\baust', replace_aust, område_value, flags=re.IGNORECASE)
		område_value = re.sub(r'\baust\b', replace_aust, område_value, flags=re.IGNORECASE)
		område_value = re.sub(r'aust\b', replace_aust, område_value, flags=re.IGNORECASE)


		with open('områder.txt', 'a', encoding='utf-8') as log_file:
			log_file.write(f"{område_value}\n")

		# Create a new PDF file
		pdf_file_path = os.path.join(output_dir, f"{base_name}_{id}.pdf")
		c = canvas.Canvas(pdf_file_path, pagesize=letter)
		# Draw the content on the PDF
		#LOGO
		c.drawImage(logo_path, side_margin, height - logo_height - top_margin, width=logo_width, height=logo_height, mask='auto')
		logo_font_size1 = 20
		logo_font_size2 = 18
		c.setFont(font_bold, logo_font_size1)
		c.drawString(side_margin + logo_width + 4, height - top_margin - logo_font_size1 + 5.73, 'MELHUS')
		c.setFont(font_bold, logo_font_size2)
		c.drawString(side_margin + logo_width + 4, height - top_margin - logo_font_size1 - logo_font_size2 + 7.5, 'kommune')
		c.line(side_margin + logo_width + 12, top_line, width - side_margin, top_line)
		gap = 200
		y_position = height - gap
		#OMRÅDE - STOR TITTEL
		lines = split_string_by_length(område_value, 30)
		c.setFont(font_bold, 26)
		gap = 30
		for line in lines:
			c.setFillColor(gray)
			c.drawString(side_margin + shadow_offset, y_position- shadow_offset, line)
			c.setFillColor(black)
			c.drawString(side_margin, y_position, line)
			y_position -= gap
		y_position -= gap
		c.setFont(font_bold, 14)
		c.drawString(side_margin, y_position, content[0])
		gap = 25
		y_position -= gap
		# ID, VEKT, DATO
		c.setFont(font_normal, 11)
		c.drawString(side_margin, y_position, content[1])
		text_width = c.stringWidth(content[1], font_normal, 11)
		c.setFont(font_bold, 11)
		c.drawString(side_margin + text_width, y_position, str(id))
		gap = 15
		y_position -= gap
		c.setFont(font_normal, 11)
		c.drawString(side_margin, y_position, content[2])
		text_width = c.stringWidth(content[2], font_normal, 11)
		c.setFont(font_bold, 11)
		c.drawString(side_margin + text_width, y_position, vekt_value)
		y_position -= gap
		c.setFont(font_normal, 11)
		c.drawString(side_margin, y_position, content[3])
		text_width = c.stringWidth(content[3], font_normal, 11)
		c.setFont(font_bold, 11)
		c.drawString(side_margin + text_width, y_position, dato_value)
		gap = 50
		y_position -= gap
		if områdebeskrivelse_value is not None:
			if y_position - gap - 30 - 15 - 20 > bottom_margin:
				# OMRÅDEBESKRIVELSE
				lines = split_string_by_length(områdebeskrivelse_value, line_length)
				c.setFont(font_bold, 12)
				c.drawString(side_margin, y_position, content[4])
				gap = 15
				y_position -= gap
				c.setFont(font_normal, 11)
				for line in lines:
					c.drawString(side_margin, y_position, line)
					y_position -= gap
				y_position -= gap
				# VURDERING AV VILTOMRÅDET
				lines = split_string_by_length(vurdering_value, line_length)
				c.setFont(font_bold, 12)
				c.drawString(side_margin, y_position, content[5])
				gap = 15
				y_position -= gap
				c.setFont(font_normal, 11)
				for line in lines:
					c.drawString(side_margin, y_position, line)
					y_position -= gap
				y_position -= gap
			else:
				c.line(side_margin, bottom_margin, width - side_margin, bottom_margin)
				c.showPage()
				#LOGO
				c.drawImage(logo_path, side_margin, height - logo_height - top_margin, width=logo_width, height=logo_height, mask='auto')
				logo_font_size1 = 20
				logo_font_size2 = 18
				c.setFont(font_bold, logo_font_size1)
				c.drawString(side_margin + logo_width + 4, height - top_margin - logo_font_size1 + 5.73, 'MELHUS')
				c.setFont(font_bold, logo_font_size2)
				c.drawString(side_margin + logo_width + 4, height - top_margin - logo_font_size1 - logo_font_size2 + 7.5, 'kommune')
				c.line(side_margin + logo_width + 12, top_line, width - side_margin, top_line)
				gap = 200
				y_position = height - gap
				# OMRÅDEBESKRIVELSE
				lines = split_string_by_length(områdebeskrivelse_value, line_length)
				c.setFont(font_bold, 12)
				c.drawString(side_margin, y_position, content[4])
				gap = 15
				y_position -= gap
				c.setFont(font_normal, 11)
				for line in lines:
					c.drawString(side_margin, y_position, line)
					y_position -= gap
				y_position -= gap
				# VURDERING AV VILTOMRÅDET
				lines = split_string_by_length(vurdering_value, line_length)
				c.setFont(font_bold, 12)
				c.drawString(side_margin, y_position, content[5])
				gap = 15
				y_position -= gap
				c.setFont(font_normal, 11)
				for line in lines:
					c.drawString(side_margin, y_position, line)
					y_position -= gap
				y_position -= gap
		# NOTAT
		c.setFont(font_bold, 12)
		c.drawString(side_margin, y_position, content[6])
		gap = 15
		y_position -= gap
		if note_value:
			split_notes = split_string_by_length(note_value, line_length)
			for line in split_notes:
				if y_position - gap - 30 - 15 - 20 > bottom_margin:
					c.setFont(font_normal, 11)
					c.drawString(side_margin, y_position, line)
					y_position -= gap
				else:
					c.line(side_margin, bottom_margin, width - side_margin, bottom_margin)
					c.showPage()
					#LOGO
					c.drawImage(logo_path, side_margin, height - logo_height - top_margin, width=logo_width, height=logo_height, mask='auto')
					logo_font_size1 = 20
					logo_font_size2 = 18
					c.setFont(font_bold, logo_font_size1)
					c.drawString(side_margin + logo_width + 4, height - top_margin - logo_font_size1 + 5.73, 'MELHUS')
					c.setFont(font_bold, logo_font_size2)
					c.drawString(side_margin + logo_width + 4, height - top_margin - logo_font_size1 - logo_font_size2 + 7.5, 'kommune')
					c.line(side_margin + logo_width + 12, top_line, width - side_margin, top_line)
					gap = 200
					y_position = height - gap
					c.setFont(font_normal, 11)
					c.drawString(side_margin, y_position, line)
					gap = 15
					y_position -= gap
		c.setFont(font_italic, 11)
		text_width = c.stringWidth(note_author_value, font_italic, 11)
		start_x = right_margin - text_width
		c.drawString(start_x, y_position, note_author_value)
		gap = 30
		y_position -= gap
		# KONTAKTPERSON
		c.setFont(font_bold, 12)
		c.drawString(side_margin, y_position, content[-3])
		y_position -= gap
		c.setFont(font_normal, 11)
		gap = 15
		for line in content[-2:]:
			c.drawString(side_margin, y_position, line)
			y_position -= gap
		c.line(side_margin, bottom_margin, width - side_margin, bottom_margin)
		gap = 20
		y_position -= gap
		c.save()
	

def split_string_by_length(s, max_length):
    words = s.split()
    lines = []
    current_line = ""
    for word in words:
        if len(current_line) + len(word) + 1 <= max_length:
            if current_line:
                current_line += " " + word
            else:
                current_line = word
        else:
            lines.append(current_line)
            current_line = word
    if current_line:
        lines.append(current_line)
    return lines


def combine_art_values(series):
	return ', '.join(series.dropna().unique())


def choose_files(init_dir, filetypes, title='Choose files'):
	root = tk.Tk()
	root.withdraw()
	files = filedialog.askopenfilenames(initialdir=init_dir, title=title, filetypes=filetypes)
	return files


def parse_excel_file(file_path_excel):
	begrenset = 'Begrenset off'
	id = 'ID_LOKAL/NATURBASENUMMER'
	område = 'OMRÅDENAVN_Område'
	note_author = 'NAVN/FORFATTER'
	note = 'OMRÅDEBESKRIVELSE'
	vekt = 'VEKT'
	dato = 'REGDATO'
	arter = 'ART'
	kilde_id = 'KILDE_ID'
	
	df1 = pd.read_excel(file_path_excel, sheet_name='Område')
	df2 = pd.read_excel(file_path_excel, sheet_name='Arter')
	df3 = pd.read_excel(file_path_excel, sheet_name='Kildekopling')
	df4 = pd.read_excel(file_path_excel, sheet_name='Kilder')
	df2[begrenset] = df2[begrenset].apply(lambda x: x.lower() if isinstance(x, str) else x)
	df2[arter] = df2[arter].apply(lambda x: x.lower() if isinstance(x, str) else x)
	df2_yes = df2[df2[begrenset] == 'ja']
	df2_no = df2[df2[begrenset] == 'nei']
	merged_df_yes = pd.merge(df1, df2_yes, on=id, how='inner', suffixes=('_Område', '_Arter'))
	merged_df_no = pd.merge(df1, df2_no, on=id, how='inner', suffixes=('_Område', '_Arter'))
	merged_df_kilde = pd.merge(df3, df4, on=kilde_id, how='inner', suffixes=('_Kildekopling', '_Kilder'))
	merged_df_kilde = merged_df_kilde.rename(columns={'ID_LOKAL': id})
	merged_df_yes = pd.merge(merged_df_yes, merged_df_kilde[[id, note_author]], on=id, how='left')
	merged_df_no = pd.merge(merged_df_no, merged_df_kilde[[id, note_author]], on=id, how='left')
	idx = merged_df_yes.groupby(id)[dato].idxmax()
	aggregated_yes = merged_df_yes.loc[idx].copy()
	aggregated_yes = merged_df_yes.groupby(id).agg({	
		dato: 'max',
        område: 'first',
		note_author: 'first',
        note: 'first',
		vekt: 'max',
        arter: combine_art_values,
		begrenset: 'first'
	}).reset_index()
	idx = merged_df_no.groupby(id)[dato].idxmax()
	aggregated_no = merged_df_no.loc[idx].copy()
	aggregated_no = merged_df_no.groupby(id).agg({	
		dato: 'max',
        område: 'first',
        note_author: 'first',
        note: 'first',
		vekt: 'max',
        arter: combine_art_values,
		begrenset: 'first'
	}).reset_index()
	aggregated_yes[dato] = aggregated_yes[dato].dt.strftime('%d.%m.%Y')
	aggregated_no[dato] = aggregated_no[dato].dt.strftime('%d.%m.%Y')
	excel_data_yes = aggregated_yes.set_index('ID_LOKAL/NATURBASENUMMER').T.to_dict()
	excel_data_no = aggregated_no.set_index('ID_LOKAL/NATURBASENUMMER').T.to_dict()
	return excel_data_yes, excel_data_no


def parse_sosi_file(file_path):
	def read_file_with_encoding(file_path, encoding):
		with open(file_path, 'r', encoding=encoding) as file:
			return file.readlines()
	def is_mangled(lines):
		# Check for mangled Norwegian characters
		for line in lines:
			if '�' in line:  # Common replacement character for mangled text
				return True
		return False
	encodings = ['utf-8', 'ISO8859-10']
	lines = None
	for encoding in encodings:
		try:
			lines = read_file_with_encoding(file_path, encoding)
			if not is_mangled(lines):
				break
		except UnicodeDecodeError:
			continue
	if lines is None:
		raise ValueError("Unable to read the file with the provided encodings.")

	parsed_sosi = []
	current_element = None
	start_collecting = False
	for i in range(len(lines)-1):
		if '.FLATE' in lines[i] or '.PUNKT' in lines[i] or '.KURVE' in lines[i] or '.HODE' in lines[i]:
			current_element = [lines[i]]
			start_collecting = True
		elif '.FLATE' in lines[i+1] or '.KURVE' in lines[i+1] or '.PUNKT' in lines[i+1] or '.SLUTT' in lines[i+1]:
			if isinstance(current_element, list):
				current_element.append(lines[i])
				parsed_sosi.append(current_element)
			else:
				parsed_sosi.append(lines[i])
			start_collecting = False
			current_element = None
		elif start_collecting:
			current_element.append(lines[i])
		else:
			parsed_sosi.append(lines[i])
	parsed_sosi.append(lines[-1])
	return parsed_sosi


def merge_duplicates(parsed_sosi, file_name):
	unique_ids = []
	unique_refs = []
	indexes_to_remove = set()
	objekt_id = 1
	unique_kurve_coordinates = []
	refs_to_delete = []
	# find duplicates
	for i, line in enumerate(parsed_sosi):
		if isinstance(line, list):
			if 'linje' in file_name.lower():
				if line[0].startswith('.KURVE'):
					unique_kurve = ''
					for kurve_line in line[6:]:
						unique_kurve=unique_kurve+str(kurve_line)
					if unique_kurve not in unique_kurve_coordinates:
						unique_kurve_coordinates.append(unique_kurve)
					else:
						indexes_to_remove.add(i)
						indexes_to_remove.add(i-1)
						refs_to_delete.append(line[0].split(' ', 1))
				for line_i, element_line in enumerate(line):
					ref = None
					match_ref = re.match(r'(\.\.REF\s*:\s*)(-?\d+)', element_line)
					if match_ref:
						ref = match_ref.group(2)
					if ref:
						if ref not in unique_refs:
							unique_refs.append(ref)
						else:
							indexes_to_remove.add(i)
							indexes_to_remove.add(i+1)

					if '.REF' in element_line:
						match_ref = re.match(r'(\.\.REF\s*:\s*)(-?\d+)', element_line)
						if match_ref:
							ref = match_ref.group(2)
						
						if ref in refs_to_delete:
							indexes_to_remove.add(i)
							indexes_to_remove.add(i+1)
							break
			else:
				for element_line in line:
					id = None
					match_id = re.match(r'\.{2,}(ID|ID_LOKAL) (\d+)', element_line)
					if match_id:
						id = match_id.group(2)
					if id:
						if id not in unique_ids:
							unique_ids.append(id)
						else:
							indexes_to_remove.add(i)
							break
	# delete duplicates
	for i in sorted(indexes_to_remove, reverse=True):
		parsed_sosi.pop(i)
	# renumber 
	for i, line in enumerate(parsed_sosi):
		if isinstance(line, list):
			for y, element_line in enumerate(line):
				if '.FLATE' in element_line or '.PUNKT' in element_line or '.KURVE' in element_line:
					parts = element_line.split(' ', 1)  # Split only on the first space
					parsed_sosi[i][y] = f'{parts[0]} {objekt_id}:\n'
					objekt_id += 1
				elif '.REF' in element_line:
					match = re.match(r'(\.\.REF\s*:\s*)(-?\d+)', element_line)
					if match:
						parts = [match.group(1), match.group(2)]
						reference_id = int(parts[1])
					if reference_id > 0:
						adjusted_refeference_id = reference_id - sum(1 for index in indexes_to_remove if reference_id > index)
					else:
						adjusted_refeference_id = reference_id + sum(1 for index in indexes_to_remove if abs(reference_id) > index)
					parsed_sosi[i][y] = f'{parts[0]}{adjusted_refeference_id}\n'
	return parsed_sosi


def change_sosi_parameters(base_name, sosi_lines, excel_data_yes, excel_data_no):
	if 'begrenset' in base_name.lower():
		excel_data = excel_data_yes
	else:
		excel_data = excel_data_no
	excel_data_keys = list(excel_data.keys())
	id = None
	for i, line in enumerate(sosi_lines):
		if isinstance(line, list):
			for y, element_line in enumerate(line):
				# change encoding
				if 'ISO8859-10' in element_line:
					sosi_lines[i][y] = element_line.replace('ISO8859-10', 'UTF-8')
				match_id = re.match(r'\.{2,}(ID|ID_LOKAL) (\d+)', element_line)
				if match_id:
					id = int(match_id.group(2))
			for y, element_line in enumerate(line):
				if id in excel_data_keys:
					if '.VEKT' in element_line:
						parts = element_line.split(' ', 1)  # Split only on the first space
						sosi_lines[i][y] = f'{parts[0]} {excel_data[id][vekt]}\n'
					elif '.ART' in element_line:
						if '.ARTSID' in element_line:
							continue
						parts = element_line.split(' ', 1)
						sosi_lines[i][y] = f'{parts[0]} {'"' + excel_data[id][arter] + '"'}\n'
					elif '.REGDATO' in element_line:
						parts = element_line.split(' ', 1)
						sosi_lines[i][y] = f'{parts[0]} {excel_data[id][dato]}\n'
					elif '.OMRÅDENAVN' in element_line:
						parts = element_line.split(' ', 1)
						sosi_lines[i][y] = f'{parts[0]} {'"' + excel_data[id][område] + '"'}\n'
			id = None
	return sosi_lines


def write_sosi_file(export_path, parsed_sosi):
	input_dir = os.path.dirname(export_path)
	output_dir = os.path.join(input_dir, 'sosi_output')
	if not os.path.exists(output_dir):
		os.makedirs(output_dir)
	base_name = os.path.basename(export_path)
	output_file_path = os.path.join(output_dir, base_name)
	'''if 'flate' in base_name.lower() or ('linje' in base_name.lower() and 'BEGRENSET' in base_name.lower()):
		encoding = encoding_flate
	else: #elif 'pkt' in base_name.lower():
		encoding = encoding_punkt_kurve'''
	
	with open(output_file_path, 'w', encoding=encoding_output) as file:
		for line in parsed_sosi:
			if isinstance(line, list):
				for element_line in line:
					file.write(element_line)
			else:
				file.write(line)


def main():
	
	# CHOOSE MANUAL OR AUTOMATIC MODE
	MANUAL = False
	

	
	# MANUAL MODE
	if MANUAL == True:
		excel_dir = r'\\<FILESERVER>\<SHARE>\... – Kopi\Vilt_Excel_test'
		sosi_dir = r'\\<FILESERVER>\<SHARE>\... – Kopi\python-filer\sosi\test'
		existing_områdebeskrivelse_folder_path = r'\\<FILESERVER>\<SHARE>\... – Kopi\python-filer\viltkartWORD\Faktaark_Vilt_Word'


		file_path_excel = choose_files(excel_dir, [("Excel files", "*.xlsx")], title='Choose Excel file')[0]
		excel_data_yes, excel_data_no = parse_excel_file(file_path_excel)
		file_path = choose_files(sosi_dir, [("SOSI files", "*.sos")], title='Choose SOSI file')[0]
		
		existing_områdebeskrivelse_excel_file_path = os.path.join(existing_områdebeskrivelse_folder_path, 'Viltområder_Melhus.xls')
		gamle_områdebeskrivelse = process_excel_file(existing_områdebeskrivelse_excel_file_path)

		input_dir = os.path.dirname(file_path)
		output_dir = os.path.join(input_dir, 'pdf_output')
		if not os.path.exists(output_dir):
			os.makedirs(output_dir)
		base_name = os.path.basename(file_path).split('.')[0]

		create_pdfs(output_dir, base_name, excel_data_yes, excel_data_no, gamle_områdebeskrivelse)

		
		parsed_sosi = parse_sosi_file(file_path)
		non_duplicate_sosi = merge_duplicates(parsed_sosi)
		sosi = change_sosi_parameters(base_name, non_duplicate_sosi, excel_data_yes, excel_data_no)

		write_sosi_file(file_path, sosi)


	# AUTOMATIC MODE
	elif MANUAL == False:
		EXCEL_DIR = r'\\<FILESERVER>\<SHARE>\... – Kopi\Vilt_Excel_test'
		
		EXCEL_LINJE = 'BM_ART_NY_5028_L_17DES2020_levertMelhus.xlsx'
		EXCEL_FLATE = 'BM_ART_NY_5028F_17DES2020_levertMelhus.xlsx'
		EXCEL_PUNKT = 'BM_ART_NY_5028P_17DES2020_levertMelhus.xlsx'
		
		
		SOSI_DIR = r'\\<FILESERVER>\<SHARE>\... – Kopi\python-filer\sosi'
		
		SOSI_FLATER1 = '5028_Viltflater_40.sos'
		SOSI_FLATER2 = '5028_Viltflater_40_BEGRENSET.sos'
		SOSI_LINJE1 = '5028_Viltlinjer_40.sos'
		SOSI_LINJE2 = '5028_Viltlinjer_40_BEGRENSET.sos'
		SOSI_PUNKTER1 = '5028_Viltpkt_40.sos'
		SOSI_PUNKTER2 = '5028_Viltpkt_40_BEGRENSET.sos'

		combinations = [
			(EXCEL_LINJE, SOSI_LINJE1),
			(EXCEL_LINJE, SOSI_LINJE2),
			(EXCEL_FLATE, SOSI_FLATER1),
			(EXCEL_FLATE, SOSI_FLATER2),
			(EXCEL_PUNKT, SOSI_PUNKTER1),
			(EXCEL_PUNKT, SOSI_PUNKTER2)
		]
		
		existing_områdebeskrivelse_folder_path = r'\\<FILESERVER>\<SHARE>\... – Kopi\python-filer\viltkartWORD\Faktaark_Vilt_Word'

		for excel_file, sosi_file in combinations:
			file_path_excel = os.path.join(EXCEL_DIR, excel_file)
			excel_data_yes, excel_data_no = parse_excel_file(file_path_excel)
			file_path = os.path.join(SOSI_DIR, sosi_file)

			existing_områdebeskrivelse_excel_file_path = os.path.join(existing_områdebeskrivelse_folder_path, 'Viltområder_Melhus.xls')
			gamle_områdebeskrivelse = process_excel_file(existing_områdebeskrivelse_excel_file_path)
			input_dir = os.path.dirname(file_path)
			output_dir = os.path.join(input_dir, 'pdf_output')
			if not os.path.exists(output_dir):
				os.makedirs(output_dir)
			base_name = os.path.basename(file_path).split('.')[0]
			create_pdfs(output_dir, base_name, excel_data_yes, excel_data_no, gamle_områdebeskrivelse)
			parsed_sosi = parse_sosi_file(file_path)
			non_duplicate_sosi = merge_duplicates(parsed_sosi, base_name)
			sosi = change_sosi_parameters(base_name, non_duplicate_sosi, excel_data_yes, excel_data_no)
			write_sosi_file(file_path, sosi)
	

if __name__ == '__main__':
	main()
import os
import pandas as pd

def process_excel_file(file_path):
    # Read the Excel file
    df = pd.read_excel(file_path)
    
    # Initialize an empty dictionary to store the extracted data
    extracted_data = {}
    
    # Iterate through the rows of the DataFrame
    for index, row in df.iterrows():
        område_string = row['Område navn']
        områdebeskrivelse = row['Områdebeskrivelse']
        vurdering_av_viltområdet = row['Verdivurdering viltvekt']
        
        # Store the extracted data in the dictionary
        extracted_data[område_string] = [områdebeskrivelse, vurdering_av_viltområdet]
    
    return extracted_data



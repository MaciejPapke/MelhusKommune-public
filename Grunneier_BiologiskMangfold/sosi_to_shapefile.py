import os
import subprocess
import tkinter as tk
from tkinter import filedialog, messagebox

def convert_sosi_to_shapefile():
    # Create a Tkinter root window
    root = tk.Tk()
    root.withdraw()  # Hide the root window
    # Open file dialog to select a SOSI file
    sosi_file_path = filedialog.askopenfilename(
        title="Select SOSI File",
        filetypes=[("SOSI files", "*.sos")]
    )
    if not sosi_file_path:
        messagebox.showwarning("No File Selected", "No SOSI file selected. Exiting.")
        return
    print(f"Selected SOSI file: {sosi_file_path}")
    # Define the path to the executable
    exe_path = os.path.join(os.path.dirname(__file__), 'sosicon.exe')
    # Change the current working directory to the directory of the executable
    os.chdir(os.path.dirname(exe_path))
    # Run the executable with the selected SOSI file and output shapefile path
    try:
        subprocess.run([exe_path, '-2shp', sosi_file_path], check=True)
        messagebox.showinfo("Conversion Complete", f"SOSI file converted to Shapefile successfully.")
    except subprocess.CalledProcessError as e:
        messagebox.showerror("Conversion Failed", f"Failed to convert SOSI file to Shapefile.\nError: {e}")
    

# Example usage
if __name__ == "__main__":
    convert_sosi_to_shapefile()
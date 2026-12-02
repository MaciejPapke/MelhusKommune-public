import bpy
import csv
import os

# Get the directory of the current .blend file
dir_path = bpy.path.abspath("//")

# Open a CSV file in the same directory
with open(os.path.join(dir_path, 'object_sizes.csv'), 'w', newline='') as csvfile:
    # Create a CSV writer
    writer = csv.writer(csvfile)

    # Write the header row
    writer.writerow(['Collection', 'Object', 'Vertices', 'Faces'])

    # Iterate over all collections
    for collection in bpy.data.collections:
        # Iterate over all objects in the collection
        for obj in collection.objects:
            # Check if the object is a mesh
            if obj.type == 'MESH':
                # Get the mesh data
                mesh = obj.data

                # Count the vertices and faces
                num_vertices = len(mesh.vertices)
                num_faces = len(mesh.polygons)

                # Write the data to the CSV file
                writer.writerow([collection.name, obj.name, num_vertices, num_faces])
import bpy

# Specify the maximum number of polygons an object can have before it's simplified
max_polygons = 800  # Adjust this value as needed

# Specify the maximum angle for dissolve (in degrees)
max_angle = 5  # Adjust this value as needed

# Iterate over all collections
for collection in bpy.data.collections:
    # Check if the collection's name starts with "BIM_"
    if collection.name.startswith("BIM_"):
        # Iterate over all objects in the collection
        for obj in collection.objects:
            # Check if the object is a mesh and not a terrain
            if obj.type == 'MESH' and 'terrain' not in obj.name.lower():
                # Get the mesh data
                mesh = obj.data

                # Count the faces
                num_faces = len(mesh.polygons)

                # Check if the object has more polygons than the maximum
                if num_faces > max_polygons:
                    # Select the object
                    bpy.context.view_layer.objects.active = obj
                    obj.select_set(True)

                    # Switch to edit mode
                    bpy.ops.object.mode_set(mode='EDIT')

                    # Select all mesh elements
                    bpy.ops.mesh.select_all(action='SELECT')

                    # Dissolve limited
                    bpy.ops.mesh.dissolve_limited(angle_limit=max_angle/180.0*3.14159)

                    # Switch back to object mode
                    bpy.ops.object.mode_set(mode='OBJECT')

                    # Deselect the object
                    obj.select_set(False)
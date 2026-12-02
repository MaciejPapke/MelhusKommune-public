import bpy

total_objects = len(bpy.context.scene.objects)
print(f"Total number of objects in the scene: {total_objects}")

processed_objects = 0

# Use a list to collect objects to delete
objects_to_delete = []

for obj in bpy.context.scene.objects:
    processed_objects += 1
    print(f"{obj.name} ({processed_objects}/{total_objects})")
    
    in_bim_collection = any(coll.name.startswith("BIM_") for coll in obj.users_collection)
    
    # Check if the object is in a BIM_ collection
    if in_bim_collection:
        # Handle MESH objects
        if obj.type == 'MESH':
            if len(obj.data.vertices) == 0 and len(obj.data.edges) == 0 and len(obj.data.polygons) == 0:
                objects_to_delete.append(obj)
                print(f"Marked {obj.name} for deletion")
        # Handle EMPTY objects or potentially other types you wish to delete
        elif obj.type == 'EMPTY':
            objects_to_delete.append(obj)
            print(f"Marked {obj.name} for deletion")
        # Optionally, add more conditions for other types if needed

# Delete marked objects
for obj in objects_to_delete:
    bpy.data.objects.remove(obj, do_unlink=True)
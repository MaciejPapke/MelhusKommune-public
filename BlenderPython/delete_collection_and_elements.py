import bpy

# Iterate over all collections
for collection in bpy.data.collections:
    # Check if the collection's name starts with "BIM_"
    if collection.name.endswith("_Import"):
        # Get the total number of objects in the collection
        total_objects = len(collection.objects)
        # Iterate over the objects in the collection
        count = 0
        for i, obj in enumerate(collection.objects):
            # Print the progress to the console
            print(f"Deleting object {i+1} of {total_objects} in collection {collection.name}: {obj.name}")
            # Delete the object
            bpy.data.objects.remove(obj, do_unlink=True)
            # Save the .blend file
            if count == 1000:
                bpy.ops.wm.save_mainfile()
                count = 0
            count += 1
        # Delete the collection
        bpy.data.collections.remove(collection)
        bpy.ops.wm.save_mainfile()
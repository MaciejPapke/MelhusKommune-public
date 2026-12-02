import bpy


collection_names = ['BIM_Melhusbanken', 'BIM_Melhusporten', 'BIM_MelhusTorget']
existing_material_name = 'BIM_import'


existing_material = bpy.data.materials.get(existing_material_name)
if existing_material is None:
    print(existing_material_name + ' does not exist. Creating it...')
    existing_material = bpy.data.materials.new(name=existing_material_name)
for collection_name in collection_names:
    collection = bpy.data.collections.get(collection_name)
    if collection is not None:
        for obj in collection.objects:
            if obj.type == 'MESH':
                obj.data.materials.clear()
                obj.data.materials.append(existing_material)
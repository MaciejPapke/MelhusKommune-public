import bpy
import os

# Function to store original state of objects
def store_original_state():
    original_state = {}
    for obj in bpy.context.scene.objects:
        obj_data = {'modifiers': []}
        for mod in obj.modifiers:
            mod_data = {
                'name': mod.name,
                'type': mod.type,
                'show_viewport': mod.show_viewport,
                # Add additional modifier settings here as needed
            }
            # Store vertex group information if applicable
            if obj.vertex_groups.get(mod.name) is not None:
                mod_data['vertex_group'] = mod.vertex_group
            obj_data['modifiers'].append(mod_data)
        original_state[obj.name] = obj_data
    return original_state

# Function to revert objects to original state
def revert_to_original_state(original_state):
    for obj_name, data in original_state.items():
        obj = bpy.context.scene.objects.get(obj_name)
        if obj:
            obj.modifiers.clear()  # Clear existing modifiers
            for mod_data in data['modifiers']:
                new_mod = obj.modifiers.new(name=mod_data['name'], type=mod_data['type'])
                new_mod.show_viewport = mod_data['show_viewport']
                # Apply additional modifier settings
                if 'vertex_group' in mod_data:
                    new_mod.vertex_group = mod_data['vertex_group']

# Store original state
original_state = store_original_state()

# List to store single-user copies of mesh objects
single_user_copies = []

'''
# Deselect all objects
bpy.ops.object.select_all(action='DESELECT')
'''

# Iterate through all objects in the scene
for obj in bpy.context.scene.objects:
    # Check if the object is mesh
    if obj.type == 'MESH' and obj.data.users > 1:
        # Create a single-user copy of the mesh data
        single_user_copy = obj.data.copy()
        single_user_copies.append(single_user_copy)
    
        # Assign the single-user copy to the object
        obj.data = single_user_copy
    
    if obj.type == 'MESH':
        # Apply all modifiers to the mesh object
        bpy.context.view_layer.objects.active = obj
        for modifier in obj.modifiers:
            if modifier.type == 'PARTICLE_SYSTEM':
                print('Found particle system')
                bpy.ops.object.duplicates_make_real()
            else:
                bpy.ops.object.modifier_apply(modifier=modifier.name)

# Get the directory of the current .blend file
blend_dir = bpy.path.abspath("//")

# Get the name of the current .blend file without the extension
file_name = os.path.splitext(bpy.path.basename(bpy.context.blend_data.filepath))[0]

# Create a file path relative to the .blend file
dae_path = os.path.join(blend_dir, 'dae', f'{file_name}.dae')

# Export mesh objects to Collada file
bpy.ops.wm.collada_export(filepath=dae_path, selected=True)

# Revert to original state
revert_to_original_state(original_state)

# Deselect all objects after conversion
bpy.ops.object.select_all(action='DESELECT')
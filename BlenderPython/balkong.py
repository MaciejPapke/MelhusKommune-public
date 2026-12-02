import bpy
import bmesh
from mathutils import Vector

# Define material names
material1_name = 'veranda_balustrade'
material2_name = 'veranda_gulv'

# Create materials if they don't exist
if material1_name not in bpy.data.materials:
    bpy.data.materials.new(name=material1_name)
if material2_name not in bpy.data.materials:
    bpy.data.materials.new(name=material2_name)

# Get the materials
material1 = bpy.data.materials[material1_name]
material2 = bpy.data.materials[material2_name]

# Set material properties
material1.use_nodes = True
if "Principled BSDF" in material1.node_tree.nodes:
    principled_bsdf = material1.node_tree.nodes["Principled BSDF"]
    if 'Transmission' in principled_bsdf.inputs:
        principled_bsdf.inputs['Transmission'].default_value = 0.3
    if 'Roughness' in principled_bsdf.inputs:
        principled_bsdf.inputs['Roughness'].default_value = 0.0
    if 'Base Color' in principled_bsdf.inputs:
        principled_bsdf.inputs['Base Color'].default_value = (0.515242, 0.515242, 0.515242, 1)
    if 'Alpha' in principled_bsdf.inputs:
        principled_bsdf.inputs['Alpha'].default_value = 0.5

material2.use_nodes = True
if "Principled BSDF" in material2.node_tree.nodes:
    principled_bsdf = material2.node_tree.nodes["Principled BSDF"]
    if 'Base Color' in principled_bsdf.inputs:
        principled_bsdf.inputs['Base Color'].default_value = (0.074917, 0.023178, 0.008605, 1)

# Get the collection
collection = bpy.data.collections['Veranda']

# Iterate over all objects in the collection
for obj in collection.objects:
    # Ensure the object is a mesh
    if obj.type == 'MESH':
        # If the object doesn't have faces, perform the geometry transformations
        if len(obj.data.polygons) == 0:
            # Create a bmesh object and link it to the mesh data
            bm = bmesh.new()
            bm.from_mesh(obj.data)
            # Store the original edges
            original_edges = bm.edges[:]
            # Create faces from selected edges
            bmesh.ops.contextual_create(bm, geom=original_edges)
            # Extrude the original edges
            extruded = bmesh.ops.extrude_edge_only(bm, edges=original_edges)
            # Translate the extruded geometry 1.6m up
            bmesh.ops.translate(bm, vec=Vector((0, 0, 1.6)), verts=[v for v in extruded['geom'] if isinstance(v, bmesh.types.BMVert)])
            # Translate the entire mesh 1.6m down
            bmesh.ops.translate(bm, vec=Vector((0, 0, -1.6)), verts=bm.verts)
            # Write the bmesh data back to the mesh data
            bm.to_mesh(obj.data)
            bm.free()
        # Assign materials
        if len(obj.data.materials) == 0:
            obj.data.materials.append(material1)
            obj.data.materials.append(material2)
        else:
            obj.data.materials[0] = material1
            obj.data.materials[1] = material2
        # Assign material to the vertical faces
        for polygon in obj.data.polygons:
            if polygon.normal.z == 0:
                polygon.material_index = 0
            else:
                polygon.material_index = 1
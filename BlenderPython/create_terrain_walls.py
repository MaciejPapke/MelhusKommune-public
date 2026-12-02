import bpy
import bmesh
import math
from mathutils import Vector

object_name = 'terreng'
extrusion_distance = 100
material_name = 'terreng'
material_color = (0.123, 0.084, 0.054, 1)  # Dark brown color
material_roughness = 1
material = bpy.data.materials.get(material_name)
if not material:
    material = bpy.data.materials.new(name=material_name)
    material.diffuse_color = material_color
    material.roughness = material_roughness
obj = bpy.data.objects.get(object_name)
original_collections = obj.users_collection
new_obj = obj.copy()
new_obj.data = obj.data.copy()
new_obj.animation_data_clear()
for collection in original_collections:
    collection.objects.link(new_obj)
bpy.context.view_layer.objects.active = new_obj
new_obj.select_set(True)
for modifier in new_obj.modifiers:
    bpy.ops.object.modifier_apply(modifier=modifier.name)
bpy.ops.object.mode_set(mode='EDIT')
bm = bmesh.from_edit_mesh(new_obj.data)
outer_edges = [edge for edge in bm.edges if edge.is_boundary]
original_faces = [face for face in bm.faces]
inner_edges = [edge for edge in bm.edges if not edge.is_boundary]
for face in original_faces:
    bm.faces.remove(face)
for edge in inner_edges:
    bm.edges.remove(edge)
lowest_point = min(v.co.z for v in bm.verts)
extruded_geom = bmesh.ops.extrude_edge_only(bm, edges=outer_edges)
extruded_verts = [v for v in extruded_geom['geom'] if isinstance(v, bmesh.types.BMVert)]
for v in extruded_verts:
    v.co.z = lowest_point - extrusion_distance
center = sum((v.co for v in extruded_verts), Vector()) / len(extruded_verts)
extruded_verts.sort(key=lambda v: math.atan2(v.co.y - center.y, v.co.x - center.x))
bm.faces.new(extruded_verts)
for edge in outer_edges:
    for v1 in edge.verts:
        for v2 in extruded_verts:
            if (v1.co.xy - v2.co.xy).length < 1e-6:  # If original and extruded vertices are aligned in xy plane
                try:
                    if not any(set([v1, v1.link_edges[0].other_vert(v1), v2.link_edges[0].other_vert(v2), v2]).issubset(face.verts) for face in bm.faces):
                        bm.faces.new([v1, v1.link_edges[0].other_vert(v1), v2.link_edges[0].other_vert(v2), v2])
                except ValueError:
                    pass
bmesh.update_edit_mesh(new_obj.data)
bpy.ops.object.mode_set(mode='OBJECT')
if new_obj.data.materials:
    new_obj.data.materials[0] = material
else:
    new_obj.data.materials.append(material)
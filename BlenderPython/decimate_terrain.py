import bmesh
from mathutils import Vector
from math import degrees, acos
import bpy
import logging

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')

def angle_between_faces(face1, face2):
    normal1 = face1.normal
    normal2 = face2.normal
    dot_product = normal1.dot(normal2)
    # Clamp the dot product to the range [-1, 1]
    dot_product = max(min(dot_product, 1.0), -1.0)
    angle = degrees(acos(dot_product))
    return angle

def decimate_by_angle(obj, angle_limit):
    logging.info("Starting decimation process")
    
    # Ensure we are in object mode
    bpy.ops.object.mode_set(mode='OBJECT')
    
    # Create a BMesh from the object
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    
    # Find edges to collapse
    edges_to_collapse = []
    for edge in bm.edges:
        if len(edge.link_faces) == 2:
            face1, face2 = edge.link_faces
            angle = angle_between_faces(face1, face2)
            if angle < angle_limit:
                edges_to_collapse.append(edge)
    
    total_edges = len(edges_to_collapse)
    logging.info(f"Found {total_edges} edges to collapse")
    
    # Initialize progress bar
    wm = bpy.context.window_manager
    wm.progress_begin(0, total_edges)
    
    # Collapse edges in batches with progress logging
    batch_size = 2000
    for i in range(0, total_edges, batch_size):
        batch = edges_to_collapse[i:i + batch_size]
        valid_edges = [edge for edge in batch if edge.is_valid]
        try:
            bmesh.ops.collapse(bm, edges=valid_edges)
        except RuntimeError as e:
            logging.warning(f"Error collapsing edges {i + 1} to {min(i + batch_size, total_edges)}: {e}")
        logging.info(f"Collapsed edges {i + 1} to {min(i + batch_size, total_edges)}/{total_edges}")
        percent_complete = (i + batch_size) / total_edges * 100
        logging.info(f"Decimation progress: {percent_complete:.2f}%")
        wm.progress_update(min(i + batch_size, total_edges))
        # Yield control to Blender to keep the UI responsive
        bpy.ops.wm.redraw_timer(type='DRAW_WIN_SWAP', iterations=1)
    
    # Write the BMesh back to the mesh
    bm.to_mesh(obj.data)
    bm.free()
    logging.info("Decimation process completed")
    
    # End progress bar
    wm.progress_end()



# Example usage
obj = bpy.context.active_object
angle_limit = 4  # Angle limit in degrees
logging.info(f"Decimating object: {obj.name} with angle limit: {angle_limit}")
decimate_by_angle(obj, angle_limit)
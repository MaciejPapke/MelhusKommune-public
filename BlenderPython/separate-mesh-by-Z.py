import bpy
from mathutils import Vector

def parse_mesh(mesh):
    points = []
    for vertex in mesh.data.vertices:
        points.append(vertex.co)
    return points

def separate_points(points, z_value):
    points_below = []
    points_above = []
    for point in points:
        if point.z < z_value:
            points_below.append(point)
        else:
            points_above.append(point)
    return points_below, points_above

def create_mesh(points, name):
    if not points:  # Don't create mesh if there are no points
        return
    mesh = bpy.data.meshes.new(name)
    object = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(object)
    mesh.from_pydata(points, [], [])
    object.update_tag()

north_collection = bpy.data.collections.get('north')
south_collection = bpy.data.collections.get('south')
if north_collection is not None:
    for obj in north_collection.objects:
        points = parse_mesh(obj)
        points_below, points_above = separate_points(points, 183.5)
        create_mesh(points_below, f'PointsBelow_{obj.name}')
        create_mesh(points_above, f'PointsAbove_{obj.name}')
if south_collection is not None:
    for obj in south_collection.objects:
        points = parse_mesh(obj)
        points_below, points_above = separate_points(points, 233.5)
        create_mesh(points_below, f'PointsBelow_{obj.name}')
        create_mesh(points_above, f'PointsAbove_{obj.name}')
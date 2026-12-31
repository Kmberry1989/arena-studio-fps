"""Build an abstract first person scale block with three animation clips."""
import math
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)


def mat(name, color):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    return m


blue = mat('Ceramic blue', (.10, .32, .48))
amber = mat('Forward marker', (.95, .48, .08))
white = mat('Top marker', (.75, .83, .88))
root = bpy.data.objects.new('Viewmodel animation origin', None)
bpy.context.collection.objects.link(root)
parts = [root]


def block(name, pos, size, material):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos)
    obj = bpy.context.object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.parent = root
    obj.data.materials.append(material)
    bevel = obj.modifiers.new('Soft corners', 'BEVEL')
    bevel.width, bevel.segments = .012, 2
    bpy.ops.object.modifier_apply(modifier=bevel.name)
    parts.append(obj)


# Blender +Y becomes glTF -Z (camera forward).
block('Size block 0.12 x 0.12 x 0.50m', (0, 0, 0), (.12, .50, .12), blue)
block('Forward end', (0, .245, 0), (.13, .025, .13), amber)
block('Top', (0, 0, .063), (.035, .20, .012), white)

root.animation_data_create()
for label, duration in [('Idle', 48), ('Fire', 12), ('Reload', 36)]:
    root.animation_data.action = None
    root.location = (0, 0, 0)
    root.rotation_euler = (0, 0, 0)
    for f in range(0, duration+1, 3):
        t = f/duration
        if label == 'Idle':
            root.location.z = .004*math.sin(t*math.tau)
        elif label == 'Fire':
            root.location.y = -.035*math.sin(t*math.pi)
            root.rotation_euler.x = math.radians(4)*math.sin(t*math.pi)
        else:
            root.location.z = -.14*math.sin(t*math.pi)
            root.rotation_euler.y = math.radians(25)*math.sin(t*math.pi)
        root.keyframe_insert(data_path='location', frame=f+1)
        root.keyframe_insert(data_path='rotation_euler', frame=f+1)
    action = root.animation_data.action
    action.name = label
    root.animation_data.action = None
    track = root.animation_data.nla_tracks.new()
    track.name = label
    track.strips.new(label, 1, action)

root.location = (0, 0, 0)
root.rotation_euler = (0, 0, 0)
bpy.ops.object.select_all(action='DESELECT')
for obj in parts:
    obj.select_set(True)
bpy.context.view_layer.objects.active = root
bpy.ops.export_scene.gltf(
    filepath=str(ROOT / 'assets/models/weapons/01-viewmodel-size-block.glb'),
    export_format='GLB', use_selection=True, export_animations=True,
    export_animation_mode='NLA_TRACKS')

"""Run with Blender: blender -b -P scripts/build_reference_models.py.

Creates original low poly reference meshes, a Mixamo named deform skeleton,
and simple in-place animation clips. Coordinates here are Blender Z-up, -Y front.
"""
import math
import json
import struct
from pathlib import Path

import bpy
from mathutils import Quaternion, Vector

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / 'reference'
for directory in (REF / 'mixamo/animations', REF / 'scale', ROOT / 'assets/models/characters', ROOT / 'assets/models/npcs',
                  ROOT / 'assets/models/animations', ROOT / 'assets/models/weapons'):
    directory.mkdir(parents=True, exist_ok=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1
scene.render.fps = 24


def material(name, rgb):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb, 1)
    mat.use_nodes = True
    mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = (*rgb, 1)
    return mat


body = material('Ceramic blue', (0.10, 0.32, 0.48))
joint = material('Graphite joints', (0.035, 0.055, 0.075))
accent = material('Amber front markers', (0.95, 0.48, 0.08))
white = material('Porcelain', (0.75, 0.83, 0.88))
red = material('X red', (0.85, 0.09, 0.08))
green = material('Y green', (0.10, 0.68, 0.24))
blue = material('Z blue', (0.10, 0.30, 0.95))

arm = bpy.data.armatures.new('Mixamo reference skeleton')
rig = bpy.data.objects.new('Mixamo reference rig', arm)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
bones = {}


def bone(name, head, tail, parent=None):
    b = arm.edit_bones.new('mixamorig:' + name)
    b.head, b.tail = Vector(head), Vector(tail)
    if parent:
        b.parent = bones[parent]
    bones[name] = b


bone('Hips', (0, 0, .94), (0, 0, 1.08))
bone('Spine', (0, 0, 1.08), (0, 0, 1.24), 'Hips')
bone('Spine1', (0, 0, 1.24), (0, 0, 1.39), 'Spine')
bone('Spine2', (0, 0, 1.39), (0, 0, 1.49), 'Spine1')
bone('Neck', (0, 0, 1.49), (0, 0, 1.57), 'Spine2')
bone('Head', (0, 0, 1.57), (0, 0, 1.80), 'Neck')
for side, sign in (('Left', 1), ('Right', -1)):
    def pt(x, y, z):
        return (sign * x, y, z)
    bone(side+'Shoulder', pt(.035, 0, 1.46), pt(.19, 0, 1.46), 'Spine2')
    bone(side+'Arm', pt(.19, 0, 1.46), pt(.48, 0, 1.46), side+'Shoulder')
    bone(side+'ForeArm', pt(.48, 0, 1.46), pt(.73, 0, 1.46), side+'Arm')
    bone(side+'Hand', pt(.73, 0, 1.46), pt(.83, 0, 1.46), side+'ForeArm')
    for finger, y in (('Thumb', -.058), ('Index', -.035), ('Middle', -.01),
                      ('Ring', .015), ('Pinky', .04)):
        x = .77 if finger == 'Thumb' else .83
        parent = side+'Hand'
        for n in range(1, 4):
            name = side+'Hand'+finger+str(n)
            bone(name, pt(x, y, 1.46), pt(x+.025, y, 1.46), parent)
            parent, x = name, x+.025
    bone(side+'UpLeg', pt(.105, 0, .94), pt(.105, 0, .52), 'Hips')
    bone(side+'Leg', pt(.105, 0, .52), pt(.105, 0, .10), side+'UpLeg')
    bone(side+'Foot', pt(.105, 0, .10), pt(.105, -.17, .045), side+'Leg')
    bone(side+'ToeBase', pt(.105, -.17, .045), pt(.105, -.24, .045), side+'Foot')
bpy.ops.object.mode_set(mode='OBJECT')
rig.show_in_front = True
arm.display_type = 'OCTAHEDRAL'
parts = []


def bind(obj, name, mat):
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    group = obj.vertex_groups.new(name='mixamorig:' + name)
    group.add(list(range(len(obj.data.vertices))), 1, 'REPLACE')
    parts.append(obj)


def oval(name, pos, scale, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, location=pos)
    obj = bpy.context.object
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bind(obj, name, mat)


def box(name, pos, size, mat, bevel=.025):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos)
    obj = bpy.context.object
    obj.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    mod = obj.modifiers.new('Rounded edges', 'BEVEL')
    mod.width, mod.segments = bevel, 2
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bind(obj, name, mat)


box('Hips', (0, 0, 1.00), (.30, .19, .17), joint)
box('Spine', (0, 0, 1.16), (.27, .17, .18), body)
box('Spine2', (0, 0, 1.36), (.39, .20, .25), body, .045)
box('Spine2', (0, -.108, 1.39), (.13, .018, .08), accent, .008)
oval('Neck', (0, 0, 1.52), (.065, .065, .075), joint)
box('Head', (0, 0, 1.68), (.21, .19, .24), white, .045)
box('Head', (0, -.103, 1.70), (.18, .032, .075), accent, .014)
for side, sign in (('Left', 1), ('Right', -1)):
    oval(side+'Shoulder', (sign*.19, 0, 1.46), (.075, .075, .075), joint)
    box(side+'Arm', (sign*.335, 0, 1.46), (.24, .12, .13), body)
    oval(side+'ForeArm', (sign*.48, 0, 1.46), (.055, .055, .055), joint)
    box(side+'ForeArm', (sign*.60, 0, 1.46), (.21, .105, .11), body)
    box(side+'Hand', (sign*.775, 0, 1.46), (.10, .095, .065), white, .018)
    for finger, y in (('Thumb', -.058), ('Index', -.035), ('Middle', -.01),
                      ('Ring', .015), ('Pinky', .04)):
        x = .80 if finger == 'Thumb' else .86
        box(side+'Hand'+finger+'1', (sign*x, y, 1.46), (.055, .019, .025), white, .007)
    oval(side+'UpLeg', (sign*.105, 0, .93), (.08, .08, .08), joint)
    box(side+'UpLeg', (sign*.105, 0, .73), (.15, .17, .34), body)
    oval(side+'Leg', (sign*.105, 0, .52), (.07, .07, .07), joint)
    box(side+'Leg', (sign*.105, 0, .31), (.135, .15, .34), body)
    box(side+'Foot', (sign*.105, -.065, .065), (.14, .27, .13), joint, .025)

bpy.ops.object.select_all(action='DESELECT')
for obj in parts:
    obj.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
mesh = bpy.context.object
mesh.name = 'Arena mannequin 1.80m'
mesh.parent = rig
mod = mesh.modifiers.new('Mixamo deformation', 'ARMATURE')
mod.object = rig


def select(objects, active):
    bpy.ops.object.select_all(action='DESELECT')
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = active


def glb(path, objects, active, animation=False):
    select(objects, active)
    bpy.ops.export_scene.gltf(filepath=str(path), export_format='GLB',
        use_selection=True, export_animations=animation,
        export_animation_mode='ACTIVE_ACTIONS', export_skins=True)
    if animation:
        # ACTIVE_ACTIONS can export a generic clip name. Give the clip a useful name.
        data = path.read_bytes()
        size = struct.unpack_from('<I', data, 12)[0]
        doc = json.loads(data[20:20+size])
        if doc.get('animations'):
            doc['animations'][0]['name'] = path.stem
            chunk = json.dumps(doc, separators=(',', ':')).encode()
            chunk += b' ' * (-len(chunk) % 4)
            rest = data[20+size:]
            path.write_bytes(struct.pack('<4sII', b'glTF', 2, 20+len(chunk)+len(rest))
                + struct.pack('<I4s', len(chunk), b'JSON') + chunk + rest)


glb(ROOT / 'assets/models/npcs/01-mannequin-mixamo.glb', [rig, mesh], rig)
body.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = (.10, .48, .32, 1)
glb(ROOT / 'assets/models/characters/01-mannequin-character.glb', [rig, mesh], rig)
body.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = (.10, .32, .48, 1)
select([rig, mesh], rig)
bpy.ops.export_scene.fbx(filepath=str(REF / 'mixamo/Mannequin_T_Pose.fbx'),
    use_selection=True, add_leaf_bones=False, bake_anim=False,
    axis_forward='-Z', axis_up='Y', apply_unit_scale=True)


def rotate(name, axis, degrees, frame, extra=None):
    p = rig.pose.bones['mixamorig:' + name]
    basis = p.bone.matrix_local.to_quaternion()
    q = Quaternion(Vector(axis), math.radians(degrees))
    if extra:
        q = Quaternion(Vector((1, 0, 0)), math.radians(extra)) @ q
    p.rotation_mode = 'QUATERNION'
    p.rotation_quaternion = basis.inverted() @ q @ basis
    p.keyframe_insert(data_path='rotation_quaternion', frame=frame, group=p.name)


def reset():
    rig.animation_data_clear()
    for p in rig.pose.bones:
        p.matrix_basis.identity()


actions = {}
for label, frames in [('Idle', 49), ('Run', 25), ('Attack', 25), ('Death', 37),
                      ('Walk', 41), ('Jump', 33), ('Crouch', 25)]:
    reset()
    scene.frame_start, scene.frame_end = 1, frames
    for frame in range(1, frames+1, 4):
        t = (frame-1)/(frames-1)
        wave = math.sin(t*math.tau)
        for side, sign in (('Left', 1), ('Right', -1)):
            # Lower arms from the neutral T pose.
            angle = 72
            if label == 'Attack':
                angle = 72 - 35*math.sin(t*math.pi)
            if label == 'Death':
                angle = 72 + 10*t
            forward = -65*math.sin(t*math.pi) if label == 'Attack' else 0
            if label in ('Run', 'Walk'):
                forward = -sign*wave*30
            rotate(side+'Arm', (0, 1, 0), sign*angle, frame, forward)
            stride = 0
            if label in ('Run', 'Walk'):
                stride = sign * wave * (38 if label == 'Run' else 23)
            if label == 'Jump':
                stride = -18*math.sin(t*math.pi)
            if label == 'Crouch':
                stride = -30*math.sin(t*math.pi)
            rotate(side+'UpLeg', (1, 0, 0), stride, frame)
            rotate(side+'Leg', (1, 0, 0), -abs(stride)*.55, frame)
            swing = -sign*wave*22 if label in ('Run', 'Walk') else 0
            rotate(side+'ForeArm', (1, 0, 0), swing, frame)
        lean = 65*t*t if label == 'Death' else (8 if label == 'Run' else 0)
        if label == 'Crouch':
            lean = 15*math.sin(t*math.pi)
        rotate('Spine', (1, 0, 0), lean, frame)
    action = rig.animation_data.action
    action.name = label
    action.use_fake_user = True
    actions[label] = action
    scene.frame_set(1)
    glb(ROOT / ('assets/models/animations/' + label + '.glb'), [rig], rig, True)
    select([rig], rig)
    bpy.ops.export_scene.fbx(filepath=str(REF / ('mixamo/animations/' + label + '.fbx')),
        use_selection=True, add_leaf_bones=False, bake_anim=True,
        bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False,
        axis_forward='-Z', axis_up='Y', apply_unit_scale=True)

reset()
scene.frame_start, scene.frame_end = 1, 49
scene.frame_set(1)
select([rig, mesh], rig)
bpy.ops.wm.save_as_mainfile(filepath=str(REF / 'mixamo/Mannequin_Rig_and_Actions.blend'))

# Simple scale references, deliberately outside the indexed asset folders.
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)


def plain_box(name, pos, size, mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos)
    obj = bpy.context.object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    return obj


cube = plain_box('1m cube | base at origin', (0, 0, .5), (1, 1, 1), white)
glb(REF / 'scale/One_Meter_Cube.glb', [cube], cube)
bpy.data.objects.remove(cube, do_unlink=True)
parts = [plain_box('2m ruler', (0, 0, 1), (.07, .07, 2), white)]
for i in range(10):
    parts.append(plain_box('20cm tick', (.08, 0, .1+i*.2), (.10, .075, .025), accent))
glb(REF / 'scale/Two_Meter_Ruler.glb', parts, parts[0])
for obj in parts:
    bpy.data.objects.remove(obj, do_unlink=True)

# Origin axes overlay. Blender -Y maps to glTF +Z (blue).
def arrow(name, direction, mat):
    d = Vector(direction).normalized()
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=.012, depth=.42,
        location=d*.21)
    shaft = bpy.context.object
    shaft.name = name + ' shaft'
    shaft.rotation_euler = Vector((0, 0, 1)).rotation_difference(d).to_euler()
    shaft.data.materials.append(mat)
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=.045, radius2=0,
        depth=.12, location=d*.48)
    tip = bpy.context.object
    tip.name = name + ' tip'
    tip.rotation_euler = Vector((0, 0, 1)).rotation_difference(d).to_euler()
    tip.data.materials.append(mat)
    return [shaft, tip]


axes = []
axes += arrow('glTF +X red', (1, 0, 0), red)
axes += arrow('glTF +Y green', (0, 0, 1), green)
axes += arrow('glTF +Z blue front', (0, -1, 0), blue)
origin = plain_box('Origin 0 0 0', (0, 0, 0), (.055, .055, .055), white)
axes.append(origin)
glb(REF / 'scale/Origin_Axes.glb', axes, origin)
for obj in axes:
    bpy.data.objects.remove(obj, do_unlink=True)

# Abstract first person size block: Blender +Y is glTF -Z.
parts = [
    plain_box('Viewmodel block | origin center', (0, 0, 0), (.12, .50, .12), body),
    plain_box('Forward end marker', (0, .245, 0), (.13, .025, .13), accent),
    plain_box('Top marker', (0, 0, .063), (.035, .20, .012), white),
]
glb(ROOT / 'assets/models/weapons/01-viewmodel-size-block.glb', parts, parts[0])

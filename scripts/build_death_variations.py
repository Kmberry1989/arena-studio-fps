"""Generate original mannequin fall animations with Blender.

Run with -- --output-dir PATH. Existing files are never overwritten.
"""
import argparse
import json
import math
import struct
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Quaternion, Vector

ROOT = Path(__file__).resolve().parents[1]
VARIATIONS = [
    # name, fall direction, knee bend, torso twist, arm asymmetry, recoil
    ("Front_Drop", "front", 0.25, 0, 0.0, 8),
    ("Front_Kneel", "front", 0.95, 12, 0.3, 4),
    ("Front_Twist", "front", 0.50, -28, -0.5, 13),
    ("Back_Drop", "back", 0.20, 0, 0.0, 12),
    ("Back_Kneel", "back", 0.85, 18, 0.4, 8),
    ("Back_Twist", "back", 0.42, -25, -0.6, 16),
    ("Left_Sag", "left", 0.75, 12, 0.5, 5),
    ("Left_Roll", "left", 0.28, -32, -0.4, 10),
    ("Left_Fold", "left", 1.00, 25, 0.7, 3),
    ("Right_Sag", "right", 0.72, -12, -0.5, 5),
    ("Right_Roll", "right", 0.30, 32, 0.4, 10),
    ("Right_Fold", "right", 0.98, -25, -0.7, 3),
]


def smooth(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    out = args.output_dir.resolve()
    out.mkdir(parents=True, exist_ok=True)
    paths = [out / ("Death_" + v[0] + ".glb") for v in VARIATIONS]
    if any(p.exists() for p in paths):
        raise FileExistsError("An output file already exists")
    bpy.ops.wm.open_mainfile(filepath=str(ROOT / "reference/mixamo/Mannequin_Rig_and_Actions.blend"))
    scene = bpy.context.scene
    scene.render.fps = 30
    scene.render.fps_base = 1
    rig = next(o for o in scene.objects if o.type == "ARMATURE")
    mesh = next(o for o in scene.objects if o.type == "MESH" and o.parent == rig)
    bones = {b.name.split(":")[-1]: b for b in rig.pose.bones}
    basis = {name: (rig.matrix_world @ b.bone.matrix_local).to_quaternion().normalized()
             for name, b in bones.items()}
    axes = [Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))]
    def q(axis, degrees):
        return Quaternion(axes[axis], math.radians(degrees))
    def rotate(name, rotation):
        b = bones[name]
        b.rotation_mode = "QUATERNION"
        b.rotation_quaternion = basis[name].inverted() @ rotation @ basis[name]

    for variant, path in zip(VARIATIONS, paths):
        name, direction, bend, twist, asym, recoil = variant
        rig.animation_data_clear()
        scene.frame_start, scene.frame_end = 1, 39
        for frame in range(1, 40, 2):
            scene.frame_set(frame)
            for b in rig.pose.bones:
                b.matrix_basis.identity()
            t = (frame - 1) / 38
            fall = smooth(0.12, 0.88, t)
            flinch = math.sin(math.pi * min(1, t / 0.28))
            sign = 1 if direction in ("front", "left") else -1
            axis = 0 if direction in ("front", "back") else 1
            rotate("Hips", q(2, twist * fall * 0.45) @ q(axis, sign * (88 * fall - recoil * flinch)))
            rotate("Spine", q(0, 12 * fall + recoil * flinch) @ q(2, twist * fall * 0.35))
            rotate("Spine1", q(0, 8 * fall) @ q(2, twist * fall * 0.2))
            rotate("Neck", q(0, -8 * fall))
            for side, side_sign in (("Left", 1), ("Right", -1)):
                imbalance = asym * side_sign
                rotate(side + "UpLeg", q(0, -65 * bend * math.sin(math.pi * fall) - 12 * bend * fall)
                       @ q(1, side_sign * 6 * fall))
                rotate(side + "Leg", q(0, 95 * bend * math.sin(math.pi * fall) + 18 * bend * fall))
                rotate(side + "Foot", q(0, 12 * bend * fall))
                rotate(side + "Arm", q(0, (-18 + 24 * imbalance) * fall - 15 * flinch)
                       @ q(1, side_sign * (72 - 22 * fall + 18 * imbalance * fall)))
                rotate(side + "ForeArm", q(0, -12 - 18 * bend * fall))
            bpy.context.view_layer.update()
            evaluated = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get())
            coords = np.empty(len(evaluated.data.vertices) * 3, dtype=np.float32)
            evaluated.data.vertices.foreach_get("co", coords)
            coords = coords.reshape((-1, 3))
            row = evaluated.matrix_world[2]
            min_z = float(np.min(coords @ np.array(row[:3]) + row[3]))
            travel = Vector({"front": (0, -1, 0), "back": (0, 1, 0),
                             "left": (1, 0, 0), "right": (-1, 0, 0)}[direction]) * (0.22 * fall)
            travel.z = -min_z + 0.025 * math.sin(math.pi * fall)
            bones["Hips"].location = basis["Hips"].inverted() @ travel
            for b in rig.pose.bones:
                b.keyframe_insert(data_path="rotation_quaternion", frame=frame, group=b.name)
            bones["Hips"].keyframe_insert(data_path="location", frame=frame, group=bones["Hips"].name)
        rig.animation_data.action.name = "Death_" + name
        scene.frame_set(1)
        bpy.ops.object.select_all(action="DESELECT")
        rig.select_set(True)
        bpy.context.view_layer.objects.active = rig
        bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", use_selection=True,
                                 export_animations=True, export_animation_mode="ACTIVE_ACTIONS")
        data = path.read_bytes()
        size = struct.unpack_from("<I", data, 12)[0]
        doc = json.loads(data[20:20 + size])
        doc["animations"][0]["name"] = "Death_" + name
        chunk = json.dumps(doc, separators=(",", ":")).encode()
        chunk += b" " * (-len(chunk) % 4)
        rest = data[20 + size:]
        path.write_bytes(struct.pack("<4sII", b"glTF", 2, 20 + len(chunk) + len(rest))
                         + struct.pack("<I4s", len(chunk), b"JSON") + chunk + rest)
        print("DEATH_VARIATION_OK", path.name)


if __name__ == "__main__":
    main()

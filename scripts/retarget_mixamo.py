"""Retarget a local Mixamo FBX onto the Arena reference rig and export a GLB.

Run with Blender in background mode. Source files stay outside the repository.
The reference .blend is never saved or modified.
"""
import argparse
import json
import math
import struct
import sys
from pathlib import Path

import bpy
from mathutils import Vector


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--rig", type=Path, default=Path(__file__).resolve().parents[1]
                        / "reference/mixamo/Mannequin_Rig_and_Actions.blend")
    parser.add_argument("--in-place", action="store_true",
                        help="Remove horizontal hip translation while preserving vertical movement")
    return parser.parse_args(sys.argv[sys.argv.index("--") + 1:])


def world_rotation(matrix):
    return matrix.to_quaternion().normalized()


def clean_name(name):
    return name.split(":")[-1]


def main():
    args = arguments()
    if not args.source.is_file() or not args.rig.is_file():
        raise FileNotFoundError("The source FBX and reference blend must exist")
    if args.output.exists():
        raise FileExistsError(f"Output already exists: {args.output}")
    bpy.ops.wm.open_mainfile(filepath=str(args.rig.resolve()))
    target = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
    target.animation_data_clear()
    for bone in target.pose.bones:
        bone.matrix_basis.identity()
    scene = bpy.context.scene
    scene.render.fps = 30
    scene.render.fps_base = 1
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=str(args.source.resolve()))
    imported = set(bpy.data.objects) - before
    source = next((o for o in imported if o.type == "ARMATURE"), None)
    if source is None or source.animation_data is None or source.animation_data.action is None:
        raise RuntimeError("Source FBX must contain an animated armature")
    source_action = source.animation_data.action
    start, end = (int(round(x)) for x in source_action.frame_range)
    if end <= start:
        raise RuntimeError("Source action has no duration")
    source_bones = {clean_name(b.name): b for b in source.pose.bones}
    ordered = []
    def visit(bone):
        ordered.append(bone)
        for child in bone.children:
            visit(child)
    for bone in target.pose.bones:
        if bone.parent is None:
            visit(bone)
    matched = [b for b in ordered if clean_name(b.name) in source_bones]
    if len(matched) < 15:
        raise RuntimeError(f"Only {len(matched)} bones match the reference rig")

    target_rest = {b.name: target.matrix_world @ b.bone.matrix_local for b in ordered}
    source_rest = {key: source.matrix_world @ b.bone.matrix_local
                   for key, b in source_bones.items()}
    target_hip = next(b for b in matched if clean_name(b.name) == "Hips")
    source_hip = source_bones["Hips"]
    hip_height = target_rest[target_hip.name].translation.z
    source_height = source_rest["Hips"].translation.z
    if abs(source_height) < 0.00001:
        raise RuntimeError("Cannot calculate source hip height")
    scale = hip_height / source_height
    previous = {}
    for frame in range(start, end + 1):
        scene.frame_set(frame)
        posed = {}
        for bone in ordered:
            rest_q = world_rotation(target_rest[bone.name])
            if bone.parent:
                parent = bone.parent.name
                base_q = posed[parent] @ world_rotation(target_rest[parent]).inverted() @ rest_q
            else:
                base_q = rest_q
            name = clean_name(bone.name)
            if name not in source_bones:
                posed[bone.name] = base_q
                continue
            src_pose = source.matrix_world @ source_bones[name].matrix
            delta = world_rotation(src_pose) @ world_rotation(source_rest[name]).inverted()
            desired = (delta @ rest_q).normalized()
            local = (base_q.inverted() @ desired).normalized()
            if bone.name in previous:
                local.make_compatible(previous[bone.name])
            previous[bone.name] = local.copy()
            bone.rotation_mode = "QUATERNION"
            bone.rotation_quaternion = local
            bone.keyframe_insert(data_path="rotation_quaternion", frame=frame, group=bone.name)
            posed[bone.name] = desired
            if bone == target_hip:
                displacement = (src_pose.translation - source_rest[name].translation) * scale
                if args.in_place:
                    displacement.x = displacement.y = 0
                bone.location = world_rotation(target_rest[bone.name]).inverted() @ displacement
                bone.keyframe_insert(data_path="location", frame=frame, group=bone.name)
    action = target.animation_data.action
    action.name = args.name
    scene.frame_start, scene.frame_end = start, end
    scene.frame_set(start)
    bpy.ops.object.select_all(action="DESELECT")
    target.select_set(True)
    bpy.context.view_layer.objects.active = target
    args.output.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(args.output.resolve()), export_format="GLB",
                             use_selection=True, export_animations=True,
                             export_animation_mode="ACTIVE_ACTIONS", export_skins=True)
    # Give the exported animation a stable name for the game's clip mapper.
    data = args.output.read_bytes()
    size = struct.unpack_from("<I", data, 12)[0]
    doc = json.loads(data[20:20 + size])
    if not doc.get("animations"):
        raise RuntimeError("GLB export contained no animation")
    doc["animations"][0]["name"] = args.name
    chunk = json.dumps(doc, separators=(",", ":")).encode()
    chunk += b" " * (-len(chunk) % 4)
    rest = data[20 + size:]
    args.output.write_bytes(struct.pack("<4sII", b"glTF", 2, 20 + len(chunk) + len(rest))
                            + struct.pack("<I4s", len(chunk), b"JSON") + chunk + rest)
    print(f"RETARGET_OK {args.name} frames={start}-{end} matched={len(matched)} scale={scale:.3f}")


if __name__ == "__main__":
    main()

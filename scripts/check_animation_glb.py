"""Check that animation-only GLBs target bones present in the Arena mannequin."""
import argparse
import json
import math
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read_glb(path):
    data = path.read_bytes()
    magic, version, length = struct.unpack_from("<4sII", data)
    if magic != b"glTF" or version != 2 or length != len(data):
        raise ValueError("Invalid GLB header")
    size, kind = struct.unpack_from("<I4s", data, 12)
    if kind != b"JSON":
        raise ValueError("Missing JSON chunk")
    return json.loads(data[20:20 + size])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clips", type=Path, nargs="+")
    parser.add_argument("--model", type=Path, default=ROOT / "assets/models/npcs/01-mannequin-mixamo.glb")
    args = parser.parse_args()
    model = read_glb(args.model)
    bones = {model["nodes"][i].get("name") for skin in model["skins"] for i in skin["joints"]}
    paths = sorted({p for item in args.clips for p in (item.rglob("*.glb") if item.is_dir() else [item])})
    if not paths:
        parser.error("No GLB files found")
    errors = 0
    for path in paths:
        try:
            doc = read_glb(path)
            animations = doc.get("animations", [])
            if not animations:
                raise ValueError("No animations")
            for animation in animations:
                channels = animation.get("channels", [])
                if not channels:
                    raise ValueError("Empty animation")
                targets = {doc["nodes"][c["target"]["node"]].get("name") for c in channels}
                if targets - bones:
                    raise ValueError(f"Unknown targets {sorted(targets - bones)}")
                for sampler in animation["samplers"]:
                    accessor = doc["accessors"][sampler["input"]]
                    if accessor["count"] < 2 or not all(math.isfinite(v) for v in accessor.get("max", [])):
                        raise ValueError("Invalid animation timing")
        except (ValueError, KeyError, IndexError, struct.error) as error:
            errors += 1
            print(f"FAIL {path}: {error}")
    print(f"Checked {len(paths)} GLBs, {errors} failed")
    raise SystemExit(bool(errors))


if __name__ == "__main__":
    main()

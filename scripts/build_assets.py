#!/usr/bin/env python3
"""Index supported files for the static Arena Studio asset pack."""
import argparse
import json
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
SLOTS = {
    'character': ('models/characters', {'.glb'}),
    'npc': ('models/npcs', {'.glb'}),
    'weapon': ('models/weapons', {'.glb'}),
    'animations': ('models/animations', {'.glb'}),
    'floor': ('textures/floor', {'.png', '.jpg', '.jpeg', '.webp'}),
    'wall': ('textures/walls', {'.png', '.jpg', '.jpeg', '.webp'}),
    'sky': ('textures/sky', {'.png', '.jpg', '.jpeg', '.webp'}),
    'logo': ('graphics/logos', {'.png', '.jpg', '.jpeg', '.webp', '.svg'}),
    'crosshair': ('ui/visuals/crosshair', {'.png', '.webp', '.svg'}),
    'hud': ('ui/visuals/hud', {'.png', '.webp', '.svg'}),
    'fire': ('audio/sfx/fire', {'.mp3', '.wav', '.ogg', '.m4a'}),
    'reload': ('audio/sfx/reload', {'.mp3', '.wav', '.ogg', '.m4a'}),
    'footsteps': ('audio/sfx/footsteps', {'.mp3', '.wav', '.ogg', '.m4a'}),
    'ui': ('ui/audio', {'.mp3', '.wav', '.ogg', '.m4a'}),
    'music': ('audio/music', {'.mp3', '.wav', '.ogg', '.m4a'}),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'assets-manifest.json')
    args = parser.parse_args()
    manifest = {}
    for slot, (folder, extensions) in SLOTS.items():
        directory = ROOT / 'assets' / folder
        files = sorted(p for p in directory.rglob('*') if p.is_file() and p.suffix.lower() in extensions)
        manifest[slot] = [quote(p.relative_to(ROOT).as_posix(), safe='/') for p in files]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    print(f'Wrote {args.output} ({sum(map(len, manifest.values()))} assets)')


if __name__ == '__main__':
    main()

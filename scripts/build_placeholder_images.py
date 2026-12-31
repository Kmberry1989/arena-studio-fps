"""Generate original, repeatable arena color textures using Python's standard library."""
import math
import random
import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'


def png(path, width, height, pixel):
    def chunk(kind, data):
        return struct.pack('!I', len(data)) + kind + data + struct.pack('!I', zlib.crc32(kind + data) & 0xffffffff)
    rows = bytearray()
    for y in range(height):
        rows.append(0)
        for x in range(width):
            rows.extend(max(0, min(255, round(c))) for c in pixel(x, y))
    data = b'\x89PNG\r\n\x1a\n'
    data += chunk(b'IHDR', struct.pack('!2I5B', width, height, 8, 2, 0, 0, 0))
    data += chunk(b'IDAT', zlib.compress(rows, 9)) + chunk(b'IEND', b'')
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def floor(x, y):
    # A 512px tile with 32px minor and 128px major grid lines.
    a, b = x % 128, y % 128
    if a < 3 or b < 3:
        return (68, 122, 142)
    if x % 32 == 0 or y % 32 == 0:
        return (40, 65, 78)
    if (a in (8, 9) and b < 15) or (b in (8, 9) and a < 15):
        return (163, 116, 49)
    grain = ((x * 37 + y * 73 + x * y * 11) % 7) - 3
    return (28 + grain, 39 + grain, 48 + grain)


def wall(x, y):
    a, b = x % 256, y % 128
    if a < 4 or b < 4:
        return (20, 28, 35)
    if a < 7 or b < 7:
        return (76, 95, 107)
    if any((a-cx)**2 + (b-cy)**2 < 16 for cx in (15, 240) for cy in (15, 112)):
        return (106, 126, 135)
    if 18 < a < 62 and 100 < b < 106 and (a // 6) % 2:
        return (184, 127, 47)
    grain = ((x * 19 + y * 31 + x * y) % 5) - 2
    return (48 + grain, 62 + grain, 72 + grain)


rng = random.Random(42)
stars = {(rng.randrange(1024), rng.randrange(20, 225)): rng.randrange(35, 105) for _ in range(450)}


def sky(x, y):
    # Longitude wraps with a periodic function; horizon lies at image center.
    h = math.exp(-((y - 258) / 72) ** 2)
    clouds = (math.sin(x * math.tau / 256 + y * .025)
              + math.sin(x * math.tau / 128 - y * .036)) * h * 3
    star = stars.get((x, y), 0)
    return (10 + 31*h + clouds + star, 18 + 42*h + clouds + star, 34 + 48*h + clouds + star)


if __name__ == '__main__':
    png(ASSETS / 'textures/floor/Grid_Floor.png', 512, 512, floor)
    png(ASSETS / 'textures/walls/Panel_Wall.png', 512, 512, wall)
    png(ASSETS / 'textures/sky/Blue_Horizon_2to1.png', 1024, 512, sky)

#!/usr/bin/env python3
"""tools/fake_game.py FOLDER   a made-up game and Windower, enough to run the app without FFXI (the demo, the build's checks).

Makes FOLDER/game and FOLDER/Windower4. Nothing in it comes from the game."""
import struct
import sys
from pathlib import Path

ZONES = {87: "North Gustaberg [S]", 88: "Grauberg [S]", 83: "Vunkerl Inlet [S]"}      # those of the demo
MAP_FILE = 53295 + 3        # where the game's file table has the first zone's map


def entry(zone, index):
    return struct.pack("<HBBBB2xHhh", zone, 0, 1, 1, {87: 4, 88: 1, 83: 2}[zone], index, -256, -256)     # as find_map_table expects them


def picture(size=512):
    """A map file as the game stores them: a header, 256 colours and a number for each pixel. A grid, to see it move."""
    palette = bytes((60, 70, 80, 0)) + bytes((120, 140, 150, 0)) * 255
    pixels = bytes(1 if x % 32 == 0 or y % 32 == 0 else 0 for y in range(size) for x in range(size))
    return b"m_087_00" + struct.pack("<3i", 40, size, size) + bytes(28) + bytes(4) + palette + pixels


def make(folder):
    folder = Path(folder)
    game, windower = folder / "game", folder / "Windower4"
    (windower / "addons").mkdir(parents=True, exist_ok=True)
    (windower / "res").mkdir(exist_ok=True)
    (windower / "res/zones.lua").write_text("return {\n" + "".join(
        f'    [{zone}] = {{id={zone},en="{name}"}},\n' for zone, name in ZONES.items()) + "}\n", encoding="utf8")
    (game / "ROM/0").mkdir(parents=True, exist_ok=True)
    table = b"".join(entry(zone, 3 if zone == 87 else 100 + zone) for zone in ZONES)
    (game / "FFXiMain.dll").write_bytes(bytes(64) + table + bytes(64))
    used, where = bytearray(MAP_FILE + 1), bytearray(2 * (MAP_FILE + 1))
    used[MAP_FILE] = 1
    struct.pack_into("<H", where, 2 * MAP_FILE, 1)      # ROM/0/1.DAT
    (game / "VTABLE.DAT").write_bytes(used)
    (game / "FTABLE.DAT").write_bytes(where)
    (game / "ROM/0/1.DAT").write_bytes(picture())
    return game, windower


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    make(sys.argv[1])

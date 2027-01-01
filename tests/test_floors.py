"""Made-up ground, so no game files are needed."""
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from questcompass.floors import GROUND, Floors, zone_file   # noqa: E402
from questcompass.gamemaps import GameMaps   # noqa: E402

PLACE, MESH, ENTRY = 100, 700, 900      # where things stand in the made-up file


def ground(pieces):
    """A zone of one block of 40 yalms; every piece is a flat square of 8 yalms at 0..8, 0..8: (height down, map number)."""
    data = bytearray(1400)
    data[12:16] = 1, 1, 40, 40
    struct.pack_into("<I", data, 8, 32)
    struct.pack_into("<I", data, 32 + 16, 1000)     # the grid of 10x10 squares
    struct.pack_into("<4I", data, MESH, MESH + 16, 0, MESH + 64, 2)
    struct.pack_into("<12f", data, MESH + 16, 0, 0, 0, 8, 0, 0, 8, 0, 8, 0, 0, 8)
    struct.pack_into("<8H", data, MESH + 64, 0x8000, 1, 0x8002, 0, 0x8000, 2, 3, 0)
    struct.pack_into("<I", data, 1000 + 4 * 55, ENTRY)
    struct.pack_into("<I", data, ENTRY, len(pieces))
    for i, (height, number) in enumerate(pieces):
        at = PLACE + i * 192
        struct.pack_into("<16f", data, at, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, height, 0, 1)
        struct.pack_into("<I", data, at + 164, (number & 7) << 3 | (number >> 3) << 26)
        struct.pack_into("<2I", data, ENTRY + 4 + 8 * i, at, MESH)
    data += bytes(-len(data) % 16)
    return struct.pack("<4sI8x", b"test", GROUND | (len(data) // 16 + 1) << 7) + data


class FloorsTest(unittest.TestCase):
    def test_floor_below_the_feet(self):
        floors = Floors(ground([(-20, 1), (0, 18)]), None)
        self.assertEqual([floors.at(1, 2, h) for h in (-25, -20, -19, -10, 0, 5)], [1, 1, 1, 18, 18, None])
        self.assertIsNone(floors.at(-3, 2, 0))          # no ground there
        self.assertIsNone(floors.at(900, 900, 0))       # outside the zone

    def test_zone_files(self):
        self.assertEqual((zone_file(26), zone_file(256)), (126, 83891))
        with self.assertRaises(ValueError):
            Floors(b"", None)

    def test_map_of_a_position(self):
        maps = object.__new__(GameMaps)
        maps.zones, maps.keys = {26: [(1,), (18,)], 87: [(0,)]}, b"x"
        maps.floors = 26, Floors(ground([(-20, 18), (0, 0)]), None)
        self.assertEqual(maps.floor(26, 1, 2, -20), 1)
        self.assertIsNone(maps.floor(26, 1, 2, 0))      # number 0 is no map here
        self.assertIsNone(maps.floor(87, 1, 2, 0))      # one map: nothing to choose
        self.assertEqual([maps.height(26, 1, 2, index) for index in (0, 1)], [None, -20])
        self.assertIsNone(maps.height(26, -3, 2, 0))    # no ground there


if __name__ == "__main__":
    unittest.main()

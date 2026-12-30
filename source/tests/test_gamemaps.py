"""Made-up maps, so no game files are needed."""
import os
import struct
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from questcompass.gamemaps import GameMaps, OfflineMaps, SavedMaps   # noqa: E402


def picture(color, size=64):
    """A map file of one color, as the game stores them: a header, 256 colors and a number for each pixel."""
    palette = bytes((color[2], color[1], color[0], 0)) * 256
    return b"m_087_00" + struct.pack("<3i", 40, size, size) + bytes(28) + bytes(4) + palette + bytes(size * size)


class SavedMapsTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.source = self.root / "map.DAT"
        self.source.write_bytes(picture((200, 100, 50)))
        self.saved, self.cache = SavedMaps(self.root / "saved"), self.root / "cache"

    def game(self, saved):
        maps = object.__new__(GameMaps)
        maps.zones, maps.names, maps.cache, maps.saved, maps.shown = {87: [(0, 0.4, 1, 2, 3)]}, {87: "North Gustaberg [S]"}, self.cache, saved, {}
        maps.file_for = lambda zone, entry: self.source if self.source.exists() else None
        return maps

    def test_saved_and_shown_without_the_game(self):
        maps = self.game(self.saved)
        path = maps.image(87, 0)
        self.assertEqual(path.suffix, ".webp")
        self.assertEqual(Image.open(path).convert("RGB").getpixel((5, 5)), (200, 100, 50))
        self.saved.keep_table(maps.zones, maps.names)
        self.source.unlink()
        self.assertEqual(self.game(self.saved).image(87, 0), path)
        offline = OfflineMaps(self.saved)
        self.assertEqual((offline.zones, offline.names), (maps.zones, maps.names))
        self.assertEqual(offline.image(87, 0), path)
        self.assertIsNone(offline.image(88, 0))

    def test_a_changed_map_replaces_the_saved_one(self):
        old = self.game(self.saved).image(87, 0)
        self.source.write_bytes(picture((1, 2, 3)))
        os.utime(self.source, (1, 1))
        new = self.game(self.saved).image(87, 0)
        self.assertNotEqual(old, new)
        self.assertEqual(list(self.saved.folder.glob("*")), [new])

    def test_turned_off_saves_nothing(self):
        self.assertEqual(self.game(None).image(87, 0).suffix, ".png")
        self.assertFalse(self.saved.folder.exists())

    def test_no_room_to_save(self):
        self.saved.folder.write_text("in the way")
        self.assertEqual(self.game(self.saved).image(87, 0).suffix, ".png")

    def test_last_reports(self):
        (self.root / "position.json").write_text("{}")
        os.utime(self.root / "position.json", (50, 50))
        self.saved.keep_reports(self.root)
        self.assertEqual((self.saved.folder / "position.json").stat().st_mtime, 50)


if __name__ == "__main__":
    unittest.main()

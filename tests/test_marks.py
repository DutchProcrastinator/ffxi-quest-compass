"""The squares you mark and your own marker on a map. Needs no game files."""
import unittest
from types import SimpleNamespace

from test_guide import NAMES, ROOT, ZONES, guide
from test_options import control
from questcompass.guide import MARKER


class Marks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.guide = guide.Guide(ROOT / "quests", ZONES, NAMES)

    def setUp(self):
        self.control = control(self)
        self.control.guide = self.guide
        self.control.maps = SimpleNamespace(height=lambda *_: None)
        self.addCleanup(setattr, self.guide, "marker", None)
        self.zone = next(zone for zone, maps in ZONES.items() if len(maps) == 1)

    def test_squares_go_through_the_colours(self):
        key = f"{self.zone}-0"
        seen = []
        for _ in range(4):
            self.control.mark_square(self.zone, 0, 6, 6)
            seen.append(self.control.memory()["squares"].get(key, {}).get("G-7"))
        self.assertEqual(seen, [1, 2, 3, None])
        self.control.mark_square(self.zone, 0, 15, 0)       # off the map
        self.assertEqual(self.control.memory()["squares"], {})

    def test_marker_is_routed_to_and_removed(self):
        self.control.place_marker(self.zone, 0, 200, 300, 5)
        marker = self.control.memory()["marker"]
        self.assertEqual((marker["at"], marker["label"]), ([200, 300], "your marker, F-9"))
        self.assertEqual(self.control.destination, (self.zone, MARKER))
        self.assertEqual(self.guide.spot(self.zone, MARKER), marker)
        self.assertIsNone(self.guide.spot(self.zone + 1, MARKER))
        self.control.destination = None                     # gone elsewhere: a double click on it leads there again
        self.control.place_marker(self.zone, 0, 202, 301, 5)
        self.assertEqual(self.control.destination, (self.zone, MARKER))
        self.assertEqual(self.control.memory()["marker"]["at"], [200, 300])
        self.control.place_marker(self.zone, 0, 202, 301, 5)
        self.assertNotIn("marker", self.control.memory())
        self.assertIsNone(self.control.destination)

    def test_route_to_the_marker(self):
        self.control.place_marker(self.zone, 0, 200, 300, 5)
        spot = self.control.memory()["marker"]
        position = {"zone": self.zone, "x": 0, "y": 0, "z": 0}
        view = self.guide.view(position, {}, destination=(self.zone, MARKER))
        self.assertEqual(view["head"], f"Go to {spot['label']}")
        self.assertEqual(view["target"]["at"], tuple(spot["at"]))
        self.assertTrue(view["route"])


if __name__ == "__main__":
    unittest.main()

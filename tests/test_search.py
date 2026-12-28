"""Run: python3 -B -m unittest discover tests   (needs no game files)"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from questcompass import guide   # noqa: E402
from questcompass.search import LIMIT, plain   # noqa: E402

ZONES = {87: [(0, .8, -424, -208, 156)], 82: [(0, .2, -264, -256, 151)], 89: [(0, .2, -224, -288, 158)],
         26: [(1, .4, -160, -256, 197), (2, .4, -304, -336, 198), (3, .4, -144, -176, 199)]}
NAMES = {87: "Bastok Markets [S]", 82: "Jugner Forest [S]", 89: "Grauberg [S]", 26: "Tavnazian Safehold", 144: "Waughroon Shrine", 154: "Dragon's Aery"}


class SearchTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.guide = guide.Guide(ROOT / "quests", ZONES, NAMES)
        cls.search = cls.guide.search

    def first(self, text, here=None):
        found = self.search.find(text, here)
        return found and (found[0]["kind"], found[0]["name"])

    def test_plain(self):
        self.assertEqual(plain("Ku'Jhu  Graniteskin"), "kujhu graniteskin")
        self.assertEqual(plain("Bastok Markets [S]"), plain("bastok markets (s)"))

    def test_dangers(self):
        found = self.search.dangers(89, 1, 0)
        self.assertTrue(any(d["nm"] for d in found) and any(not d["nm"] for d in found))
        self.assertEqual(found, sorted(found, key=lambda d: d["nm"]))        # notorious ones on top
        self.assertTrue(all(d["nm"] for d in self.search.dangers(89, 99999, 0)))
        self.assertTrue(all(d["nm"] for d in self.search.dangers(89, None, 0)))

    def test_find_each_kind(self):
        self.assertEqual(self.first("grau"), ("zone", "Grauberg [S]"))
        self.assertEqual(self.first("decrepit"), ("monster", "Decrepit Gnole"))
        self.assertEqual(self.first("kevan"), ("person", "Kevan"))
        self.assertEqual(self.first("better part"), ("quest", "Better Part of Valor"))
        self.assertEqual(self.first("kujhu"), ("monster", "Ku'Jhu Graniteskin"))
        self.assertEqual(self.first("markets bastok"), ("zone", "Bastok Markets [S]"))     # words in any order

    def test_nothing(self):
        for text in ("", "  ", "???", "qqqq"):
            self.assertEqual(self.search.find(text), [])

    def test_order(self):
        found = self.search.find("gnole")
        self.assertTrue(found[0]["name"].lower().startswith("gnole") or not any(f["name"].lower().startswith("gnole") for f in found))
        self.assertLessEqual(len(self.search.find("a")), LIMIT)
        self.assertEqual(self.first("g", 87), min((("person", n) for n, z in self.search.found["person"].items() if 87 in z and plain(n).startswith("g")),
                                                  key=lambda f: (len(plain(f[1])), plain(f[1]))))       # the player's zone first

    def test_only_zones_the_game_names(self):
        for kind in self.search.found.values():
            for zones in kind.values():
                self.assertTrue(zones and set(zones) <= set(NAMES))

    def test_route_to_a_place_off_the_map(self):
        places = self.search.found["person"]
        places["Nobody"] = {87: [[9000, 9000, 0]]}
        try:
            one, = self.search.show("person", "Nobody")["maps"]
            self.assertEqual(one["route"], {"to": [87, None], "label": "Bastok Markets [S]"})
        finally:
            del places["Nobody"]

    def test_show_monster(self):
        shown = self.search.show("monster", "Decrepit Gnole")
        one, = shown["maps"]
        self.assertEqual((shown["zone"], one["map"]), (82, 0))
        self.assertIn("Level 73 to 75.", one["text"])
        self.assertIn("Not checked in the game.", one["text"])
        self.assertTrue(one["dots"] and all(0 <= n <= 512 for dot in one["dots"] for n in dot))
        json.dumps(shown)

    def test_show_starts_with_your_zone(self):
        name, zones = next((n, z) for n, z in self.search.found["monster"].items() if {82, 89} <= set(z))
        self.assertEqual(self.search.show("monster", name, None, 82)["zone"], 82)
        self.assertEqual(self.search.show("monster", name, 89, 82)["zone"], 89)
        self.assertEqual([z for z, _ in self.search.show("monster", name)["zones"]], sorted(zones, key=self.guide.name))

    def test_show_unknown(self):
        self.assertIsNone(self.search.show("monster", "Nobody"))
        self.assertIsNone(self.search.show("nothing", "Kevan"))

    def test_zone_maps(self):
        self.assertEqual([m["map"] for m in self.search.show("zone", "Tavnazian Safehold")["maps"]], [0, 1, 2])
        self.assertEqual([m["map"] for m in self.search.show("zone", "Waughroon Shrine")["maps"]] if "Waughroon Shrine" in self.search.found["zone"] else [None], [None])

    def test_maps_by_floor(self):
        name = max((n for n, z in self.search.found["person"].items() if 26 in z), key=lambda n: len(self.search.found["person"][n][26]))
        places = self.search.found["person"][name][26]
        before, self.guide.floor = self.guide.floor, lambda zone, x, north, height: 2
        self.addCleanup(lambda: (setattr(self.guide, "floor", before), self.guide.known.clear()))
        self.guide.known.clear()
        one, = self.search.maps("person", name, 26)
        self.assertEqual((one["map"], one["title"], len(one["dots"])), (2, "Map 3 of 3", len(places)))
        self.guide.known.clear()
        self.guide.floor = lambda *_: None
        one, = self.search.maps("person", name, 26)
        self.assertEqual((one["map"], one["dots"]), (None, []))
        self.assertIn("Which map of the zone is not known.", one["text"])
        self.assertIsNone(one["route"]["to"][1])        # to the zone, as the spot is not certain

    def test_route(self):
        """The route leads to one of the dots, and the window can show it."""
        one, = self.search.show("monster", "Decrepit Gnole")["maps"]
        zone, name = one["route"]["to"]
        spot = self.guide.spot(zone, name)
        self.assertIn(spot["at"], one["dots"])
        self.assertTrue(one["route"]["label"].startswith("Decrepit Gnole, "))
        view = self.guide.view({"zone": 82, "x": 0, "y": 0}, {"quests": {}}, destination=(zone, name))
        self.assertEqual(view["target"]["at"], tuple(spot["at"]))
        self.assertTrue(view["head"].startswith("Go to Decrepit Gnole"))
        self.assertTrue(self.guide.to_claim((zone, name), {}, {}))        # it is no teleporter, so it stays

    def test_wrong_spot(self):
        for name in ("monster:Decrepit Gnole:9999", "monster:Decrepit Gnole:-1", "monster:Nobody:0", "x", "a:b:c"):
            self.assertIsNone(self.search.spot(82, name))
        self.assertIsNone(self.search.spot(87, "monster:Decrepit Gnole:0"))

    def test_every_name_can_be_shown(self):
        for kind, names in self.search.found.items():
            for name in names:
                shown = self.search.show(kind, name)
                self.assertTrue(shown["maps"], name)


if __name__ == "__main__":
    unittest.main()

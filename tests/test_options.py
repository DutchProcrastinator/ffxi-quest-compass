"""Ways of travel switched off, the map settings, your own floor and monster pictures. Needs no game files."""
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from test_collect import having
from test_guide import NAMES, ROOT, ZONES, guide
from questcompass import models
from questcompass.collect import DEFAULT
from questcompass.controller import MOUNTS, Controller, Dirs


def control(test):
    folder = tempfile.TemporaryDirectory()
    test.addCleanup(folder.cleanup)
    dirs = Dirs(*(Path(folder.name) / name for name in ("config.json", "state.json", "cache", "maps")))
    return Controller(SimpleNamespace(evaluate=lambda script: None), dirs, {}, False, None)


class Switched(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.guide = guide.Guide(ROOT / "quests", ZONES, NAMES)

    def kinds(self, marks, **progress):
        marks = {p["own"]: False for p in self.guide.ways.points.values()} | {"guide-36": True, "maw-3": True} | marks
        ways = self.guide.ways.options((88, -200, 540), (82, None, None), progress, marks)
        return {kind for way in ways for _, kind, _, _ in way["legs"]}

    def test_routes_leave_out_what_is_off(self):
        self.assertLessEqual({"guide", "maw"}, self.kinds({}))
        self.assertNotIn("guide", self.kinds({"unused": ["guide"]}))
        self.assertFalse({"guide", "maw"} & self.kinds({"unused": ["guide", "maw"]}))

    def test_warp_off(self):
        warp = {"warp": "home-69"}
        def names(marks):
            return [w["name"] for w in self.guide.travel(102, 87, {"x": 0, "y": 0}, None, {"key_items": []}, marks)]
        self.assertEqual(names(warp)[0], "Warp")
        self.assertNotIn("Warp", names(warp | {"unused": ["warp"]}))
        cooling = {"key_items": [], "warps": {"28540": 2e10}}
        self.assertEqual(self.guide.warp_wait((102, 0, 0), (87, None, None), cooling, {"unused": ["warp"]}, []), ("", ""))

    def test_teleports_route(self):
        state = having([("home", self.guide.ways.points["home-0"]["bit"])])
        stops = self.guide.collector.missing(DEFAULT, state, {})
        self.assertTrue(self.guide.collector.plan((235, None, None), stops, state, {})[0])
        everything = {"unused": ["home", "guide", "spell", "maw", "ship", "waypoint", "runic", "campaign", "outpost", "unity", "rune"]}
        walked = self.guide.collector.plan((230, None, None), stops, state, everything)
        self.assertEqual(len(walked[0]) + len(walked[1]), len(stops))

    def test_listing(self):
        self.assertEqual(self.guide.ways.listing({}, {"unused": ["ship"]})["unused"], ["ship"])


class Settings(unittest.TestCase):
    def test_use(self):
        made = control(self)
        memory = made.memory()
        for kind, on in (("maw", False), ("warp", False), ("maw", True), ("nothing", False)):
            made.use(kind, on)
        self.assertEqual(memory["unused"], ["warp"])
        self.assertEqual(made.marks(memory), {"unused": ["warp"]})

    def test_settings(self):
        made = control(self)
        self.assertEqual([made.settings()[k] for k in ("zoomRoute", "zoomClose", "dangersOnFoot", "superwarp", "fastcs")],
                         [False, False, False, True, True])
        made.change_settings({"zoomRoute": True, "zoomClose": True, "dangersOnFoot": True, "superwarp": False, "fastcs": False})
        self.assertEqual([made.settings()[k] for k in ("zoomRoute", "zoomClose", "dangersOnFoot", "superwarp", "fastcs")],
                         [True, True, True, False, False])
        self.assertIn(102, MOUNTS)          # La Theine Plateau
        self.assertNotIn(230, MOUNTS)       # Southern San d'Oria


class Floor(unittest.TestCase):
    def test_your_own_floor(self):
        """Ground far below your feet counts only when there is no map to keep."""
        made = control(self)
        made.maps = SimpleNamespace(floor=lambda zone, x, north, height, reach=None: {0: 0, 1: None, 2: 1}[x] if reach else 1)
        def floor(x, last=(5, 0)):
            made.floor = last
            return made.floor_of(5, {"x": x, "y": 0, "z": 0})
        self.assertEqual(floor(2), 1)                       # ground under your feet
        self.assertEqual(floor(1), 0)                       # a ledge: the map you were on
        self.assertEqual(floor(1, (9, 3)), 1)               # nothing to keep: what lies below
        made.state["floor"] = [5, 0]
        self.assertEqual(floor(1, (9, 3)), 0)               # from before logging out


class Pictures(unittest.TestCase):
    def test_numbers(self):
        self.assertEqual([models.file_number(n) for n in (1, 1500, 3000)], [1301, 51795, 99907])
        name, (usual, others) = next(iter(models.MODELS.items()))
        self.assertEqual(models.of(name, -1), usual)
        self.assertIsNone(models.of("Nobody", 1))

    def test_nothing_to_draw(self):
        self.assertIsNone(models.picture(b""))
        self.assertIsNone(models.picture(b"\x01" * 64))

    def test_a_search_says_which(self):
        found = guide.Guide(ROOT / "quests", ZONES, NAMES).search
        name, zones = next((n, z) for n, z in found.found["monster"].items() if models.MODELS.get(n))
        self.assertEqual(found.show("monster", name)["picture"], models.of(name, found.show("monster", name)["zone"]))


if __name__ == "__main__":
    unittest.main()

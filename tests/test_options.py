"""Ways of travel switched off, the map settings, your own floor and monster pictures. Needs no game files."""
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from test_collect import having
from test_guide import NAMES, ROOT, ZONES, guide
from vanasuite import models, travel
from vanasuite.collect import DEFAULT
from vanasuite.controller import COMMAND, MOUNTS, Controller, Dirs
from vanasuite.gamemaps import ADDON_DATA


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

    def test_style(self):
        made = control(self)
        self.assertEqual(made.settings()["style"], "mythril")
        made.change_settings({"style": "crystal"})
        made.change_settings({"style": "neon"})
        self.assertEqual(made.settings()["style"], "crystal")


class Commands(unittest.TestCase):
    def test_copy_unless_switched_on(self):
        made, copied, said = control(self), [], []
        made.front.copy, made.front.toast = copied.append, lambda text, **_: said.append(text)
        self.assertFalse(made.settings()["sendCommands"])
        for text in ("//hp por 1", "//lua unload fastcs", "//hp set", "//sg all x", "//hp a por", "//sg p x", "//hp w ALL por", "//hp por set", "//lua load other", "//hp a;input /shutdown"):
            made.on_message({"command": text})
        self.assertEqual((copied, said), (["//hp por 1", "//lua unload fastcs"], []))
        made.change_settings({"sendCommands": True})
        made.on_message({"command": "//hp por 1"})
        self.assertEqual((len(copied), said), (2, ["The game is not running"]))

    def test_send(self):
        made, said = control(self), []
        made.front.toast = lambda text, **_: said.append(text)
        windower = made.dirs.cache / "windower"
        (windower / ADDON_DATA).mkdir(parents=True)
        made.state["send_commands"], made.maps, made.install = True, True, (None, windower)
        made.files = SimpleNamespace(read=lambda: ({}, {"character": 7}, True))
        made.on_message({"command": "//hp por 1"})
        file = windower / ADDON_DATA / "command.txt"
        self.assertRegex(file.read_text(), r"^\d+ 7 //hp por 1\n$")
        made.sent = 0, made.sent[1]
        made.check_sent()
        self.assertFalse(file.exists())     # not taken: taken back
        self.assertIn("did not take", said[-1])
        # Logged out, the last character's progress is still there: nothing is left for the next login.
        made.files = SimpleNamespace(read=lambda: ({"logged_in": False, "zone": 0}, {"character": 7}, True))
        made.on_message({"command": "//hp por 1"})
        self.assertFalse(file.exists())
        self.assertEqual(said[-1], "Log in to a character first")

    def test_open_ingame(self):
        made, said = control(self), []
        made.front.toast = lambda text, **_: said.append(text)
        windower = made.dirs.cache / "windower"
        (windower / ADDON_DATA).mkdir(parents=True)
        made.maps, made.install = True, (None, windower)
        made.files = SimpleNamespace(read=lambda: ({}, {"character": 7}, True))
        file = windower / ADDON_DATA / "command.txt"
        made.on_message({"command": "//vanasuite"})     # sends also with the commands switched off
        self.assertFalse(file.exists())
        self.assertIn("not in Windower", said[-1])
        (windower / "addons/vanasuite").mkdir()
        (windower / "addons/vanasuite/vanasuite.lua").touch()
        made.on_message({"command": "//vanasuite"})
        self.assertRegex(file.read_text(), r"^\d+ 7 //vanasuite\n$")
        self.assertEqual(said[-1], "Opening the companion in the game")

    def generated(self):
        """Every command a route can show: each point, arriving in its own zone and in each zone Superwarp knows."""
        ways = guide.Guide(ROOT / "quests", ZONES, NAMES).ways
        names = {name for zones in travel.SHORT.values() for name in zones} | {"Port Jeuno", "Ru'Aun Gardens [S]"}
        zones = {p.get("zone") for p in ways.points.values()} | {50} | travel.ESCHA | travel.ADOULIN
        made = {travel.superwarp(p["kind"], p, p.get("zone"), NAMES.get(p.get("zone"), "x")) for p in ways.points.values()}
        made |= {travel.superwarp(p["kind"], p, there, name)
                 for p in ways.points.values() if p["kind"] != "waypoint"     # numbered by where you arrive
                 for there in {p.get("zone"), 50}
                 for name in (travel.SHORT["ca"] if p["kind"] == "campaign" else names)}   # campaigns go to the past only
        made |= {travel.superwarp(p["kind"], p, there, "Port Jeuno") for p in ways.points.values()
                 if p["kind"] not in ("waypoint", "campaign") for there in zones}
        # The short names by themselves, with and without the number of a point.
        made |= {f"//{system} {short}{tail}" for system, known in travel.SHORT.items()
                 for short, _ in known.values() for tail in ("", " 1")}
        return sorted(made - {None} | {"//ca port", "//po return", "//ew enter", "//ew exit",
                                       "//lua load fastcs", "//lua unload fastcs"})

    def test_every_superwarp_command_is_allowed(self):
        self.assertEqual([c for c in self.generated() if not COMMAND.fullmatch(c)], [])

    def test_only_travel_is_allowed(self):
        for command in ("//hp missing", "//hp warp por 1", "//hp w por 1", "//hp Help", "//sg missing", "//un missing",
                        "//ca return", "//ca port 1", "//po assault", "//po return x", "//hp  missing", "//hp set",
                        "//hp por set", "//hp all por", "//ew domain", "//lua load other"):
            self.assertIsNone(COMMAND.fullmatch(command), command)

    @unittest.skipUnless(shutil.which("luajit"), "needs luajit")
    def test_the_add_on_allows_them_too(self):
        source = (ROOT / "addon/vanasuitelink/vanasuitelink.lua").read_text(encoding="utf8")
        check = re.search(r"^local FIXED = .*?^local function allowed\(text\).*?^end$", source, re.M | re.S)[0]
        check += "\nfor line in io.lines() do if not allowed(line) then print(line) end end\n"
        done = subprocess.run(["luajit", "-e", check], input="".join(c + "\n" for c in self.generated()),
                              capture_output=True, text=True, check=True)
        self.assertEqual(done.stdout, "")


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

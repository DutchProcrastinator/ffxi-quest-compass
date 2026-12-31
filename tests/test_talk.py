"""Steps that list who to talk to."""
import json
import unittest
from pathlib import Path

from questcompass.guide import Guide
from tests.test_guide import NAMES, ZONES

QUESTS = Path(__file__).resolve().parent.parent / "quests"


class Talk(unittest.TestCase):
    def setUp(self):
        zones = {int(zone): ZONES[next(iter(ZONES))] for zone in json.loads((QUESTS / "places.json").read_text(encoding="utf8"))["zones"]}
        self.guide = Guide(QUESTS, zones | ZONES, NAMES)

    def test_everyone_listed_has_a_route(self):
        for quest in self.guide.quests:
            for step in quest["steps"]:
                for one in self.guide.talk(step, {})[0]:
                    self.assertIsNotNone(one["route"], (quest["id"], one["name"]))

    def test_talking(self):
        step = self.guide.by_id["proof-of-valor"]["steps"][0]
        talking = lambda **position: self.guide.talk(step, position)[1]
        self.assertEqual(talking(zone=80, talking="Farouel")["say"], ["Smilodons", "Tauri", "Ghosts"])
        self.assertIsNone(talking(zone=80, talking="Aissaville"))      # nothing to say to them
        self.assertIsNone(talking(zone=87, talking="Farouel"))
        self.assertIsNone(talking(zone=80))

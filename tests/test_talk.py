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

    def test_what_they_take(self):
        step = self.guide.by_id["proof-of-valor"]["steps"][0]
        progress = {"items": {"4545": 99}}
        bags = {"storage": {"items": [[4545, 198], [2521, 1]]}}
        needs = {one["name"]: one["needs"] for one in self.guide.talk(step, {}, progress, bags)[0]}
        greens = needs["Sabiliont"][0]
        self.assertEqual((greens["where"], greens["ready"]), ("99 in your inventory, 198 in Storage", False))
        self.assertEqual(needs["Rongelouts N Distaud"][0]["where"], "1 in Storage")
        self.assertTrue(needs["Eumielle"][0]["missing"])
        self.assertEqual(len(needs["Coucheutand"]), 4)

    def test_tally(self):
        step = self.guide.by_id["proof-of-valor"]["steps"][0]
        self.assertIn("not seen yet", self.guide.tally(step, {}))
        self.assertEqual(self.guide.tally(step, {"petition": 12}), "Signatures: 12 of 20 needed.")
        self.assertEqual(self.guide.tally(step, {"petition": 35}), "Signatures: 35, enough to hand in.")

    def test_tally_is_marked_when_enough(self):
        marked = lambda **progress: self.guide.view({}, progress, quest="proof-of-valor")["tallied"]
        self.assertFalse(marked())
        self.assertFalse(marked(petition=19))
        self.assertTrue(marked(petition=20))

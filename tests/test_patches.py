"""Run: python3 -B -m unittest discover tests   (needs no game files)"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from questcompass import guide, patches, travel   # noqa: E402

NIGHT = guide.DAY_ZERO                      # 00:00 in the game
HOUR = guide.DAYS["game"][1] / 24
SAPLINGS = "daughter-of-a-knight"


class Patches(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        guide.set_game_clock(0, guide.DAY_ZERO)
        cls.guide = guide.Guide(ROOT / "quests", {}, {})

    def test_doors_and_maws(self):
        doors = [e for e in self.guide.ways.entrances if e.get("door")]
        self.assertEqual(len(doors), 2 * (len(patches.DOORS) + len(patches.MAWS)))
        self.assertIsNone(travel.superwarp("line", doors[0], doors[0]["to"], "Heavens Tower"))

    def test_walls_and_gates(self):
        walled = self.guide.roads
        self.assertTrue(walled[98].walls and walled[120].walls)
        self.assertFalse(walled[98].reaches((-150, -300), (320, -200)))      # the Cavernous Maw is behind the barrier
        for _, left, right in patches.GATES[164]:
            for a, b in walled[164].segments:
                self.assertFalse(abs(a[2] + 2) < 8 and guide.crossing(a, b, left, right), (a, b))
        self.assertNotIn(98, self.guide.ways.measured)

    def test_bring(self):
        rows = self.guide.by_id["vegetable-vegetable-crisis"]["bring"]
        self.assertEqual([r["item"] for r in rows][-3:], [3919, 3927, 8708])
        either = self.guide.by_id["a-good-pair-of-crocs"]["bring"]
        self.assertTrue(all(r["either"] for r in either))
        several = [r for r in self.guide.by_id["a-stones-throw-away"]["bring"] if r["item"] == 605]
        self.assertIn("break", several[0]["several"])
        view = self.guide.view({}, {}, quest="a-good-pair-of-crocs")
        self.assertTrue(view["bring"][0]["either"])

    def test_battles_show_no_way_back(self):
        self.assertEqual(self.guide.by_id["in-a-haze-of-glory"]["steps"][1]["battle"], 129)
        view = self.guide.view({"zone": 129}, {}, quest="in-a-haze-of-glory", manual=1)
        self.assertIsNone(view["travel"])

    def test_hours(self):
        quest = self.guide.by_id["a-sea-dogs-summons"]       # 18:00 to 5:00
        self.assertTrue(self.guide.wait(quest, 0, {}, NIGHT + 2 * HOUR)["dawned"])
        closed = self.guide.wait(quest, 0, {}, NIGHT + 12 * HOUR)
        self.assertEqual(closed["head"], "Wait until 18:00")
        self.assertIn("It is 12:00 in the game", closed["text"])
        self.assertIsNone(self.guide.due(quest, 0, {}, NIGHT + 2 * HOUR))
        at = self.guide.due(quest, 0, {}, NIGHT + 12 * HOUR)[0]
        self.assertAlmostEqual(at, NIGHT + 18 * HOUR, delta=2)
        self.assertIsNone(self.guide.due(quest, 0, {}, NIGHT + 12 * HOUR, told="a-sea-dogs-summons:0"))
        self.assertFalse(self.guide.time_waits({}, {"quests": {"0": ""}}, [], {quest["id"]: 1}, {}, NIGHT))
        self.assertEqual(self.guide.waits_for(quest, {}, NIGHT + 12 * HOUR), "")

    def test_hunt_spots(self):
        step = self.guide.by_id[SAPLINGS]["steps"][1]
        self.assertEqual(len(step["places"]), 3)
        self.assertEqual([step["zone"], step["spot"]], step["places"][0])

    def test_optional_steps(self):
        ident = "a-barrel-of-laughs"
        quest = self.guide.by_id[ident]
        finished = len(quest["steps"])
        memory = {"manual": {ident: finished}, "undone": {}}
        self.assertEqual(self.guide.hold(ident, {}, [], memory), quest)
        view = self.guide.view({}, {}, quest=ident, manual=finished)
        self.assertEqual(view["head"], "Quest complete")
        self.assertIn("Peladi", view["optional"])
        self.assertEqual(view["extras"][0]["state"], "now")
        self.guide.tick_extra(quest, memory, 1)
        self.assertNotIn("after", memory)
        self.assertIsNone(self.guide.hold(None, {}, [], memory))
        self.assertEqual(self.guide.view({}, {}, quest=ident, manual=finished, ticked=1)["optional"], "")
        self.guide.tick_extra(quest, memory, 0)       # taken back
        self.assertEqual(memory["after"], ident)
        # Not ticked before the quest is finished.
        self.assertEqual(self.guide.view({}, {}, quest=ident)["extras"][0]["state"], "")


if __name__ == "__main__":
    unittest.main()

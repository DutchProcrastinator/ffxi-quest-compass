"""The lines for items a step asks for, their sellers and the extra step icons."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

from questcompass import guide, patches                             # noqa: E402
from questcompass.guide import brought                              # noqa: E402
from test_guide import NAMES, ROOT, ZONES, progress            # noqa: E402

QUEST = "a-good-pair-of-crocs"


class Where(unittest.TestCase):
    ROW = {"item": 7, "name": "Thing"}

    def test_bags(self):
        bags = {"safe": {"items": [[7, 1]]}, "satchel": {"items": [[7, 2], [7, 3]]}}
        found = brought(self.ROW, {"items": {"7": 4}}, bags)
        self.assertEqual(found["where"], "4 in your inventory, 1 in Mog Safe, 5 in Mog Satchel")
        self.assertTrue(found["ready"])
        found = brought(self.ROW, {"items": {}}, bags)
        self.assertEqual((found["ready"], found["missing"]), (False, False))

    def test_none(self):
        self.assertEqual(brought(self.ROW, {}, {"safe": {"items": []}})["where"], "not in any of your bags")
        self.assertEqual(brought(self.ROW, {}, None)["where"], "not in your inventory")      # the bags are not known

    def test_a_tool_that_can_break(self):
        row = self.ROW | {"several": "Bring a few."}
        self.assertFalse(brought(row, {"items": {"7": 1}}, None)["ready"])
        self.assertTrue(brought(row, {"items": {"7": 2}}, None)["ready"])


class Shops(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sold = json.loads((ROOT / "questcompass" / "shops.json").read_text(encoding="utf8"))["items"]
        counters = json.loads((ROOT / "questcompass" / "shops.json").read_text(encoding="utf8"))["counters"]
        rows = [*(row for found in sold.values() for row in found), *counters]
        zones = {}
        for row in rows:
            zones[row["zone"]] = [(0, .2, -256, -256, 1)] * max(len(zones.get(row["zone"], [])), row.get("map", 0) + 1)
        cls.guide = guide.Guide(ROOT / "quests", zones | ZONES, NAMES)

    def test_every_asked_item_has_its_name(self):
        asked = {row["name"] for quest in self.guide.quests for row in patches.bring(quest)}
        texts = " ".join(step.get(key, "") for quest in self.guide.quests for step in quest["steps"] for key in ("title", "head", "note", "text"))
        needs = {need["name"] for quest in self.guide.quests for step in quest["steps"] for one in step.get("talk", []) for need in one.get("needs", [])}
        self.assertEqual({item for item in self.guide.sellers if item not in asked | needs and item not in texts}, set())

    def test_auction_house_for_what_no_npc_sells(self):
        self.assertEqual(self.guide.sellers["Flint Stone"], self.guide.counters)
        view = self.guide.view({"zone": 87}, progress(), quest=QUEST, destination="Flint Stone")
        self.assertIn("Flint Stone from the Auction House, ", view["destination"])
        self.assertFalse(view["bought"]["other"])

    def test_auction_house_instead_of_a_shop(self):
        item = next(iter(sorted(self.guide.either)))
        shop = self.guide.view({"zone": 87}, progress(), quest=QUEST, destination=item)
        self.assertEqual(shop["bought"]["other"]["label"], "Auction House instead")
        auction = self.guide.view({"zone": 87}, progress(), quest=QUEST, destination=shop["bought"]["other"]["seller"])
        self.assertIn(f"{item} from the Auction House, ", auction["destination"])
        self.assertEqual(auction["bought"]["other"], {"seller": item, "label": "Shop instead"})

    def test_route_to_a_seller(self):
        item = next(iter(self.guide.sellers))
        view = self.guide.view({"zone": 87}, progress(), quest=QUEST, destination=item)
        self.assertIn(f"{item} from ", view["destination"])
        zones = [zone for zone, _, _ in self.guide.sellers[item]]
        self.assertIn(self.guide.bought[1][0], zones)

    def test_at_the_seller(self):
        item = next(iter(self.guide.sellers))
        zone, spot, note = self.guide.sellers[item][0]
        view = self.guide.view({"zone": zone}, progress(), quest=QUEST, destination=item)
        self.assertEqual(view["head"], f"Go to {item} from {self.guide.destination_label(zone, spot)}, {note}")


class Signs(unittest.TestCase):
    def setUp(self):
        self.guide = guide.Guide(ROOT / "quests", ZONES, NAMES)

    def test_off_by_default(self):
        self.assertNotIn("signs", self.guide.view({"zone": 87}, progress(), quest=QUEST)["steps"][0])

    def test_signs(self):
        quest = self.guide.by_id[QUEST]
        asked = [b for b in quest["bring"] if b.get("either")]
        number = asked[0]["until"]
        step = self.guide.view({"zone": 87}, progress(), quest=QUEST, icons=True)["steps"][number]
        self.assertEqual(step["signs"]["bag"], "bag")
        state = progress() | {"items": {str(asked[-1]["item"]): 1}}       # one of them is enough
        step = self.guide.view({"zone": 87}, state, quest=QUEST, icons=True)["steps"][number]
        self.assertEqual(step["signs"]["bag"], "ready")

    def test_another_zone_than_yours(self):
        first = self.guide.by_id[QUEST]["steps"][0]["zone"]
        for zone, travel in ((first, False), (first + 1, True)):
            step = self.guide.view({"zone": zone}, progress(), quest=QUEST, icons=True)["steps"][0]
            self.assertEqual(step["signs"].get("travel", False), travel)


if __name__ == "__main__":
    unittest.main()

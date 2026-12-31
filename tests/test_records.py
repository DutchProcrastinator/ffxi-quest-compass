"""The Log page: quests under way and Records of Eminence."""
import tempfile
import unittest
from pathlib import Path

from questcompass import records
from questcompass.guide import EXPANSIONS, Guide
from questcompass.profile import Resources

ROOT = Path(__file__).resolve().parent.parent
NAMES = '''return {
    [2] = {id=2,en="Vanquish One Enemy",count=1,endesc="Defeat one monster.\\nBring food.",exp=500,repeatable=false,sparks=100},
    [12] = {id=12,en="Vanquish Multiple Enemies I",count=200,endesc="Defeat them.",exp=5000,repeatable=true,sparks=1000},
    [13] = {id=13,en="Vanquish Multiple Enemies II",count=500,endesc="More.",repeatable=true},
    [57] = {id=57,en="Total Successful Synthesis Attempts",count=30,repeatable=true},
}'''
CATEGORIES = '''return {
    [48] = {id=48,en="Basics",categories={},objectives={2,57}},
    [50] = {id=50,en="Combat (General)",categories={},objectives={12,13}},
}'''
LOCKS = {"gates": {13: [65536 + 57], 57: [7 * 65536 + 3]}, "hidden": {}}


def slots(*found):
    data = bytearray(256)
    for slot, number, count in found:
        data[slot * 4:slot * 4 + 4] = (number + count * 4096).to_bytes(4, "little")
    return data.hex()


def done(*numbers):
    data = bytearray(128)
    for number in numbers:
        data[number // 8] |= 1 << number % 8
    return {"0": data.hex()}


class Records(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        res = Path(cls.folder.name) / "res"
        res.mkdir()
        (res / "roe_objectives.lua").write_text(NAMES, encoding="utf8")
        (res / "roe_categories.lua").write_text(CATEGORIES, encoding="utf8")
        cls.res = Resources(cls.folder.name)

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def page(self, kept, words=""):
        return records.records_page(self.res, {"records": kept}, words, LOCKS)

    def test_nothing_sent(self):
        page = self.page({})
        self.assertIn("change zones once", page["notes"][0])
        self.assertEqual(page["groups"], [])

    def test_claim_active_and_suggestions(self):
        kept = {"active": slots((0, 12, 143), (1, 2, 1), (63, 57, 4)), "done": done()}
        groups = {g["name"]: g for g in self.page(kept)["groups"]}
        self.assertEqual([r["name"] for r in groups["Complete, not claimed (1)"]["rows"]], ["Vanquish One Enemy"])
        going = groups["Active (2)"]["rows"]
        self.assertEqual([r["right"] for r in going], ["limited time, 4/30", "143/200"])     # the limited-time one first
        self.assertNotIn("Easy ones not done yet (1)", groups)      # both of Basics are set
        self.assertNotIn("Fill up while you fight (1)", groups)     # one set, the other locked
        opened = {g["name"]: g for g in self.page(kept | {"done": done(57)})["groups"]}
        self.assertEqual([r["name"] for r in opened["Fill up while you fight (1)"]["rows"]], ["Vanquish Multiple Enemies II"])

    def test_search_says_how_each_stands(self):
        kept = {"active": slots((0, 12, 1)), "done": done(2), "of_unity": 1}
        rows = self.page(kept, "vanquish")["groups"][0]["rows"]
        self.assertEqual([(r["name"], r["right"]) for r in rows],
                         [("Vanquish Multiple Enemies I", "active"), ("Vanquish Multiple Enemies II", "locked"), ("Vanquish One Enemy", "done")])
        self.assertEqual(rows[1]["locked"], "Locked: first complete Total Successful Synthesis Attempts.")
        self.assertEqual(rows[2]["lines"], ["Defeat one monster.", "Bring food."])
        self.assertEqual(rows[2]["gives"], "Reward: 100 sparks, 500 experience.")
        self.assertEqual(self.page(kept, "total")["groups"][0]["rows"][0]["locked"], "Locked: it is for another Unity.")
        self.assertEqual(self.page(kept, "nothing such")["groups"][0]["note"], "No record is called that.")

    def test_shipped_locks(self):
        locks = records.lock_data()
        self.assertTrue(locks["gates"] and locks["hidden"])

    def test_quests_under_way(self):
        guide = Guide(ROOT / "quests", {}, {})
        self.assertIn("change zones once", records.quests_page(guide, EXPANSIONS, {})["note"])
        quest = guide.by_id["better-part-of-valor"]
        log = bytearray(32)
        log[quest["current"]["bit"] // 8] |= 1 << quest["current"]["bit"] % 8
        page = records.quests_page(guide, EXPANSIONS, {"quests": {str(quest["current"]["log"]): log.hex()}})
        self.assertIn(quest["id"], [r["id"] for g in page["groups"] for r in g["rows"]])
        self.assertEqual(page["note"], "")


if __name__ == "__main__":
    unittest.main()

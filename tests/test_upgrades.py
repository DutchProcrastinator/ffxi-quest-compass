import contextlib
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from questcompass import profile, upgrades

ROOT = Path(__file__).resolve().parent.parent

LISTS = {
    "jobs": '[1] = {id=1,en="Warrior",ens="WAR"},\n    [3] = {id=3,en="White Mage",ens="WHM"},\n    [7] = {id=7,en="Paladin",ens="PLD"},\n    [13] = {id=13,en="Ninja",ens="NIN"},',
    "skills": '[3] = {id=3,en="Sword",category="Combat"},\n    [33] = {id=33,en="Healing Magic",category="Magic"},\n    [48] = {id=48,en="Fishing",category="Synthesis"},',
    "items": '[1] = {id=1,en="Cermet Chunk",enl="cermet chunk"},\n    [2] = {id=2,en="Darksteel Ingot"},',
    "key_items": '[385] = {id=385,en="map of Somewhere",category="Magical Maps"},\n    [1866] = {id=1866,en="map of Leujaoam Sanctum",category="Magical Maps"},\n'
                 '    [606] = {id=606,en="limit breaker",category="Permanent Key Items"},\n    [3072] = {id=3072,en="♪Chocobo companion",category="Mounts"},',
    "spells": '[1] = {id=1,en="Cure",type="WhiteMagic",levels={[3]=1}},\n    [5] = {id=5,en="Cure V",type="WhiteMagic",levels={[3]=61}},\n'
              '    [26] = {id=26,en="Dia IV",type="WhiteMagic",levels={},unlearnable=true},\n    [894] = {id=894,en="Refresh III",type="WhiteMagic",levels={[3]=1200}},\n'
              '    [896] = {id=896,en="Shantotto",type="Trust",levels={}},\n    [952] = {id=952,en="Pieuje (UC)",type="Trust",levels={}},',
}
TABLE = {"ranks": {"Sword": {"WAR": "b"}, "Healing Magic": {"WHM": "a"}}, "caps": {"b": list(range(3, 300, 3)), "a": list(range(4, 400, 4))}}


class Quests:
    """Enough of a Guide: the quests themselves."""
    def __init__(self):
        self.by_id = {f.stem: json.loads(f.read_text(encoding="utf8")) | {"id": f.stem} for f in (ROOT / "quests").glob("*.json")
                      if f.name not in ("places.json", "roads.json", "search.json", "spawns.json", "travel.json", "walks.json")}

    def completed(self, quest, progress):
        return False

    def active(self, quest, logs):
        return None

    def sold(self, item):
        return [(230, "", "from a chest")] if item == "Map of Somewhere" else []


def flags(*quests):
    """Quest logs with these quests finished, the other nations' and Jeuno's logs sent."""
    logs = {str(log): bytearray(32) for log in (144, 152, 160, 168, 176, 184, 192)}
    for quest in quests:
        done = json.loads((ROOT / "quests" / f"{quest}.json").read_text(encoding="utf8"))["completed"]
        data = logs.setdefault(str(done["log"]), bytearray(32))
        data[done["bit"] // 8] |= 1 << done["bit"] % 8
    return {log: data.hex() for log, data in logs.items()}


class UpgradesTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        lists = Path(folder.name) / "res"
        lists.mkdir()
        for name, rows in LISTS.items():
            (lists / f"{name}.lua").write_text(f"return {{\n    {rows}\n}}\n", encoding="utf8")
        self.res, self.guide = profile.Resources(folder.name), Quests()

    def page(self, progress, about=None, held=None):
        found = upgrades.upgrades(self.guide, self.res, progress, about or {}, held or {})
        return {s["name"]: {r["name"]: r for r in s["rows"]} for s in found["sections"]}

    def test_keeping(self):
        who = upgrades.Character(self.guide, self.res, {"items": {"1": 2}}, {}, {"bags": {"safe": {"items": [[1, 3], [2, 1]]}}})
        asked = {"cermetchunk": [["Better Part of Valor", "better-part-of-valor"], ["Mog Locker", True]], "darksteelingot": [["A Quest"]]}
        quests, others = upgrades.keeping(who, {}, asked)
        self.assertEqual([(r["name"], r["note"], r["quest"]) for r in quests["rows"]],
                         [("Cermet Chunk", "x5", "better-part-of-valor"), ("Darksteel Ingot", "x1", None)])
        self.assertEqual(quests["rows"][0]["need"], "For Better Part of Valor. In inventory, Mog Safe.")
        self.assertEqual([r["name"] for r in others["rows"]], ["Cermet Chunk"])
        quests, _ = upgrades.keeping(who, {"storage": False}, asked)
        self.assertEqual([(r["name"], r["note"]) for r in quests["rows"]], [("Cermet Chunk", "x2")])
        self.guide.completed = lambda quest, progress: True       # finished: no longer counts
        quests, _ = upgrades.keeping(who, {}, asked)
        self.assertEqual([r["name"] for r in quests["rows"]], ["Darksteel Ingot"])

    def test_gear_sets(self):
        table = {"WAR": {"page": "All Jobs Gear Sets/Warrior", "sets": [["Savage Blade", "Mid buff", "2000 TP",
                                                                       ["Cermet Chunk (STR)", "Darksteel Ingot"]]]}}
        table = {"jobs": table, "from": {"Cermet Chunk": [["Monster: Ou, Henge", "", "monster", "Ou", "Henge"]]}}
        self.guide.names = {292: "Henge"}
        def found(level):
            who = upgrades.Character(self.guide, self.res, {}, {"main_job": 1, "jobs": {"WAR": level}},
                                     {"bags": {"safe": {"items": [[1, 1]]}}})
            return upgrades.gear_sets(who, table)
        self.assertIsNone(found(98))
        section = found(99)
        row = section["rows"][0]
        self.assertEqual((section["name"], row["name"], row["note"]), ("Gear sets: Warrior", "Savage Blade, Mid buff", "1 of 2"))
        self.assertEqual(row["items"], [["Cermet Chunk (STR)", True], ["Darksteel Ingot", False]])
        self.assertEqual(section["from"]["Cermet Chunk (STR)"]["from"], [["Monster: Ou, Henge", "", "monster", "Ou", 292]])
        self.assertEqual(section["from"]["Darksteel Ingot"]["from"], [])

    def test_gear_sets_data(self):
        data = upgrades.gear_table()
        table = data["jobs"]
        self.assertGreater(len(data["from"]), 300)
        self.assertEqual(len(table), 22)
        for job, found in table.items():
            self.assertTrue(found["sets"] and all(items for *_, items in found["sets"]), job)
        # Renamed in the game since the wiki's sets were written: owned pieces are matched by name.
        names = {item.split(" (")[0] for found in table.values() for *_, items in found["sets"] for item in items}
        self.assertFalse(names & {"Arc. Bracca +4", "Plun. Poulaines +5"})
        self.assertLessEqual({"Arc. Braccae +4", "Plun. Poulaines +4"}, names)
        with contextlib.closing(sqlite3.connect(ROOT / "companion" / "questcompanion" / "bg-wiki" / "words.db")) as db:
            addon = "".join(body for body, in db.execute("SELECT body FROM data WHERE name LIKE 'gear!_%' ESCAPE '!'"))
        self.assertTrue("Arc. Braccae +4" in addon and "Arc. Bracca +4" not in addon and "Plun. Poulaines +5" not in addon)

    def bag(self, key, size, *ids):
        return {"key": key, "name": key, "size": size, "items": [{"id": i} for i in ids]}

    def test_split(self):
        stacks = {1: {"stack": 12}, 2: {"stack": 12}, 3: {"stack": 1}}
        def bag(key, *items):
            return {"key": key, "name": key, "items": [{"id": n, "name": str(n), "count": c} for n, c in items]}
        # Two full stacks, gear, temporary items and two stacks in one bag only are left alone.
        found = profile.split({"items": stacks}.get, [bag("inventory", (1, 7), (2, 12), (3, 1)), bag("sack", (1, 5), (2, 12), (3, 1)),
                                                     bag("temporary", (1, 1))])
        self.assertEqual([(i["name"], i["count"], i["slots"], i["where"]) for i in found], [("1", 12, 1, "7 in inventory, 5 in sack")])
        self.assertEqual(profile.split({"items": stacks}.get, [bag("case", (1, 2), (1, 3))]), [])

    def test_gather(self):
        bag = self.bag
        # The one with the least else in it wins, before the one needing the fewest moves.
        found = upgrades.gather([bag("inventory", 30, 1, 2, 9), bag("satchel", 80, 1, 8, 8), bag("safe", 60),
                                 bag("wardrobe", 80, 2), bag("temporary", 10, 1)], {1, 2})
        self.assertEqual(found, "Keep what you shouldn't sell (red border) in one bag: move 3 items to the safe, "
                                "which has nothing else in it. Gear in your wardrobes can stay there.")
        # Too little room passes a bag over.
        found = upgrades.gather([bag("inventory", 30, 1, 2), bag("sack", 1), bag("case", 30, 8)], {1, 2})
        self.assertIn("move 2 items to the case, which has 1 other item in it.", found)
        found = upgrades.gather([bag("inventory", 30, 1, 2, 3), bag("sack", 2), bag("case", 1)], {1, 2, 3})
        self.assertIn("No storage bag has room", found)
        self.assertIn("The sack has the most room: 2 free.", found)
        self.assertIn("is in the sack.", upgrades.gather([bag("sack", 30, 1)], {1}))
        self.assertIsNone(upgrades.gather([bag("inventory", 30, 9), bag("sack", 30)], {1}))
        self.assertIsNone(upgrades.gather([bag("inventory", 30, 1)], {1}))
        self.assertIsNone(upgrades.gather([bag("wardrobe", 80, 1), bag("sack", 30)], {1}))

    def test_inventory_marks_what_not_to_sell(self):
        held = {"bags": {"inventory": {"size": 30, "items": [[1, 1], [2, 1]]}, "sack": {"size": 30, "items": []}}}
        page = upgrades.mark_kept(profile.inventory(self.res, held), self.guide, self.res, {}, held,
                                  {"cermetchunk": [["Mog Locker", True], ["A Quest"]]})
        self.assertEqual([i.get("keep") for i in page["bags"][0]["items"]], ["Don't sell: for A Quest, Mog Locker.", None])
        self.assertIn("move 1 item to the Mog Sack", page["advice"])

    def test_uses_are_shipped(self):
        found = upgrades.uses()
        self.assertGreater(len(found), 1000)
        for names in found.values():
            for use in names:
                if len(use) > 1 and use[1] is not True:
                    self.assertIn(use[1], self.guide.by_id)

    def test_a_missed_map_leads_to_its_source(self):
        rows = self.page({"key_items": []})["Maps"]
        self.assertTrue(rows["Map of Somewhere"]["route"])
        self.assertNotIn("route", self.page({"key_items": [385]})["Maps"]["Map of Somewhere"])

    def test_every_quest_exists(self):
        wanted = [f"the-gobbiebag-part-{n}" for n, _ in upgrades.GOBBIEBAG] + [q for q, _ in upgrades.MOG_SAFE + upgrades.SECOND_FLOOR]
        wanted += [*upgrades.JOB_QUESTS.values(), *upgrades.SUPPORT_QUESTS, *upgrades.MOUNT_QUESTS.values(), "immortal-sentries"]
        wanted += [q for _, q in upgrades.LIMITS] + [w[1] for w in upgrades.WEAPON_SKILLS]
        self.assertEqual([q for q in wanted if q not in self.guide.by_id], [])
        self.assertEqual([q for q in wanted if not {"completed", "mission"} & self.guide.by_id[q].keys()], [])

    def test_nothing_known(self):
        self.assertFalse(upgrades.upgrades(self.guide, self.res, {}, {}, {})["known"])
        page = self.page({"character": 1, "quests": {}})
        self.assertIsNone(page["Storage"]["Gobbiebag"]["done"])
        self.assertIsNone(page["Weapon skills"]["Savage Blade"]["done"])
        self.assertIsNone(page["Maps"]["Map of Somewhere"]["done"])

    def test_storage(self):
        held = {"bags": {"inventory": {"size": 45}, "sack": {"size": 40}}}
        page = self.page({"items": {"1": 2}, "quests": flags()}, held=held)["Storage"]
        bag = page["Gobbiebag"]
        self.assertEqual((bag["note"], bag["quest"]), ("45 of 80 slots", "the-gobbiebag-part-iv"))
        self.assertEqual(bag["items"][:2], [["Cermet Chunk", True], ["Darksteel Ingot", False]])
        self.assertEqual((page["Mog Sack"]["done"], page["Mog Safe"]["note"]), (False, "50 of 80 slots"))
        full = self.page({"quests": flags()}, held={"bags": {"inventory": {"size": 80}, "sack": {"size": 80}}})["Storage"]
        self.assertEqual((full["Gobbiebag"]["done"], full["Gobbiebag"]["items"], full["Mog Sack"]["done"]), (True, [], True))

    def test_jobs_and_weapon_skills(self):
        about = {"jobs": {"WAR": 75, "PLD": 0, "NIN": 37}, "skills": {"sword": 200}}
        page = self.page({"key_items": [606], "quests": flags("a-squires-test", "old-wounds", "in-defiant-challenge")}, about)
        paladin = page["Jobs"]["Paladin"]
        self.assertEqual((paladin["done"], paladin["quest"]), (False, "a-squires-test-ii"))      # the next one on the way
        self.assertEqual(page["Jobs"]["Level cap"]["note"], "Level 75")
        self.assertEqual(page["Jobs"]["Level cap"]["quest"], "new-worlds-await")
        self.assertEqual((page["Jobs"]["Merit Points"]["done"], page["Jobs"]["Job Points"]["done"]), (True, False))
        self.assertTrue(page["Weapon skills"]["Savage Blade"]["done"])
        self.assertEqual(page["Weapon skills"]["Evisceration"]["note"], "Dagger 230")

    def test_skill_caps(self):
        about = {"main_job": 1, "sub_job": 3, "skills": {"sword": 20, "healing_magic": 12}, "merits": {"sword": 2, "healing": 0}}
        who = upgrades.Character(self.guide, self.res, {"jobs": {"1": 10, "3": 5}}, about, {})
        rows = upgrades.skill_caps(who, TABLE)["rows"]
        self.assertEqual([(r["name"], r["done"], r["note"]) for r in rows],
                         [("Sword", False, "20 of 34"), ("Healing Magic", False, "12 of 20")])

    def test_the_real_skill_table(self):
        table = upgrades.skill_table()
        self.assertEqual({len(caps) for caps in table["caps"].values()}, {99})
        self.assertEqual((table["ranks"]["Great Axe"]["WAR"], table["caps"]["a_plus"][98]), ("a_plus", 424))
        self.assertIn("Stringed Instrument", table["ranks"])

    def test_spells_and_trusts(self):
        about = {"jobs": {"WHM": 99}, "job_points": {"whm": {"jp_spent": 100}}, "spells": [1], "trusts": []}
        page = self.page({"quests": {}}, about)
        self.assertEqual({n: r["done"] for n, r in page["White magic"].items()}, {"Cure": True, "Cure V": False})
        self.assertEqual(list(page["Trusts"]), ["Shantotto"])
        self.assertEqual(page["Trusts"]["Shantotto"]["wiki"], "https://www.bg-wiki.com/ffxi/Special:Search?search=Cipher%3A%20Shantotto")
        about["job_points"] = {"whm": {"jp_spent": 1200}}
        self.assertEqual(self.page({"quests": {}}, about)["White magic"]["Refresh III"]["note"], "WHM 1200 JP")
        del about["spells"]      # an add-on before 0.13
        self.assertNotIn("White magic", self.page({"quests": {}}, about))

    def test_mounts_and_maps(self):
        page = self.page({"key_items": [3072], "quests": {}})
        self.assertTrue(page["Mounts"]["Chocobo companion"]["done"])
        self.assertEqual(list(page["Maps"]), ["Map of Somewhere"])      # temporary ones are left out


if __name__ == "__main__":
    unittest.main()

"""Run: python3 -B -m unittest discover tests   (needs PyYAML, no emulator files)"""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("check_quest", ROOT / "tools" / "check_quest.py")
check_quest = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_quest)

SCRIPT = """
    [xi.zone.TOWN] =
    {
        onZoneIn = function(player, prevZone)
            return 60
        end,
        onEventFinish = { },
            [60] = function(player) player:startEvent(77) end,
            [77] = function(player) quest:begin(player) npcUtil.giveKeyItem(player, xi.keyItem.OLD_KEY) end,
    },
    [xi.zone.FIELD] = { onTrigger = function() return quest:event(5) end },
"""


class Server:
    zones, key_items, items = {1: "town", 2: "field"}, {10: "OLD_KEY", 11: "RED_BALLOON"}, {}
    quests, missions, scripts = {136: {4: "A_KNIGHTS_TEST"}}, {"WOTG": {}, "ROV": {8: "A_NEW_TEST_I"}}, {("Quest", "crystalWar", "A_KNIGHTS_TEST"): ("test.lua", SCRIPT)}

    def things(self, zone):
        return {"old man": [(100.0, 50.0, -3.0)]}


class CheckTest(unittest.TestCase):
    def errors(self, at=(100, 50, -3), bit=4, **step):
        check = check_quest.Check(Server(), {})
        check.places = {"1": {"spots": {"man": {"world": list(at), "label": "Old Man, H-8"}}}}
        steps = [{"done": [{"event": "1:77"}, {"key_item": 10}], "zone": 1, "spot": "man"} | step]
        quest = {"name": "A Knight's Test", "current": {"log": 136, "bit": bit}, "completed": {"log": 200, "bit": bit}, "steps": steps}
        return [text for kind, text in check.quest(quest) if kind == "ERROR"]

    def test_events(self):
        known, matter = check_quest.events(SCRIPT, Server.zones)
        self.assertEqual((known, matter), ({1: {60, 77}, 2: {5}}, {1: {60, 77}, 2: set()}))

    def test_shared_events(self):
        script = "local zones = { xi.zone.TOWN }\nlocal seen = { onZoneIn = function() return 30 end, onEventFinish = {\n [30] = done } }\n" + SCRIPT
        self.assertEqual(check_quest.events(script, Server.zones)[0], {1: {30, 60, 77}, 2: {30, 5}})

    def test_rhapsodies(self):
        def errors(**change):
            check = check_quest.Check(Server(), {})
            quest = {"name": "A New Test", "mission": 8, "current": {"log": 65535}, "steps": [{"done": []}, {"done": [{"completed": True}]}]} | change
            return [text for kind, text in check.quest(quest) if kind == "ERROR"]
        self.assertEqual(errors(), [])
        for wrong in ({"mission": 9}, {"completed": {"log": 216, "bit": 72}}, {"name": "Another Test"}):
            self.assertEqual(len(errors(**wrong)), 1, wrong)

    def test_right(self):
        self.assertEqual(self.errors(), [])
        self.assertEqual(self.errors(wait={"day": "earth", "zone": True, "after": "fire-in-the-hole"}), [])

    def test_bring_until(self):
        """"until" counts the steps from 0, as the add-on and the guide do."""
        def errors(until):
            check = check_quest.Check(Server(), {})
            check.server.items = {790: "GARNET"}
            quest = {"name": "A Knight's Test", "current": {"log": 136, "bit": 4}, "completed": {"log": 200, "bit": 4},
                     "steps": [{"done": [{"completed": True}]}], "bring": [{"item": 790, "name": "Garnet", "until": until}]}
            return [text for kind, text in check.quest(quest) if kind == "ERROR" and "no step" in text]
        self.assertEqual(errors(0), [])
        self.assertEqual(len(errors(1)), 1)
        self.assertEqual(len(errors(-1)), 1)

    def test_scan(self):
        self.assertEqual(self.errors(scan={"1": "Logging Point"}), [])

    def test_missions_of_the_same_name(self):
        """San d'Oria and Windurst both have a Magicite, and Journey Abroad's parts are named Journey to ..."""
        check = check_quest.Check(Server(), {})
        check.server.missions = {"SANDORIA": {13: "MAGICITE", 6: "JOURNEY_ABROAD"}, "WINDURST": {13: "MAGICITE"}}
        check.server.scripts = {("Mission", series, name): ("x.lua", f"[xi.zone.TOWN] = {name} {series}") for series, name in
                                (("sandoria", "MAGICITE"), ("windurst", "MAGICITE"), ("sandoria", "JOURNEY_ABROAD"),
                                 ("sandoria", "JOURNEY_TO_BASTOK2"), ("bastok", "JOURNEY_TO_WINDURST"))}
        def script(series, number, name):
            return check.numbers({"name": name, "mission": number, "current": {"log": 65535, "series": series}})
        self.assertEqual(script("sandoria", 13, "Magicite"), "[xi.zone.TOWN] = MAGICITE sandoria")
        self.assertEqual(script("windurst", 13, "Magicite"), "[xi.zone.TOWN] = MAGICITE windurst")
        self.assertEqual(script("sandoria", 6, "Journey Abroad"),
                         "[xi.zone.TOWN] = JOURNEY_ABROAD sandoria[xi.zone.TOWN] = JOURNEY_TO_BASTOK2 sandoria")

    def test_wrong(self):
        for wrong in ({"done": [{"event": "1:5"}]}, {"done": [{"event": "2:77"}]}, {"done": [{"key_item": 11}]}, {"done": [{"key_item": 12}]},
                      {"done": [{"seen": True}]}, {"done": [{"not_key_item": 10}]}, {"spot": "woman"}, {"spot_": "man"}, {"spot": "man", "zone": 2},
                      {"wait": {"day": "week"}}, {"wait": {"day": "game", "after": "no-such-quest"}}):
            self.assertEqual(len(self.errors(**wrong)), 1, wrong)
        self.assertEqual(len(self.errors(at=(100, -3, 50))), 1)       # height and north swapped
        self.assertTrue(self.errors(bit=5))


if __name__ == "__main__":
    unittest.main()

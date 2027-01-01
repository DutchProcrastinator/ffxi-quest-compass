"""Add-on files with values of the wrong type: unknown, as if not written."""
import json
import tempfile
import unittest
from pathlib import Path

from questcompass import controller, currencies, gathering, pace, profile, records
from questcompass.guide import Guide, stats
from questcompass.upgrades import upgrades

ROOT = Path(__file__).resolve().parent.parent

# (file, key, bad value): each of these raised in a tick or on a page
BAD = [("progress", "items", []), ("progress", "items", "nope"), ("progress", "key_items", "x"), ("progress", "quests", []),
       ("progress", "timed", [[1, 2, 3]]), ("progress", "gil", "12"), ("progress", "jobs", []), ("progress", "jobs", "x"),
       ("progress", "bag", "x"), ("progress", "exp", "x"), ("progress", "spells", "x"), ("progress", "warps", []),
       ("progress", "currencies", "nope"), ("progress", "currencies", []), ("progress", "currencies", {"1": "12"}),
       ("progress", "records", "nope"), ("progress", "records", {"done": 1}), ("position", "time", "x"),
       ("position", "points", [1, 2, 3, 4]), ("items", "bags", {"inventory": {"size": 1, "items": "nope"}}),
       ("profile", "jobs", "nope"), ("profile", "job_points", "nope"), ("profile", "skills", "nope"),
       ("profile", "merits", "nope"), ("profile", "status", {"unity": "x"})]


def read(name, data):
    with tempfile.TemporaryDirectory() as folder:
        (Path(folder) / f"{name}.json").write_text(json.dumps(data), encoding="utf8")
        files = controller.GameFiles(Path(folder))
        files.read()
        return files.data[name]


class WrongTypes(unittest.TestCase):
    def test_a_wrong_type_is_left_out(self):
        for name, key, value in BAD:
            with self.subTest(key=key, value=value):
                found = read(name, {"character": 1, key: value})
                self.assertEqual(found["character"], 1)
                self.assertIn(found.get(key), (None, {}, [], {"inventory": {"size": 1}}))

    def test_good_values_stay(self):
        progress = {"character": 1, "key_items": [1], "items": {"4096": 2}, "quests": {"80": "00"}, "gil": 0, "jobs": {},
                    "bag": [1, 55], "exp": [1, 2], "spells": {}, "warps": {"28540": 5}, "currencies": {"1": [1, "00"]},
                    "records": {"done": {"0": "00"}, "of_unity": 1}, "timed": [[1, "87:116", 2.5]], "events": ["87:116"],
                    "unity": False, "session": 5, "teleports": "", "something_newer": "kept"}
        self.assertEqual(read("progress", progress), progress | {"spells": []})
        position = {"logged_in": True, "zone": 87, "x": 1.5, "y": -2, "z": 0, "points": [["Mining Point", 1, 2, 0]]}
        self.assertEqual(read("position", position), position)

    def test_one_bad_entry_leaves_the_others(self):
        self.assertEqual(read("progress", {"items": {"1": 2, "2": "x", "a": 1}, "key_items": [3, "x"]}),
                         {"items": {"1": 2}, "key_items": [3]})

    def test_a_position_is_whole_or_not_at_all(self):
        self.assertEqual(read("position", {"zone": 87, "x": 1, "y": "x", "z": 0}), {"zone": 87})

    def test_what_is_left_can_be_shown(self):
        guide, res = Guide(ROOT / "quests", {}, {}), profile.Resources("no-windower")
        for name, key, value in BAD:
            with self.subTest(key=key, value=value):
                data = {name: read(name, {"character": 1, key: value})}
                progress = data.get("progress", {"character": 1})
                position = data.get("position", {"zone": 87, "logged_in": True})
                about, held = data.get("profile", {"character": 1}), data.get("items", {"character": 1})
                guide.view(position, progress, marks={})
                stats(progress)
                pace.take({}, progress.get("timed", []), lambda *_: None, True)
                gathering.spots({}, 87, position.get("points", []), lambda *_: None)
                currencies.listing(progress)
                records.records_page(res, progress)
                guide.ways.listing(progress, {})
                upgrades(guide, res, progress, about, held, {})
                profile.profile(res, about)
                profile.inventory(res, held)
                profile.equipment(res, held)


if __name__ == "__main__":
    unittest.main()

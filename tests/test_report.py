import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import parse_qs, urlsplit

from vanasuite import report
from vanasuite.controller import Controller, Dirs


class Report(unittest.TestCase):
    def test_checksum_follows_the_steps_only(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "quest.json"

            def of(**quest):
                path.write_text(json.dumps(quest), encoding="utf8")
                return report.checksum(path)
            first = of(steps=[{"text": "a"}], checked=False)
            self.assertRegex(first, "^[0-9a-f]{8}$")
            self.assertEqual(first, of(steps=[{"text": "a"}], checked=True))
            self.assertNotEqual(first, of(steps=[{"text": "b"}]))

    def test_short_list_is_filled_in_a_long_one_goes_as_the_file(self):
        text = report.listing([("a-quest", "A Quest & More", "0011aabb")], "a test")
        link, filled = report.address(text)
        self.assertTrue(filled)
        self.assertEqual(parse_qs(urlsplit(link).query)["body"][0], text.strip("\n") + "\n")
        link, filled = report.address("x" * report.LONGEST)
        self.assertFalse(filled)
        self.assertIn(report.FILE, parse_qs(urlsplit(link).query)["body"][0])
        self.assertLessEqual(len(link), report.LONGEST)

    def test_button_saves_the_completed_quests_and_opens_the_issue(self):
        with tempfile.TemporaryDirectory() as folder:
            dirs = Dirs(*(Path(folder) / name for name in ("config.json", "state.json", "cache", "maps")))
            opened = []
            control = Controller(SimpleNamespace(evaluate=lambda script: None, open_url=opened.append), dirs, {}, False, None)
            control.maps = True
            control.guide = SimpleNamespace(quests=[{"id": "proof-of-valor", "name": "Proof of Valor", "order": 1}],
                                            completed=lambda quest, progress: True)
            control.report()
            self.assertEqual(opened, [])      # no quest logs yet
            control.seen = ({"quests": {"0": ""}, "character": "Somebody"}, ())
            control.report()
            saved = (Path(folder) / report.FILE).read_text(encoding="utf8")
            self.assertIn("proof-of-valor | Proof of Valor | ", saved)
            self.assertNotIn("Somebody", saved + opened[0])
            self.assertTrue(opened[-1].startswith(report.BUG))


if __name__ == "__main__":
    unittest.main()

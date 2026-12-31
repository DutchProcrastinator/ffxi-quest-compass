import json
import unittest
from pathlib import Path

PLACES = Path(__file__).resolve().parent.parent / "quests" / "places.json"


class PlacesTest(unittest.TestCase):
    def test_no_name_twice(self):
        """A repeated name silently replaces the earlier place."""
        def check(pairs):
            names = [name for name, _ in pairs]
            self.assertEqual(sorted({n for n in names if names.count(n) > 1}), [])
            return dict(pairs)
        json.loads(PLACES.read_text(), object_pairs_hook=check)

"""Add-on files with short or bad values, and a tick that fails."""
import contextlib
import io
import unittest
from pathlib import Path
from unittest import mock

from questcompass import currencies, gathering, guide, profile, records
from questcompass.travel import MENUS, Travel

try:
    from questcompass import app     # needs GTK; opens no window
except (ImportError, ValueError):
    app = None


class ShortData(unittest.TestCase):
    def test_quest_logs(self):
        self.assertIsNone(guide.has_bit({"80": "00"}, 80, 40))
        self.assertIsNone(guide.has_bit({"80": "0"}, 80, 0))
        self.assertIsNone(guide.has_bit({"80": "zz"}, 80, 0))
        self.assertIs(guide.has_bit({"80": "010"}, 80, 0), True)
        self.assertIsNone(guide.nation({"65535": "000"}))
        self.assertIsNone(guide.current_mission({"65535": "000"}, 65535))

    def test_records(self):
        self.assertIsNone(records.done({"done": {"0": "00"}}, 100))
        self.assertIsNone(records.done({"done": {"0": "0"}}, 0))
        self.assertEqual(records.active({"active": "000"}), [])
        self.assertIsNone(records.locked({"bytes": "000"}, [6 * 65536 + 5 * 256]))

    def test_profile_and_currencies(self):
        self.assertTrue(profile.ascension("000"))
        self.assertEqual(currencies.listing({"currencies": {"1": [1, "000"]}})["groups"], [])

    def test_teleporters(self):
        ways = Travel(Path(__file__).resolve().parent.parent / "quests", {})
        short = ways.owned({"teleports": "000", "menus": {key: "000" for keys, _ in MENUS.values() for key in keys}}, {})
        self.assertEqual(short.keys(), ways.owned({}, {}).keys())

    def test_gathering_points(self):
        added, live = gathering.spots({}, 1, [["Mining Point", 1, 2], ["Mining Point", 3, 4, 0]], lambda *_: None)
        self.assertEqual(live, {"Mining Point": {"3 4"}})


@unittest.skipUnless(app, "no GTK here")
class Tick(unittest.TestCase):
    def test_a_failing_tick_keeps_the_timer(self):
        window = mock.Mock()
        window.control.tick.side_effect = ValueError("bad file")
        with contextlib.redirect_stderr(io.StringIO()) as shown:
            self.assertIs(app.Window.tick(window), True)
        self.assertIn("bad file", shown.getvalue())

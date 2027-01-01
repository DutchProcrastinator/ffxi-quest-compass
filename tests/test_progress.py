"""Story order, picks that end with your session, the Warp Ring warning, reading speed and gathering points."""
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from questcompass import gathering, pace
from questcompass.controller import Controller, Dirs
from questcompass.guide import EXPANSIONS, Guide

ROOT = Path(__file__).resolve().parent.parent
# Mission 1 of Wings of the Goddess done.
MAWS = {"216": "00" * 8 + "01" + "00" * 23}


def controller(test):
    folder = tempfile.TemporaryDirectory()
    test.addCleanup(folder.cleanup)
    dirs = Dirs(*(Path(folder.name) / name for name in ("config.json", "state.json", "cache", "maps")))
    return Controller(SimpleNamespace(evaluate=lambda script: None), dirs, {}, False, None)


class Order(unittest.TestCase):
    def test_release_order_before_wings_of_the_goddess(self):
        guide = Guide(ROOT / "quests", {}, {})
        new = guide.current({"quests": {}})
        self.assertEqual(guide.expansion(new), EXPANSIONS[0][0])
        started = next(q for q in guide.quests if q["id"] == "cavernous-maws")
        self.assertTrue(guide.completed(started, {"quests": MAWS}))
        first = next(q for q in guide.quests if not guide.other_nation(q, MAWS) and not q.get("open") and not guide.passed(q, {"quests": MAWS}))
        self.assertEqual(guide.current({"quests": MAWS}), first)


class Session(unittest.TestCase):
    def test_picks_end_with_the_session(self):
        control = controller(self)
        memory = control.memory()
        memory.update(quest="one", expansion="wotg", campaign="windurst")
        control.new_session({"session": 5}, memory)        # the first time says nothing
        self.assertEqual(memory["quest"], "one")
        control.new_session({"session": 5}, memory)
        control.new_session({}, memory)
        self.assertEqual(memory["expansion"], "wotg")
        control.new_session({"session": 9}, memory)
        self.assertEqual((memory.get("quest"), memory.get("expansion"), memory["campaign"]), (None, None, "windurst"))

    def test_the_map_step_and_way_in_view_are_not_for_the_next_character_or_session(self):
        control = controller(self)
        memory = control.memory(1)
        control.new_session({"session": 5}, memory)
        control.peek, control.number, control.option = 2, 1, "walk"
        control.new_session({"session": 5}, control.memory(1))
        self.assertEqual((control.peek, control.number, control.option), (2, 1, "walk"))
        control.memory(2)
        self.assertEqual((control.peek, control.number, control.option), (None, None, None))
        control.peek, control.number, control.option = 2, 1, "walk"
        control.new_session({"session": 9}, control.memory(1))
        control.peek, control.number, control.option = 2, 1, "walk"
        control.new_session({"session": 12}, control.memory(1))      # the same character, logged in again
        self.assertEqual((control.peek, control.number, control.option), (None, None, None))


class WarpRing(unittest.TestCase):
    def test_once_after_arriving_until_taken_off_or_seen(self):
        control = controller(self)
        on = {"character": 1, "arrived": 100, "warp_ring": True}
        self.assertEqual(control.watch_warp(on, True, 102), "")         # the game may still be sending what you wear
        self.assertEqual(control.watch_warp(on, True, 105), "Your Warp Ring is still equipped.")
        self.assertEqual(control.watch_warp({"character": 1, "arrived": 100}, True, 106), "")
        self.assertEqual(control.watch_warp(on, True, 107), "")         # put on while you stand there
        again = on | {"arrived": 200}
        self.assertTrue(control.watch_warp(again, True, 206))
        control.on_message({"warpSeen": True})
        self.assertEqual(control.watch_warp(again, True, 207), "")
        control.state["warp_ring"] = False
        self.assertEqual(control.watch_warp(on | {"arrived": 300}, True, 306), "")
        self.assertEqual(control.watch_warp(on, False, 400), "")


class Pace(unittest.TestCase):
    def test_median_of_what_can_be_read(self):
        reading = {}
        words = {(1, n): (100, 10.0) for n in range(1, 8)} | {(1, 8): (20, 0)}
        count = lambda zone, event: words.get((zone, event))
        # 100 words in 60, 30, 20, 40 and 50 seconds besides the pauses.
        timed = [[n, f"1:{n}", seconds + 10] for n, seconds in enumerate((60, 30, 20, 40, 50), 1)]
        self.assertTrue(pace.take(reading, timed[:4], count, True))
        self.assertIsNone(pace.speed(reading))
        # Also not counted: a skipped scene, a few lines, an event the files don't know.
        pace.take(reading, timed + [[6, "1:6", 11], [7, "1:8", 60], [8, "2:1", 60]], count, True)
        self.assertEqual((len(reading["samples"]), pace.speed(reading)), (5, 150))
        self.assertFalse(pace.take(reading, timed, count, True))        # each once
        away = {"samples": [[400, 3600], *reading["samples"]]}          # left standing: never counted
        self.assertEqual((pace.speed(away), len(pace.kept(away))), (150, 5))
        self.assertEqual(pace.note(reading, True), "Your speed: 150 words a minute, from your last 5 cutscenes.")
        pace.take(reading, [[9, "1:7", 70]], count, False)
        self.assertEqual(len(reading["samples"]), 5)
        # Very slow or fast readers: what is outside the limits counts when you say so.
        pace.take(reading, [[10, "1:7", 3010]], count, True, slow=True)
        self.assertEqual((len(pace.kept(reading)), len(pace.kept(reading, slow=True))), (5, 6))
        pace.take(reading, [[11, "1:6", 11]], count, True, fast=True)
        self.assertEqual(len(pace.kept(reading, fast=True)), 6)
        self.assertEqual((pace.own("100"), pace.own(""), pace.own(5000)), (100, None, None))
        self.assertEqual([pace.own(typed) for typed in ("150.0", "150.5", "2000.5", "9.9", "nan", "inf")],
                         [150, 150, None, None, None, None])
        self.assertEqual(pace.note(reading, False, 100), "Reading times count 100 words a minute, as you set.")
        self.assertEqual(pace.note(reading, True, 100), "Reading times count 100 words a minute, as you set. Measured: 150.")

    def test_a_timing_that_cannot_be_counted_yet_waits(self):
        reading, timed = {}, [[1, "1:1", 60]]
        self.assertFalse(pace.take(reading, timed, lambda zone, event: None, True))     # the game's files aren't there
        self.assertTrue(pace.take(reading, timed, lambda zone, event: (100, 0), True))
        self.assertEqual(reading["samples"], [[100, 60]])
        self.assertFalse(pace.take(reading, timed, lambda zone, event: (100, 0), True))


class Gathering(unittest.TestCase):
    def test_spots_are_kept_with_their_floor(self):
        kept, floor = {}, lambda zone, x, y, z: 1 if z > 0 else 0
        added, live = gathering.spots(kept, 7, [["Mining Point", 10, 20, -1]], floor)
        self.assertTrue(added)
        self.assertEqual(gathering.listing(kept, 7, live), {"Mining Point": [(10, 20, 0, True)]})
        added, live = gathering.spots(kept, 7, [["Mining Point", 10, 20, 5]], floor)     # the same place, a floor up
        self.assertTrue(added)
        self.assertEqual(sorted(gathering.listing(kept, 7, live)["Mining Point"]), [(10, 20, 0, False), (10, 20, 1, True)])
        self.assertFalse(gathering.spots(kept, 7, [["Mining Point", 10, 20, -1]], floor)[0])
        self.assertEqual(gathering.listing(kept, 8, {}), {})


if __name__ == "__main__":
    unittest.main()

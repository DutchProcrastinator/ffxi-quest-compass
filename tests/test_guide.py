"""Run: python3 -B -m unittest discover tests   (needs no game files)"""
import math
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from questcompass import demo, gamemaps, guide   # noqa: E402

ZONES = {87: [(0, .8, -424, -208, 156)], 88: [(0, .2, -248, -328, 157)], 83: [(0, .2, -264, -264, 152)],
         89: [(0, .2, -224, -288, 158)], 105: [(0, .2, 0, 0, 1), (1, .4, 0, 0, 2)]}
ZONES[82] = [(0, .2, -264, -256, 151)]
NAMES = {87: "Bastok Markets [S]", 88: "North Gustaberg [S]", 83: "Vunkerl Inlet [S]", 89: "Grauberg [S]"}
ON, OFF = "0010" + "00" * 30, "00" * 32


def progress(key_items=(), claw=0, active=True, completed=False):
    return {"key_items": list(key_items), "items": {"2521": claw} if claw else {},
            "quests": {"136": ON if active else OFF, "200": ON if completed else OFF}}


class GuideTest(unittest.TestCase):
    def setUp(self):
        self.guide = guide.Guide(ROOT / "quests", ZONES, NAMES)
        self.quest = self.guide.quests[0]

    def step(self, *args, events=(), manual=0, **kw):
        return self.guide.step(self.quest, progress(*args, **kw), events, manual)[0]

    def test_steps(self):
        self.assertEqual(self.step(active=False), 0)
        self.assertEqual(self.step([918]), 1)
        self.assertEqual(self.step(), 2)
        self.assertEqual(self.step(events=["88:3"]), 3)
        self.assertEqual(self.step(claw=1, events=["88:3"]), 4)
        self.assertEqual(self.step([919], events=["88:3"]), 5)
        self.assertEqual(self.step([920], completed=True), 6)

    def test_early_claw_skips_nothing(self):
        self.assertEqual(self.step(claw=1), 2)
        self.assertEqual(self.step([918], claw=1), 1)

    def test_manual(self):
        self.assertEqual(self.step(manual=3), 3)
        self.assertEqual(self.step(claw=1, manual=3), 4)

    def test_bring_ends_after_the_trade(self):
        self.assertEqual(len(self.guide.view({"zone": 87}, progress())["bring"]), 1)
        self.assertEqual(self.guide.view({"zone": 87}, progress([919]))["bring"], [])

    def test_unknown_log(self):
        view = self.guide.view({"zone": 87}, {})
        self.assertFalse(view["logKnown"])

    def test_known_positions(self):
        for zone, x, y, cell in ((87, -80, -125.3, "K-10"), (88, -228.7, 426, "F-8"), (83, 207, 315.5, "J-6")):
            self.assertEqual(gamemaps.cell_name(*gamemaps.to_map(ZONES[zone][0], x, y)), cell)

    def test_route_follows_roads(self):
        place = self.guide.places["87"]
        goal = place["spots"]["engelhart"]["at"]
        path = guide.route(place["roads"], (650 * guide.PIXEL, 330 * guide.PIXEL), goal)
        self.assertEqual(path[-1], goal)
        length = sum(math.dist(a, b) for a, b in zip(path, path[1:]))
        self.assertGreater(length, 1.3 * math.dist(path[0], goal))
        self.assertEqual(guide.route([], (1, 1), (5, 5)), [(1, 1), (5, 5)])

    def test_every_spot_has_a_route(self):
        for zone, place in self.guide.places.items():
            for name, spot in place["spots"].items():
                self.assertIn(spot["at"], [p for road in place["roads"] for p in road], f"{zone} {name}")

    def test_travel(self):
        def ways(zone, goal, state, marks=None, x=0, y=0):
            return self.guide.travel(zone, goal, {"x": x, "y": y}, None, state, marks or {})
        everything = {"teleports": "ff" * 32 + "00" * 32, "key_items": []}
        nothing = {"teleports": "00" * 64, "key_items": []}
        all_no = {p["own"]: False for p in self.guide.ways.points.values()}
        # One zone line beats any teleporter.
        self.assertEqual(ways(87, 88, everything)[0]["name"], "On foot")
        # Only what this character has.
        self.assertEqual(ways(87, 83, everything)[0]["name"], "Survival Guide")
        self.assertEqual(ways(87, 83, everything)[0]["cost"], "1,000 gil")
        self.assertEqual(ways(87, 83, everything | {"key_items": [2884]})[0]["cost"], "200 gil")
        walk = ways(87, 83, nothing, all_no)
        self.assertEqual([w["name"] for w in walk], ["On foot"])
        # On foot it goes round by the north, not through the entrance with the drop.
        self.assertEqual(len(walk[0]["legs"]), 7)
        self.assertIn("Exit at L-6", walk[0]["legs"][-1][1])
        # An unmarked teleporter is asked about; the answer settles it.
        asked = next(w for w in ways(87, 83, nothing) if w["ask"])
        self.assertEqual(asked["ask"]["id"], "campaign-9")
        yes = next(w for w in ways(87, 83, nothing, all_no | {"campaign-9": True}) if w["name"] == "Campaign Arbiter")
        self.assertIsNone(yes["ask"])
        # The player's mark wins over the game.
        names = [w["name"] for w in ways(87, 83, everything, all_no | {"guide-65": False})]
        self.assertNotIn("Survival Guide", names)

    def test_owned(self):
        state = {"teleports": "02" + "00" * 63, "key_items": [352, 8]}
        owned = self.guide.ways.owned(state, {"home-0": True, "home-1": False})
        self.assertEqual(owned["home-0"], (True, False))
        self.assertEqual(owned["home-1"], (False, False))
        self.assertEqual(owned["home-2"], (False, True))
        self.assertEqual(owned["spell-holla"], (None, False))       # crystal, but can you cast it?
        self.assertEqual(owned["spell-dem"], (False, True))
        self.assertEqual(owned["ship-bastok_jeuno_airship"], (True, True))
        self.assertEqual(self.guide.ways.owned({}, {})["home-0"], (None, False))
        self.assertEqual(self.guide.ways.owned({}, {"warp": "nonsense"})["warp"][0], None)

    def test_warp(self):
        ways = self.guide.travel(102, 87, {"x": 0, "y": 0}, None, {"key_items": []}, {"warp": "home-69"})
        self.assertEqual(ways[0]["name"], "Warp")

    def test_listing(self):
        listing = self.guide.ways.listing({}, {})
        rows = [r["id"] for g in listing["groups"] for r in g["rows"]]
        self.assertEqual(len(rows), len(set(rows)))
        self.assertEqual(len([r for r in rows if r.startswith("maw-")]), 9)
        self.assertTrue(all(g["rows"] for g in listing["groups"]))

    def test_view_picks_the_chosen_way(self):
        view = self.guide.view({"zone": 87, "x": -300, "y": -100}, progress([], 1) | {"teleports": "ff" * 32 + "00" * 32}, ["88:3"])
        ids = [o["id"] for o in view["travel"]["options"]]
        self.assertEqual(view["travel"]["chosen"], 0)
        again = self.guide.view({"zone": 87, "x": -300, "y": -100}, progress([], 1) | {"teleports": "ff" * 32 + "00" * 32}, ["88:3"], option=ids[-1])
        self.assertEqual(again["travel"]["chosen"], len(ids) - 1)
        self.assertTrue(again["target"]["label"].startswith("Exit"))

    def test_other_floor_hides_target(self):
        view = self.guide.view({"zone": 105, "x": 0, "y": 0}, progress([918]), number=1)
        self.assertEqual((view["maps"], view["map"], view["target"]), (2, 1, None))

    def test_demo_reaches_every_step(self):
        seen = []
        for position, state in demo.states(ZONES):
            view = self.guide.view(position, state, state["events"])
            self.assertTrue(view["me"]["cell"])
            if not seen or seen[-1] != view["current"]:
                seen.append(view["current"])
        self.assertEqual(seen, [0, 1, 2, 4, 5, 6])

    def test_map_table(self):
        import struct
        def entry(zone, scale, dx, dy, index):
            return struct.pack("<HBBBBBBHhh", zone, 0, 1, 1, scale, 2, 0, index, dx, dy)
        dll = b"\xff" * 50 + entry(86, 2, 1, 2, 3) + entry(87, 4, -424, -208, 156) + entry(88, 1, -248, -328, 157) + b"\xff" * 50
        table = gamemaps.find_map_table(dll)
        self.assertEqual(sorted(table), [86, 87, 88])
        self.assertEqual(table[87], ZONES[87])


if __name__ == "__main__":
    unittest.main()

"""Run: python3 -B -m unittest discover tests   (needs no game files)"""
import itertools
import random
import unittest

from test_guide import NAMES, ROOT, ZONES, guide
from questcompass.collect import DEFAULT, NEVER, Order


def having(missing=()):
    """Progress of a character that has all home points and survival guides, except these bits: (kind, bit)."""
    raw = bytearray(b"\xff" * 56)
    for kind, bit in missing:
        raw[{"home": 0, "guide": 16, "waypoint": 32}[kind] + bit // 8] &= ~(1 << bit % 8)
    return {"teleports": raw.hex(), "key_items": [], "quests": {}}


class CollectTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.guide = guide.Guide(ROOT / "quests", ZONES, NAMES)
        cls.collector, cls.points = cls.guide.collector, cls.guide.ways.points

    def bits(self, *names):
        return [(self.points[n]["kind"], self.points[n]["bit"]) for n in names]

    def test_missing(self):
        state = having(self.bits("home-0", "guide-0", "waypoint-1"))
        self.assertEqual({p["id"] for p in self.collector.missing(DEFAULT, state, {})}, {"home-0", "guide-0"})
        self.assertEqual({p["id"] for p in self.collector.missing(DEFAULT, state, {"home-0": True})}, {"guide-0"})
        self.assertEqual(self.collector.missing(("waypoint",), state, {}), [])      # not without the geomagnetron
        self.assertEqual(len(self.collector.missing(("waypoint",), state | {"key_items": [2155]}, {})), 1)
        self.assertEqual(self.collector.missing(DEFAULT, {}, {}), [])               # nothing read yet: unknown, not missing
        self.assertEqual(self.collector.unknown(("home",), {}, {}), 121)
        self.assertEqual(self.collector.unknown(("home",), state, {}), 0)

    def test_plan(self):
        names = ["home-0", "home-1", "guide-0"]
        state = having(self.bits(*names))
        rows, lost = self.collector.plan((230, None, None), self.collector.missing(DEFAULT, state, {}), state, {})
        self.assertEqual(sorted(p["id"] for p, _ in rows), sorted(names))
        self.assertEqual(lost, [])
        self.assertEqual(rows[-1][0]["id"], "guide-0")          # the two in the city first, then outside
        self.assertTrue(all(0 <= seconds < 3600 for _, seconds in rows))
        self.assertEqual(self.collector.plan((230, None, None), [], state, {}), ([], []))

    def test_doors_of_the_story(self):
        """Leafallia and Outer Ra'Kaznar have no way in until the Adoulin missions have opened it."""
        state = having(self.bits("home-112", "waypoint-303"))
        stops = self.collector.missing(("home",), state, {})
        self.assertEqual(self.collector.plan((267, None, None), stops, state, {})[0], [])
        self.assertIn("A Shrouded Canopy", self.guide.locked(281, state))
        def at(mission):
            return state | {"quests": {"65535": (bytes(24) + (mission * 2 + 110).to_bytes(4, "little") + bytes(4)).hex()}}
        self.assertEqual(self.guide.ways.opened(at(85)), {"Liseran Door: Entrance"})
        self.assertEqual(self.guide.ways.opened(at(89)), {"Liseran Door: Entrance", "Blockaded Path"})
        self.assertEqual(len(self.collector.plan((267, None, None), stops, at(89), {})[0]), 1)
        self.assertEqual(self.guide.locked(281, at(89)), "")
        ways = self.guide.ways.options((267, 0.0, 0.0), (274, -148.0, 27.0), at(85), {})
        self.assertTrue(any(leg[2] and leg[2].get("name") == "Liseran Door: Entrance" for leg in ways[0]["legs"]))

    def test_times_agree_with_the_route(self):
        """The time to the first stop is that of the quickest way the main page offers, with teleporters it is sure of."""
        for name, zone in (("guide-0", 230), ("home-52", 234), ("guide-60", 100)):
            p, state = self.points[name], having(self.bits(name))
            rows, _ = self.collector.plan((zone, None, None), [p], state, {})
            ways = self.guide.ways.options((zone, None, None), (p["zone"], *p["at"]), state, {})
            self.assertAlmostEqual(rows[0][1], min(w["seconds"] for w in ways if not w["unsure"]), delta=1, msg=name)

    def test_claimed_places_are_ways_back(self):
        # Stops 0 and 1 are near each other, 2 is far from both; from 2, the menu leads back to 0, next to 1.
        times = [[0, 10, 500], [10, 0, 900], [500, 900, 0], [5, 100, 400]]
        order = Order(times, [[45], [45], [45], [NEVER]], [0, 0, 0], 1)
        self.assertEqual(order.legs([0, 2, 1]), [5, 500, 55])
        self.assertEqual(order.legs([2, 1, 0]), [400, 900, 10])         # 0 is not claimed yet when it goes to 1

    def test_small_wins_count(self):
        order = Order([[0, 5], [5, 0], [20, 19.6]], [[]] * 3, [None] * 2, 0)
        self.assertEqual(order.compare([0, 1], [20, 5], [1, 0]), [19.6, 5])
        order.times[-1] = [20, 20]
        self.assertIsNone(order.compare([0, 1], [20, 5], [1, 0]))          # as long is not quicker
        order.times = [[0, 0.3], [0.2, 0], [0.1, 0.2]]                    # 0.1 + 0.3 and 0.2 + 0.2 differ in the last digit
        self.assertIsNone(order.compare([0, 1], [0.1, 0.3], [1, 0]))

    def test_no_way(self):
        times = [[0, NEVER, 10], [NEVER, 0, NEVER], [10, NEVER, 0], [5, NEVER, 20]]
        found, lost = Order(times, [[]] * 4, [None] * 3, 0).best()
        self.assertEqual((found, lost), ([(0, 5), (2, 10)], [1]))

    def test_from_nothing(self):
        state = {"teleports": "00" * 56, "key_items": [], "quests": {}}
        stops = [self.points[n] for n in ("home-0", "guide-0", "home-52", "home-73")]
        rows, lost = self.collector.plan((230, None, None), stops, state, {})
        self.assertEqual([p["id"] for p in lost], ["home-73"])
        self.assertTrue(all(seconds < NEVER for _, seconds in rows))
        self.assertEqual(len(rows), 3)

    def test_without_a_place(self):
        """Logged out, and never seen where: it starts at any home point or survival guide the player has."""
        names = ["home-0", "home-1", "guide-0"]
        state = having(self.bits(*names))
        rows, lost = self.collector.plan(None, self.collector.missing(DEFAULT, state, {}), state, {})
        self.assertEqual((sorted(p["id"] for p, _ in rows), lost), (sorted(names), []))
        self.assertTrue(all(0 <= seconds < 3600 for _, seconds in rows))

    def test_close_to_the_best_order(self):
        pick, mine, best = random.Random(1), 0, 0
        for _ in range(12):
            state = having([("home", pick.randrange(121)) for _ in range(60)] + [("guide", pick.randrange(98)) for _ in range(50)])
            stops = pick.sample(self.collector.missing(DEFAULT, state, {}), 6)
            order = self.collector.prepare((pick.choice([230, 234, 238]), None, None), stops, state, {})
            found, lost = order.best()
            mine += sum(seconds for _, seconds in found)
            best += min(sum(order.legs(o)) for o in itertools.permutations(i for i, _ in found))
            self.assertEqual(sorted([i for i, _ in found] + lost), list(range(6)))
        self.assertLess(mine, best * 1.02)

    def test_words(self):
        state, choice = having(self.bits("home-0", "guide-0")), {"on": True, "kinds": ["home"], "skip": []}
        missing = self.collector.missing(DEFAULT, state, {})
        plan = self.collector.plan((230, None, None), [p for p in missing if p["kind"] == "home"], state, {})
        page = self.guide.tour_page(choice, missing, plan, state, {})
        self.assertEqual([(k["kind"], k["missing"]) for k in page["kinds"] if k["on"]], [("home", 1)])
        self.assertEqual([r["id"] for r in page["rows"]], ["home-0"])
        self.assertEqual(self.guide.tour_page(choice | {"skip": ["home-0"]}, missing, ([], []), state, {})["skipped"][0]["id"], "home-0")
        self.assertTrue(self.guide.tour_page(choice, missing, None, state, {})["busy"])
        stop = self.guide.tour_stop(plan)
        self.assertEqual(stop["to"], (230, None))       # no map of this zone in the tests: the route leads to the zone
        self.assertIn("Touch it.", stop["next"])
        self.guide.view({"zone": 230}, state, destination=stop["to"])
        self.assertIn("Nothing left", self.guide.tour_stop(([], []))["text"])
        self.assertIn("last 1", self.guide.tour_stop(([], missing[:1]))["text"])


if __name__ == "__main__":
    unittest.main()

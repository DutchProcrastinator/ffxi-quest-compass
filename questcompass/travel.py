"""The fastest way to another zone, over zone lines and the teleporters this character has. No GUI code."""
import heapq
import json
import re
import math
import time
from itertools import count
from pathlib import Path

from .hexes import unhex
from .patches import CHANGED

RUN = 5 / 1.4               # yalms per second in a straight line, with a margin because paths are never straight
PATH = 5 / 1.1              # and along a measured path, with a margin for steering
RIDE = 8 / 5                # a mount is that much faster than running (BG Wiki: Movement Speed)
SAVE = 30                   # seconds a teleport must save over going there yourself, in the same zone
# Zones where a mount can be called, from the server emulator (companion/tools/build_mounts.py).
MOUNTS = frozenset(json.loads(Path(__file__).with_name("mounts.json").read_text(encoding="utf8")))
GAP = 600                   # seconds extra where the measured ground has no way: no proof, but a poor bet
LINE, MENU, CAST = 10, 20, 40   # seconds for a zone line, a teleporter with its menu, a spell or scroll
UNSURE = 180                # an unconfirmed teleporter must save this much to be suggested first
HASSLE = 10                 # and each extra teleport this much, or it isn't worth the bother
GIL = 10                    # gil worth one more second on the way: a free teleport beats a slightly faster paid one
RHAPSODY = 2884             # key item: 80% off home points and survival guides
WARP = "warp"
# Ways to warp: name, what it costs, and the item. The first one that can be used now is suggested.
WARP_ITEMS = (("Warp Ring", "Free", "28540"), ("Warp Cudgel", "1 charge", "17040"))
WARP_SPELL, WARP_JOB, WARP_LEVEL, WARP_SCROLL = 261, "4", 17, "4181"
ESCHA = {288, 289, 291}       # zones that Superwarp enters and leaves at their portals
ADOULIN = {256, 257}
# Where Superwarp's name or number differs from travel.json's: warp runes named for the city they stand near,
# and two home points of Ru'Aun Gardens that the emulator numbers the other way round.
SUPERWARP = {"rune-209": ("wp", "Aht Urhgan Whitegate", None), "rune-210": ("wp", "Nashmau", None),
             "home-60": ("hp", "Ru'Aun Gardens", 2), "home-61": ("hp", "Ru'Aun Gardens", 3)}
# The shortest part of each zone name that Superwarp knows it by, made by tools/build_superwarp.py.
SHORT = json.loads(Path(__file__).with_name("superwarp.json").read_text(encoding="utf8"))
KINDS = {
    "home": ("Home Points", "Home Point"), "guide": ("Survival Guides", "Survival Guide"),
    "spell": ("Teleport spells", ""), "maw": ("Cavernous Maws", "Cavernous Maw"),
    "campaign": ("Campaign Arbiters", "Campaign Arbiter"), "outpost": ("Outposts", "Outpost teleporter"),
    "waypoint": ("Waypoints", "Waypoint"), "rune": ("Warp runes", "Warp rune"),
    "unity": ("Unity", "Unity warp"), "runic": ("Runic Portals", "Runic Portal"), "ship": ("Airships and boats", ""),
}
# Menus the add-on saves when the player opens them: zone, menu, and where the list of open places starts.
MENUS = {"runic": ({"50:101"}, 4), "campaign": ({"80:458", "87:458", "94:458"}, 0),
         "outpost": ({"231:716", "234:581", "240:552"}, 28), "unity": ({"230:3529", "235:598", "239:879", "241:879", "256:5149"}, 24)}
# Teleporters the player claims by touching them there. The others are bought, earned or come with a quest.
CLAIM = {"home": "Touch it.", "guide": "Open it once.", "waypoint": "Touch it.", "maw": "Examine it and accept.",
         "spell": "Touch it for the gate crystal, which the teleport needs.", "runic": "Use it once. This needs the mission Immortal Sentries."}
GEOMAGNETRON = 2155   # key item: waypoints can't be claimed without it
ABOUT = {
    "home": "Read from the game.", "guide": "Read from the game.",
    "spell": "Read from the game: the gate crystal, and the spell on your current job or a teleport ring you carry. Retrace leads to your own nation of the past: mark that one.",
    "maw": "Read from the game.",
    "campaign": "From a city of the past. Costs Allied Notes. Read from the game when you ask a Campaign Arbiter there for a teleport. Do it again after a new place opens.",
    "outpost": "From your nation's teleporter. Costs gil, more when another nation holds the region. Read from the game when you talk to that teleporter: what you can use at your level. Do it again after a supply run.",
    "waypoint": "Adoulin and its fields. Costs kinetic units. Read from the game.", "rune": "One way, from any waypoint. Read from your key items.",
    "unity": "Read from the game: if you are in a Unity. Some places open later; the app reads those when you talk to a Unity teleporter in a city. Costs accolades, and higher areas need higher levels.",
    "runic": "From Aht Urhgan Whitegate, and back. Read from the game when you use the Runic Portal in Whitegate without assault orders.", "ship": "Airships are read from your key items. Waiting times are averages.",
}

# For a teleporter the app isn't sure of: what makes the app read it, and how the player can see it in the game.
ZONING = "The app reads this by itself after you change zones once, with the add-on loaded."
CHECK = {
    "home": (ZONING, "Touch any home point and look for this place in its list."),
    "guide": (ZONING, "Open any survival guide and look for this place in its list."),
    "waypoint": (ZONING, "Touch any waypoint and look for this place in its list."),
    "maw": (ZONING, "Examine the maw: you have it when it offers to take you to the other side."),
    "spell": ("The app reads this by itself while you are logged in, with the add-on loaded.",
              "You need the gate crystal (key items), and the spell on your current job or its teleport ring."),
    "retrace": ("The app can't read which nation Retrace takes you to.", "It is the nation of the past you have your allegiance with. Not sure? Cast it once and see where you arrive. Mark only that one."),
    "campaign": ("In a city of the past, ask a Campaign Arbiter for a teleport. The app reads the list when it opens; you don't have to go anywhere.",
                 "You have it when this place is in that list."),
    "outpost": ("Talk to your own nation's outpost teleporter. The app reads the list when it opens; you don't have to go anywhere.",
                "You have it when you can choose this place there."),
    "rune": ("The app reads this by itself while you are logged in, with the add-on loaded.", "Look for this place's warp rune in your key items."),
    "unity": ("Talk to a Unity teleporter in a city. The app reads the list when it opens; you don't have to go anywhere.",
              "You have it when this place is in that list."),
    "member": (ZONING, "You have these when you are in a Unity."),
    "runic": ("Use the Runic Portal in Aht Urhgan Whitegate, without assault orders. The app reads the list when it opens; you don't have to go anywhere.",
              "You have it when this place is in that list."),
    "ship": ("The app reads this by itself while you are logged in, with the add-on loaded.", "Look for the airship pass in your key items."),
}


def superwarp(kind, p, there, name):
    """The command of the Superwarp add-on for one leg of a trip, or None when it has none. there: the zone arrived in, name: its name."""
    if p and ("quest" in p or p.get("door")):            # a door you examine yourself
        return None
    if p and p.get("id") in SUPERWARP:
        system, name, number = SUPERWARP[p["id"]]
    elif kind == "home":
        system, number = "hp", p["label"].lstrip("#")
    elif kind == "guide":
        system, number = "sg", None
    elif kind == "rune":
        system, number = "wp", None
    elif kind == "waypoint":
        system, label = "wp", p["label"]
        if label in ("Enigmatic Device", "Frontier Station"):
            number = "ed" if label == "Enigmatic Device" else "fs"
        else:    # in the city they are numbered in the menu's order, elsewhere they are numbered bivouacs
            number = int(p["id"].split("-")[1]) % 20 if there in ADOULIN else int(label.rsplit("#", 1)[1])
    elif kind == "runic":
        if there == 50:
            return "//po return"
        system, name, number = "po", p["label"], None
    elif kind == "campaign":
        system, name, number = "ca", name.removeprefix("The "), None
    elif kind == "unity":
        system, number = "un", None
    elif kind == "maw":
        return "//ca port"
    elif kind == "line" and p:        # a portal: only Escha and Reisenjima have named ones
        return f"//ew {'enter' if there in ESCHA else 'exit'}"
    else:
        return None
    # Superwarp takes part of a name; a zone with one point needs no number.
    short, one = SHORT[system].get(re.sub(r"[^a-z0-9\s]", "", name.lower()), (name, False))
    return f"//{system} {short}" + ("" if number is None or one else f" {number}")


class Travel:
    def __init__(self, folder, names, avoid=(), entrances=()):
        data = json.loads((Path(folder) / "travel.json").read_text(encoding="utf8"))
        self.names, self.points, self.ships = names, {}, data["ships"]
        self.regions = {int(zone): name for zone, name in data["regions"].items()}
        self.avoid = {tuple(a) for a in avoid}
        self.nodes, self.by_zone, self.edges = [], {}, {}   # node: (zone, x, north)
        self.heights = []                                   # height down of each node
        self.desks, self.arrive = {}, {}                    # kind -> nodes; point id -> node
        self.signs = {}                                     # node -> what the player looks for there
        for p in data["points"]:
            # Both ends of a maw share an id, as do all Unity warps: you have them or you don't.
            p["own"] = p.get("own", p["id"])
            node = self._node(p["zone"], p["at"], p["z"])
            if p["kind"] == "maw":
                self._edge(self._node(p["other"], p["at"], p["z"]), node, "maw", p)
                self.points.setdefault(p["id"], p)
                continue
            self.points[p["id"]], self.arrive[p["id"]] = p, node
            if p["kind"] in ("home", "guide", "waypoint"):
                self.desks.setdefault(p["kind"], []).append(node)
                self.signs[node] = f"{KINDS[p['kind']][1]} {p['label'] if p['kind'] == 'home' else ''}".strip()
        for d in data["desks"]:
            node = self._node(d["zone"], d["at"], d["z"])
            self.desks.setdefault(d["kind"], []).append(node)
            self.signs[node] = d["name"]
            if d["kind"] == "runic":
                for p in self.points.values():
                    if p["kind"] == "runic":
                        self._edge(self.arrive[p["id"]], node, "runic", p)
        self.desks["rune"] = self.desks["waypoint"]
        self.desk_of = {}
        for kind, nodes in self.desks.items():
            for node in nodes:
                self.desk_of.setdefault(node, []).append(kind)
        for s in self.ships:
            s["kind"], s["own"] = "ship", s["id"]
            a, b = self._node(s["from"], s["at"], s["z"]), self._node(s["to"], s["to_at"], s["to_z"])
            self._edge(a, b, "ship", s)
            self._edge(b, a, "ship", s)
        for a, ax, ay, b, bx, by, az, bz, *portal in data["lines"]:
            if (a, b) not in self.avoid:
                self._edge(self._node(a, (ax, ay), az), self._node(b, (bx, by), bz), "line", {"name": portal[0]} if portal else None)
        # Ways in that the story opens, which the server's zone lines lack.
        self.entrances = list(entrances)
        for e in self.entrances:
            self._edge(self._node(e["from"], e["at"][:2], e["at"][2]), self._node(e["to"], e["arrive"][:2], e["arrive"][2]), "line", e)
        self.opened = lambda progress: frozenset()      # names of the entrances this character can use. The guide knows.
        self.open = frozenset()
        self.group = {self.arrive[p["id"]]: p["group"] for p in self.points.values() if p["kind"] == "home"}
        self.by_kind = {}
        for p in self.points.values():
            if p["id"] in self.arrive:
                self.by_kind.setdefault(p["kind"], []).append(p)
        self.cache = {}
        # Yalms on foot from a to b, by zone: math.inf where the measured ground has no way. Not every zone is measured.
        self.measured = {int(zone): {(tuple(a), tuple(b)): math.inf if yalms is None else yalms
                                     for a, row in zip(walks["from"], walks["yalms"]) for b, yalms in zip(walks["to"], row)}
                         for zone, walks in json.loads((Path(folder) / "walks.json").read_text(encoding="utf8"))["zones"].items() if int(zone) not in CHANGED}
        self.reaches = lambda zone, a, b: True      # can you walk from a to b inside this zone? The guide knows.
        self.length = lambda zone, a, b: None       # yalms from anywhere, over the zone's lines; None when it has none. Also the guide's.
        self.walks = {}                             # seconds between two places

    def _node(self, zone, at, height):
        self.nodes.append((zone, *at))
        self.heights.append(height)
        self.by_zone.setdefault(zone, []).append(len(self.nodes) - 1)
        return len(self.nodes) - 1

    def _edge(self, a, b, kind, point):
        self.edges.setdefault(a, []).append((b, kind, point))

    def zone_name(self, zone):
        return self.names.get(zone, f"Zone {zone}")

    def region(self, kind, zone):
        """The region to look under in a teleporter's menu, or "" when it isn't sorted by region or not known."""
        return self.regions.get(zone, "") if kind in ("home", "guide", "outpost") else ""

    # What this character has

    def owned(self, progress, marks):
        """{own id: (True, False or None when unknown, read from the game?)}"""
        raw, held = unhex(progress.get("teleports", "")), progress.get("key_items")
        masks = {"home": raw[0:16], "guide": raw[16:32], "waypoint": raw[32:48], "maw": raw[52:56]} | self._menus(progress.get("menus", {}))
        unity = marks["unity"] if isinstance(marks.get("unity"), bool) else progress.get("unity")
        out = {}
        for p in [*self.points.values(), *self.ships]:
            own, state = p["own"], None
            if own in out:
                continue
            if p.get("free"):
                state = True
            elif p["kind"] == "unity" and ("bit" not in p or not unity):
                state = False if unity is False else True if unity and "bit" not in p else None
            elif p["kind"] == "spell":
                state = self._spell(p, progress)
            elif "bit" in p and p["bit"] // 8 < len(masks.get(p["kind"], b"")):
                state = bool(masks[p["kind"]][p["bit"] // 8] >> p["bit"] % 8 & 1)
            elif "key" in p and held is not None:
                state = p["key"] in held
            elif p["kind"] == "ship" and "key" not in p:
                state = True
            out[own] = (marks[own], False) if isinstance(marks.get(own), bool) else (state, state is not None)
        home = marks.get(WARP)
        out[WARP] = (home in self.arrive or None, False)
        return out

    def claimable(self, zone, progress, marks):
        """Teleporters in this zone, or anywhere when it is None, that the player can claim and surely doesn't have. Maws: only from the past, where that always works."""
        owned, held, out = self.owned(progress, marks), progress.get("key_items"), []
        for p in self.points.values():
            if zone not in (None, p["zone"]) or p["kind"] not in CLAIM:
                continue
            if p["kind"] == "spell":            # only the crystal is claimed here, not the spell
                missing = "key" in p and held is not None and p["key"] not in held and marks.get(p["own"]) is not True
            else:
                missing = owned[p["own"]][0] is False
            if missing and not (p["kind"] == "waypoint" and held is not None and GEOMAGNETRON not in held):
                out.append(p)
        return out

    def _menus(self, menus):
        """{kind: bits of the open places} from the menus the player opened."""
        out = {}
        for kind, (keys, start) in MENUS.items():
            for data in (unhex(menus[k]) for k in sorted(keys) if k in menus):
                if len(data) < 32 or kind == "outpost" and data[20] != data[21]:    # another nation's teleporter
                    continue
                # For outposts a bit means closed, and only your own nation's teleporter counts. The others' menus are
                # kept from different days and a place stays open, so what any of them showed counts.
                found = bytes(255 - b for b in data[start:]) if kind == "outpost" else data[start:]
                out[kind] = bytes(a | b for a, b in zip(found, out.get(kind, found)))
        return out

    def _spell(self, p, progress):
        """Can this character use a teleport spell now? None when the game doesn't tell."""
        held, spells = progress.get("key_items"), progress.get("spells")
        items = {*progress.get("gear", []), *(int(i) for i in progress.get("items", {}))}
        if items & set(p.get("no_key", [])):
            return True
        if held is not None and "key" in p and p["key"] not in held:
            return False
        if spells is None or held is None:      # an older add-on, or not logged in
            return None
        jobs = progress.get("jobs", {})
        if not (items & set(p["items"]) or p["spell"] in spells and jobs.get(str(p["job"]), 0) >= p["level"]):
            return False
        return True if "key" in p else None     # Retrace: the spell is there, but to which nation?

    def warp(self, progress):
        """(name, cost) of what can warp this character now, None when nothing can. An older add-on doesn't tell: then just "Warp"."""
        ready = progress.get("warps")
        if ready is None:
            return "Warp", "Spell, ring or scroll"
        for name, cost, item in WARP_ITEMS:
            if item in ready and ready[item] <= time.time():
                return name, cost
        if WARP_SPELL in progress.get("spells", []) and progress.get("jobs", {}).get(WARP_JOB, 0) >= WARP_LEVEL:
            return "Warp spell", "MP"
        return ("Scroll of Instant Warp", "1 scroll") if progress.get("items", {}).get(WARP_SCROLL) else None

    def cooldown(self, progress):
        """(name, item, seconds left) of the ring or cudgel that is ready first. None when something can warp now, or none is cooling down."""
        waits = [(progress.get("warps", {}).get(item, 0) - time.time(), name, item) for name, _, item in WARP_ITEMS]
        waits = [w for w in waits if w[0] > 0]
        if not waits or self.warp(progress):
            return None
        seconds, name, item = min(waits)
        return name, item, seconds

    def check(self, p):
        """(how to let the app read whether the player has this, how to see it yourself)"""
        kind = "retrace" if p["kind"] == "spell" and "key" not in p else "member" if p["own"] == "unity" else p["kind"]
        return CHECK[kind]

    def title(self, p, place=True):
        zone = self.zone_name(p["zone"]) if "zone" in p else ""
        if p["kind"] == "ship":
            return f"{p['name']}: {self.zone_name(p['from'])} – {self.zone_name(p['to'])}"
        if p["kind"] == "maw":
            return f"{self.zone_name(p['other'])} – {zone}"
        if p["kind"] == "unity":
            if p["own"] == "unity":
                return "Unity warps"
            zones = {q["zone"]: None for q in self.by_kind["unity"] if q["own"] == p["own"]}
            return "Unity warps: " + ", ".join(self.zone_name(z) for z in zones)
        label = p.get("label", "")
        if p["kind"] == "spell":
            return f"{label} ({zone})"
        return f"{zone} {label}" if p["kind"] == "home" else f"{zone}, {label}" if label else zone

    def listing(self, progress, marks):
        """Every teleporter by kind, for the page where the player marks them."""
        owned, groups, seen = self.owned(progress, marks), [], set()
        for kind, (name, _) in KINDS.items():
            rows = []
            for p in [*self.points.values(), *self.ships]:
                if p["kind"] == kind and p["own"] not in seen and not p.get("free"):
                    seen.add(p["own"])
                    state, game = owned[p["own"]]
                    rows.append({"id": p["own"], "name": self.title(p), "have": state, "game": game})
            groups.append({"kind": kind, "name": name, "about": ABOUT[kind], "rows": sorted(rows, key=lambda r: r["name"])})
        homes = sorted(((self.title(p), p["id"]) for p in self.by_kind["home"]))
        return {"groups": groups, "warp": marks.get(WARP, ""), "homes": homes, "unused": sorted(marks.get("unused", ()))}

    # Finding the way

    def passable(self, line):
        """Whether a zone line can be taken: the doors that the story opens only once it has."""
        return not line or "quest" not in line or line["name"] in self.open

    def _walk(self, a, b, start, goal):
        """Seconds to walk between two nodes of a zone, None when you can't. "start" and "goal" are places of this trip."""
        ends = [start if n == "start" else goal if n == "goal" else self.nodes[n] for n in (a, b)]
        key = tuple(ends)
        if key not in self.walks:
            if len(self.walks) > 20000:
                self.walks.clear()
            self.walks[key] = self.seconds(ends[0][0], tuple(ends[0][1:]), tuple(ends[1][1:]))
        return self.walks[key]

    def seconds(self, zone, a, b):
        """Time to walk or ride between two points (x, north) of a zone, None when you can't: measured, else along the lines, else a guess."""
        if None in a or None in b:
            return 0
        if not self.reaches(zone, a, b):
            return None
        yalms = self.measured.get(zone, {}).get((a, b))
        if yalms is None:
            yalms = self.length(zone, a, b)
        straight, faster = math.dist(a, b), RIDE if zone in MOUNTS else 1
        if yalms is None:
            return straight / RUN / faster
        return straight / RUN / faster + GAP if yalms == math.inf else max(yalms, straight) / PATH / faster

    def _search(self, start, goal, allowed, marks, banned, cheap):
        """Best way by time and gil from start to goal, both (zone, x, north) with x None when unknown."""
        # Teleporters of a kind lead to one hub, and the hub to every place this character has.
        # A home point hub per group: inside a group the teleport is free.
        order, queue, done = count(), [(0, 0, "start", None, None)], {}
        while queue:
            cost, _, node, previous, how = heapq.heappop(queue)
            if node in done:
                continue
            done[node] = (previous, how, cost)
            if node == "goal":
                break
            def go(to, seconds, way, gil=0):
                if to not in done:
                    heapq.heappush(queue, (cost + seconds + gil / GIL, next(order), to, node, way))
            if isinstance(node, tuple):         # a hub
                for p in self.by_kind[node[0]]:
                    if allowed(p):
                        go(self.arrive[p["id"]], MENU, (node[0], p), self.fare(node[0], p, node[1], cheap))
                continue
            here = start if node == "start" else self.nodes[node]
            if here[0] == goal[0] and (seconds := self._walk(node, "goal", start, goal)) is not None:
                go("goal", seconds, ("walk", None))
            if node == "start":
                if "spell" not in banned:
                    for p in self.by_kind["spell"]:
                        if allowed(p):
                            go(self.arrive[p["id"]], CAST, ("spell", p))
                if marks.get(WARP) in self.arrive and WARP not in banned:
                    go(self.arrive[marks[WARP]], CAST, (WARP, self.points[marks[WARP]]))
            if how is None or how[0] != "walk":
                for other in self.by_zone.get(here[0], ()):
                    if other != node and (other in self.edges or other in self.desk_of) and (seconds := self._walk(node, other, start, goal)) is not None:
                        go(other, seconds, ("walk", None))
            if node == "start":
                continue
            for kind in self.desk_of.get(node, ()):
                if kind not in banned:
                    go((kind, self.group.get(node) if kind == "home" else None), 0, ("desk", None))
            for to, kind, p in self.edges.get(node, ()):
                if kind == "line":
                    if self.passable(p):
                        go(to, LINE, ("line", p))
                elif kind not in banned and allowed(p):
                    go(to, p["wait"] + p["ride"] if kind == "ship" else MENU, (kind, p), self.fare(kind, p, None, cheap))
        if "goal" not in done:
            return None
        path, node = [], "goal"
        while node != "start":
            previous, how, _ = done[node]
            path.append((previous, how, node))
            node = previous
        return done["goal"][2], path[::-1]      # seconds, with the gil counted as time

    def _legs(self, path):
        """[(from node, kind, point, to node)], without walking and hubs."""
        legs, at = [], None
        for a, (kind, p), b in path:
            if kind == "desk":
                at = a
            elif kind != "walk":
                legs.append((at if isinstance(a, tuple) else a, kind, p, b))
        return legs

    def options(self, start, goal, progress, marks):
        """Different ways to go, the best one first. Each: id, legs, seconds, unsure teleporter or None."""
        owned = self.owned(progress, marks)
        self.open = self.opened(progress)
        if not self.warp(progress):         # on cooldown, or nothing to warp with
            marks = {k: v for k, v in marks.items() if k != WARP}
        rough = (start[0], *(None if v is None else round(v / 15) * 15 for v in start[1:]))
        # Near a wall, a rounded position can lie on the other side.
        apart = tuple(self.reaches(start[0], start[1:], self.nodes[n][1:]) for n in self.by_zone.get(start[0], ()))
        cheap = self.cheap(progress)
        unused = frozenset(marks.get("unused", ()))        # ways of travel the player switched off
        key = (rough, apart, goal, tuple(owned.values()), marks.get(WARP), cheap, self.open, unused)
        if key in self.cache:
            return self.cache[key]
        found = {}
        for sure in (True, False):
            allowed = (lambda p: owned[p["own"]][0]) if sure else (lambda p: owned[p["own"]][0] is not False)
            banned, bans = set(unused), 0
            while bans < 6:
                result = self._search(start, goal, allowed, marks, banned, cheap)
                if not result:
                    break
                legs = self._legs(result[1])
                paid = sum(self.fare(k, p, self.group.get(a), cheap) for a, k, p, _ in legs) / GIL
                seconds = result[0] - paid
                unsure = next((p for _, k, p, _ in legs if p and k not in ("line", WARP) and owned[p["own"]][0] is None), None)
                name = ">".join(p["id"] if p and k != "line" else str(n) for _, k, p, n in legs)
                found.setdefault(name, {"id": name, "legs": legs, "seconds": seconds, "paid": paid, "unsure": unsure})
                first = next((k for _, k, _, _ in legs if k != "line"), None)
                if not first:
                    break
                banned.add(first)
                bans += 1
        ways = sorted(found.values(), key=lambda o: o["seconds"] + o["paid"] + (UNSURE if o["unsure"] else 0) + HASSLE * sum(k != "line" for _, k, _, _ in o["legs"]))
        sure = [o for o in ways if not o["unsure"]]
        # Asking about a teleporter is only worth it when it would beat what is certain.
        limit = sure[0]["seconds"] if sure else math.inf
        maybe = [o for o in ways if o["unsure"] and o["seconds"] < limit * 0.8][:2]
        best = [o for o in ways if o in maybe or o in sure[:4]]
        if len(self.cache) > 200:
            self.cache.clear()
        self.cache[key] = best
        return best

    def shortcuts(self, start, goal, progress, marks):
        """For a goal in the zone you are in: the ways with a teleport that clearly beat going there yourself,
        with going there last. Nothing when there are none."""
        if None in start or None in goal:
            return []
        walk = self.seconds(start[0], start[1:], goal[1:])
        if walk is None or walk <= SAVE:
            return []
        faster = [w for w in self.options(start, goal, progress, marks) if not w["unsure"] and w["seconds"] <= walk - SAVE
                  and any(kind != "line" for _, kind, _, _ in w["legs"])]
        return faster and faster + [{"id": "walk", "name": "Ride there" if start[0] in MOUNTS else "Walk there",
                                     "legs": [], "seconds": walk, "paid": 0, "unsure": None}]

    def cheap(self, progress):
        """What home points and survival guides are divided by."""
        return 5 if RHAPSODY in progress.get("key_items", []) else 1

    def fare(self, kind, p, group, cheap):
        """Gil for one teleport. group: of the home point it starts at."""
        if kind == "home":
            return 0 if p["group"] and p["group"] == group else p["cost"] // cheap
        return 1000 // cheap if kind == "guide" else 0

    def cost(self, legs, progress):
        """What the trip costs, in words."""
        cheap = self.cheap(progress)
        gil, more = 0, []
        for a, kind, p, _ in legs:
            if kind in ("home", "guide"):
                gil += self.fare(kind, p, self.group.get(a), cheap)
            elif kind == "outpost":
                more.append(f"{p['cost']} gil, or {p['cost'] * 3} if another nation holds the region")
            else:
                more.append({"campaign": "Allied Notes", "waypoint": "Kinetic units", "rune": "Kinetic units", "unity": "Unity accolades",
                             "runic": "Permit or Imperial Standing", "ship": "Fare", "spell": "Spell, ring or scroll", WARP: (self.warp(progress) or ("", ""))[1]}.get(kind))
        words = ([f"{gil:,} gil"] if gil else []) + [m for m in dict.fromkeys(more) if m and m != "Free"]
        return " + ".join(words) or "Free"

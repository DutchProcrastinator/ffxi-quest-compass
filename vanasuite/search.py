"""The search field: finds zones, monsters, people and quests by a part of their name, and shows where they are. No GUI code here."""
import json
import math
from collections import Counter
from pathlib import Path

from . import models
from .gamemaps import cell_name, to_map
from .wiki import url

LIMIT = 40
NEAR = 50           # yalms: how close together spawn points count as one crowd
KINDS = {"zone": "Zone", "quest": "Quest or mission", "monster": "Monster", "person": "NPC"}       # NPCs include things like a Cavernous Maw


def plain(text):
    """For comparing: small letters, without the signs nobody types. Ku'Jhu and kujhu are the same, Bastok Markets [S] and bastok markets s too."""
    text = text.lower().replace("'", "").replace("’", "").replace(".", "")
    return " ".join("".join(c if c.isalnum() else " " for c in text).split())


def levels(low, high):
    return "" if not high else f"level {low}" if low == high else f"level {low} to {high}"


# The past zones, [S], where Campaign battles are fought.
PAST = {*range(80, 86), *range(87, 93), *range(94, 100), 136, 137, 138, 155, 156, 164, 171, 175}


class Search:
    def __init__(self, folder, guide):
        self.guide = guide
        data = json.loads((Path(folder) / "search.json").read_text(encoding="utf8"))
        self.pageless = set(data["pageless"])
        self.notorious, self.monsters_in = set(data.get("notorious", [])), {}
        self.campaign = set(data.get("campaign", []))
        zones = {}
        for zone, name in guide.names.items():
            if zone in guide.zones or name in guide.routes:
                zones.setdefault(name, []).append(zone)
        # kind -> name -> zone -> [x, north, height] of each place; a monster's levels stand before them
        self.found = {"zone": {name: {zone: [] for zone in ids} for name, ids in zones.items()},
                      "monster": self._numbers(data["monsters"]), "person": self._numbers(data["people"])}
        self.names = [(plain(name), kind, name, name) for kind, names in self.found.items() for name in names]
        self.names += [(plain(q["name"]), "quest", q["id"], q["name"]) for q in guide.quests]

    def _numbers(self, names):
        """Zones the game doesn't name, such as ones only the emulator has, are left out."""
        out = {name: {int(z): places for z, places in zones.items() if int(z) in self.guide.names} for name, zones in names.items()}
        return {name: zones for name, zones in out.items() if zones}

    # Finding names

    def find(self, text, here=None):
        """The best matches for what was typed so far, as rows for the list. here: the player's zone, whose names come first among equals."""
        words = plain(text).split()
        if not words:
            return []
        whole, found = " ".join(words), []
        for name, kind, key, title in self.names:
            if not all(w in name for w in words):
                continue
            starts = f" {name}"
            rank = (0 if name == whole else 1 if name.startswith(whole) else 2 if all(f" {w}" in starts for w in words) else 3)
            near = kind != "quest" and here in self.found[kind][key] and (kind == "zone" or bool(self.places(kind, key, here)))
            found.append((rank, not near, list(KINDS).index(kind), len(name), name, key, title))
        kinds = list(KINDS)
        return [{"kind": kinds[f[2]], "key": f[5], "name": f[6], "note": self.note(kinds[f[2]], f[5])} for f in sorted(found)[:LIMIT]]

    def note(self, kind, key):
        """The small line under a name in the list."""
        if kind == "quest":
            return f"{KINDS[kind]}, {self.guide.by_id[key]['label']}"
        if kind == "zone":
            return KINDS[kind]
        zones = self.found[kind][key]
        where = self.guide.name(next(iter(zones))) if len(zones) == 1 else f"{len(zones)} zones"
        level = ""
        if kind == "monster":
            known = [z[:2] for z in zones.values() if z[1] and len(z) > 2] or [z[:2] for z in zones.values() if z[1]]
            level = levels(min((z[0] for z in known), default=0), max((z[1] for z in known), default=0))
        return ", ".join(part for part in (KINDS[kind], level, where) if part)

    # Dangers

    def dangers(self, zone, level, number):
        """Spawn points on one map of a zone of the Notorious Monsters, and of the monsters that can be above this level
        (None: not known, so only the former). Those of the former come last, to be drawn on top."""
        if zone not in self.monsters_in:
            found = self.monsters_in[zone] = []
            for name, zones in self.found["monster"].items():
                if zone in PAST and name in self.campaign:
                    continue        # fought in Campaign battles: not a danger on the way
                for x, north, height in zones.get(zone, [])[2:]:
                    found.append((name, zones[zone][0], zones[zone][1], (x, north), height))
        out = []
        for name, low, high, at, height in self.monsters_in[zone]:
            nm = name in self.notorious
            if (nm or level and high > level) and self.guide.map_of(zone, at, height) == number:
                out.append({"at": to_map(self.guide.zones[zone][number], *at), "nm": nm,
                            "label": ", ".join(part for part in (name, levels(low, high)) if part)})
        return sorted(out, key=lambda d: d["nm"])

    # Showing one

    def show(self, kind, name, zone=None, here=None):
        """What the window with the map shows: every zone it is in, and the maps of one of them. None when there is no such name.
        zone: the one to show; when left out the player's zone, or else the one with the most places."""
        zones = self.found.get(kind, {}).get(name)
        if not zones:
            return None
        if zone not in zones:
            zone = here if here in zones else max(zones, key=lambda z: len(zones[z]))
        order = sorted(zones, key=lambda z: (self.guide.name(z), z))
        return {"picture": models.of(name, zone) if kind == "monster" else None, "kind": kind, "name": name, "wiki": None if name in self.pageless else url(name), "zone": zone,
                "zones": [[z, self.guide.name(z)] for z in order], "maps": self.maps(kind, name, zone)}

    def places(self, kind, name, zone):
        return self.found[kind][name][zone][2 if kind == "monster" else 0:]

    def maps(self, kind, name, zone):
        """One for each map of the zone it is on, the one with the most places first."""
        guide, count = self.guide, len(self.guide.zones.get(zone, []))
        spots = {}
        for i, (x, north, height) in enumerate(self.places(kind, name, zone)):
            number = guide.map_of(zone, (x, north), height)
            spots.setdefault(number, []).append((i, (x, north)))
        if kind == "zone":
            spots = {number: [] for number in range(count)}
        level = levels(*self.found[kind][name][zone][:2]) if kind == "monster" else ""
        out = []
        for number in sorted(spots, key=lambda n: (n is None, -len(spots[n]), n)) or [None]:
            here = spots.get(number, [])
            dots = [] if number is None else [to_map(guide.zones[zone][number], *at) for _, at in here]
            squares = [cell for cell, _ in Counter(cell_name(*dot) for dot in dots).most_common(3) if cell]
            out.append({"map": number, "title": f"Map {number + 1} of {count}" if number is not None else "Map not known", "dots": dots,
                        "text": self.words(kind, level, here, squares), "route": self.route(kind, name, zone, here if number is not None else [])})
        return out

    def words(self, kind, level, places, squares):
        if kind == "zone":
            return ""
        text = f"{level[0].upper()}{level[1:]}. " if level else ""
        if not places:
            return f"{text}Where in the zone is not known, often because something you do makes it appear."
        many = len(places) > 1
        what = "spawn point" if kind == "monster" else "place"
        lost = " Which map of the zone is not known." if not squares else ""
        where = f"{', most at' if len(set(squares)) > 2 else ' at'} {', '.join(squares)}" if squares else ""
        return f"{text}{len(places) if many else 'One'} {what}{'s' if many else ''}{where}.{lost} Not checked in the game."

    def route(self, kind, name, zone, places):
        """Where a route from here goes: [zone, spot name or None] and how to say it. None when no way into the zone is known."""
        guide = self.guide
        if zone not in guide.ways.by_zone:
            return None
        spot = None
        if places:
            # The place with the most others around it, so a route to a monster ends where there are many.
            # A place off the edge of the map can't be shown as a target: the next best one, or else just the zone.
            crowded = sorted(places, key=lambda p: -sum(math.dist(p[1], q[1]) < NEAR for q in places))
            spot = next((s for s in (f"{kind}:{name}:{i}" for i, _ in crowded) if self.spot(zone, s)), None)
        return {"to": [zone, spot], "label": guide.destination_label(zone, spot)}

    def spot(self, zone, spot):
        """A place from route() as a spot to walk to, None when there is no such place."""
        kind, _, rest = spot.partition(":")
        name, _, number = rest.rpartition(":")
        zones = self.found.get(kind, {}).get(name, {})
        if zone not in zones or not number.isdigit() or int(number) >= len(self.places(kind, name, zone)):
            return None
        x, north, height = self.places(kind, name, zone)[int(number)]
        cell = self.guide.cell(zone, (x, north), height)
        return self.guide.place(zone, (x, north), height, f"{name}, {cell}" if cell else name)

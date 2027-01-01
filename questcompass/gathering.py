"""Gathering points the add-on has seen loaded around you (about 50 yalms). Every spot is kept, for all characters:
the points move between set spots, so an old one is still worth a look. As lib/scan.lua in Quest Companion."""

RANGE = 50      # yalms


def spots(kept, zone, points, floor):
    """Adds the loaded points to kept, {zone: {name: {key: [x, y, floor]}}}. points: [name, x, y, z] of each.
    floor(zone, x, y, z): the map a position is on, or None. Returns (whether kept changed, the loaded keys by name)."""
    added, live = False, {}
    for name, x, y, z in (p for p in points if len(p) == 4):
        known, key, level = kept.setdefault(str(zone), {}).setdefault(name, {}), f"{x} {y}", floor(zone, x, y, z)
        if key in known and level is not None and known[key][2] not in (None, level):
            key = f"{key} {level}"      # the same place on another floor
        live.setdefault(name, set()).add(key)
        if key not in known or level is not None and known[key][2] is None:
            known[key], added = [x, y, level], True
    return added, live


def listing(kept, zone, live):
    """{name: [(x, y, floor, loaded now)]} of the zone."""
    return {name: [(x, y, level, key in live.get(name, ())) for key, (x, y, level) in found.items()]
            for name, found in kept.get(str(zone), {}).items()}

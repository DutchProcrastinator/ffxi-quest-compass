"""A made-up trip through the quest, to try the window without the game."""
import math

from .currencies import TABLE

# Made-up amounts for the currencies page.
AMOUNTS = {"Conquest Points (Bastok)": 48210, "Beastman Seals": 37, "Guild Points (Cooking)": 12500, "Sparks of Eminence": 84300,
           "Unity Accolades": 9120, "Cruor": 156000, "Fire Crystals": 240, "Bayld": 30500, "Escha Silt": 7800}


def currencies():
    """The two packets as the add-on would write them, seen on a made-up day."""
    out = {}
    for menu, rows in TABLE["menus"].items():
        data = bytearray(max(at + size for at, size, *_ in rows))
        for at, size, name, _ in rows:
            data[at:at + size] = AMOUNTS.get(name, 0).to_bytes(size, "little")
        out[menu] = [1700000000, data.hex()]
    return out

CURRENT, COMPLETED, BIT = "136", "200", "00" * 1 + "10" + "00" * 30
NONE = "00" * 32
DONE_BEFORE, DONE_AFTER = "80" + "00" * 31, "8010" + "00" * 30      # The Fighting Fourth; and this quest
MISSIONS = {"128": "00" * 24 + "01000000" + "00" * 4, "216": "00" * 8 + "01" + "00" * 23}      # mission 1 is done
PORTS = "ff" * 14 + "0000" + "ff" * 8 + "fdffffff01" + "00" * 35     # all home points and survival guides but one
# zone, key items, events, claw, completed, path as map pixels (1400x1400)
TRIP = [
    (87, [], [], 0, 0, [(690, 385), (650, 385), (650, 315)]),
    (88, [918], [], 0, 0, [(880, 765), (905, 792)]),
    (87, [918], [], 1, 0, [(650, 330), (650, 385), (610, 425), (610, 505), (723, 508), (723, 632), (612, 640), (612, 715), (735, 737), (800, 778), (984, 843)]),
    (87, [], ["87:116"], 1, 0, [(984, 843), (880, 818), (735, 737), (612, 715)]),
    (88, [], ["87:116"], 1, 0, [(528, 722), (540, 695), (553, 664)]),
    (88, [], ["87:116", "88:3"], 1, 0, [(553, 664), (540, 695), (528, 722)]),
    (83, [], ["87:116", "88:3"], 1, 0, [(470, 625), (448, 665), (545, 775), (600, 738), (728, 692), (803, 650), (835, 549)]),
    (83, [919], ["87:116", "88:3", "83:101"], 0, 0, [(835, 549), (834, 552)]),
    (87, [919], ["87:116", "88:3", "83:101"], 0, 0, [(520, 785), (545, 740), (612, 715), (735, 737), (800, 778), (984, 843)]),
    (87, [920], ["87:116", "88:3", "83:101"], 0, 1, [(984, 843), (980, 843)]),
]


def states(zones, speed=9):
    """Yield (position, progress) for each tick of the trip."""
    for zone, key_items, events, claw, completed, path in TRIP:
        _, scale, dx, dy, _ = zones[zone][0]
        progress = {"character": 0, "key_items": key_items, "items": {"2521": claw} if claw else {}, "events": events, "teleports": PORTS, "jobs": {"1": 75, "13": 37}, "gil": 1234567, "bag": [61, 80], "exp": [39800, 44000], "warps": {"28540": 0}, "currencies": currencies(),
                    "quests": {CURRENT: BIT if key_items or events else NONE, COMPLETED: DONE_AFTER if completed else DONE_BEFORE} | MISSIONS}
        for a, b in zip(path, path[1:]):
            count = max(1, int(math.dist(a, b) / speed))
            for i in range(count):
                x, y = (a[k] + (b[k] - a[k]) * i / count for k in (0, 1))
                yield {"logged_in": True, "zone": zone, "x": (x * 512 / 1400 + dx) / scale, "y": -(y * 512 / 1400 + dy) / scale,
                       "facing": math.atan2(b[1] - a[1], b[0] - a[0])}, progress
        for _ in range(15):
            yield {"logged_in": True, "zone": zone, "x": (b[0] * 512 / 1400 + dx) / scale, "y": -(b[1] * 512 / 1400 + dy) / scale,
                   "facing": 0}, progress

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

def records():
    """A made-up Records of Eminence list: some done, three set."""
    slots = bytearray(256)
    for slot, number, count in ((0, 12, 143), (1, 2, 1), (2, 57, 4)):
        slots[slot * 4:slot * 4 + 4] = (number + count * 4096).to_bytes(4, "little")
    return {"active": slots.hex(), "done": {"0": "0e" + "00" * 127, "1": "00" * 128}}


def about(name):
    """A made-up character, as the add-on would write it."""
    if name == "profile":
        return {"name": "Adventurer", "main_job": 1, "sub_job": 13, "jobs": {"WAR": 99, "MNK": 49, "WHM": 75, "BLM": 0, "RDM": 0, "THF": 60, "PLD": 0, "DRK": 0, "BST": 0, "BRD": 0, "RNG": 0,
                                                    "SAM": 0, "NIN": 37, "DRG": 0, "SMN": 0, "BLU": 0, "COR": 0, "PUP": 0, "DNC": 0, "SCH": 0, "GEO": 0, "RUN": 0},
                "job_points": {"war": {"jp": 120, "jp_spent": 2100, "cp": 14000}}, "masters": {"1": 24}, "played": 7_300_000,
                "status": {"title": 3, "rank": 7, "rank_points": 1830, "home": 234, "nation": 1, "item_level": 119, "unity": 6, "unity_rank": 2,
                           "unity_points": 4200, "master": 24, "exemplar": 51000, "exemplar_needed": 90000},
                "merit_points": {"points": 12, "max": 75, "limit": 6200}, "merits": {"str": 5, "max_hp": 8, "critical_hit_rate": 4},
                "skills": {"great_axe": 424, "axe": 388, "sword": 368, "evasion": 373, "parrying": 334, "healing_magic": 210,
                           "enhancing_magic": 180, "fishing": 42, "cooking": 70, "woodworking": 11},
                "trusts": [896, 897, 898], "spells": [1, 2, 7, 43, 47, 338, 339], "eminence": "00" * 8 + "40" + "00" * 119}
    return {"bags": {"inventory": {"size": 55, "items": [[2521, 1], [4096, 7], [4112, 12], [4148, 4], [16535, 1], [12497, 1], [28540, 1]]},
                     "safe": {"size": 60, "items": [[4097, 3]]},
                     "sack": {"size": 50, "items": [[4096, 5]]},
                     "satchel": {"size": 80, "items": [[4097, 7], [640, 7], [13454, 1]]},
                     "wardrobe": {"size": 80, "items": [[16535, 1], [12497, 1], [12576, 1], [12832, 1], [13014, 1]]}},
            "equipment": {"main": 16535, "head": 12497, "body": 12576, "legs": 12832, "feet": 13014, "left_ring": 13454}}


# Made-up Auction House prices for the inventory page: {item: {"single" or "stack": [gil, sales a day]}}.
PRICES = {"4096": {"single": [900, 12.0], "stack": [120000, 40.0]}, "4112": {"single": [1500, 5.0]},
          "640": {"single": [2000, 3.0], "stack": [240000, 1.5]}, "13454": {"single": [250000, 0.2]},
          "4148": {"single": [300, 2.0]}}

CURRENT, COMPLETED, BIT = "136", "200", "00" * 1 + "10" + "00" * 30
NONE = "00" * 32
DONE_BEFORE, DONE_AFTER = "80" + "00" * 31, "8010" + "00" * 30      # The Fighting Fourth; and this quest
MISSIONS = {"128": "00" * 24 + "01000000" + "00" * 4, "216": "00" * 8 + "01" + "00" * 23}      # mission 1 is done
# Made-up key items and finished quests for the upgrades page: some maps, mounts and the Limit breaker; a few quests per log.
OWNED = [385, 386, 388, 389, 606, 3055, 3072]
FINISHED = {log: "ff" * 4 + "00" * 28 for log in ("144", "152", "160", "168", "176", "184", "192")}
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
        progress = {"character": 0, "key_items": key_items + OWNED, "items": {"2521": claw} if claw else {}, "events": events, "teleports": PORTS, "jobs": {"1": 75, "13": 37}, "gil": 1234567, "bag": [7, 55], "exp": [39800, 44000], "warps": {"28540": 0}, "currencies": currencies(), "records": records(),
                    "quests": {CURRENT: BIT if key_items or events else NONE, COMPLETED: DONE_AFTER if completed else DONE_BEFORE} | MISSIONS | FINISHED}
        for a, b in zip(path, path[1:]):
            count = max(1, int(math.dist(a, b) / speed))
            for i in range(count):
                x, y = (a[k] + (b[k] - a[k]) * i / count for k in (0, 1))
                yield {"logged_in": True, "zone": zone, "x": (x * 512 / 1400 + dx) / scale, "y": -(y * 512 / 1400 + dy) / scale,
                       "facing": math.atan2(b[1] - a[1], b[0] - a[0])}, progress
        for _ in range(15):
            yield {"logged_in": True, "zone": zone, "x": (b[0] * 512 / 1400 + dx) / scale, "y": -(b[1] * 512 / 1400 + dy) / scale,
                   "facing": 0}, progress

#!/usr/bin/env python3
"""Make quests/travel.json from a LandSandBoat checkout (GPL-3.0).

  git clone --depth 1 --filter=blob:none --sparse https://github.com/LandSandBoat/server.git FOLDER
  git -C FOLDER sparse-checkout set data scripts/globals src/map/utils
  python3 -I tools/build_travel.py FOLDER quests/travel.json

Needs PyYAML. Only numbers and place names are taken. It is an emulator: details can differ from the real game.
"""
import json
import re
import sys
from pathlib import Path

import yaml

NUMBER = r"\s*(-?[\d.]+)\s*"
SPOT = r"\{" + ",".join([NUMBER] * 4) + r",\s*xi\.zone\.(\w+)\s*\}"      # x, height, north, turn, zone
AIRSHIP, BOAT = (432, 300), (576, 900)      # average wait and ride in seconds; the rides are estimates
SHIPS = [("port_san_doria", "sandoria_jeuno_airship", "port_jeuno", "jeuno_sandoria_airship", "Airship", 8),
         ("port_bastok", "bastok_jeuno_airship", "port_jeuno", "jeuno_bastok_airship", "Airship", 8),
         ("port_windurst", "windurst_jeuno_airship", "port_jeuno", "jeuno_windurst_airship", "Airship", 8),
         ("kazham", "kazham_jeuno_airship", "port_jeuno", "jeuno_kazham_airship", "Airship", 9),
         ("selbina", "selbina_mhaura_boat", "mhaura", "mhaura_selbina_boat", "Boat", None),
         ("mhaura", "mhaura_whitegate_boat", "aht_urhgan_whitegate", "whitegate_mhaura_boat", "Boat", None),
         ("aht_urhgan_whitegate", "whitegate_nashmau_boat", "nashmau", "nashmau_whitegate_boat", "Boat", None)]
# name, label, gate crystal, spell, job, level, items that do the same, items that do it without the crystal
WHM, BLM = 3, 4
SPELLS = [("HOLLA", "Teleport-Holla", "holla", 122, WHM, 36, [14661], [26176]), ("DEM", "Teleport-Dem", "dem", 123, WHM, 36, [14662], [26177]),
          ("MEA", "Teleport-Mea", "mea", 124, WHM, 36, [14663], [26178]), ("VAHZL", "Teleport-Vahzl", "vahzl", 139, WHM, 42, [14664], []),
          ("YHOAT", "Teleport-Yhoat", "yhoator", 120, WHM, 38, [14665], []), ("ALTEP", "Teleport-Altep", "altepa", 121, WHM, 38, [14666], []),
          ("JUGNER", "Recall-Jugner", "jugner", 81, WHM, 53, [15841], []), ("PASHH", "Recall-Pashh", "pashhow", 82, WHM, 53, [15842], []),
          ("MERIPH", "Recall-Meriph", "meriphataud", 83, WHM, 53, [15843], []),
          *((city, "Retrace", None, 241, BLM, 55, [5428], []) for city in ("SOUTHERN_SAN_DORIA_S", "BASTOK_MARKETS_S", "WINDURST_WATERS_S"))]
# Unity warps that need something more, with their bit in the menu. From the Superwarp add-on.
GATES = {"lufaise_meadows": 1, "misareaux_coast": 2, "den_of_rancor": 3, "bostaunieux_oubliette": 4, "wajaom_woodlands": 5,
         "mount_zhayolm": 5, "alzadaal_undersea_ruins": 6, "caedarva_mire": 6, "aydeewa_subterrane": 7}
RUNIC = [("AZOUPH_SP", "Azouph Isle"), ("DVUCCA_SP", "Dvucca Isle"), ("MAMOOL_SP", "Mamool Ja"),
         ("HALVUNG_SP", "Halvung"), ("ILRUSI_SP", "Ilrusi Atoll"), ("NYZUL_SP", "Nyzul Isle")]
# Which bit of the game's list belongs to which maw. The server has another order, and that one is wrong: the game numbers
# its own maw cameras like this, and a player's list fits it (Jugner Forest's maw was closed, North Gustaberg's open).
MAWS = ["EAST_RONFAURE", "JUGNER_FOREST", "BATALLIA_DOWNS", "NORTH_GUSTABERG", "PASHHOW_MARSHLANDS", "ROLANBERRY_FIELDS",
        "WEST_SARUTABARUTA", "MERIPHATAUD_MOUNTAINS", "SAUROMUGUE_CHAMPAIGN"]
DESKS = [("campaign", "southern_san_doria_s", "Scarlette_CA"), ("campaign", "bastok_markets_s", "Narkissa_CA"),
         ("campaign", "windurst_waters_s", "Wenonah_CA"), ("outpost", "northern_san_doria", "Jeanvirgaud"),
         ("outpost", "bastok_mines", "Conrad"), ("outpost", "port_windurst", "Rottata"),
         ("unity", "southern_san_doria", "Urbiolaine"), ("unity", "bastok_markets", "Igsli"),
         ("unity", "windurst_woods", "Yonolala"), ("unity", "western_adoulin", "Nunaarl_Bthtrogg"),
         ("runic", "aht_urhgan_whitegate", "Runic_Portal")]

# Portals you examine to go to another zone: (from, name there, to, name on the other side, does it lead back?). The one in Reisenjima
# counts as one way, because which crag it leads back to is not in the data.
PORTALS = [("qufim_island", "Undulating_Confluence", "escha_zitah", "Undulating_Confluence", True),
           ("misareaux_coast", "Undulating_Confluence", "escha_ruaun", "Undulating_Confluence", True),
           *((crag, "Dimensional_Portal", "reisenjima", "Dimensional_Portal", False) for crag in ("la_theine_plateau", "konschtat_highlands", "tahrongi_canyon"))]

# The regions by which the teleporter menus are sorted, in the game's words. Left out: the server's regions
# around Aht Urhgan Whitegate and Adoulin, because the game divides those differently.
REGIONS = {"Sandoria": "San d'Oria", "QufimIsland": "Qufim", "Litelor": "Li'Telor", "ElshimoLowlands": "Elshimo Lowlands",
           "ElshimoUplands": "Elshimo Uplands", "Tulia": "Tu'Lia", "TavnazianArchipelago": "Tavnazian Archipelago",
           "TavnazianMarquisate": "Tavnazian Marquisate", "MamoolJaSavage": "Mamool Ja Savagelands", "Halvung": "Halvung Territory",
           "Arrapago": "Arrapago Islands", "Alzadaal": "Ruins of Alzadaal",
           **{name: name for name in ("Ronfaure", "Zulkheim", "Norvallen", "Gustaberg", "Derfland", "Sarutabaruta", "Kolshushu", "Aragoneu", "Fauregandi",
                                      "Valdeaunia", "Kuzotz", "Vollbow", "Movalpolos", "Lumoria", "Bastok", "Windurst", "Jeuno")},
           **{name + "Front": f"The {name} Front" for name in ("Ronfaure", "Norvallen", "Gustaberg", "Derfland", "Sarutabaruta", "Aragoneu", "Fauregandi", "Valdeaunia")}}


def main(source, target):
    source = Path(source)

    def data(path):
        return yaml.load((source / "data" / path).read_text(encoding="utf8"), Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader)) or {}

    def script(name):
        return (source / "scripts/globals" / name).read_text(encoding="utf8")

    zones, keys = data("enums/zone.yaml")["values"], data("enums/key_item.yaml")["values"]
    points, lines, desks, ships = [], [], [], []

    def at(x, north):
        return [round(float(x), 1), round(float(north), 1)]

    def point(kind, number, zone, x, height, north, **more):
        zone = zone if isinstance(zone, int) else zones[zone.lower()]
        points.append({"id": f"{kind}-{number}", "kind": kind, "zone": zone, "at": at(x, north), "z": round(float(height), 1)} | more)

    for m in re.finditer(r"\[\s*(\d+)\] = \{ group = (\d+), fee = (\d+), dest = " + SPOT + r" \}, -- (.*)", script("homepoint.lua")):
        if "DOESN'T" not in m[9]:
            point("home", m[1], m[8], *m.group(4, 5, 6), bit=int(m[1]), group=int(m[2]), cost=500 * int(m[3]), label="#" + m[9].rsplit("#", 1)[1].strip())

    for m in re.finditer(r"zoneId = xi\.zone\.(\w+),\s*group = (\d+),.*?groupIndex = (\d+),\s*posX = (.*?),\s*posY = (.*?),\s*posZ = (.*?),", script("teleports/survival_guide_map.lua"), re.S):
        bit = (int(m[2]) - 1) * 32 + int(m[3]) - 1
        point("guide", bit, m[1], *m.group(4, 5, 6), bit=bit)

    text = script("waypoint.lua")
    runes = [keys[name.lower()] for name in re.findall(r"xi\.keyItem\.(\w+_WARP_RUNE)", text)]
    for m in re.finditer(r"\[(\d+)\] = \{[^{]*?(\d+|nil), (?:\d+|nil), " + SPOT + r"(?:,\s*(\d+))?.*?\}, -- (.*)", text):
        number = int(m[1])
        if number == 100:
            point("waypoint", 100, m[7], *m.group(3, 4, 5), label="Lower Jeuno", free=True)
        elif 200 <= number < 300:
            point("rune", number, m[7], *m.group(3, 4, 5), key=runes[number - 200])
        elif number < 100 or number >= 300:
            point("waypoint", number, m[7], *m.group(3, 4, 5), label="Enigmatic Device" if number >= 300 else m[9].strip(), bit=int(m[8]))

    # The id keeps the server's number, because the player's marks use it; the bit is the game's own.
    for m in re.finditer(r"\[xi\.zone\.(\w+)\]\s*= \{ bit = (\d+), .*?dest = \{" + ",".join([NUMBER] * 5) + r"\}", script("maws.lua")):
        point("maw", m[2], int(m[7]), *m.group(3, 4, 5), other=zones[m[1].lower()], bit=MAWS.index(m[1].removesuffix("_S")))

    text = script("teleports.lua")
    single = {m[1]: m for m in re.finditer(r"\[ids\.(\w+)\]\s*= \{" + ",".join([NUMBER] * 5) + r"\}", text)}
    for name, label, crystal, spell, job, level, items, free in SPELLS:
        m = single[name]
        point("spell", name.lower(), int(m[6]), *m.group(2, 3, 4), label=label, **({"key": keys[crystal + "_gate_crystal"]} if crystal else {}),
              spell=spell, job=job, level=level, items=items, **({"no_key": free} if free else {}))
    for bit, (name, label) in enumerate(RUNIC, 1):
        m = single[name]
        point("runic", name.lower(), int(m[6]), *m.group(2, 3, 4), label=label, bit=bit)
    campaign = text.split("campaignDestinations =")[1].split("\n}")[0]
    for m in re.finditer(r"\[\s*(\d+)\] = \{" + ",".join([NUMBER] * 5) + r"\}", campaign):
        if not 15 <= int(m[1]) <= 17:       # the cities themselves
            point("campaign", m[1], int(m[6]), *m.group(2, 3, 4), bit=int(m[1]))

    regions = data("enums/region.yaml")["values"]
    fees = {m[1]: (int(m[2]), int(m[3])) for m in re.finditer(r"\[xi\.region\.(\w+)\]\s*= \{ zone = .*?lvl = (\d+), fee = (\d+)", script("conquest.lua"))}
    for m in re.finditer(r"\[xi\.region\.(\w+)\]\s*= \{" + ",".join([NUMBER] * 5) + r"\}", text.split("outpostDestinations =")[1].split("\n}")[0]):
        if m[1] != "TULIA":                 # not obtainable in the real game
            level, fee = fees[m[1]]
            point("outpost", m[1].lower(), int(m[6]), *m.group(2, 3, 4), level=level, cost=fee, bit=regions[m[1].lower()] + 5)

    seen = set()
    for m in re.finditer(r"\[\s*(\d+)\] = " + SPOT, script("unity.lua")):
        if m[6] not in seen:
            seen.add(m[6])
            gate = GATES.get(m[6].lower())
            point("unity", m[1], m[6], *m.group(2, 3, 4), **({"own": f"unity-gate-{gate}", "bit": gate} if gate else {"own": "unity"}))

    docks = {}
    for folder in sorted((source / "data/zones").iterdir()):
        if not (folder / "zone.yaml").exists() or folder.name not in zones:
            continue
        zone = data(f"zones/{folder.name}/zone.yaml")
        for line in (zone.get("zonelines") or {}).values():
            if line["to"] in zones and line["to"] != folder.name:
                lines.append([zones[folder.name], *at(line["from"][0], line["from"][2]), zones[line["to"]], *at(line["at"][0], line["at"][2]),
                              *(round(float(line[end][1]), 1) for end in ("from", "at"))])
        for name, run in ((zone.get("transport") or {}).get("runs") or {}).items():
            if "dock" in run:
                docks[name] = at(run["dock"][0], run["dock"][2]), round(float(run["dock"][1]), 1)
    for start, run, end, back, name, key in SHIPS:
        wait, ride = AIRSHIP if name == "Airship" else BOAT
        ships.append({"id": f"ship-{run}", "name": name, "from": zones[start], "at": docks[run][0], "z": docks[run][1],
                      "to": zones[end], "to_at": docks[back][0], "to_z": docks[back][1],
                      "wait": wait, "ride": ride} | ({"key": key} if key else {}))

    def person(zone, name):
        return next(n for n in data(f"zones/{zone}/npcs.yaml")["npcs"].values() if n.get("script") == name and "at" in n)

    for start, name, end, other, back in PORTALS:
        a, b = ([zones[zone], *(round(float(v), 1) for v in person(zone, who)["at"][:3])] for zone, who in ((start, name), (end, other)))
        for (here, x, height, north), (there, to_x, to_height, to_north) in ((a, b), (b, a))[:1 + back]:
            lines.append([here, x, north, there, to_x, to_north, height, to_height, name.replace("_", " ")])
    for kind, zone, name in DESKS:
        npc = person(zone, name)
        desks.append({"kind": kind, "zone": zones[zone], "at": at(npc["at"][0], npc["at"][2]), "z": round(float(npc["at"][1]), 1), "name": name.replace("_CA", ", C.A.").replace("_", " ")})

    # Which region a zone is in: the server names zones without underscores there.
    plain, areas = {name.replace("_", ""): number for name, number in zones.items()}, {}
    text = (source / "src/map/utils/zoneutils.cpp").read_text(encoding="utf8").split("auto GetCurrentRegion(")[1].split("\n}")[0]
    for cases, region in re.findall(r"((?:case xi::ZoneId::\w+:\s*)+)return xi::Region::(\w+);", text):
        if region in REGIONS:
            areas |= {plain[name.lower()]: REGIONS[region] for name in re.findall(r"ZoneId::(\w+)", cases)}
    used = {p["zone"] for p in points if p["kind"] in ("home", "guide", "outpost")}
    areas = {str(zone): areas[zone] for zone in sorted(areas) if zone in used}

    about = "Made by tools/build_travel.py from LandSandBoat, a server emulator. Positions are world x and north, z is the height (down); a zone line ends with both heights, and the name when it is a portal. Not checked in the game."
    rows = lambda items: "[\n" + ",\n".join("  " + json.dumps(i) for i in items) + "\n ]"
    Path(target).write_text("{\n" + f' "about": {json.dumps(about)},\n "points": {rows(points)},\n "desks": {rows(desks)},\n "ships": {rows(ships)},\n "lines": {rows(lines)},\n "regions": {json.dumps(areas)}\n' + "}\n", encoding="utf8")
    counts = {}
    for p in points:
        counts[p["kind"]] = counts.get(p["kind"], 0) + 1
    print(counts, len(lines), "zone lines")


if __name__ == "__main__":
    main(*sys.argv[1:])

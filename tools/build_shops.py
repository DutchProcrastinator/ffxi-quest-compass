#!/usr/bin/env python3
"""Make source/questcompass/shops.json, the NPCs that sell what a step asks you to bring, from a LandSandBoat
checkout (GPL-3.0).

  git clone --depth 1 --filter=blob:none --sparse https://github.com/LandSandBoat/server.git FOLDER
  git -C FOLDER sparse-checkout set data scripts

  python3 -B tools/build_shops.py FOLDER, then tools/build_data.py

In zones with more maps, the game's files say which one a shop is on: the game folder is found through
~/.config/quest-compass/config.json ({"drive_c": ...}).
"""
import json
import re
import sys
import tempfile
from pathlib import Path

import build_data
from questcompass import gamemaps

SOURCE = Path(__file__).resolve().parent.parent / "source"
NATIONS = {"SANDORIA": "San d'Oria", "BASTOK": "Bastok", "WINDURST": "Windurst"}
DAYS = {"FIRESDAY": "Firesday", "EARTHSDAY": "Earthsday", "WATERSDAY": "Watersday", "WINDSDAY": "Windsday",
        "ICEDAY": "Iceday", "LIGHTNINGDAY": "Lightningday", "LIGHTSDAY": "Lightsday", "DARKSDAY": "Darksday"}


def plain(name):
    return re.sub(r"\W", "", name.replace("_[S]", "_S")).lower()


def wanted():
    """{item id: every name the steps use for it}."""
    out = {}
    for file in (SOURCE / "quests").glob("*.json"):
        data = json.loads(file.read_text(encoding="utf8"))
        for row in data.get("bring", []) if isinstance(data, dict) else []:
            out.setdefault(row["item"], set()).add(row["name"])
    for steps in build_data.BRING.values():
        for _, _, items in steps:
            for item, name in items:
                out.setdefault(item, set()).add(name)
    return out


def sellers(server, items):
    """(zone folder, NPC, item id, note) for each item an NPC sells."""
    guild = (server / "scripts/data/guild_shops.lua").read_text(encoding="utf8")
    guilds = {m[1]: m[2] for m in re.finditer(r"^    \['(\w+)'\] =\n    \{(.*?)^    \},", guild, re.M | re.S)}
    for file in sorted(server.glob("scripts/zones/*/npcs/*.lua")):
        zone, npc = file.parts[-3], file.stem
        if zone.startswith(("Ship_", "Silver_Sea")):
            continue
        text = file.read_text(encoding="utf8")
        if "xi.guildShops" in text:
            shop = guilds.get(npc, "")
            hours = re.search(r"hours\s*=\s*\{\s*(\d+),\s*(\d+)", shop)
            closed = re.search(r"holiday\s*=\s*xi\.day\.(\w+)", shop)
            note = "guild shop"
            if hours:
                note += f", {int(hours[1]):02}:00 to {int(hours[2]):02}:00"
            if closed:
                note += f", closed on {DAYS[closed[1]]}"
            for name in re.findall(r"id = xi\.item\.(\w+)", shop):
                if name in items:
                    yield zone, npc, items[name], note
            continue
        if not re.search(r"xi\.(shop\.(general|nation)|besieged\.shop)\(", text):
            continue
        nation = re.search(r"xi\.shop\.nation\(player, \w+, xi\.nation\.(\w+)", text)
        for m in re.finditer(r"\{\s*xi\.item\.(\w+)\s*,\s*(\d+)([^}]*)\}", text):
            if m[1] not in items:
                continue
            note = f"{int(m[2]):,} gil"
            rank = re.match(r"\s*,\s*([12])\b", m[3])
            if nation and rank:
                note += f", only while {NATIONS[nation[1]]} ranks {'first' if rank[1] == '1' else 'first or second'}"
            if "astralCandescence = true" in m[3]:
                note += ", only while Al Zahbi holds the Astral Candescence"
            yield zone, npc, items[m[1]], note


def set_maps(rows):
    """Put "map" (0 the first) on the shops of zones with more maps."""
    config = json.loads((Path.home() / ".config/quest-compass/config.json").read_text(encoding="utf8"))
    drive = Path(config["drive_c"])
    maps = gamemaps.GameMaps(drive / gamemaps.GAME, drive / gamemaps.WINDOWER, tempfile.mkdtemp())
    for row in rows:
        numbers = [entry[0] for entry in maps.zones.get(row["zone"], [])]
        if len(numbers) < 2:
            continue
        x, north, height = row["world"]
        # Some stand a little above the ground, or below it. floor() counts the zone's maps from 0.
        found = (maps.floor(row["zone"], x, north, height + lift) for lift in (0, 3, -3))
        number = next((n for n in found if n is not None), None)
        if number is None:
            print("map not known:", row["zone"], row["label"])
        else:
            row["map"] = number


def main():
    server = Path(sys.argv[1])
    names = wanted()
    enum = (server / "scripts/enum/item.lua").read_text(encoding="utf8")
    items = {m[1]: int(m[2]) for m in re.finditer(r"^\s*(\w+)\s*=\s*(\d+)", enum, re.M) if int(m[2]) in names}
    ids = {plain(m[1]): int(m[2]) for m in re.finditer(r"^\s*(\w+)\s*=\s*(\d+)",
                                                       (server / "scripts/enum/zone.codegen.lua").read_text(encoding="utf8"), re.M)}
    folders = {plain(f.name): f for f in (server / "data/zones").iterdir()}
    out = {}
    for zone, npc, item, note in sellers(server, items):
        npcs = (folders[plain(zone)] / "npcs.yaml").read_text(encoding="utf8")
        found = re.search(rf"script:\s+{re.escape(npc)}\n(?:    .*\n)*?    at:\s+\[([^\]]+)\]", npcs)
        if not found:
            print("no position:", zone, npc)
            continue
        x, height, north = (float(v) for v in found[1].split(",")[:3])
        label = re.search(rf"script:\s+{re.escape(npc)}\n    display_name:\s+(.+)", npcs)
        label = label[1].strip("'\" ").replace("_", " ") if label else npc.replace("_", " ")
        for name in sorted(names[item]):
            out.setdefault(name, []).append({"zone": ids[plain(zone)], "spot": "shop-" + plain(npc), "label": label,
                                             "world": [round(x, 1), round(north, 1), round(height, 1)], "note": note})
    set_maps([row for found in out.values() for row in found])
    rows = ",\n".join(f"  {json.dumps(name)}: [\n" + ",\n".join(f"    {json.dumps(row)}" for row in out[name]) + "\n  ]"
                      for name in sorted(out))
    (SOURCE / "questcompass" / "shops.json").write_text(
        "{\n\"about\": \"Made by tools/build_shops.py from LandSandBoat, a server emulator: check in the game.\",\n"
        f"\"items\": {{\n{rows}\n}}}}\n", encoding="utf8")
    print(f"{len(out)} items sold, of {len(names)} asked for")


if __name__ == "__main__":
    main()

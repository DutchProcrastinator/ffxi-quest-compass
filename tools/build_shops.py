#!/usr/bin/env python3
"""Make questcompass/shops.json: the NPCs that sell what the steps ask for or name, which of those items can
be on the Auction House, and where its counters are. From a LandSandBoat checkout (GPL-3.0).

  git clone --depth 1 --filter=blob:none --sparse https://github.com/LandSandBoat/server.git FOLDER
  git -C FOLDER sparse-checkout set data scripts

  python3 -B tools/build_shops.py FOLDER (then companion/tools/build_data.py)

Item names come from Windower's list, and in zones with more maps the game's files say which one a shop is
on: the game folder is found through
~/.config/quest-compass/config.json ({"drive_c": ...}).
"""
import json
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from questcompass import gamemaps, patches, wiki                                  # noqa: E402
NATIONS = {"SANDORIA": "San d'Oria", "BASTOK": "Bastok", "WINDURST": "Windurst"}
DAYS = {"FIRESDAY": "Firesday", "EARTHSDAY": "Earthsday", "WATERSDAY": "Watersday", "WINDSDAY": "Windsday",
        "ICEDAY": "Iceday", "LIGHTNINGDAY": "Lightningday", "LIGHTSDAY": "Lightsday", "DARKSDAY": "Darksday"}


def plain(name):
    return re.sub(r"\W", "", name.replace("_[S]", "_S")).lower()


def zone_key(name):
    """A zone's name in scripts, data/zones and data/enums/zone.yaml alike."""
    return re.sub(r"[\W_]", "", name).lower()


def game_folder():
    return Path(json.loads((Path.home() / ".config/quest-compass/config.json").read_text(encoding="utf8"))["drive_c"])


def item_names():
    """{item id: its short and full name}, from Windower's list."""
    text = (game_folder() / gamemaps.WINDOWER / "res/items.lua").read_text(encoding="utf8")
    found = re.finditer(r'\[(\d+)\] = \{id=\d+,en="((?:[^"\\]|\\.)*)",ja="(?:[^"\\]|\\.)*",enl="((?:[^"\\]|\\.)*)"', text)
    return {int(m[1]): [m[2].replace("\\", ""), m[3].replace("\\", "")] for m in found}


def wanted(items):
    """{item id: every name the steps use for it}: what they ask you to bring, hand over or hold, and the items
    they name that are a link. items: server_items()."""
    out, texts, known_names = {}, [], item_names()
    for file in (ROOT / "quests").glob("*.json"):
        data = json.loads(file.read_text(encoding="utf8"))
        if not isinstance(data, dict) or "steps" not in data:
            continue
        rows = patches.bring(data | {"id": file.stem})
        rows += [need for step in data["steps"] for one in step.get("talk", []) for need in one.get("needs", [])]
        for row in rows:
            out.setdefault(row["item"], set()).add(row["name"])
        texts += [step.get(key, "") for step in data["steps"] for key in ("title", "head", "note", "text")]
        # Items a step only checks that you hold: by the names its texts use, as written there.
        said = "\n".join(texts[-4 * len(data["steps"]):])
        for test in (test for step in data["steps"] for test in step.get("done", []) if "item" in test):
            for name in known_names.get(test["item"], []):
                if found := re.search(rf"(?<![\w']){re.escape(name)}(?!\w)", said, re.I):
                    out.setdefault(test["item"], set()).add(found[0])
    text = "\n".join(texts)
    terms = set(wiki.TERMS)
    for number, names in known_names.items():
        # A scroll has the name of its spell: "Sneak" in a text is not the item.
        if number in items and "scroll" not in items[number]["flags"]:
            for name in names:
                if name in terms and re.search(rf"(?<![\w']){re.escape(name)}(?!\w)", text):
                    out.setdefault(number, set()).add(name)
    return out


def server_items(server):
    """{item id: {"key": its name in scripts, "auction": can it be listed, "flags": [...]}}."""
    out = {}
    for block in re.split(r"^  (?=\w+:$)", (server / "data/items.yaml").read_text(encoding="utf8"), flags=re.M)[1:]:
        number = re.search(r"^    id:\s+(\d+)", block, re.M)
        if not number:
            continue
        flags = re.search(r"^    flags:\s+\[([^\]]*)\]", block, re.M)
        flags = [f.strip() for f in flags[1].split(",")] if flags else []
        auction = re.search(r"^    auction:\s+(\w+)", block, re.M)
        out[int(number[1])] = {"key": block.split(":", 1)[0].upper(), "flags": flags,
                               "auction": bool(auction) and auction[1] != "none" and "no_auction" not in flags}
    return out


def counters(server, ids, folders):
    """One Auction Counter for each zone that has them."""
    for folder in sorted(folders.values()):
        if not (folder / "npcs.yaml").exists() or zone_key(folder.name) not in ids:
            continue
        found = re.findall(r"display_name:\s+Auction Counter\n(?:    .*\n)*?    at:\s+\[([^\]]+)\]",
                           (folder / "npcs.yaml").read_text(encoding="utf8"))
        if found:
            x, height, north = (float(v) for v in found[len(found) // 2].split(",")[:3])
            yield {"zone": ids[zone_key(folder.name)], "spot": "auction-counter", "label": "Auction Counter",
                   "world": [round(x, 1), round(north, 1), round(height, 1)]}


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
    drive = game_folder()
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
    known = server_items(server)
    names = wanted(known)
    items = {known[number]["key"]: number for number in names if number in known}
    zones = (server / "data/enums/zone.yaml").read_text(encoding="utf8").split("\nvalues:", 1)[1]
    ids = {zone_key(m[1]): int(m[2]) for m in re.finditer(r"^  (\w+):\s+(\d+)", zones, re.M)}
    folders = {zone_key(f.name): f for f in (server / "data/zones").iterdir()}
    out = {}
    for zone, npc, item, note in sellers(server, items):
        npcs = (folders[zone_key(zone)] / "npcs.yaml").read_text(encoding="utf8")
        found = re.search(rf"script:\s+{re.escape(npc)}\n(?:    .*\n)*?    at:\s+\[([^\]]+)\]", npcs)
        if not found:
            print("no position:", zone, npc)
            continue
        x, height, north = (float(v) for v in found[1].split(",")[:3])
        label = re.search(rf"script:\s+{re.escape(npc)}\n    display_name:\s+(.+)", npcs)
        label = label[1].strip("'\" ").replace("_", " ") if label else npc.replace("_", " ")
        for name in sorted(names[item]):
            out.setdefault(name, []).append({"zone": ids[zone_key(zone)], "spot": "shop-" + plain(npc), "label": label,
                                             "world": [round(x, 1), round(north, 1), round(height, 1)], "note": note})
    listed = sorted({name for number, used in names.items() if number in known and known[number]["auction"] for name in used})
    at = list(counters(server, ids, folders))
    set_maps([row for found in out.values() for row in found] + at)
    rows = ",\n".join(f"  {json.dumps(name)}: [\n" + ",\n".join(f"    {json.dumps(row)}" for row in out[name]) + "\n  ]"
                      for name in sorted(out))
    (ROOT / "questcompass" / "shops.json").write_text(
        "{\n\"about\": \"Made by tools/build_shops.py from LandSandBoat, a server emulator: check in the game.\",\n"
        f"\"items\": {{\n{rows}\n}},\n\"auction\": {json.dumps(listed)},\n"
        "\"counters\": [\n" + ",\n".join(f"  {json.dumps(row)}" for row in at) + "\n]}\n", encoding="utf8")
    print(f"{len(out)} items sold and {len(listed)} listed on the Auction House, of {len(names)} asked for")


if __name__ == "__main__":
    main()

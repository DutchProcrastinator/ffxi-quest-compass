#!/usr/bin/env python3
"""Make source/questcompass/maps.json, where each of the game's maps is bought or obtained, for the Upgrades page.

  python3 -B tools/build_maps.py SERVER [WIKI], then tools/build_data.py

SERVER is a LandSandBoat checkout (see source/tools/build_shops.py), for where the NPCs stand. WIKI is the folder of the local copy
of BG Wiki (source/tools/search_wiki.py), for who sells which map and for what. Only those facts are taken, no text.
The maps' names and the zones' come from Windower, found through ~/.config/quest-compass/config.json.
"""
import json
import re
import sys
from pathlib import Path

import build_data

sys.path.insert(0, str(build_data.SOURCE / "tools"))
import build_shops                                                                # noqa: E402
import search_wiki                                                                # noqa: E402

# Maps that are not bought, in words of our own: (zone, NPC or None, how).
OTHER = {
    "map of adoulin": ("Western Adoulin", "Brenton", "from a mission, Seekers of Adoulin 1-5"),
    "map of abdh. isle-purgonorgo": ("Abdhaljs Isle-Purgonorgo", None, "given at your first Brenner match there"),
    "map of dio. abdhaljs-ghelsba": ("Diorama Abdhaljs-Ghelsba", None, "given at your first Ballista match there"),
    "map of promyvion - holla": ("Promyvion - Holla", None, "trade a Teal Memosphere to the ??? at M-8"),
    "map of promyvion - dem": ("Promyvion - Dem", None, "trade a Beryl Memosphere to the ??? at J-9"),
    "map of promyvion - mea": ("Promyvion - Mea", None, "trade an Indigo Memosphere to the ??? at H-4"),
    "map of promyvion - vahzl": ("Promyvion - Vahzl", None, "trade a White Memosphere to the ??? at D-8"),
    "map of the chocobo circuit": ("Chocobo Circuit", None, "from a ??? at H-9 or H-10"),
}
INSTALLED = "Frontier Station must have been established"
INSTANCE = re.compile(r"\{\{Key Item Acquisition Instance\s*\n(.*?)\n\s*\}\}", re.S)


def unlinked(text):
    return re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", text).replace("'''", "").strip()


def sellers(wikitext):
    """(zone, NPC, price) for each place the page's map is bought."""
    for body in INSTANCE.findall(wikitext):
        fields = dict(re.findall(r"\|\s*(npcname|zone|cost)\s*=((?:(?!\|\s*\w+\s*=)[^\n])*)", body))
        cost = unlinked(fields.get("cost", ""))
        price = re.match(r"([\d,]+)\s*(Gil|Cruor|Bayld|Silt)\b", cost, re.I)
        if not price:
            continue
        number = int(price[1].replace(",", ""))
        note = f"{number:,} {price[2].lower()}" if number else "free"
        if INSTALLED in cost:
            note += ", once its Frontier Station is there"
        yield unlinked(fields["zone"]).split(" (")[0], unlinked(fields["npcname"]), note


def main():
    server = Path(sys.argv[1])
    wiki = Path(sys.argv[2]) if len(sys.argv) > 2 else search_wiki.FOLDER
    drive = Path(json.loads((Path.home() / ".config/quest-compass/config.json").read_text(encoding="utf8"))["drive_c"])
    res = drive / "Windower4" / "res"
    maps = [m[1].replace('\\"', '"') for m in re.finditer(
        r'en="((?:[^"\\]|\\.)*)",[^}]*category="Magical Maps"', (res / "key_items.lua").read_text(encoding="utf8"))]
    zones = {build_shops.plain(m[2]): int(m[1]) for m in re.finditer(
        r'\{id=(\d+),en="((?:[^"\\]|\\.)*)"', (res / "zones.lua").read_text(encoding="utf8"))}
    folders = {build_shops.plain(f.name).replace("_", ""): f for f in (server / "data/zones").iterdir()}
    pages = {page["title"].lower(): page["wikitext"] for page in search_wiki.pages(wiki)}

    def place(zone, npc, note):
        npc = npc and npc.split(" (")[0]
        if build_shops.plain(zone) not in zones:
            print("no such zone:", zone, npc)
            return None
        row = {"zone": zones[build_shops.plain(zone)], "note": note}
        if not npc:
            return row
        file = folders.get(build_shops.plain(zone).replace("_", ""), Path()) / "npcs.yaml"
        text = file.read_text(encoding="utf8") if file.is_file() else ""
        for block in re.split(r"\n(?=  \S)", text):
            names = re.findall(r"(?:script|display_name):\s+(.+)", block)
            at = re.search(r"\bat:\s+\[([^\]]+)\]", block)
            if at and build_shops.plain(npc) in (build_shops.plain(n) for n in names):
                x, height, north = (float(v) for v in at[1].split(",")[:3])
                return row | {"spot": "map-" + build_shops.plain(npc), "label": npc,
                              "world": [round(x, 1), round(north, 1), round(height, 1)]}
        print("no position:", zone, npc)
        return row

    out = {}
    for name in maps:
        key = name.replace("\u266a", "").lower()
        if key in OTHER:
            found = [OTHER[key]]
        else:
            found = list(sellers(pages.get(key, "")))
        if found:
            out[key] = [row for one in found if (row := place(*one))]
        else:
            print("no source:", name)
    build_shops.set_maps([row for found in out.values() for row in found if "world" in row])
    rows = ",\n".join(f"  {json.dumps(name)}: [\n" + ",\n".join(f"    {json.dumps(row)}" for row in out[name]) + "\n  ]"
                      for name in sorted(out))
    (build_data.SOURCE / "questcompass" / "maps.json").write_text(
        "{\n\"about\": \"Made by tools/build_maps.py: who sells each map (BG Wiki) and where they stand (LandSandBoat, "
        f"a server emulator). Check in the game.\",\n\"maps\": {{\n{rows}\n}}}}\n", encoding="utf8")
    print(f"{len(out)} maps with a source, of {len(maps)}")


if __name__ == "__main__":
    main()

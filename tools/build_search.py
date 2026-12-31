#!/usr/bin/env python3
"""Make quests/search.json, where every monster and person of the game is, from a LandSandBoat checkout (GPL-3.0).

  git clone --depth 1 --filter=blob:none --sparse https://github.com/LandSandBoat/server.git FOLDER
  git -C FOLDER sparse-checkout set data
  python3 -I tools/build_search.py FOLDER quests/search.json [WIKI]

Needs PyYAML. WIKI: folder with the local copy of BG Wiki (see AGENTS.md); used are its page titles, for the right spelling
(the server writes KuJhu for Ku'Jhu) and to know which names have a page, and which pages are of a Notorious Monster. It is an emulator: places can differ from the real game.
"""
import gzip
import json
import os
import re
import sys
from multiprocessing import Pool
from pathlib import Path

import yaml

LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
NAME = re.compile(r"(?!Door|Test)[A-Z][a-z]+(?:[-' ][A-Z]?[a-z]+)*(?:, [A-Z]\.[A-Z]\.)?")      # how a name looks that is no door or leftover
UNPLACED = [0, 0, 0], [1, 1, 1]         # where the server puts what a script or a fishing rod brings up


def key(name):
    return "".join(c for c in name.lower() if c.isalnum())


def middle(points):
    """[x, north, height] in the middle of an area, in whole yalms."""
    return [round((min(axis) + max(axis)) / 2) for axis in (list(zip(*points))[i] for i in (0, 2, 1))]


def read(path, part):
    return (yaml.load(path.read_text(encoding="utf8"), LOADER) or {}).get(part) or {} if path.exists() else {}


def wiki_titles(folder):
    """{letters of the title: title}. Pages in the wiki's own spaces are left out."""
    out = {}
    for name in ("bg-wiki.jsonl.gz", "bg-wiki-categories.jsonl.gz"):
        with gzip.open(Path(folder) / name, "rt", encoding="utf8") as file:
            for line in file:
                title = json.loads(line)["title"]
                if ":" not in title and "/" not in title:
                    out.setdefault(key(title), title)
    return out


def notorious(folder, names):
    """Which of these monsters BG Wiki calls a Notorious Monster: by the page's category, or the class in its description."""
    found = set()
    with gzip.open(Path(folder) / "bg-wiki.jsonl.gz", "rt", encoding="utf8") as file:
        for line in file:
            page = json.loads(line)
            if "Notorious Monster" in page.get("categories", []) or re.search(r"\{\{Adversary Description[^}]*\|Class=NM\b", page.get("wikitext", "")):
                found.add(key(page["title"]))
    return sorted(name for name in names if key(name) in found)


TOWNS = {80, 87, 94}        # San d'Oria, Bastok and Windurst [S], where monsters only come with a Campaign battle


def campaign(folder, monsters):
    """Which of these monsters only appear in a Campaign battle: BG Wiki says so or names a town [S] as their zone,
    or they have a place in such a town."""
    names = {key(name): name for name in monsters}
    found = {name for name, zones in monsters.items() if any(len(zones.get(town, zones.get(str(town), []))) > 2 for town in TOWNS)}
    with gzip.open(Path(folder) / "bg-wiki.jsonl.gz", "rt", encoding="utf8") as file:
        for line in file:
            page = json.loads(line)
            name = names.get(key(page["title"]))
            if not name:
                continue
            text = page.get("wikitext", "")
            if ({"Campaign", "Campaign Battle NPCs", "Shadowreign NPCs"} & set(page.get("categories", []))
                    or re.search(r"Spawns during \[\[Campaign", text)
                    or re.search(r"\|\s*Zone\s*=\s*(\[\[)?(Southern San d'Oria|Bastok Markets|Windurst Waters) \(S\)", text)):
                found.add(name)
    return sorted(found)


def read_zone(path):
    """({monster: {zone: levels and places}}, {person: {zone: places}}) of one zone's folder."""
    monsters, people = {}, {}
    templates, regions = read(path / "mobs.yaml", "templates"), read(path / "regions.yaml", "regions")
    for number, spawn in read(path / "mobs.yaml", "spawns").items():
        template = templates.get(spawn.get("template"), {})
        name = (template.get("display_name") or spawn.get("script") or spawn["template"]).replace("_", " ")
        chosen = spawn.get("region", [])
        areas = [regions[r]["poly"] for r in (chosen if isinstance(chosen, list) else [chosen])] or ([[spawn["at"][:3]]] if "at" in spawn else [])
        place = monsters.setdefault(name, {}).setdefault(number >> 12 & 0xFFF, {"levels": [], "at": set()})      # a number holds its zone
        found = {tuple(middle(area)) for area in areas if area[0] not in UNPLACED}
        if found and not place["at"]:
            place["levels"] = []        # those of spawns without a place are often made up
        if found or not place["at"]:
            place["levels"] += spawn.get("level", [])
        place["at"] |= found
    for number, person in read(path / "npcs.yaml", "npcs").items():
        if person.get("display_name") and person.get("at", [0, 0, 0])[:3] not in UNPLACED:
            people.setdefault(re.sub(r" #\d+$", "", person["display_name"]), {}).setdefault(number >> 12 & 0xFFF, set()).add(tuple(middle([person["at"][:3]])))
    return monsters, people


def main(folder, target, wiki="~/.local/share/bg-wiki"):
    titles = wiki_titles(Path(wiki).expanduser())
    monsters, people = {}, {}
    with Pool(min(6, os.cpu_count() or 1)) as pool:
        for found in pool.imap(read_zone, sorted(Path(folder, "data/zones").iterdir())):
            for whole, part in zip((monsters, people), found):
                for name, zones in part.items():
                    whole.setdefault(name, {}).update(zones)

    pageless = set()

    def named(found, add):
        """The same with the wiki's spelling. Without a page, only what looks like a name and has a place."""
        out = {}
        for name, zones in sorted(found.items()):
            title = titles.get(key(name)) if key(name) else None
            if not title and not (NAME.fullmatch(name) and any(z["at"] if isinstance(z, dict) else z for z in zones.values())):
                continue
            if not title:
                pageless.add(name)
            for zone, value in zones.items():
                add(out.setdefault(title or name, {}), zone, value)
        return out

    def add_monster(zones, zone, place):
        low, high, *at = zones.get(zone, [0, 0])
        levels = [n for n in (low, high, *place["levels"]) if n]
        zones[zone] = [min(levels, default=0), max(levels, default=0), *sorted({*map(tuple, at), *place["at"]})]

    def add_person(zones, zone, at):
        zones[zone] = sorted({*map(tuple, zones.get(zone, [])), *at})

    monsters, people = named(monsters, add_monster), named(people, add_person)

    nms = notorious(Path(wiki).expanduser(), monsters)
    battle = campaign(Path(wiki).expanduser(), monsters)

    def lines(found):
        return "{\n" + ",\n".join(f"{json.dumps(name)}:{json.dumps(zones, separators=(',', ':'))}" for name, zones in sorted(found.items())) + "\n}"
    about = ("Made by tools/build_search.py from LandSandBoat, a server emulator. Not checked in the game. Monsters: per zone the lowest and "
             "highest level (0: not known), then the places as [x, north, height]; none when a script brings it up. People: per zone the places. "
             "pageless: names without a page on BG Wiki. notorious: monsters BG Wiki calls Notorious Monsters. "
             "campaign: monsters that only appear in a Campaign battle.")
    Path(target).write_text(f'{{"about": {json.dumps(about)},\n"monsters": {lines(monsters)},\n"people": {lines(people)},\n'
                            f'"pageless": {json.dumps(sorted(pageless), separators=(",", ":"))},\n'
                            f'"notorious": {json.dumps(nms, separators=(",", ":"))},\n'
                            f'"campaign": {json.dumps(battle, separators=(",", ":"))}}}\n', encoding="utf8")
    print(f"{len(monsters)} monsters, {len(people)} people, {len(pageless)} names without a page, {len(nms)} notorious, {Path(target).stat().st_size // 1024} KB")


if __name__ == "__main__":
    main(*sys.argv[1:])

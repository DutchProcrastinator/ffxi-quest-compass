#!/usr/bin/env python3
"""Make quests/spawns.json, where the monsters with a needed drop appear, from a LandSandBoat checkout (GPL-3.0).

  git clone --depth 1 --filter=blob:none --sparse https://github.com/LandSandBoat/server.git FOLDER
  git -C FOLDER sparse-checkout set data
  python3 -I tools/build_spawns.py FOLDER quests/spawns.json

Needs PyYAML. It is an emulator: places can differ from the real game. A zone counts when the monster drops the item there.
"""
import json
import sys
from pathlib import Path

import yaml

LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
# Link in the guide's texts: the server's names for the monster, and the item it is wanted for.
WANTED = {"Decrepit Gnole": (["Decrepit_Gnole"], "gnole_claw"),
          "Fusty Gnole": (["Fusty_Gnole"], "gnole_claw"),
          "Lobison": (["Lobison", "Lobison_Large"], "gnole_claw"),
          "Wandering Saplings": (["Wandering_Sapling", "Wandering_Sapling_past"], "cernunnos_bulb")}


def middle(points):
    """[x, north, height] in the middle of an area."""
    return [round((min(axis) + max(axis)) / 2, 1) for axis in (list(zip(*points))[i] for i in (0, 2, 1))]


def main(folder, target):
    out = {name: [] for name in WANTED}
    for path in sorted(Path(folder, "data/zones").glob("*/mobs.yaml")):
        text = path.read_text(encoding="utf8")
        if not any(f"  {n}:\n" in text and item in text for names, item in WANTED.values() for n in names):
            continue
        data = yaml.load(text, LOADER)
        regions = path.with_name("regions.yaml")
        regions = yaml.load(regions.read_text(encoding="utf8"), LOADER)["regions"] if regions.exists() else {}
        for name, (templates, item) in WANTED.items():
            drops = {t for t in templates if item in {d.get("item") for d in data["templates"].get(t, {}).get("loot", {}).get("drops", [])}}
            spots, levels, zone = [], [], None
            for number, spawn in data["spawns"].items():
                if spawn.get("template") not in drops:
                    continue
                area = regions[spawn["region"]]["poly"] if "region" in spawn else [spawn["at"][:3]] if "at" in spawn else None
                if area:
                    spots.append(middle(area))
                    levels += spawn["level"]
                    zone = number >> 12 & 0xFFF      # a monster's number holds its zone
            if spots:
                out[name].append({"zone": zone, "level": [min(levels), max(levels)], "at": spots})
    missing = [name for name, found in out.items() if not found]
    if missing:
        sys.exit(f"Not found: {', '.join(missing)}")
    lines = [f' {json.dumps(name)}: [\n  ' + ",\n  ".join(json.dumps(z) for z in found) + "]" for name, found in out.items()]
    Path(target).write_text("{\n" + ",\n".join(lines) + "\n}\n", encoding="utf8")
    for name, found in out.items():
        print(name, [(z["zone"], z["level"], len(z["at"])) for z in found])


main(*sys.argv[1:])

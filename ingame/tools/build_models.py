"""Makes the row models of questcompanion/guide.db and questcompass/models.json, the model each monster looks like, from a LandSandBoat checkout (GPL-3.0):

  git clone --depth 1 --filter=blob:none --sparse https://github.com/LandSandBoat/server.git FOLDER
  git -C FOLDER sparse-checkout set data/zones
  python3 -I tools/build_models.py FOLDER

Needs PyYAML. The names are those of quest-compass's quests/search.json. Monsters built from equipment parts, as
people are, have no single model and are left out."""
import collections
import json
import sys
from pathlib import Path

import yaml

import database

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT.parent / "questcompass" / "models.json"     # the app's copy
LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)


def key(name):
    return "".join(c for c in name.lower() if c.isalnum())


def look(entry):
    return ((entry.get("attributes") or {}).get("render") or {}).get("look")


def main(folder):
    search = json.loads((ROOT.parent / "quests" / "search.json").read_text(encoding="utf8"))
    names = {key(name): name for name in search["monsters"]}
    seen = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))     # name -> zone -> model -> spawns
    for path in sorted(Path(folder, "data/zones").glob("*/mobs.yaml")):
        data = yaml.load(path.read_text(encoding="utf8"), LOADER) or {}
        templates = data.get("templates") or {}
        for number, spawn in (data.get("spawns") or {}).items():
            template = templates.get(spawn.get("template")) or {}
            called = (template.get("display_name") or spawn.get("script") or spawn["template"]).replace("_", " ")
            found = look(spawn) or look(template)
            if key(called) in names and found and found.get("type") == "standard" and found.get("model"):
                seen[names[key(called)]][number >> 12 & 0xFFF][found["model"]] += 1     # a number holds its zone
    lines, app = [], {}
    for name, zones in sorted(seen.items()):
        usual = sum(zones.values(), collections.Counter()).most_common(1)[0][0]
        others = [(zone, models.most_common(1)[0][0]) for zone, models in sorted(zones.items())]
        app[name] = [usual, {str(zone): model for zone, model in others if model != usual}]
        others = ",".join(f"[{zone}]={model}" for zone, model in others if model != usual)
        lines.append(f"[{json.dumps(name, ensure_ascii=False)}]={{{usual}{',' if others else ''}{others}}},")
    database.put(database.GUIDE, {"models": (
        "-- Made by tools/build_models.py from LandSandBoat (GPL-3.0), a server emulator. Do not edit.\n"
        "-- Per monster the number of its usual model, and by zone where it differs.\n"
        "return {\n" + "\n".join(lines) + "\n}\n")})
    APP.write_text(json.dumps(app, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf8")
    print(f"{len(lines)} of {len(names)} monsters have a model")


if __name__ == "__main__":
    main(sys.argv[1])

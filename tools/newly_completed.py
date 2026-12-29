#!/usr/bin/env python3
"""Lists quests and missions completed in the game since the last look that are still marked unchecked.

    tools/newly_completed.py            list them
    tools/newly_completed.py --seen     remember what is completed now, after the list was handled

Reads the installed app's config and the add-on's progress file (Linux). What was already seen is kept
per character in the app's state folder, outside the repository."""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from questcompass import setup                                  # noqa: E402
from questcompass.controller import ADDON_DATA, load, save      # noqa: E402
from questcompass.gamemaps import GameMaps                      # noqa: E402
from questcompass.guide import Guide                            # noqa: E402


def folder(variable, default):
    return Path(os.environ.get(variable) or Path.home() / default) / "quest-compass"


def main():
    install = setup.installed(load(folder("XDG_CONFIG_HOME", ".config") / "config.json"))
    if not install:
        sys.exit("The app has no game folder on this computer.")
    progress = load(install[1] / ADDON_DATA / "progress.json")
    if not progress.get("quests"):
        sys.exit("The add-on has written no quest logs yet.")
    maps = GameMaps(*install, folder("XDG_CACHE_HOME", ".cache"), None)
    guide = Guide(ROOT / "quests", maps.zones, maps.names)
    done = {q["id"] for q in guide.quests if guide.completed(q, progress)}

    path = folder("XDG_STATE_HOME", ".local/state") / "completed-seen.json"
    seen, character = load(path), str(progress.get("character"))
    if "--seen" in sys.argv[1:]:
        seen[character] = sorted(done | set(seen.get(character, ())))
        save(path, seen)
    elif character not in seen:
        print("Nothing to compare with for this character yet: run with --seen.")
    else:
        new = [i for i in sorted(done - set(seen[character])) if not guide.by_id[i].get("checked", True)]
        print("\n".join(f"quests/{i}.json" for i in new) or "Nothing new.")


if __name__ == "__main__":
    main()

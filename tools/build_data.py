"""Makes questcompanion/db/ and questcompanion/bg-wiki/ from the sibling project quest-compass: python3 tools/build_data.py

The order of the story, the expansions and the teleporter list come from quest-compass's own code."""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT.parent / "quest-compass"
sys.path.insert(0, str(SOURCE))

from questcompass import wiki                                                         # noqa: E402
from questcompass.guide import CAMPAIGNS, DEFAULT_CAMPAIGN, EXPANSIONS, NATIONS, Guide, series_of    # noqa: E402

CHUNK = 50      # quests per file, so only a small part is loaded at a time


def lua(value):
    if value is None:
        return "nil"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return repr(value)
    if isinstance(value, str):
        return '"' + value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\r", "") + '"'
    if isinstance(value, dict):
        return "{" + ",".join(f"[{lua(k)}]={lua(v)}" for k, v in value.items() if v is not None) + "}"
    return "{" + ",".join(map(lua, value)) + "}"


def write(path, value, header):
    path.write_text(f"-- {header}\n-- Made by tools/build_data.py; don't edit.\nreturn {lua(value)}\n", encoding="utf8")


def main():
    guide = Guide(SOURCE / "quests", {}, {})
    ways = guide.ways
    ways.zone_name = lambda zone: "{%d}" % zone     # the add-on puts in the game's own name
    db, words = ROOT / "questcompanion" / "db", ROOT / "questcompanion" / "bg-wiki"
    for folder in (db, words):
        shutil.rmtree(folder, ignore_errors=True)
        folder.mkdir(parents=True)

    campaign_of = {q: name for name, line in CAMPAIGNS.items() for q in line}
    order = {q["id"]: q["order"] for q in guide.quests}
    for name, line in CAMPAIGNS.items():        # another nation's line takes the places of Bastok's
        for ours, theirs in zip(CAMPAIGNS[DEFAULT_CAMPAIGN], line):
            if ours in order and theirs in order:
                order[theirs] = guide.by_id[ours]["order"]
    quests = sorted(guide.quests, key=lambda q: (order[q["id"]], q["id"]))

    index, steps, texts = [], [], []
    licence, pages = wiki.texts(SOURCE / "bg-wiki")
    for number, quest in enumerate(quests):
        series = series_of(quest)
        now, over = quest["current"], quest.get("completed", {})
        mission = "mission" in quest
        index.append({"id": quest["id"], "name": quest["name"], "label": quest["label"], "exp": guide.expansion(quest),
                      "nation": series if series in NATIONS else None, "campaign": campaign_of.get(quest["id"]),
                      "steps": len(quest["steps"]), "stub": quest.get("stub") or None,
                      # Where the game's quest logs say how far you are, see lib/story.lua.
                      "series": series if mission else None, "mission": quest.get("mission"), "next": quest.get("next"),
                      "open": quest.get("open") or None, "finale": quest.get("finale") or None, "log": None if mission else now["log"], "bit": now.get("bit"),
                      "done_log": over.get("log"), "done_bit": over.get("bit"),
                      "requires": guide.plain[quest["id"]][1] or None,        # as written: for Bastok's campaign
                      "url": wiki.url(quest.get("page", quest["name"]))})
        steps.append({"about": quest["about"] + ("" if quest.get("checked", True) else " Not checked in the game yet."),
                      "finished": quest["finished"],
                      "bring": [{"name": b["name"], "item": b["item"], "until": b["until"]} for b in quest.get("bring", [])],
                      "steps": [{"title": s["title"], "note": s["note"], "head": s["head"], "text": s["text"], "zone": s.get("zone"),
                                 "spot": s.get("spot"), "wait": s.get("wait", {}).get("day"),
                                 "done": s["done"], "any_order": s.get("any_order"), "after": s.get("after")} for s in quest["steps"]]})
        page = pages.get(quest["id"])
        texts.append(page and {"page": page["page"], "url": wiki.url(page["page"]), "changed": page["changed"] or None,
                               "steps": page["steps"]})

    write(db / "quests.lua", index, "Every quest and mission in story order, from quest-compass (GPL-3.0-or-later).")
    for first in range(0, len(quests), CHUNK):
        number = first // CHUNK + 1
        write(db / f"steps{number}.lua", steps[first:first + CHUNK], "Quest steps from quest-compass (GPL-3.0-or-later).")
        write(words / f"words{number}.lua", {i + 1: t for i, t in enumerate(texts[first:first + CHUNK]) if t},
              f"Text from BG Wiki (https://www.bg-wiki.com), {licence['name']}, {licence.get('url', '')}. Not GPL.")

    spots = {int(zone): {name: {"world": s["world"][:2], "map": s.get("map", 0) + 1, "label": s["label"]}
                         for name, s in place["spots"].items()}
             for zone, place in json.loads((SOURCE / "quests" / "places.json").read_text(encoding="utf8"))["zones"].items()}
    write(db / "places.lua", spots, "Places the steps point at, from quest-compass (GPL-3.0-or-later; positions from LandSandBoat).")

    listing = ways.listing({}, {})
    write(db / "ports.lua", {
        "expansions": [{"id": i, "name": name, "short": short} for i, name, short, _ in EXPANSIONS],
        "groups": [{"kind": g["kind"], "name": g["name"], "about": g["about"],
                    "rows": [{"id": r["id"], "name": r["name"]} for r in g["rows"]]} for g in listing["groups"]],
        "homes": [{"name": name, "id": i} for name, i in listing["homes"]],
    }, "Teleporters and expansions, from quest-compass (GPL-3.0-or-later; positions from LandSandBoat).")

    (words / "README.md").write_text(
        "# Text from BG Wiki\n\nThe `words*.lua` files hold text from [BG Wiki](https://www.bg-wiki.com), copied by "
        f"Quest Compass,\nunder [{licence['name']}]({licence.get('url', '')}). Credit is BG Wiki and its editors; each entry\n"
        "names its page and says what was changed. They are **not** under this project's GPL: noncommercial use only,\n"
        "and share alike. Delete this folder to have the add-on without them.\n", encoding="utf8")
    print(f"{len(quests)} quests, {sum(map(lambda t: bool(t), texts))} with BG Wiki text")


if __name__ == "__main__":
    main()

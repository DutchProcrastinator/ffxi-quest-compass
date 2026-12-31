"""Makes the row uses of questcompanion/bg-wiki/words.db: what quests and upgrades ask for each item, for the Upgrades page's list of
items not to sell. From BG Wiki's "used in quests" tables and quest headers, and from the guide's own Bring lines.

    python3 tools/build_uses.py [FOLDER]      FOLDER holds bg-wiki.jsonl.gz, by default ~/.local/share/bg-wiki
"""
import gzip
import json
import re
import sys
from pathlib import Path

import database
from build_data import ROOT, SOURCE, lua
from questcompass import patches

# The usage tables' types that are a quest or mission, and those that are an upgrade. Left out: monsters,
# battlefields, events, gardening and such. A table without a type mostly lists quests.
QUESTS = {"", "q", "quest", "m", "mission"}
UPGRADES = {"u", "upgrade", "magian", "trials", "aug", "c"}
# What the wiki has no table or link for.
EXTRA = {"Imperial Bronze Piece": "Mog Locker lease", "Imperial Mythril Piece": "Mog Locker",
         "Imperial Gold Piece": "Mog Locker", "Carbon Fishing Rod": "Songbirds in a Snowstorm",
         "Elixir Tank": "The Truth Lies Hid", "Sowilo Claymore": "Forging New Bonds"}


def plain(name):
    return re.sub(r"[^a-z0-9]", "", name.lower())


def templates(text, name):
    """Each {{name ...}} in the text, with the templates inside it."""
    for found in re.finditer(r"\{\{" + name + r"\s*(?=[|}\n])", text):
        depth = 0
        for brace in re.finditer(r"\{\{|\}\}", text[found.start():]):
            depth += 1 if brace.group() == "{{" else -1
            if not depth:
                yield text[found.start():found.start() + brace.end()]
                break


def title(value):
    """The words shown for a Name field."""
    value = value.split("{{!}}")[-1]
    value = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", value)
    value = re.sub(r"\{\{[^{}]*\}\}|<[^>]*>|'{2,}|[\[\]{}]", "", value)
    return value.split("|")[0].strip()


def wiki_uses(pages):
    """(item, what asks for it, whether that is an upgrade) triples."""
    for page, text in pages:
        for table in templates(text, "Item Quest Usage Table"):
            kind = re.search(r"\|\s*Type\s*=[ \t]*(\w*)", table)
            kind = kind.group(1).lower() if kind else ""
            if kind not in QUESTS | UPGRADES:
                continue
            for entry in templates(table, "Item Quest Usage"):
                name = re.search(r"\|\s*Name\s*=[ \t]*([^\n]*)", entry)
                if name and title(name.group(1)):
                    yield page, title(name.group(1)), kind in UPGRADES
        for header in templates(text, "Quest Header"):
            needs = re.search(r"\|\s*Item Reqs\s*=(.*?)(?=\n\s*\||\n?\}\}\s*$)", header, re.S)
            if not needs:
                continue
            # A link straight after {{KI}} is a key item: you can't sell those.
            for found in re.finditer(r"(\{\{KI\}\}\s*)?\[\[([^\]|#:]+)[\]|]", needs.group(1)):
                if not found.group(1):
                    yield found.group(2).strip(), page, False


def write_shared(out):
    """The same as source/bg-wiki/items/uses.json, for quest-compass."""
    rows = ",\n".join(f"  {json.dumps(item, ensure_ascii=False)}: {json.dumps(found, ensure_ascii=False)}" for item, found in out.items())
    path = SOURCE / "bg-wiki" / "items" / "uses.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text('{\n"about": "From BG Wiki (https://www.bg-wiki.com), CC BY-NC-SA 3.0, changed: only item and quest names. Not GPL. '
                    'Made by quest-companion\'s tools/build_uses.py.",\n"items": {\n' + rows + "\n}\n}\n", encoding="utf8")


def main(folder):
    quests = {}
    for path in sorted((SOURCE / "quests").glob("*.json")):
        quest = json.loads(path.read_text(encoding="utf8"))
        if isinstance(quest, dict) and "steps" in quest:
            quests[path.stem] = {**quest, "id": path.stem}
    by_name = {}
    for id, quest in quests.items():
        by_name.setdefault(plain(quest.get("page") or quest["name"]), id)
        by_name.setdefault(plain(quest["name"]), id)

    uses = {}

    def add(item, what, upgrade=False):
        id = by_name.get(plain(what))
        found = uses.setdefault(plain(item), {})
        # What the guide has as a quest is one. So is what any source calls a quest.
        one = found.setdefault(id or plain(what), [quests[id]["name"] if id else what, id or upgrade])
        if not id and not upgrade:
            one[1] = False

    for id, quest in quests.items():
        for entry in patches.bring(quest):
            add(entry["name"], quest.get("page") or quest["name"])
    with gzip.open(folder / "bg-wiki.jsonl.gz", "rt", encoding="utf8") as dump:
        pages = ((page["title"], page["wikitext"]) for page in map(json.loads, dump))
        for item, what, upgrade in wiki_uses(pages):
            add(item, what, upgrade)
    for item, what in EXTRA.items():
        add(item, what, what.startswith("Mog Locker"))

    # An entry is {name} or {name, quest id} for a quest or mission, {name, true} for an upgrade.
    out = {item: [[v for v in one if v] for one in found.values()] for item, found in sorted(uses.items()) if item}
    write_shared(out)
    database.put(database.WORDS, {"uses": "-- From BG Wiki (https://www.bg-wiki.com), CC BY-NC-SA 3.0, changed: only item and quest names. Not GPL.\n"
                    f"-- Made by tools/build_uses.py; don't edit.\nreturn {lua(out)}\n"})
    print(f"{len(out)} items")


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else Path.home() / ".local/share/bg-wiki"))

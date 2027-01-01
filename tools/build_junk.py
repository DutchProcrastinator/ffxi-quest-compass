#!/usr/bin/env python3
"""Make questcompass/junk.json, the items nothing is known to use, for the inventory page's "sell or drop" list, from
a LandSandBoat checkout (GPL-3.0) and the local BG Wiki.

    python3 -B tools/build_junk.py SERVER [FOLDER]

SERVER holds LandSandBoat's sql/ and scripts/ (also in its container image, under /server). FOLDER holds
bg-wiki.jsonl.gz, by default ~/.local/share/bg-wiki.

A dropped item is gone, so an item is only listed when every check finds nothing: a plain item (no gear, food,
scroll or furnishing), not Rare or Ex, in no recipe or desynthesis, in no server script (trades, rewards, shops),
and with a BG Wiki page that shows no use for it. What quests and upgrades ask for (bg-wiki/items/uses.json) is
checked again when the page is shown.
"""
import gzip
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEXT = r"'(?:[^'\\]|\\.|'')*'"
ITEM = re.compile(rf"^INSERT INTO `item_basic` VALUES \((\d+),\d+,({TEXT}),{TEXT},{TEXT},([^,]+),\d+,([^,]+),[^,]+,(\d+)\);", re.M)
RECIPE = re.compile(r"^INSERT INTO `synth_recipes` VALUES \((?:\d+,){11}((?:\d+,){10})", re.M)    # crystals and ingredients
# Anywhere on the page: a usage table's entry, or words for a use in crafting, trading or upgrading.
USED = re.compile(r"\{\{\s*(Item Quest Usage\b|Synth|Recipe|Desynth|Magian)|used (in|for|to|as)\b|can be (traded|exchanged|stored)|"
                  r"trade[ds]? (it|this|to)\b|required (for|to)\b|\|\s*Used\s*In\s*=\s*\S|"
                  r"\|\s*type\s*=\s*Quest Item|\|\s*ah listing\s*=\s*(Pet Items|Ninja Tools|Ammunition|Cards)|chocobo|"
                  r"appraise|monstrosity|mog bonanza|"
                  r"Item Desynth|Item Synergy|synerg|ingredient|\|\s*type\s*=\s*redeem", re.I)


def plain(name):
    return re.sub(r"[^a-z0-9]", "", name.lower())


def candidates(server):
    """{item number: (name, what a shop pays)} for the items the server's data gives no use."""
    ingredients = {int(number) for row in RECIPE.findall((server / "sql/synth_recipes.sql").read_text(encoding="utf8"))
                   for number in row.split(",") if number}
    enum = dict((name, int(number)) for name, number in re.findall(
        r"^\s*(\w+)\s*=\s*(\d+),", (server / "scripts/enum/item.lua").read_text(encoding="utf8"), re.M))
    scripted = set()
    for path in (server / "scripts").rglob("*.lua"):
        if "enum" not in path.parts:
            scripted.update(enum.get(name) for name in re.findall(r"xi\.item\.(\w+)", path.read_text(encoding="utf8", errors="replace")))
    found = {}
    for number, name, kind, flags, price in ITEM.findall((server / "sql/item_basic.sql").read_text(encoding="utf8")):
        number = int(number)
        if (kind.strip() == "@GENERAL_TYPE" and not re.search("FLAG_EX|FLAG_RARE|FLAG_GM_ONLY", flags)
                and number not in ingredients and number not in scripted
                and "???" not in name and "unidentified" not in name):
            found[number] = name.strip("'"), 0 if "FLAG_NOSALE" in flags else int(price)
    return found


def main(server, folder):
    found = candidates(server)
    names = {plain(name.replace("\\", "")): number for number, (name, _) in found.items()}
    # The server spells a name out ("chunk_of_copper_ore"); the wiki's page is the short name.
    pages = {}
    with gzip.open(folder / "bg-wiki.jsonl.gz", "rt", encoding="utf8") as dump:
        for page in map(json.loads, dump):
            text, title = page["wikitext"], plain(page["title"])
            number = names.get(title)
            if number is None:
                inside = [n for short, n in names.items() if short.endswith("of" + title)]
                number = inside[0] if len(inside) == 1 else None
            if number is not None:
                pages.setdefault(number, []).append(text)
    out = {str(n): found[n][1] for n in sorted(pages) if not any(USED.search(t) for t in pages[n])}
    rows = ",\n".join(f'  "{number}": {price}' for number, price in out.items())
    (ROOT / "questcompass/junk.json").write_text(
        '{\n"about": "Items nothing is known to use: {item: what a shop pays, 0 for none}. From LandSandBoat (GPL-3.0), '
        'checked against BG Wiki. Made by tools/build_junk.py; don\'t edit.",\n"items": {\n' + rows + "\n}\n}\n", encoding="utf8")
    print(f"{len(found)} without a use on the server, {len(pages)} with a wiki page, {len(out)} listed")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2] if len(sys.argv) > 2 else Path.home() / ".local/share/bg-wiki"))

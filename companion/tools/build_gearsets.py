"""Makes the gear sets of the Upgrades page from BG Wiki's "All Jobs Gear Sets" pages: bg-wiki/items/gearsets.json for the app
and the rows gear_<job> of questcompanion/bg-wiki/words.db for the add-on.

    python3 companion/tools/build_gearsets.py [FOLDER]      FOLDER holds bg-wiki.jsonl.gz, by default ~/.local/share/bg-wiki
"""
import gzip
import json
import re
import sys
from pathlib import Path

import database
from build_data import ROOT, SOURCE, lua
from build_uses import templates, title

PAGES = "All Jobs Gear Sets/"
JOBS = {"Warrior": "WAR", "Monk": "MNK", "White Mage": "WHM", "Black Mage": "BLM", "Red Mage": "RDM", "Thief": "THF",
        "Paladin": "PLD", "Dark Knight": "DRK", "Beastmaster": "BST", "Bard": "BRD", "Ranger": "RNG", "Samurai": "SAM",
        "Ninja": "NIN", "Dragoon": "DRG", "Summoner": "SMN", "Blue Mage": "BLU", "Corsair": "COR", "Puppetmaster": "PUP",
        "Dancer": "DNC", "Scholar": "SCH", "Geomancer": "GEO", "Rune Fencer": "RUN"}
SLOTS = ("Main", "Sub", "Range", "Ammo", "Head", "Neck", "Ear1", "Ear2", "Body", "Hands", "Ring1", "Ring2", "Back", "Waist",
         "Legs", "Feet")


def fields(template):
    """{field: value} of a template's own lines."""
    return {key: value.strip() for key, value in re.findall(r"^\s*\|\s*([\w ]+?)\s*=[ \t]*([^\n]*)", template, re.M)}


def words(value):
    """A field as plain words: links without their address, footnote stars and markup gone."""
    value = re.sub(r"\[\[(?:[^\]|]*\|)?\*\]\]", "", value)
    value = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", value)
    return " ".join(re.sub(r"<[^>]*>|'{2,}|\{\{[^{}]*\}\}", " ", value).split())


def note(group):
    """The Equipment Set Notes, which may run over several lines."""
    found = re.search(r"\|\s*Equipment Set Notes\s*=(.*?)(?=\n\s*\|[\w ]+=|\n?\s*\}\}\s*$)", group, re.S)
    return " · ".join(filter(None, map(words, found.group(1).split("\n")))) if found else ""


def gear_sets(text):
    """[[name, variant, note, [item]]] of a page."""
    out = []
    for group in templates(text, r"\s*Guide Equipment Set"):
        name = re.search(r"\|\s*Set Name\s*=[ \t]*([^\n]*)", group)
        for one in templates(group, r"\s*Equipment Set"):
            got = fields(one)
            items = []
            for slot in SLOTS:
                item = title(got.get(slot, ""))
                if item:
                    augment = words(got.get(f"{slot}Aug", ""))
                    items.append(f"{item} ({augment})" if augment else item)
            if items:
                out.append([words(name.group(1)) if name else "Set", words(got.get("CaptionTop", "")), note(group), items])
    return out


def main(folder):
    jobs = {}
    with gzip.open(folder / "bg-wiki.jsonl.gz", "rt", encoding="utf8") as dump:
        for page in map(json.loads, dump):
            job = JOBS.get(page["title"].removeprefix(PAGES)) if page["title"].startswith(PAGES) else None
            if job:
                jobs[job] = {"page": page["title"], "sets": gear_sets(page["wikitext"])}
    about = ("From BG Wiki (https://www.bg-wiki.com), CC BY-NC-SA 3.0, changed: only set names, their notes and item names. "
             "Calculated by Kastra and others. Not GPL.")
    rows = ",\n".join(f"  {json.dumps(job)}: {json.dumps(jobs[job], ensure_ascii=False)}" for job in sorted(jobs))
    path = SOURCE / "bg-wiki" / "items" / "gearsets.json"
    path.write_text(f'{{\n"about": {json.dumps(about + " Made by companion/tools/build_gearsets.py.")},\n"jobs": {{\n{rows}\n}}\n}}\n',
                    encoding="utf8")
    database.put(database.WORDS, {f"gear_{job}": f"-- {about}\n-- Made by tools/build_gearsets.py; don't edit.\nreturn {lua(found)}\n"
                                  for job, found in jobs.items()})
    print(f"{len(jobs)} jobs, {sum(len(j['sets']) for j in jobs.values())} sets")


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else Path.home() / ".local/share/bg-wiki"))

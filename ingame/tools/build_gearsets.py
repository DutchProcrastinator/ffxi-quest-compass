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
from build_uses import plain, templates, title
from questcompass.guide import Guide

PAGES = "All Jobs Gear Sets/"
JOBS = {"Warrior": "WAR", "Monk": "MNK", "White Mage": "WHM", "Black Mage": "BLM", "Red Mage": "RDM", "Thief": "THF",
        "Paladin": "PLD", "Dark Knight": "DRK", "Beastmaster": "BST", "Bard": "BRD", "Ranger": "RNG", "Samurai": "SAM",
        "Ninja": "NIN", "Dragoon": "DRG", "Summoner": "SMN", "Blue Mage": "BLU", "Corsair": "COR", "Puppetmaster": "PUP",
        "Dancer": "DNC", "Scholar": "SCH", "Geomancer": "GEO", "Rune Fencer": "RUN"}
SLOTS = ("Main", "Sub", "Range", "Ammo", "Head", "Neck", "Ear1", "Ear2", "Body", "Hands", "Ring1", "Ring2", "Back", "Waist",
         "Legs", "Feet")
# Names the sets still use for what the game has renamed since (July 2025).
RENAMED = {"Arc. Bracca +4": "Arc. Braccae +4", "Plun. Poulaines +5": "Plun. Poulaines +4"}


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
                item = RENAMED.get(item, item)
                if item:
                    augment = words(got.get(f"{slot}Aug", ""))
                    items.append(f"{item} ({augment})" if augment else item)
            if items:
                out.append([words(name.group(1)) if name else "Set", words(got.get("CaptionTop", "")), note(group), items])
    return out


def item_name(item):
    """Without what is in brackets: a weapon's stage or a cape's augment."""
    return re.sub(r" \(.*\)$", "", item)


def field(template, name):
    """A field's words, which may run over several lines."""
    found = re.search(r"\|[ \t]*" + name + r"[ \t]*=(.*?)(?=\n[ \t]*\|[ \t]*[\w ]+=|\n?[ \t]*\}\}\s*$)", template, re.S)
    if not found:
        return ""
    value = re.sub(r"\[\[[^\]|]*\{\{!\}\}", "[[", found.group(1)).replace("{{!}}", "|").replace("{{KI}}", "")
    return words(re.sub(r"<br ?/?>|\n\*?", " ", value))


def shorten(text, most=220):
    return text if len(text) <= most else text[:most].rsplit(" ", 1)[0] + " …"


class Known:
    """The people, monsters and quests the guide can lead to."""
    def __init__(self):
        guide = Guide(SOURCE / "quests", {}, {})
        data = json.loads((SOURCE / "quests" / "search.json").read_text(encoding="utf8"))
        self.found = {"person": {plain(n): (n, z) for n, z in data["people"].items()},
                      "monster": {plain(n): (n, z) for n, z in data["monsters"].items()}}
        self.quests = {}
        for quest in guide.quests:
            for name in (quest.get("page"), quest["name"]):
                if name:
                    self.quests.setdefault(plain(name), quest["id"])

    def place(self, kind, name, zone):
        """(kind, name, zone) to show it with, or (None, None, None). zone: the wiki's name of one, which the
        app and the add-on match with the game's."""
        found = self.found[kind].get(plain(name))
        if not found:
            return None, None, None
        return kind, found[0], zone


def where(value):
    """A Zone field's zones and the positions written with them, each as its words."""
    return [words(part.split("{{!}}")[-1]) for part in value.split("{{mi}}")]


def sources(text, known):
    """[[what it is, the wiki's notes, kind, key, zone name]] of an item's page; kind "" when the guide can't lead there."""
    out = []

    def add(said, note="", kind=None, key=None, zone=None):
        entry = [said, shorten(note), kind or "", key or "", zone or ""]
        if entry not in out:
            out.append(entry)

    for template, label in (("Item NPC", "NPC"), ("Item Monster(?: 2)?", "Monster")):
        for one in templates(text, r"\s*" + template):
            name = field(one, f"{label} Name")
            raw = re.search(r"\|[ \t]*Zone[ \t]*=[ \t]*([^\n]*)", one)
            zones = where(raw.group(1)) if raw else []
            zone = re.sub(r"\s*\(.*$", "", zones[0]) if zones else ""
            at = field(one, "position")
            place = ", ".join(filter(None, zones)) + (f" ({at})" if at and len(zones) == 1 else "")
            if name:
                add(f"{label}: {name}" + (f", {place}" if place else ""), field(one, "Notes"),
                    *known.place("person" if label == "NPC" else "monster", name, zone))
    for one in templates(text, r"\s*Item Quest Reward"):
        name = field(one, "Name")
        quest = known.quests.get(plain(name))
        if name:
            add(f"Quest or mission: {name}", field(one, "Notes"), "quest" if quest else None, quest)
    for one in templates(text, r"\s*Item Instance"):
        name, zone, entry = field(one, "Battle Name"), field(one, "Zone"), field(one, "Entry Item")
        add("Battle: " + ", ".join(filter(None, [name, zone])), f"Entry: {entry}" if entry else "")
    for one in templates(text, r"\s*Item Synth"):
        craft, level = field(one, "Craft Name"), field(one, "Craft Level")
        recipe = re.findall(r"^\*[ \t]*\[\[(?:[^\]|]*\|)?([^\]]+)\]\]", one.split("NQ")[0], re.M)
        if craft:
            add(f"Crafted: {craft} {level}".strip(), "From " + ", ".join(recipe) if recipe else "")
    if next(templates(text, r"\s*Item Synergy"), None):
        add("Made with synergy")
    return out[:6]


def main(folder):
    jobs, pages = {}, {}
    with gzip.open(folder / "bg-wiki.jsonl.gz", "rt", encoding="utf8") as dump:
        for page in map(json.loads, dump):
            pages[page["title"].lower()] = page["wikitext"]
            job = JOBS.get(page["title"].removeprefix(PAGES)) if page["title"].startswith(PAGES) else None
            if job:
                jobs[job] = {"page": page["title"], "sets": gear_sets(page["wikitext"])}
    known, came = Known(), {}
    for item in sorted({item_name(i) for job in jobs.values() for *_, items in job["sets"] for i in items}):
        text = pages.get(item.lower(), "")
        moved = re.match(r"#redirect\s*\[\[([^\]#|]+)", text, re.I)
        if moved:
            text = pages.get(moved.group(1).strip().lower(), "")
        found = sources(text, known)
        if found:
            came[item] = found
    about = ("From BG Wiki (https://www.bg-wiki.com), CC BY-NC-SA 3.0, changed: set names, their notes, item names and, shortened, "
             "where the items come from. Sets calculated by Kastra and others. Not GPL.")
    rows = ",\n".join(f"  {json.dumps(job)}: {json.dumps(jobs[job], ensure_ascii=False)}" for job in sorted(jobs))
    path = SOURCE / "bg-wiki" / "items" / "gearsets.json"
    froms = ",\n".join(f"  {json.dumps(item, ensure_ascii=False)}: {json.dumps(found, ensure_ascii=False)}" for item, found in came.items())
    path.write_text(f'{{\n"about": {json.dumps(about + " Made by companion/tools/build_gearsets.py.")},\n"jobs": {{\n{rows}\n}},\n'
                    f'"from": {{\n{froms}\n}}\n}}\n', encoding="utf8")
    for found in jobs.values():
        names = {item_name(i) for *_, items in found["sets"] for i in items}
        found["from"] = {name: came[name] for name in sorted(names) if name in came}
    database.put(database.WORDS, {f"gear_{job}": f"-- {about}\n-- Made by tools/build_gearsets.py; don't edit.\nreturn {lua(found)}\n"
                                  for job, found in jobs.items()})
    print(f"{len(jobs)} jobs, {sum(len(j['sets']) for j in jobs.values())} sets, {len(came)} items with a source")


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else Path.home() / ".local/share/bg-wiki"))

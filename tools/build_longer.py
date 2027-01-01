#!/usr/bin/env python3
"""Make questcompass/longer.json: longer names in the guide's texts that hold a link name, so the short one is not
linked inside them ("Walnut" in "Walnut Door", "Twitherym" in "Twitherym Wings").

    tools/build_longer.py [WIKI FOLDER]

The longer names are BG Wiki's page titles (the local copy, see AGENTS.md), also with a plural s, and the monsters
and people of quests/search.json. Run it again after adding a quest, a wiki text or a link name.
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
from questcompass.guide import Guide  # noqa: E402
from search_wiki import FOLDER, pages  # noqa: E402

# Places that neither source has a name for.
MORE = ["Lion Springs", "Lion Spring's"]
# The files in quests/ and bg-wiki/ whose strings are not shown as text.
NOT_TEXT = {"search.json", "travel.json", "roads.json", "walks.json", "spawns.json", "licence.json"}
# What can follow a link name without making it something else: a qualifier, an upgraded item's +1, and a mission's
# number after its series' name.
SAME = re.compile(r"(?: \([^)]*\)| \+\d| Missions? \d.*)$")
TITLE = re.compile(r"(?:Lady|President) ")       # before a name, still the same person
CALLED = re.compile(r"(?:(?:mission|quest)s?(?: is| called)?,?|Next is) $", re.I)       # as in ui/app.js


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for one in value.values():
            yield from strings(one)
    elif isinstance(value, list):
        for one in value:
            yield from strings(one)


def texts():
    for folder in ("quests", "bg-wiki", "bg-wiki/items"):
        for file in sorted((ROOT / folder).glob("*.json")):
            if file.name not in NOT_TEXT:
                for text in strings(json.loads(file.read_text(encoding="utf8"))):
                    yield text.replace("(S)", "[S]")


def longer(texts, names, quests, titles):
    """The longer names as the texts write them. names: the links, quests: {name: {"strict": ...}}, titles: all longer names."""
    every = dict.fromkeys(sorted({*names, *quests}, key=len, reverse=True))
    pattern = re.compile(r"(?<![\w'])(" + "|".join(map(re.escape, every)) + r")(?!\w| \[S\])")
    starts = defaultdict(list)      # first word of a link name: the names
    for name in every:
        if word := re.search(r"\w+", name):
            starts[word.group()].append(name)
    holding = defaultdict(set)      # link name: (a title that holds it, where in the title)
    for title in titles:
        title = title.replace("(S)", "[S]")
        if "/" in title or SAME.sub("", title) in every.keys() - {title}:      # two names in one, or a link name's own
            continue
        for word in re.finditer(r"(?<![\w'])\w+", title):
            for name in starts.get(word.group(), ()):
                at = word.start() - name.find(word.group())
                if at >= 0 and title.startswith(name, at) and not re.match(r"\w", title[at + len(name):]):
                    before, after = title[:at], title[at + len(name):]
                    # "Amchuchu's Laboratory" still names Amchuchu.
                    if (before + after).strip('"') and not after.startswith("'s ") and not TITLE.fullmatch(before):
                        holding[name].add((title, at))
    found = set()
    for text in texts:
        for match in pattern.finditer(text):
            name = match.group(1)
            quest = quests.get(name)
            if name not in names and quest["strict"] and not CALLED.search(text[:match.start()]):
                continue
            for title, at in holding.get(name, ()):
                start = match.start() - at
                if start >= 0 and text.startswith(title, start):
                    # A title that is a link itself counts in the plural: "Twitherym Wings".
                    whole = re.compile(r"s?(?![\w'])").match(text, start + len(title))
                    if whole and text[start:whole.end()] not in every:
                        found.add(text[start:whole.end()])
    return sorted(found)


def main():
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else FOLDER
    guide = Guide(ROOT / "quests", {}, {})
    search = json.loads((ROOT / "quests" / "search.json").read_text(encoding="utf8"))
    titles = {page["title"] for page in pages(folder) if str(page["ns"]) == "0"}
    titles |= {*search["monsters"], *search["people"], *MORE}
    found = longer(texts(), set(guide.links), guide.quest_links, titles)
    about = "Made by tools/build_longer.py: longer names (BG Wiki titles, LandSandBoat) that no short link is made inside."
    (ROOT / "questcompass" / "longer.json").write_text(
        json.dumps({"about": about, "names": found}, ensure_ascii=False, indent=0) + "\n", encoding="utf8")
    print(len(found), "longer names")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Make bg-wiki/<quest>.json: BG Wiki's words for each step, from the pages in the Windower add-on Chronicle.

    tools/build_wiki.py CHRONICLE_FOLDER            write the files
    tools/build_wiki.py CHRONICLE_FOLDER --lines    print the numbered lines of every page, to fill in PICK

BG Wiki refuses automated reading. Chronicle (https://github.com/jintawk/ffxi-chronicle) carries its walkthroughs
with every visible word kept; only its markup is taken out here. The words stay under BG Wiki's licence, see bg-wiki/README.md.
"""
import argparse
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# quest: (number of lines on the page, [the lines for each step, as "3-5 8"])
PICK = {
    "cavernous-maws": (11, ["1-10"]),
    "the-fighting-fourth": (9, ["1-3", "4", "5", "6", "7"]),
    "better-part-of-valor": (13, ["1-2", "3", "4-6", "7-8 10-11", "9", "12"]),
    "fires-of-discontent": (15, ["1-2", "3-4", "5", "6", "7-8", "9", "10", "11 13-14"]),
    "back-to-the-beginning": (56, ["53-55"]),       # the rest is about the quests before it
    "cait-sith": (6, ["1-5"]),
    "light-in-the-darkness": (19, ["1-3", "4", "5-6", "5-6", "7-9", "10-12", "13-18"]),
    "burden-of-suspicion": (13, ["1-2", "3", "4-8", "9-12"]),
    "the-queen-of-the-dance": (6, ["1-3", "4", "5"]),
    "while-the-cat-is-away": (4, ["1-3"]),
    "a-timeswept-butterfly": (16, ["1-2 4-15"]),
    "purple-the-new-black": (16, ["1 7-12", "2-5 14-15"]),
    "storm-on-the-horizon": (10, ["", "1-2", "3", "4-5", "6-9"]),
    "fire-in-the-hole": (20, ["1", "2-3", "4-14", "15", "16", "17 19"]),
    "in-the-name-of-the-father": (7, ["1-6"]),
    "dancers-in-distress": (15, ["2", "3-4", "5-12 14"]),
    "daughter-of-a-knight": (22, ["2-4", "5", "6-7", "8-11", "12-14", "15-16", "17-18", "19-21"]),
}


def clean(text):
    """The visible words of a line: {n:Name|Page|1} is Name, {@k} is an icon."""
    text = re.sub(r"\{@[^{}]*\}\s*", "", text).replace("{br}", "\n")
    while (new := re.sub(r"\{(?:c=)?\w+:([^{}|]*)(?:\|[^{}]*)?\}", r"\1", text)) != text:
        text = new
    return re.sub(r"\*\*(.+?)\*\*", r"\1", re.sub(r"__(.+?)__", r"\1", text)).strip()


def lines(body):
    """[(depth, words)]. Depth 0 is a paragraph or heading, 1 and up a list."""
    out = []
    for line in body.splitlines():
        mark, words = re.match(r"([:*#]+(?= |\*? ))?(.*)", line).groups()
        if words := clean(re.sub(r"^(=\d |\\)", "", words)):
            out.append((sum(c in "*#" for c in mark or "") + (mark or "").count(":"), words))
    return out


def chosen(spec):
    for part in spec.split():
        first, _, last = part.partition("-")
        yield from range(int(first), int(last or first) + 1)


def passage(found, spec):
    """The chosen lines as text, the list's shape kept with bullets."""
    numbers = list(chosen(spec))
    top = min((found[n][0] for n in numbers if found[n][0]), default=0)
    return "\n".join("\u2003" * max(0, found[n][0] - top) + ("• " if found[n][0] else "") + found[n][1] for n in numbers)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("chronicle", type=Path)
    parser.add_argument("--lines", action="store_true")
    options = parser.parse_args()
    for file in sorted((ROOT / "quests").glob("*.json")):
        quest = json.loads(file.read_text(encoding="utf8"))
        if "steps" not in quest:
            continue
        place = f"missions/wotg/{quest['mission']}" if "mission" in quest else f"quests/wotg/{quest['current']['bit']}"
        source = (options.chronicle / "pages" / f"{place}.lua").read_text(encoding="utf8")
        page = re.search(r"^    page = '(.*)',$", source, re.M)[1].replace("\\'", "'")
        found = lines(re.search(r"body = \[(=*)\[\n(.*?)\]\1\]", source, re.S)[2])
        if options.lines:
            print(f"\n## {file.stem}: {page}\n   steps: {[s['title'] for s in quest['steps']]}")
            print("\n".join(f"{n:3} {'  ' * depth}{words}" for n, (depth, words) in enumerate(found)))
            continue
        count, specs = PICK[file.stem]
        if len(found) != count or len(specs) != len(quest["steps"]):
            raise SystemExit(f"{file.stem}: the page has {len(found)} lines, not {count}. Check PICK with --lines.")
        out = {"page": page, "taken": date.today().isoformat(), "changed": "split over the steps, shortened", "steps": [passage(found, s) for s in specs]}
        (ROOT / "bg-wiki" / file.name).write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf8")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""tools/build_skills.py SKILLS_YAML

Writes questcompass/skills.json: per combat and magic skill the rank of each job, and per rank the cap at every level.
SKILLS_YAML is data/skills.yaml of LandSandBoat's server (branch base).
"""
import json
import re
import sys
from pathlib import Path

# The server's names where Windower's differ.
NAMES = {"parry": "Parrying", "string_instrument": "Stringed Instrument", "hand_to_hand": "Hand-to-Hand"}
RANK = re.compile(r"^    (\w+):\s*\{(.*)\}\s*$")
CAP = re.compile(r"^    (\d+):\s*\{(.*)\}\s*$")
PAIR = re.compile(r"(\w+):\s*(\w+)")


def read(text):
    ranks, caps = {}, {}
    for line in text.splitlines():
        cap, rank = CAP.match(line), RANK.match(line)
        if cap:
            for letter, value in PAIR.findall(cap[2]):
                caps.setdefault(letter, []).append(int(value))
        elif rank:
            name = NAMES.get(rank[1], rank[1].replace("_", " ").title())
            ranks[name] = {job.upper(): letter for job, letter in PAIR.findall(rank[2])}
    return {"ranks": ranks, "caps": caps}


def main():
    table = read(Path(sys.argv[1]).read_text(encoding="utf8"))
    short = {letter for letter, values in table["caps"].items() if len(values) != 99}
    used = {letter for jobs in table["ranks"].values() for letter in jobs.values()}
    if short or used - table["caps"].keys() or not table["ranks"]:
        sys.exit("The file is not as expected.")
    target = Path(__file__).resolve().parent.parent / "questcompass/skills.json"
    target.write_text(json.dumps(table, separators=(",", ":")) + "\n", encoding="utf8")
    print(f"{target.name}: {len(table['ranks'])} skills")


if __name__ == "__main__":
    main()

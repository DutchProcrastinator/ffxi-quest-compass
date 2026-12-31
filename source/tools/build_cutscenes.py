#!/usr/bin/env python3
"""Give quest steps the event number of their cutscene, for the reading time, from a LandSandBoat checkout.

  python3 -B tools/build_cutscenes.py FOLDER       FOLDER as for tools/check_quest.py

A step gets "cutscene": "zone:number" only when the script leaves one answer: the event that finishes the quest, the one
that starts it, the one that gives the step's key item or item, or the only event of the person or thing the step names.
The event is one of the step's zone, or one that plays on walking from there into another zone.
It is not a test: the step is ticked as before. Numbers already there are kept. A stub is one step for the whole quest, so it gets one of its scenes.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

from check_quest import LEAVE, ROOT, Check, Server

COMPLETES = r"(?:quest|mission):complete\(|complete(?:Quest|Mission)\("
BEGINS = r"(?:quest|mission):begin\("
CALLS = r"(?:[eE]vent|[cC]utscene)\w*\(\s*(\d+)"


def block(text, start):
    """The table that opens at or after start, braces matched; "" when the value there isn't a table."""
    opening = re.compile(r"\s*\{").match(text, start)
    if not opening:
        return ""
    depth = 0
    for found in re.compile(r"[{}]").finditer(text, opening.start()):
        depth += 1 if found[0] == "{" else -1
        if not depth:
            return text[opening.end():found.start()]
    return ""


def read_script(script, zones):
    """({(zone, event): what runs when it ends}, {(zone, person): events they start})."""
    numbers = {name.upper(): number for number, name in zones.items()}
    ends, people = {}, {}
    for found in re.finditer(r"\[xi\.zone\.(\w+)\]\s*=", script):
        zone, part = numbers.get(found[1]), block(script, found.end())
        for finish in re.finditer(r"onEventFinish\s*=", part):
            entries = re.split(r"^\s*\[(\d+)\]\s*=", block(part, finish.end()), flags=re.M)
            for number, body in zip(entries[1::2], entries[2::2]):
                ends[zone, int(number)] = ends.get((zone, int(number)), "") + body
        for person in re.finditer(r"\[\s*'([^']+)'\s*\]\s*=", part):
            value = block(part, person.end()) or part[person.end():].partition("\n")[0]
            people.setdefault((zone, person[1]), set()).update(map(int, re.findall(CALLS, value)))
    return ends, people


def entries(script, zones):
    """{(zone, event): zones you walk in from that start it}."""
    numbers = {name.upper(): number for number, name in zones.items()}
    out = {}
    for found in re.finditer(r"\[xi\.zone\.(\w+)\]\s*=", script):
        zone, part = numbers.get(found[1]), block(script, found.end())
        for arrival in re.finditer(r"^([ \t]*)onZoneIn\s*=(.*?)^\1(?:end\b|\})", part, re.M | re.S):
            for condition, number in re.findall(r"\bif\b((?:(?!\bthen\b).)*)\bthen\s+return\s+(\d+)", arrival[2], re.S):
                for name in re.findall(r"prevZone\s*==\s*xi\.zone\.(\w+)", condition):
                    out.setdefault((zone, int(number)), set()).add(numbers.get(name))
    return out


def words(text):
    return f" {' '.join(re.findall(r'[a-z0-9]+', text.lower().replace(chr(39), '')))} "


def gives(body, test):
    """Whether the handler gives what the test asks for."""
    kind, value = test
    if kind == "key_item":
        return bool(re.search(rf"(?:giveKeyItem|addKeyItem)\([^)]*\bxi\.keyItem\.{value}\b", body))
    return bool(re.search(rf"(?:giveItem|addItem)\([^)]*\bxi\.item\.{value}\b", body))


def zones_of(step):
    return {zone for zone, _ in step.get("places", [])} | ({step["zone"]} if "zone" in step else set())


def matches(quest, script, server):
    """{step index: ("zone:number", the rule that found it)}."""
    ends, people = read_script(script, server.zones)
    entered = entries(script, server.zones)
    taken = {test["event"] for step in quest["steps"] for test in step["done"] if "event" in test}
    for step in quest["steps"]:
        value = step.get("cutscene", [])
        taken |= {value} if isinstance(value, str) else set(value)
    out = {}

    def only(index, events, rule):
        """Take the event when there is just one, in the step's zone if it names one."""
        here = zones_of(quest["steps"][index])
        found = {f"{zone}:{n}" for zone, n in events if zone is not None and n not in LEAVE
                 and (not here or zone in here or here & entered.get((zone, n), set()))}
        if len(found) == 1 and not found & taken:
            out[index] = found.pop(), rule
            taken.add(out[index][0])

    free = [i for i, step in enumerate(quest["steps"])
            if "cutscene" not in step and not any("event" in test for test in step["done"])]
    for i in free:
        tests = {kind: value for test in quest["steps"][i]["done"] for kind, value in test.items()}
        if "completed" in tests:
            only(i, [at for at, body in ends.items() if re.search(COMPLETES, body)], "finishes")
        elif "active" in tests:
            only(i, [at for at, body in ends.items() if re.search(BEGINS, body)], "starts")
        else:
            for kind, names in (("key_item", server.key_items), ("item", {n: v for n, v in server.items.items()})):
                if name := names.get(tests.get(kind)):
                    only(i, [at for at, body in ends.items() if gives(body, (kind, name))], kind)

    named = {}
    for i, step in enumerate(quest["steps"]):
        said = words(f"{step.get('title', '')} . {step.get('head', '')}")
        named[i] = {(zone, person) for zone, person in people
                    if zone in zones_of(step) and len(person) > 3 and words(person.replace("_", " ")) in said}
    for i in free:
        # One person, named by no other step: else it isn't clear which of their scenes this is.
        if i not in out and len(named[i]) == 1 and not any(named[i] & other for j, other in named.items() if j != i):
            who = next(iter(named[i]))
            only(i, [(who[0], n) for n in people[who]], "person")
    return out


def insert(text, found):
    """The file with each step's cutscene after its tests; the rest keeps its hand-made layout."""
    tests = list(re.finditer(r'"done"\s*:\s*', text))       # one in each step, in order
    for index in sorted(found, reverse=True):
        start = tests[index]
        _, end = json.JSONDecoder().raw_decode(text, start.end())
        before = text[text.rfind("\n", 0, start.start()) + 1:start.start()]
        alone = not before.strip() and re.match(r",?[ \t]*\n", text[end:])      # its tests have their own lines
        gap = f",\n{before}" if alone else ", "
        text = f'{text[:end]}{gap}"cutscene": "{found[index][0]}"{text[end:]}'
    return text


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    server = Server(sys.argv[1])
    check, rules, quests = Check(server, None), Counter(), 0
    for path in sorted((ROOT / "quests").glob("*.json")):
        quest = json.loads(path.read_text(encoding="utf8"))
        if "steps" not in quest:
            continue
        check.found = []
        script = check.numbers(quest)
        found = matches(quest, script, server) if script else {}
        if found:
            path.write_text(insert(path.read_text(encoding="utf8"), found), encoding="utf8")
            quests += 1
            rules.update(rule for _, rule in found.values())
    print(f"{sum(rules.values())} steps in {quests} quests: {dict(rules)}")


if __name__ == "__main__":
    main()

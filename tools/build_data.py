"""Makes questcompanion/db/ and questcompanion/bg-wiki/ from the sibling project quest-compass: python3 tools/build_data.py

The order of the story, the expansions and the teleporter list come from quest-compass's own code."""
import json
import math
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT.parent / "quest-compass"
sys.path.insert(0, str(SOURCE))

from questcompass import travel, wiki                                                 # noqa: E402
from questcompass.guide import (CAMPAIGNS, DEFAULT_CAMPAIGN, EXPANSIONS, NATIONS, Guide, Roads, crossing,   # noqa: E402
                                joined, series_of)

CHUNK = 50      # quests per file, so only a small part is loaded at a time

# What quest-compass's lines get wrong: cliffs they climb, as lines of (x, north) that can't be crossed, and the way
# round as (x, north, height down), its ends on lines that are there. Traced on the game's ground.
# Sauromugue Champaign, then and now: the Cavernous Maw is on raised ground, reached from H-9 in the west.
CLIFF = [(-23, -215), (-23, -178), (17, -175), (60, -177), (99, -179), (101, -216), (135, -218), (140, -179), (174, -176),
         (190, -176), (215, -184), (228, -184), (230, -179), (254, -180), (255, -175), (305, -175), (309, -180), (342, -181),
         (342, -218), (379, -219), (379, -251), (378, -260), (380, -295), (383, -335)]
ROUND = [(-12, -176, -2), (-24, -176, -2), (-27, -180, -2), (-28, -195, -8), (-23, -216, -8), (75, -268, -8), (84, -268, -8),
         (85, -267, -8), (94, -265, -7), (95, -264, -8), (97, -257, -7), (96, -256, -5), (96, -255, -4), (97, -254, -3),
         (102, -254, -3), (108, -248, 1), (205, -236, 0), (219, -222, 3), (220, -223, 5), (366, -229, 8)]
MENDS = {zone: (CLIFF, ROUND) for zone in (98, 120)}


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


def mine(text):
    """quest-compass's words about itself, said of the add-on."""
    return text.replace("The app ", "The add-on ").replace("the app ", "the add-on ")


def numbers(rows):
    """Rows of numbers as one string: thousands of tables would be more than one Lua chunk may hold."""
    return ";".join(",".join(f"{v:g}" if isinstance(v, int) else repr(round(v, 2)) for v in row) for row in rows)


def mend(lines, cliff, way):
    """A zone's lines without those that cross the cliff, with the cliff as a wall and the way round it added."""
    edges = list(zip(cliff, cliff[1:]))

    def kept(a, b):
        return not any(crossing(a, b, *edge) for edge in edges)
    pieces = [(tuple(a), tuple(b)) for road in lines["roads"] for a, b in zip(road, road[1:])]
    roads = [[a, b] for a, b in joined(pieces) if kept(a, b)]
    points = [point for road in roads for point in road]
    ends = [min(points, key=lambda point: math.dist(point, end)) for end in (way[0], way[-1])]
    roads.append([ends[0], *way[1:-1], ends[1]])
    return {"roads": roads, "drops": [[a, b] for a, b in lines.get("drops", []) if kept(a, b)],
            "walls": [*lines.get("walls", []), cliff]}


def write_roads(folder, roads):
    """Each zone's walkable lines, already cut where they cross, so that the game doesn't have to."""
    for zone, lines in roads.items():
        points, at = [], {}

        def number(point):
            point = tuple(point)
            if point not in at:
                points.append(point)
                at[point] = len(points)
            return at[point]
        segments = [(number(a), number(b)) for a, b in joined([(tuple(a), tuple(b)) for road in lines.get("roads", [])
                                                               for a, b in zip(road, road[1:])])]
        drops = [(number(a), number(b)) for a, b in lines.get("drops", [])]
        walls = [(*a[:2], *b[:2]) for wall in lines.get("walls", []) for a, b in zip(wall, wall[1:])]
        write(folder / f"{zone}.lua", {"points": numbers(points), "segments": numbers(segments), "drops": numbers(drops),
                                       "walls": numbers(walls)},
              "Walkable lines, from quest-compass; computed from LandSandBoat's navigation meshes (xiNavmeshes, GPL-2.0).")


def write_travel(db, ways):
    places = json.loads((SOURCE / "quests" / "places.json").read_text(encoding="utf8"))
    data = json.loads((SOURCE / "quests" / "travel.json").read_text(encoding="utf8"))
    roads = json.loads((SOURCE / "quests" / "roads.json").read_text(encoding="utf8"))["zones"]
    for zone, how in MENDS.items():
        roads[str(zone)] = mend(roads[str(zone)], *how)
    write(db / "travel.lua", {
        "points": data["points"], "desks": data["desks"], "ships": data["ships"], "lines": data["lines"],
        "regions": {int(z): n for z, n in data["regions"].items()}, "avoid": places["avoid"], "entrances": places["entrances"],
        "hints": places["hints"], "walled": {int(z): True for z, lines in roads.items() if lines.get("walls")},
        "kinds": [{"kind": k, "name": n, "one": one, "about": mine(travel.ABOUT[k])} for k, (n, one) in travel.KINDS.items()],
        "claim": travel.CLAIM, "check": {k: [mine(a), mine(b)] for k, (a, b) in travel.CHECK.items()},
        "menus": {k: {"keys": sorted(keys), "start": start} for k, (keys, start) in travel.MENUS.items()},
        "warp_items": [{"name": n, "cost": c, "item": int(i)} for n, c, i in travel.WARP_ITEMS],
        "warp_spell": travel.WARP_SPELL, "warp_job": int(travel.WARP_JOB), "warp_level": travel.WARP_LEVEL,
        "warp_scroll": int(travel.WARP_SCROLL), "rhapsody": travel.RHAPSODY, "geomagnetron": travel.GEOMAGNETRON,
        "escha": {z: True for z in travel.ESCHA}, "adoulin": {z: True for z in travel.ADOULIN},
        "superwarp": {k: [s, n, number] if number is not None else [s, n] for k, (s, n, number) in travel.SUPERWARP.items()},
        "short": travel.SHORT,
    }, "Teleporters and zone lines, from quest-compass (GPL-3.0-or-later; positions from LandSandBoat).")

    walks = json.loads((SOURCE / "quests" / "walks.json").read_text(encoding="utf8"))["zones"]
    for zone in MENDS:
        walks.pop(str(zone), None)      # measured with the climbs: the add-on measures along the mended lines
    write(db / "walks.lua", {int(z): {"from": numbers(w["from"]), "to": numbers(w["to"]),
                                      "yalms": numbers([[-1 if y is None else y for y in row] for row in w["yalms"]])}
                             for z, w in walks.items()},
          "Yalms on foot, from quest-compass; computed from LandSandBoat's navigation meshes (xiNavmeshes, GPL-2.0).")
    (db / "roads").mkdir()
    write_roads(db / "roads", roads)


def write_links(db, guide):
    """The names that become links (questcompass/wiki.py and guide.py). Zone names are the game's, added in the add-on."""
    places = json.loads((SOURCE / "quests" / "places.json").read_text(encoding="utf8"))
    spawns = json.loads((SOURCE / "quests" / "spawns.json").read_text(encoding="utf8"))
    write(db / "links.lua", {
        "names": sorted(guide.links), "pages": wiki.PAGES, "quests": guide.quest_links,
        "spawns": {name: [{"zone": p["zone"], "level": p["level"], "at": numbers([at[:2] for at in p["at"]])} for p in found]
                   for name, found in spawns.items()},
        "sources": places["sources"],
    }, "Names that are links, from quest-compass (GPL-3.0-or-later; positions from LandSandBoat).")


def main():
    guide = Guide(SOURCE / "quests", {}, {})
    ways = guide.ways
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
                                 "places": s.get("places"), "from": {int(z): n for z, n in s.get("from", {}).items()} or None,
                                 "done": s["done"], "cutscene": s.get("cutscene"), "any_order": s.get("any_order"), "after": s.get("after")} for s in quest["steps"]]})
        page = pages.get(quest["id"])
        texts.append(page and {"page": page["page"], "url": wiki.url(page["page"]), "changed": page["changed"] or None,
                               "steps": page["steps"]})

    write(db / "quests.lua", index, "Every quest and mission in story order, from quest-compass (GPL-3.0-or-later).")
    for first in range(0, len(quests), CHUNK):
        number = first // CHUNK + 1
        write(db / f"steps{number}.lua", steps[first:first + CHUNK], "Quest steps from quest-compass (GPL-3.0-or-later).")
        write(words / f"words{number}.lua", {i + 1: t for i, t in enumerate(texts[first:first + CHUNK]) if t},
              f"Text from BG Wiki (https://www.bg-wiki.com), {licence['name']}, {licence.get('url', '')}. Not GPL.")

    spots = {int(zone): {name: {"world": s["world"], "map": s.get("map", 0) + 1, "label": s["label"]}
                         for name, s in place["spots"].items()}
             for zone, place in json.loads((SOURCE / "quests" / "places.json").read_text(encoding="utf8"))["zones"].items()}
    write(db / "places.lua", spots, "Places the steps point at, from quest-compass (GPL-3.0-or-later; positions from LandSandBoat).")

    write_travel(db, ways)
    write_links(db, guide)
    write(db / "ports.lua", {
        "expansions": [{"id": i, "name": name, "short": short} for i, name, short, _ in EXPANSIONS],
    }, "The expansions, from quest-compass (GPL-3.0-or-later).")

    (words / "README.md").write_text(
        "# Text from BG Wiki\n\nThe `words*.lua` files hold text from [BG Wiki](https://www.bg-wiki.com), copied by "
        f"Quest Compass,\nunder [{licence['name']}]({licence.get('url', '')}). Credit is BG Wiki and its editors; each entry\n"
        "names its page and says what was changed. They are **not** under this project's GPL: noncommercial use only,\n"
        "and share alike. Delete this folder to have the add-on without them.\n", encoding="utf8")
    print(f"{len(quests)} quests, {sum(map(lambda t: bool(t), texts))} with BG Wiki text")


if __name__ == "__main__":
    main()

"""Makes vanasuite/guide.db and vanasuite/bg-wiki/words.db from the data at the top of the repository: python3 tools/build_data.py

The order of the story, the expansions and the teleporter list come from vana-suite's own code."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT.parent
sys.path.insert(0, str(SOURCE))

import database                                                                   # noqa: E402
from vanasuite import patches, report, travel, wiki                                        # noqa: E402
from vanasuite.guide import (CAMPAIGNS, DEFAULT_CAMPAIGN, EXPANSIONS, NATIONS, Guide, Roads, joined,     # noqa: E402
                                series_of)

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


def write(rows, name, value, header):
    rows[name] = f"-- {header}\n-- Made by tools/build_data.py; don't edit.\nreturn {lua(value)}\n"


def mine(text):
    """vana-suite's words about itself, said of the add-on."""
    return text.replace("The app ", "The add-on ").replace("the app ", "the add-on ")


def numbers(rows):
    """Rows of numbers as one string: thousands of tables would be more than one Lua chunk may hold."""
    return ";".join(",".join(f"{v:g}" if isinstance(v, int) else repr(round(v, 2)) for v in row) for row in rows)


def write_roads(db, roads):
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
        write(db, f"roads/{zone}", {"points": numbers(points), "segments": numbers(segments), "drops": numbers(drops),
                                       "walls": numbers(walls)},
              "Walkable lines, from vana-suite; computed from LandSandBoat's navigation meshes (xiNavmeshes, GPL-2.0).")


def write_travel(db, ways):
    places = json.loads((SOURCE / "quests" / "places.json").read_text(encoding="utf8"))
    data = json.loads((SOURCE / "quests" / "travel.json").read_text(encoding="utf8"))
    roads = json.loads((SOURCE / "quests" / "roads.json").read_text(encoding="utf8"))["zones"]
    roads = patches.roads(roads)
    write(db, "travel", {
        "points": data["points"], "desks": data["desks"], "ships": data["ships"], "lines": data["lines"],
        "regions": {int(z): n for z, n in data["regions"].items()}, "avoid": places["avoid"], "entrances": places["entrances"] + patches.doors(),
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
    }, "Teleporters and zone lines, from vana-suite (GPL-3.0-or-later; positions from LandSandBoat).")

    walks = json.loads((SOURCE / "quests" / "walks.json").read_text(encoding="utf8"))["zones"]
    for zone in patches.CHANGED:
        walks.pop(str(zone), None)      # measured through the walls: the add-on measures along the mended lines
    write(db, "walks", {int(z): {"from": numbers(w["from"]), "to": numbers(w["to"]),
                                      "yalms": numbers([[-1 if y is None else y for y in row] for row in w["yalms"]])}
                             for z, w in walks.items()},
          "Yalms on foot, from vana-suite; computed from LandSandBoat's navigation meshes (xiNavmeshes, GPL-2.0).")
    write_roads(db, roads)


def map_sources():
    """{map name: where it is bought or obtained}, from tools/build_maps.py."""
    return json.loads((SOURCE / "vanasuite" / "maps.json").read_text(encoding="utf8"))["maps"]


def shops():
    """{item: the NPCs that sell it}, from tools/build_shops.py."""
    return json.loads((SOURCE / "vanasuite" / "shops.json").read_text(encoding="utf8"))["items"]


def auction(places):
    """The Auction House: its counters as {zone, spot, note}, the items only it has a place for, and those an NPC
    sells too."""
    sold = json.loads((SOURCE / "vanasuite" / "shops.json").read_text(encoding="utf8"))
    counters = [[c["zone"], c["spot"], "Auction House"] for c in sold["counters"]]
    listed = set(sold["auction"]) - set(places["sources"])
    return counters, sorted(listed - set(sold["items"])), sorted(listed & set(sold["items"]))


def write_links(db, guide):
    """The names that become links (vanasuite/wiki.py and guide.py). Zone names are the game's, added in the add-on."""
    places = json.loads((SOURCE / "quests" / "places.json").read_text(encoding="utf8"))
    spawns = json.loads((SOURCE / "quests" / "spawns.json").read_text(encoding="utf8"))
    counters, only, either = auction(places)
    write(db, "links", {
        "names": sorted(guide.links), "pages": wiki.PAGES, "quests": guide.quest_links, "longer": guide.longer,
        "spawns": {name: [{"zone": p["zone"], "level": p["level"], "at": numbers([at[:2] for at in p["at"]])} for p in found]
                   for name, found in spawns.items()},
        # A shop that is only open to you at times stays out when another one always sells the item.
        "counters": counters, "either": {item: True for item in either},
        "sources": places["sources"] | {item: counters for item in only} | {item: [[s["zone"], s["spot"], s["note"]] for s in
                                               [s for s in found if "only while" not in s["note"]] or found]
                                        for item, found in shops().items()},
    }, "Names that are links, from vana-suite (GPL-3.0-or-later; positions from LandSandBoat).")


PAST = {*range(80, 86), *range(87, 93), *range(94, 100), 136, 137, 138, 155, 156, 164, 171, 175}     # the [S] zones


def write_search(db, guide):
    """What the search field finds, and where monsters and people are (vanasuite/search.py). A file per zone,
    and one of names, which is all that is read while you search."""
    data = json.loads((SOURCE / "quests" / "search.json").read_text(encoding="utf8"))
    notorious, campaign = set(data["notorious"]), set(data["campaign"])
    zones, index = {}, {}
    for kind, names in (("m", data["monsters"]), ("p", data["people"])):
        rows = index[kind] = []
        for name, found in sorted(names.items()):
            assert not set("\t\n;") & set(name), name
            where = []
            for zone, places in sorted(found.items()):
                zone = int(zone)
                entry = zones.setdefault(zone, {"m": {}, "p": {}})[kind]
                if kind == "m":
                    low, high, *at = places
                    entry[name] = {"low": low, "high": high, "nm": name in notorious or None,
                                   "campaign": zone in PAST and name in campaign or None, "at": numbers(at)}
                    where.append(f"{zone}:{low}:{high}:{len(at)}")
                else:
                    entry[name] = numbers(places)
                    where.append(f"{zone}:0:0:{len(places)}")
            rows.append(f"{name}\t{','.join(where)}")
    header = "Monsters and people, from vana-suite (GPL-3.0-or-later; positions from LandSandBoat)."
    for zone, found in zones.items():
        write(db, f"zones/{zone}", found, header)
    write(db, "found", {"monsters": "\n".join(index["m"]), "people": "\n".join(index["p"]),
                             "pageless": {name: True for name in data["pageless"]}}, header)


def main():
    guide = Guide(SOURCE / "quests", {}, {})
    ways = guide.ways
    db, words = {}, {}          # the rows of guide.db and of bg-wiki/words.db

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
                      "steps": len(quest["steps"]), "extras": len(quest.get("extras", [])) or None,
                      "stub": quest.get("stub") or None,
                      "sum": report.checksum(SOURCE / "quests" / f"{quest['id']}.json"),    # which version of its steps
                      # Where the game's quest logs say how far you are, see lib/story.lua.
                      "series": series if mission else None, "mission": quest.get("mission"), "next": quest.get("next"),
                      "open": quest.get("open") or None, "finale": quest.get("finale") or None, "log": None if mission else now["log"], "bit": now.get("bit"),
                      "done_log": over.get("log"), "done_bit": over.get("bit"),
                      "requires": guide.plain[quest["id"]][1] or None,        # as written: for Bastok's campaign
                      "instead": quest.get("instead"),
                      "url": wiki.url(quest.get("page", quest["name"])),
                      "waits": {i: s["wait"] if "from" in s["wait"] else
                                {"day": s["wait"]["day"], "zone": s["wait"].get("zone") or None, "after": s["wait"].get("after")}
                                for i, s in enumerate(quest["steps"]) if "wait" in s} or None})
        steps.append({"about": quest["about"],
                      "finished": quest["finished"],
                      "bring": quest.get("bring", []),
                      "extras": quest.get("extras"),
                      "steps": [{"title": s["title"], "note": s["note"], "head": s["head"], "text": s["text"],
                                 "zone": s.get("zone"), "spot": s.get("spot"), "talk": s.get("talk"), "tally": s.get("tally"), "battle": s.get("battle"), "fight": s.get("fight"),
                                 "places": s.get("places"), "from": {int(z): n for z, n in s.get("from", {}).items()} or None,
                                 "done": s["done"], "timer": s.get("timer"), "cutscene": s.get("cutscene"), "any_order": s.get("any_order"), "after": s.get("after"), "scan": {int(z): n for z, n in s.get("scan", {}).items()} or None} for s in quest["steps"]]})
        page = pages.get(quest["id"])
        texts.append(page and {"page": page["page"], "url": wiki.url(page["page"]), "changed": page["changed"] or None,
                               "steps": page["steps"]})

    write(db, "quests", index, "Every quest and mission in story order, from vana-suite (GPL-3.0-or-later).")
    for first in range(0, len(quests), CHUNK):
        number = first // CHUNK + 1
        write(db, f"steps{number}", steps[first:first + CHUNK], "Quest steps from vana-suite (GPL-3.0-or-later).")
        write(words, f"words{number}", {i + 1: t for i, t in enumerate(texts[first:first + CHUNK]) if t},
              f"Text from BG Wiki (https://www.bg-wiki.com), {licence['name']}, {licence.get('url', '')}. Not GPL.")

    spots = {int(zone): {name: {"world": s["world"], "map": s.get("map", 0) + 1, "label": s["label"]}
                         for name, s in place["spots"].items()}
             for zone, place in json.loads((SOURCE / "quests" / "places.json").read_text(encoding="utf8"))["zones"].items()}
    counter_spots = json.loads((SOURCE / "vanasuite" / "shops.json").read_text(encoding="utf8"))["counters"]
    for found in [*shops().values(), counter_spots]:
        for s in found:
            spots.setdefault(s["zone"], {})[s["spot"]] = {"world": s["world"], "map": s.get("map", 0) + 1, "label": s["label"]}
    for found in map_sources().values():
        for s in found:
            if "spot" in s:
                spots.setdefault(s["zone"], {})[s["spot"]] = {"world": s["world"], "map": s.get("map", 0) + 1, "label": s["label"]}
    write(db, "maps", {name: [{1: s["zone"], 2: s.get("spot", ""), "note": s["note"]} for s in found] for name, found in map_sources().items()},
          "Where each map is bought or obtained: zone, spot, price or how (BG Wiki's facts; positions from LandSandBoat).")
    write(db, "places", spots, "Places the steps point at, from vana-suite (GPL-3.0-or-later; positions from LandSandBoat).")

    write_travel(db, ways)
    write_links(db, guide)
    write_search(db, guide)
    write(db, "skills", json.loads((SOURCE / "vanasuite" / "skills.json").read_text(encoding="utf8")),
          "Skill ranks of the jobs and caps by level, from vana-suite (GPL-3.0-or-later).")
    write(db, "ports", {
        "expansions": [{"id": i, "name": name, "short": short} for i, name, short, _ in EXPANSIONS],
    }, "The expansions, from vana-suite (GPL-3.0-or-later).")

    # Made by tools/build_models.py and build_mounts.py, which need a LandSandBoat checkout, by build_locks.lua, which
    # needs the Chronicle add-on, and by build_uses.py and build_gearsets.py, which need the wiki dump: those rows stay.
    database.put(database.GUIDE, db, keep={"models", "mounts", "locks"})
    database.put(database.WORDS, words, keep={"uses", *(n for n in database.read(database.WORDS) if n.startswith("gear_"))})
    (database.WORDS.parent / "README.md").write_text(
        "# Text from BG Wiki\n\n`words.db` holds text and names from [BG Wiki](https://www.bg-wiki.com), copied by "
        f"Vana'Suite,\nunder [{licence['name']}]({licence.get('url', '')}). Credit is BG Wiki and its editors; each entry\n"
        "names its page and says what was changed. They are **not** under this project's GPL: noncommercial use only,\n"
        "and share alike. Delete this folder to have the add-on without them.\n", encoding="utf8")
    print(f"{len(quests)} quests, {sum(map(lambda t: bool(t), texts))} with BG Wiki text")


if __name__ == "__main__":
    main()

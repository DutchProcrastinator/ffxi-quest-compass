#!/usr/bin/env python3
"""Check the numbers in quest files against a LandSandBoat checkout (GPL-3.0), to catch wrong and made-up ones.

  git clone --depth 1 --filter=blob:none --sparse https://github.com/LandSandBoat/server.git FOLDER
  git -C FOLDER sparse-checkout set data/enums data/zones scripts/enum scripts/globals scripts/quests/crystalWar scripts/missions/wotg scripts/missions/toau scripts/missions/rov scripts/missions/rotz scripts/missions/cop scripts/missions/soa scripts/quests/adoulin scripts/quests/sandoria scripts/quests/bastok scripts/quests/windurst scripts/quests/jeuno scripts/quests/otherAreas scripts/quests/outlands scripts/quests/ahtUrhgan scripts/quests/abyssea scripts/missions/acp scripts/missions/amk scripts/missions/asa scripts/missions/sandoria scripts/missions/bastok scripts/missions/windurst scripts/missions/tvr
  python3 -B tools/check_quest.py FOLDER [quest id ...]        without a quest id: every quest

Stubs (tools/import_wiki.py) are skipped: their numbers come from the emulator.
ERROR: the emulator says something else, or doesn't know it. LOOK: a person must judge it; it isn't always wrong.
Ends with status 1 when there is an ERROR. It can't check the texts, and the emulator itself can differ from the real game.
Needs PyYAML. Map squares are checked only when the app has been told where the game is (or with --drive-c).
"""
import argparse
import json
import math
import os
import re
import sys
from functools import cache
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from questcompass import gamemaps   # noqa: E402

LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
NEAR, NEAR_EXIT = 8, 15         # yalms a spot may be from a person or thing (some mark where to stand), and from a zone line
LEAVE = (10000, 32001)          # events that end an instance or a battlefield
# Quests and missions the server names unlike the wiki and the game.
SERVER_NAMES = {"MELVIEN_DE_MALECROIX": "Melvien de Malecroix (Mission)", "PREDATOR_AND_PREY": "Predators and Prey",
                "THE_LIGHT_OF_DAWN_COMES": "The Light of Dawn Comes from the East",
                "CURSES_FOILED_AGAIN_1": "Curses, Foiled Again!", "CURSES_FOILED_AGAIN_2": "Curses, Foiled...Again!?",
                "SYNERGUSTIC_PURSUITS": "Synergistic Pursuits",
                "DAZBOGS_101": "101 Dazbogs",
                "TWENTY_IN_PIRATE_YEARS": "20 in Pirate Years", "HER_MEMORIES_THE_GRAVE_RESOLVE": "Her Memories: Grave Resolve",
                "MESSAGE_ON_THE_WINDS": "Message on the Wind", "THE_SECRET_WEAPON": "Secret Weapon",
                "THE_MOOGLE_PICNIC": "The Moogle's Picnic!", "VOIDWALKER_OP_126": "VW Op. 126: Qufim Incursion", "GEOLOGICAL_SURVEY": "A Geological Survey", "OSHASHAS_VIOLATION": "Oshasha Violation"}
STEP_KEYS = {"title", "note", "done", "zone", "spot", "places", "from", "head", "text", "after", "wait", "any_order", "cutscene", "scan"}
SERIES = ("WOTG", "TOAU", "ROV", "SOA", "ZILART", "COP", "ACP", "AMK", "ASA",
          "SANDORIA", "BASTOK", "WINDURST", "TVR")         # the server's names of the mission series
NATIONS = ("sandoria", "bastok", "windurst")      # as in the log of finished missions
NAMED = ("soa", "zilart", "cop", "acp", "amk", "asa", "tvr", *NATIONS)      # series a mission's "current" names
HELPERS = ("cop", "amk", "asa")                             # their scripts share a helpers.lua
# Quest logs: log of the current ones: (log of the finished ones, the server's name of the log, and of its scripts' folder).
QUEST_LOGS = {80: (144, "SANDORIA", "sandoria"), 88: (152, "BASTOK", "bastok"), 96: (160, "WINDURST", "windurst"),
              104: (168, "JEUNO", "jeuno"), 112: (176, "OTHER_AREAS", "otherAreas"), 120: (184, "OUTLANDS", "outlands"),
              128: (192, "AHT_URHGAN", "ahtUrhgan"), 136: (200, "CRYSTAL_WAR", "crystalWar"),
              224: (232, "ABYSSEA", "abyssea"), 240: (248, "ADOULIN", "adoulin")}
TESTS = {"active", "completed", "key_item", "not_key_item", "item", "count", "not_item", "event", "in_zone"}


def key(name):
    """A name as in the server's lists: FIRE_IN_THE_HOLE."""
    return re.sub(r"[^A-Z0-9]+", "_", re.sub(r"['’.]", "", name.upper())).strip("_")


class Server:
    def __init__(self, folder):
        self.folder = Path(folder)
        self.zones = {number: name for name, number in self.values("zone").items()}
        self.key_items = {number: name.upper() for name, number in self.values("key_item").items()}
        self.items = {int(n): name.upper() for name, n in re.findall(r"^  (\w+):\n    id:\s*(\d+)", self.read("data/items.yaml"), re.M)}
        self.quests = {log: self.numbers("scripts/globals/quests.lua", f"xi.questLog.{name}")
                       for log, (_, name, _) in QUEST_LOGS.items()}
        self.missions = {name: self.numbers("scripts/globals/missions.lua", f"xi.mission.log_id.{name}") for name in SERIES}
        self.scripts = {}
        for place in (*(f"scripts/quests/{folder}" for *_, folder in QUEST_LOGS.values()),
                      "scripts/missions/wotg", "scripts/missions/toau", "scripts/missions/rov", "scripts/missions/soa",
                      "scripts/missions/rotz", "scripts/missions/cop", "scripts/missions/acp",
                      "scripts/missions/amk", "scripts/missions/asa",
                      "scripts/missions/sandoria", "scripts/missions/bastok", "scripts/missions/windurst", "scripts/missions/tvr"):
            for path in sorted((self.folder / place).glob("*.lua")):
                text = re.sub(r"--.*", "", path.read_text(encoding="utf8"))
                if made := re.search(r"(Quest|Mission):new\([^,]+,\s*xi\.(?:quest|mission)\.id\.(\w+)\.(\w+)\)", text):
                    # Two areas can have a quest of the same name (Eco-Warrior), two series a mission (Magicite).
                    self.scripts[made[1], made[2], made[3]] = path.name, text

    def read(self, path):
        return (self.folder / path).read_text(encoding="utf8")

    def values(self, name):
        return yaml.load(self.read(f"data/enums/{name}.yaml"), LOADER)["values"]

    def numbers(self, path, log):
        """{number: name} from the table of one quest log."""
        table = re.search(re.escape(f"area[{log}]]") + r"\s*=\s*\{(.*?)\}", self.read(path), re.S)[1]
        return {int(n): name for name, n in re.findall(r"^\s*(\w+)\s*=\s*(\d+)", table, re.M)}

    @cache
    def things(self, zone):
        """{name in lower case: [positions as x, north, height]} of the people and things of a zone."""
        path = self.folder / "data/zones" / self.zones.get(zone, "?") / "npcs.yaml"
        out = {}
        for thing in self.people(path):
            if "at" in thing:
                x, height, north = thing["at"][:3]
                for name in {str(thing.get("display_name", "")).lower(), str(thing.get("script", "")).replace("_", " ").lower()}:
                    out.setdefault(name, []).append((x, north, height))
        return out

    @staticmethod
    def people(path):
        """Every table with a script or display name, however deep."""
        found, queue = [], [yaml.load(path.read_text(encoding="utf8"), LOADER)] if path.exists() else []
        while queue:
            entry = queue.pop()
            if isinstance(entry, dict):
                if "script" in entry or "display_name" in entry:
                    found.append(entry)
                queue += entry.values()
            elif isinstance(entry, list):
                queue += entry
        return found


def events(text, zones):
    """({zone: every event number in its part of the script}, {zone: those that change something when they end})."""
    numbers = {name.upper(): number for number, name in zones.items()}
    parts = re.split(r"\[xi\.zone\.(\w+)\]\s*=", text)
    known, matter = {}, {}
    # Functions before the first zone are shared by the zones the script names.
    pattern = r"(?:[eE]vent|[cC]utscene)\w*\(\s*(\d+)|\breturn\s+(\d+)\s*$|^\s*\[\s*(\d+)\]\s*="
    shared = {int(n) for found in re.findall(pattern, parts[0], re.M) for n in found if n}
    if shared:
        known = {numbers.get(name): set(shared) for name in re.findall(r"xi\.zone\.(\w+)", text)}
    for name, part in zip(parts[1::2], parts[2::2]):
        ends = set(map(int, re.findall(r"^\s*\[\s*(\d+)\]\s*=", part, re.M)))
        starts = set(map(int, re.findall(r"(?:[eE]vent|[cC]utscene)\w*\(\s*(\d+)", part) + re.findall(r"\breturn\s+(\d+)\s*$", part, re.M)))
        known.setdefault(numbers.get(name), set()).update(ends | starts)
        matter.setdefault(numbers.get(name), set()).update(ends)
    return known, matter


def exits(travel):
    """{zone: [positions]} of the zone lines."""
    out = {}
    for zone, x, north, *_ in travel["lines"]:
        out.setdefault(zone, []).append((x, north))
    return out


class Check:
    def __init__(self, server, maps):
        self.server, self.maps = server, maps
        def load(name):
            return json.loads((ROOT / "quests" / name).read_text(encoding="utf8"))
        self.places = load("places.json")["zones"]
        self.exits = exits(load("travel.json"))
        self.files = {path.stem for path in (ROOT / "quests").glob("*.json")}
        self.found = []

    def error(self, text):
        self.found.append(("ERROR", text))

    def look(self, text):
        self.found.append(("LOOK", text))

    def quest(self, quest):
        self.found = []
        script = self.numbers(quest)
        # Abyssea's drops and shared code give its key items and items, not the quest's script.
        self.unused = self.look if quest["current"]["log"] == 224 else self.error
        known, matter = events(script, self.server.zones)
        self.needs(quest, script)
        # What a series' scripts share gives some of their key items.
        series = quest["current"].get("series")
        shared = self.server.read(f"scripts/missions/{series}/helpers.lua") if script and series in HELPERS else ""
        used, named = set(), set()
        for number, step in enumerate(quest["steps"], 1):
            where = f"step {number}"
            if strange := set(step) - STEP_KEYS:
                self.error(f"{where}: unknown fields {sorted(strange)}")
            if not step["done"]:
                self.look(f"{where}: no test, so only the player or a later step ticks it" + (", but the server has a script" if script else ""))
            if "wait" in step:
                self.wait(where, step["wait"])
            for test in step["done"]:
                if test and all(k.startswith("not_") for k in test):
                    self.error(f"{where}: {test} alone is also true before the player ever had it, and ticks off the steps before it; add an event")
                if any(int(v.split(":")[1]) in LEAVE for k, v in test.items() if k == "event"):
                    self.look(f"{where}: {test} comes when a battle ends; does it also come when the player loses? Better: the cutscene after winning")
            for test in [*step["done"], {k: v for k, v in step.get("after", {}).items() if k in TESTS}]:
                self.test(where, test, known, used, named, script + shared)
            if "cutscene" in step:      # only for the reading time, so it doesn't count as used
                value = step["cutscene"]
                for event in [value] if isinstance(value, str) else value:
                    self.test(where, {"event": event}, known, set(), set(), script + shared)
            self.step_places(where, step)
        for item in quest.get("bring", []):
            self.item(f"bring {item['name']}", item["item"], script, item["name"])
            if not 0 <= item["until"] < len(quest["steps"]):
                self.error(f"bring {item['name']}: there is no step {item['until']}")
        for zone, numbers in matter.items():
            if script and (rest := sorted(numbers - {n for z, n in used if z == zone})):
                self.look(f"events in the script that no step uses, zone {zone}: {', '.join(map(str, rest))}")
        if re.search(r"VanadielUniqueDay|NextConquestTally|JstMidnight", script) and not any("wait" in s for s in quest["steps"]):
            self.look("the script counts days, but no step has a wait (right when that is only after losing or a wrong trade, or for the next quest)")
        given = set(re.findall(r"(?:giveKeyItem|addKeyItem)\(\s*player,\s*(?:\{\s*)?xi\.keyItem\.(\w+)", script)) - named
        if given:
            self.look(f"key items the script gives that no step uses: {', '.join(sorted(given))}")
        return self.found

    def wait(self, where, wait):
        if wait.get("day") not in ("game", "earth") or set(wait) - {"day", "zone", "after"}:
            self.error(f"{where}: wait should be day (game or earth), and zone and after where they apply")
        if "after" in wait and wait["after"] not in self.files:
            self.error(f"{where}: wait counts from {wait['after']}, which has no file")

    def numbers(self, quest):
        """The log numbers; returns the server's script."""
        is_mission = "mission" in quest
        log = quest["current"]["log"]
        number = quest["mission"] if is_mission else quest["current"].get("bit")
        if is_mission:
            series = quest["current"]["series"].upper() if quest["current"].get("series") in (*NAMED, "toau") else "ROV" if log == 65535 else "WOTG"
            table = self.server.missions[series]
            right = {**{name.upper(): ({"log": 65535, "series": name}, None) for name in NAMED},
                     **{name.upper(): ({"log": 65535, "series": name}, {"log": 208, "bit": i * 64 + number}) for i, name in enumerate(NATIONS)},
                     "TVR": ({"log": 65534, "series": "tvr"}, None),
                     "TOAU": ({"log": 128, "series": "toau"}, None),
                     "ROV": ({"log": 65535}, None),
                     "WOTG": ({"log": 128}, {"log": 216, "bit": 64 + number})}[series]
        else:
            log = log if log in QUEST_LOGS else 136
            table, area = self.server.quests[log], QUEST_LOGS[log][2]
            right = {"log": log, "bit": number}, {"log": QUEST_LOGS[log][0], "bit": number}
        if (quest["current"], quest.get("completed")) != right:
            self.error(f"current and completed should be {right[0]} and {right[1]}")
        name = table.get(number)
        # A chapter's title of Chains of Promathia is current until its first mission is, which is the next number.
        if name in ("ANCIENT_FLAMES_BECKON", "A_TRANSIENT_DREAM", "EMPTINESS_BLEEDS"):
            name = table[min(n for n in table if n > number)]
        # Doubled letters aside: the server writes Chieftainess, the wiki and the game Chieftainness.
        single = lambda words: re.sub(r"(.)\1", r"\1", words.replace("_", ""))
        if quest["name"] != SERVER_NAMES.get(name) and single(re.sub("_I+$", "", name or "")) != single(re.sub("_I+$", "", key(quest["name"]))):
            self.error(f"number {number} is {name} on the server, not {key(quest['name'])}")
        kind, area = ("Mission", series.lower()) if is_mission else ("Quest", area)
        file, script = self.server.scripts.get((kind, area, name), (None, ""))
        # A nation mission done in the other two nations has a script per part.
        parts = "JOURNEY_TO" if name == "JOURNEY_ABROAD" else name       # San d'Oria's are named otherwise
        for (other_kind, other_area, other), (_, part) in self.server.scripts.items():
            if is_mission and script and (other_kind, other_area) == (kind, area) and re.fullmatch(f"{parts}_(SANDORIA|BASTOK|WINDURST)2?", other):
                script += part
        if not script:
            self.look("the server has no script for it: no event could be checked")
        if script and "[xi.zone." not in script:     # a script not written yet proves nothing either way
            self.look("the server's script is empty: no event or item could be checked against it")
            return ""
        return script

    def needs(self, quest, script):
        """Quests and missions that the script's first section asks for, and that have a file here."""
        first = script.partition("sections")[2].partition("[xi.zone.")[0]
        wanted = set(re.findall(r"hasCompleted(?:Quest|Mission)\([^)]*\.(\w+)\)", first))
        for name in re.findall(r"getCurrentMission\([^)]*\)\s*>=\s*xi\.mission\.id\.wotg\.(\w+)", first):
            wotg = self.server.missions["WOTG"]
            wanted |= {before for number, before in wotg.items() if wotg.get(number + 1) == name}
        for name in sorted(wanted):
            file = name.lower().replace("_", "-")
            if file in self.files and file not in quest.get("requires", []) and file != quest.get("id"):
                self.look(f"the script wants {name} finished first, and requires doesn't name {file}")

    def test(self, where, test, known, used, named, script):
        for what, value in test.items():
            if what not in TESTS:
                self.error(f"{where}: unknown test {what}")
            elif what == "event":
                zone, number = map(int, value.split(":"))
                used.add((zone, number))
                if script and number not in known.get(zone, ()):
                    self.error(f"{where}: event {value} is not in the server's script")
            elif what.endswith("key_item"):
                name = self.server.key_items.get(value)
                named.add(name)
                if not name:
                    self.error(f"{where}: there is no key item {value}")
                elif script and not re.search(rf"\bxi\.keyItem\.{name}\b", script):
                    self.unused(f"{where}: key item {value} is {name}, which the server's script doesn't use")
            elif what.endswith("item"):
                self.item(where, value, script)

    def item(self, where, number, script, label=None):
        name = self.server.items.get(number)
        if not name:
            self.error(f"{where}: there is no item {number}")
        elif label and key(label) != name:
            self.look(f"{where}: item {number} is {name} on the server")
        elif script and not re.search(rf"\bxi\.item\.{name}\b", script):
            self.unused(f"{where}: item {number} is {name}, which the server's script doesn't use")

    def step_places(self, where, step):
        spots = step.get("places") or ([[step["zone"], step["spot"]]] if "spot" in step else [])
        for zone, name in [*spots, *step.get("from", {}).items()]:
            spot = self.places.get(str(zone), {}).get("spots", {}).get(name)
            if not spot:
                self.error(f"{where}: no spot {name} in zone {zone} of places.json")
                continue
            self.spot(f"{where}, spot {zone} {name}", int(zone), spot)

    def spot(self, where, zone, spot):
        who, _, square = spot["label"].partition(", ")
        world, at_exit = spot["world"], re.match(r"(To|Exit)\b", who)
        known = self.exits.get(zone, []) if at_exit else self.server.things(zone).get(who.lower(), [])
        if not known:
            self.look(f"{where}: {'no zone line known' if at_exit else who + ' is not in the server list of people and things'}")
        else:
            # Height too: floors of a tower have things above each other.
            near = min(known, key=lambda at: math.dist(at[:min(len(at), len(world))], world[:min(len(at), len(world))]))
            far = math.dist(near[:2], world[:2])
            if len(world) > 2 and len(near) > 2:
                far = max(far, abs(world[2] - near[2]))
            if far > (NEAR_EXIT if at_exit else NEAR):
                self.error(f"{where}: {far:.0f} yalms from the nearest {'zone line' if at_exit else who}, at {[round(v, 1) for v in near]}")
        maps = self.maps.get(zone, [])
        if len(maps) > spot.get("map", 0):
            real = gamemaps.cell_name(*gamemaps.to_map(maps[spot.get("map", 0)], *world[:2]))
            if real != square:
                self.look(f"{where}: the game's map puts it in {real}, the label says {square or 'nothing'}")


def map_table(folder):
    """The game's own map table, or nothing without the game."""
    if not folder:
        config = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "quest-compass/config.json"
        folder = json.loads(config.read_text(encoding="utf8")).get("drive_c") if config.exists() else None
    dll = folder and Path(folder) / gamemaps.GAME / "FFXiMain.dll"
    return gamemaps.find_map_table(dll.read_bytes()) if dll and dll.exists() else {}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("server", help="the LandSandBoat checkout")
    parser.add_argument("quest", nargs="*", help="file name in quests/ without .json")
    parser.add_argument("--drive-c", help="the folder that holds the game, as in the app")
    options = parser.parse_args()
    maps = map_table(options.drive_c)
    check, wrong = Check(Server(options.server), maps), 0
    if not maps:
        print("The game was not found: map squares are not checked.")
    for path in sorted((ROOT / "quests").glob("*.json")):
        quest = json.loads(path.read_text(encoding="utf8"))
        if "steps" not in quest or quest.get("stub") or options.quest and path.stem not in options.quest:
            continue
        found = check.quest(quest)
        wrong += sum(kind == "ERROR" for kind, _ in found)
        print(f"{path.stem}: {'nothing found' if not found else ''}")
        for kind, text in sorted(found):
            print(f"  {kind}  {text}")
    if missing := [q for q in options.quest if not (ROOT / "quests" / f"{q}.json").exists()]:
        sys.exit(f"No such quest file: {', '.join(missing)}")
    sys.exit(1 if wrong else 0)


if __name__ == "__main__":
    main()

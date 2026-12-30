#!/usr/bin/env python3
"""Add the missions and quests that have no file yet, one step each, from the local copy of BG Wiki and LandSandBoat.

    tools/import_wiki.py SERVER [--drive-c FOLDER] toau ahturhgan rov soa adoulin     then: tools/build_wiki.py

SERVER is a checkout as in tools/check_quest.py, with scripts/missions/soa and toau too. Names, order and the start come from
BG Wiki, all numbers from the server. The files are marked "stub": the app shows BG Wiki's words until someone writes
our own steps (docs/adding-quests.md). Files that exist are never changed. Without the game (--drive-c, or the folder
chosen in the app) no spots are added, because their map square is not known.
"""
import argparse
import json
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_quest import ROOT, Server, key   # noqa: E402
from questcompass import gamemaps           # noqa: E402
from search_wiki import FOLDER, pages       # noqa: E402

QUESTS = ROOT / "quests"
# series: (server's mission log, category page, page of one mission, label, order of the first, the "current" field)
MISSIONS = {
    "sandoria": ("SANDORIA", "Category:San d'Oria Missions", "San d'Oria Mission {}", "San d'Oria", 9000, {"log": 65535, "series": "sandoria"}),
    "bastok": ("BASTOK", "Category:Bastok Missions", "Bastok Mission {}", "Bastok", 9100, {"log": 65535, "series": "bastok"}),
    "windurst": ("WINDURST", "Category:Windurst Missions", "Windurst Mission {}", "Windurst", 9200, {"log": 65535, "series": "windurst"}),
    "zilart": ("ZILART", "Category:Zilart Missions", "Zilart Mission {}", "Zilart", 6000, {"log": 65535, "series": "zilart"}),
    "cop": ("COP", "Category:Promathia Missions", "Promathia Mission {}", "Promathia", 6100, {"log": 65535, "series": "cop"}),
    "toau": ("TOAU", "Category:Aht Urhgan Missions", "Aht Urhgan Mission {}", "Aht Urhgan", 3000, {"log": 128, "series": "toau"}),
    "rov": ("ROV", "Category:Rhapsodies of Vanadiel Missions", "Rhapsodies of Vanadiel Mission {}", "Rhapsodies", 72, {"log": 65535}),
    "soa": ("SOA", "Category:Seekers of Adoulin Missions", "Seekers of Adoulin Mission {}", "Adoulin", 1000, {"log": 65535, "series": "soa"}),
    "acp": ("ACP", "Category:Crystalline Missions", "Crystalline Mission {}", "Crystalline Prophecy", 8000, {"log": 65535, "series": "acp"}),
    "amk": ("AMK", "Category:A Moogle Kupo d'Etat Missions", "Kupo Mission {}", "Moogle Kupo d'Etat", 8100, {"log": 65535, "series": "amk"}),
    "asa": ("ASA", "Category:A Shantotto Ascension Missions", "A Shantotto Ascension Mission {}", "Shantotto Ascension", 8200, {"log": 65535, "series": "asa"}),
    # The server has no number for the current one yet: port 0xFFFE of the quest log packet, its value unknown.
    "tvr": ("TVR", "Category:The Voracious Resurgence Missions", "The Voracious Resurgence Mission {}", "Voracious Resurgence", 8300, {"log": 65534, "series": "tvr"}),
}
# The nations' finished missions are log 208, 64 bits each in this order.
NATIONS = ("sandoria", "bastok", "windurst")
ABOUT = {"sandoria": "San d'Oria mission.", "bastok": "Bastok mission.", "windurst": "Windurst mission.", "zilart": "Rise of the Zilart mission.", "cop": "Chains of Promathia mission.", "toau": "Treasures of Aht Urhgan mission.", "rov": "Rhapsodies of Vana'diel mission.", "soa": "Seekers of Adoulin mission.",
         "acp": "A Crystalline Prophecy mission.", "amk": "A Moogle Kupo d'Etat mission.", "asa": "A Shantotto Ascension mission.", "tvr": "The Voracious Resurgence mission."}
# series: (server's quest log, order of the first quest, the logs of current and completed quests, label)
QUEST_LOGS = {
    "adoulin": ("ADOULIN", 2000, 240, 248, "Adoulin quest"),
    "ahturhgan": ("AHT_URHGAN", 4000, 128, 192, "Aht Urhgan quest"),
    # 144 and 208 are not checked: they follow Aht Urhgan (128, 192) and Crystal War (136, 200) by 8 per log.
    "abyssea": ("ABYSSEA", 5000, 224, 232, "Abyssea quest"),
    "crystalwar": ("CRYSTAL_WAR", 7000, 136, 200, "Crystal War quest"),
    "sandoria-quests": ("SANDORIA", 10000, 80, 144, "San d'Oria quest"),
    "bastok-quests": ("BASTOK", 11000, 88, 152, "Bastok quest"),
    "windurst-quests": ("WINDURST", 12000, 96, 160, "Windurst quest"),
    "jeuno": ("JEUNO", 13000, 104, 168, "Jeuno quest"),
    "other": ("OTHER_AREAS", 14000, 112, 176, "Other areas quest"),
    "outlands": ("OUTLANDS", 15000, 120, 184, "Outlands quest"),
}
# These are found by their pages' {{Quest Header}}: the wiki's lists are incomplete.
BY_PAGE = ("crystalwar", "sandoria-quests", "bastok-quests", "windurst-quests", "jeuno", "other", "outlands")
# Where the current quests of a log were read from before: stubs made then are moved.
OLD_LOGS = {"abyssea": 144}
# The nation or town a page's title can end with, per log.
PLACES = {"SANDORIA": "San d'Oria", "BASTOK": "Bastok", "WINDURST": "Windurst", "JEUNO": "Jeuno", "OUTLANDS": "Kazham"}
JOBS = ("Warrior", "Monk", "White Mage", "Black Mage", "Red Mage", "Thief", "Paladin", "Dark Knight", "Beastmaster", "Bard",
        "Ranger", "Samurai", "Ninja", "Dragoon", "Summoner", "Blue Mage", "Corsair", "Puppetmaster", "Dancer", "Scholar")
# (server's quest log, its name there): the wiki's page, where the two names differ.
ALIASES = {
    ("SANDORIA", "THE_RIVALRY"): "The Rivalry/The Competition",
    ("SANDORIA", "THE_COMPETITION"): "The Rivalry/The Competition",
    ("SANDORIA", "A_DISCERNING_EYE"): "A Discerning Eye (San d'Oria)",
    ("BASTOK", "A_DISCERNING_EYE"): "A Discerning Eye (Bastok)",
    ("WINDURST", "A_DISCERNING_EYE"): "A Discerning Eye (Windurst)",
    ("OUTLANDS", "A_DISCERNING_EYE"): "A Discerning Eye (Kazham)",
    ("BASTOK", "SYNERGUSTIC_PURSUITS"): "Synergistic Pursuits",
    ("WINDURST", "CURSES_FOILED_AGAIN_1"): "Curses, Foiled Again!",
    ("WINDURST", "CURSES_FOILED_AGAIN_2"): "Curses, Foiled...Again!?",
    **{("JEUNO", f"UNLOCKING_A_MYTH_{job.upper().replace(' ', '_')}"): "Unlocking a Myth" for job in JOBS},      # one page for all jobs
    ("OTHER_AREAS", "THE_MOOGLE_PICNIC"): "The Moogle's Picnic!",
    ("OUTLANDS", "TWENTY_IN_PIRATE_YEARS"): "20 in Pirate Years",
    ("CRYSTAL_WAR", "MESSAGE_ON_THE_WINDS"): "Message on the Wind",
    ("CRYSTAL_WAR", "HER_MEMORIES_THE_GRAVE_RESOLVE"): "Her Memories: Grave Resolve",
    ("CRYSTAL_WAR", "VOIDWALKER_OP_126"): "VW Op. 126: Qufim Incursion",
}
RESERVED = {"places", "roads", "search", "spawns", "travel", "walks"}       # the other files in quests/
AHT_URHGAN = re.compile(r"\[\[Category:(?:Aht Urhgan|Aht Urhgan Whitegate|Al Zahbi|Nashmau) Quests\]\]")
LINK = re.compile(r"\[\[:?([^\]|{}]+)(?:(?:\||\{\{!\}\})([^\]]*))?\]\]")
WALK = "Follow BG Wiki's walkthrough"
TRAVEL = {"Waypoint", "Home Point", "Survival Guide", "Dimensional Portal"}        # named as the way there, not the goal
BOLD = re.compile(r"'''(.+?)'''")
SQUARE = re.compile(r"\(([A-P])-(\d{1,2})\)")
DOING = re.compile(r"\b(talk|speak|examine|check|click|touch)", re.I)
LANDMARK = r"\b(next to|near|behind|north of|south of|east of|west of) (the |a )?(\[\[|''')"
ASIDE = re.compile(r"Note|Warning|Optional|[Ww]ait |fulfilled prior|cutscene that started|same cutscene|previous (Mission|fight)")


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", re.sub(r"['’.\"]", "", name.lower())).strip("-")


def field(text, name):
    """A field of a page's header box."""
    found = re.search(rf"^\|[ \t]*{name}[ \t]*=[ \t]*(.*)$", text, re.M)
    return found[1].strip() if found else ""


class Import:
    def __init__(self, server, drive_c):
        self.server = server
        self.pages = {}
        for page in pages(FOLDER):
            self.pages[page["title"].lower()] = page["wikitext"]
        self.maps = gamemaps.GameMaps(Path(drive_c) / gamemaps.GAME, Path(drive_c) / gamemaps.WINDOWER, tempfile.mkdtemp()) if drive_c else None
        self.zones = {key(name): number for number, name in server.zones.items()}
        # As the wiki writes them, for the title of a step that only knows its zone.
        self.names = {self.zones[key(m[1])]: m[1].strip() for text in self.pages.values() for m in LINK.finditer(text) if key(m[1]) in self.zones}
        self.known, self.only = {}, None
        self.places = json.loads((QUESTS / "places.json").read_text(encoding="utf8"))
        self.raw = (QUESTS / "places.json").read_text(encoding="utf8")
        self.files = {p.stem: json.loads(p.read_text(encoding="utf8")) for p in QUESTS.glob("*.json")}
        self.new_spots, self.made, self.made_again, self.notes = {}, [], [], []

    def page(self, title):
        text = self.pages.get(title.lower(), "")
        if redirect := re.match(r"#REDIRECT\s*\[\[([^\]|#]+)", text, re.I):
            return self.page(redirect[1])
        return text

    def things(self, zone):
        """The server's things of a zone by key(name): "Door: Boarding House" and door_boarding_house alike."""
        if zone not in self.known:
            out = self.known[zone] = {}
            for name, found in self.server.things(zone).items():
                if key(name):       # "???" has none
                    out.setdefault(key(name), []).extend(at for at in found if at not in out.get(key(name), []))
                else:
                    out.setdefault(name, []).extend(found)
        return self.known[zone]

    def locate(self, zone, who, at):
        """(map number, square) of a position, or None when its map is not known."""
        x, north, height = at
        maps = self.maps.zones.get(zone, [])
        number = 0 if len(maps) == 1 else self.maps.floor(zone, x, north, height) if maps else None
        if number is None and maps:
            number = self.maps.floor(zone, x, north, height - 3)
        return None if number is None else (number, gamemaps.cell_name(*gamemaps.to_map(maps[number], x, north)))

    def spot(self, zone, who, square=None):
        """Name of the spot of this person or thing in places.json, adding it when needed. None when not known.
        square: the wiki's map square, to choose between things with one name; a "???" needs it."""
        found = self.things(zone).get(key(who) or who.lower())
        if not found or not self.maps:
            return None
        placed = [(at, where) for at in found if any(at) and (where := self.locate(zone, who, at))]
        if square and (len(placed) > 1 or who == "???"):
            placed = [(at, where) for at, where in placed if where[1] == square]
        # Several far apart and nothing to choose by: don't guess.
        if not placed or any(abs(at[0] - placed[0][0][0]) > 40 or abs(at[1] - placed[0][0][1]) > 40 for at, _ in placed):
            return None
        (x, north, height), (number, square) = placed[0]
        spots = self.places["zones"].setdefault(str(zone), {"spots": {}})["spots"]
        for name, old in spots.items():
            if old["label"].split(",")[0] == who and abs(old["world"][0] - x) < 3 and abs(old["world"][1] - north) < 3:
                return name
        name = base = slug(who) or "qm"
        more = 2
        while name in spots:
            name, more = f"{base}-{more}", more + 1
        spots[name] = {"world": [round(v, 1) for v in (x, north, height)], "label": f"{who}, {square}" if square else who}
        if number:
            spots[name]["map"] = number
        self.new_spots.setdefault(str(zone), []).append(name)
        return name

    def named(self, text):
        """(zones, people and things, map square) named in a line of wiki text."""
        text = re.sub(r"(?<=\. )If [^.]*\.", "", text)                  # another way of getting there
        text = re.sub(LANDMARK + r"[^\]']*(\]\]|''')", "", text)        # only says where to look
        links = [(m[1].strip(), (m[2] or m[1]).strip().strip("'")) for m in LINK.finditer(text)]
        zones = [(m.start(), self.zones[key(m[1])]) for m in LINK.finditer(text) if key(m[1]) in self.zones]
        # "into A from B": B is where you come from, not where to go.
        zones = [z for at, z in zones if not re.search(r"\b(from|through) (the )?$", text[:at])] or [z for _, z in zones]
        names = [who for pair in links for who in pair] + [LINK.sub(lambda m: m[2] or m[1], m[1]).strip() for m in BOLD.finditer(text)]
        names = [n for n in dict.fromkeys(names) if key(n) not in self.zones and n not in TRAVEL]
        square = SQUARE.search(text)
        return zones, names, square and f"{square[1]}-{int(square[2])}"

    def start(self, text):
        """(zone, spot, person) named in this line of wiki text. The zone or the spot can be None."""
        zones, names, square = self.named(text)
        for zone in zones:
            for who in names:
                if name := self.spot(zone, who, square):
                    return zone, name, who
        # No zone on the line: a person or thing that is only in one zone needs none.
        for who in names if not zones and DOING.search(text) else ():
            if key(who):
                if self.only is None:
                    self.only = {}
                    for zone in self.server.zones:
                        for thing in self.things(zone):
                            self.only.setdefault(thing, []).append(zone)
                found = self.only.get(key(who), [])
                if len(found) == 1 and (name := self.spot(found[0], who, square)):
                    return found[0], name, who
        return (zones[0] if zones else None), None, None

    def walk(self, text):
        """(zone, spot, person) of the first thing to do in a page's walkthrough."""
        if "Walkthrough" not in text:       # else the header's lists of rewards would be read as steps
            return None, None, None
        lines = [s for s in text.split("Walkthrough", 1)[-1].splitlines() if re.match(r"\*(?!\*)", s) and not ASIDE.search(s)]
        first = self.start(lines[0]) if lines else (None, None, None)
        # "Enter the zone." and then "click the thing there": take the thing, if the next line stays in that zone.
        if first[0] and not first[1] and len(lines) > 1 and re.search(r"\b([Ee]nter|[Zz]one)\b", lines[0]):
            zones, _, _ = self.named(lines[1])
            if not zones or zones[0] == first[0]:
                found = self.start(f"[[{self.server.zones[first[0]].replace('_', ' ')}]] {lines[1]}")
                if found[0] == first[0] and found[1]:
                    return found
        return first

    def step(self, zone, spot, who):
        where = self.names.get(zone)
        title = f"Go to {who}" if spot else f"Go to {where}" if where else WALK
        note = f"{self.places['zones'][str(zone)]['spots'][spot]['label']}." if spot else "BG Wiki says what to do."
        step = {"title": title, "note": note, "done": [{"completed": True}], "head": title, "text": ""}
        if where:
            step |= {"zone": zone} | ({"spot": spot} if spot else {})
        return step

    def write(self, ident, quest):
        self.files[ident] = quest
        self.made.append(ident)

    def missions(self, series):
        log, category, page_name, label, first, current = MISSIONS[series]
        table = self.server.numbers("scripts/globals/missions.lua", f"xi.mission.log_id.{log}")
        rows = re.findall(r"^\|(?:[^|\[\n]*\|)?[ \t]*(\d+(?:-\d+)*)[ \t]*\n\|(?:[^|\[\n]*\|)?[ \t]*\[\[([^\]|]*)(?:\|([^\]]*))?\]\]", self.page(category), re.M)
        # What the game reports after the last one, or before any: not a mission.
        rows = [row for row in rows if (row[2] or row[1]).strip() not in ("The Last Verse", "Epilogue Quests")]
        table = {number: name for number, name in table.items() if name not in ("NONE", "THE_LAST_VERSE") or series not in ("zilart", "cop")}
        if series in NATIONS:   # the server also numbers the parts of 2-3 in the other two nations
            table = {number: name for number, name in table.items()
                     if name != "NONE" and not re.search(r"(JOURNEY_TO|EMISSARY|KINGDOMS)_(SANDORIA|BASTOK|WINDURST)2?$", name)}
        if series == "tvr":     # its epilogue is a set of quests, not a mission
            table = {number: name for number, name in table.items() if name != "EPILOGUE"}
        if series == "cop":     # the server also has the chapters' titles and the parts of a mission
            named = {key((shown or target).strip()) for _, target, shown in rows}
            numbers = sorted(table)
            titled = ("ANCIENT_FLAMES_BECKON", "A_TRANSIENT_DREAM", "EMPTINESS_BLEEDS")
            # A chapter's title is current before its first mission: that mission starts there.
            opens = {numbers[numbers.index(n) + 1]: n for n, name in table.items() if name in titled}
            table = {opens.get(number, number): name for number, name in table.items() if re.sub("_I+$", "", name) in named}
        if len(rows) != len(table):
            sys.exit(f"{series}: {len(rows)} missions on the wiki, {len(table)} on the server")
        have = {q["mission"]: ident for ident, q in self.files.items() if "mission" in q and q["current"] == current}
        previous = None
        for i, ((number, target, shown), (mission, server_name)) in enumerate(zip(rows, sorted(table.items()))):
            name = (shown or target).strip()
            if key(name) != re.sub("_I+$", "", server_name):
                self.notes.append(f"{series} {number}: the wiki says {name}, the server {server_name}")
            if mission in have:
                previous = have[mission]
                continue
            ident = slug(name)
            if ident in self.files:
                ident = f"{ident}-{series}"
            page = page_name.format(number)
            if not self.page(page):
                page = target.strip().replace("_", " ")
            text = self.page(page)
            if not text:
                sys.exit(f"{series} {number}: no page for {name}")
            after = rows[i + 1] if i + 1 < len(rows) else None
            quest = {"name": name, "label": f"{label} {number}", "page": page, "order": first + i, "about": ABOUT[series],
                     "checked": False, "stub": True, "mission": mission, "current": current,
                     "requires": [previous] if previous and series != "tvr" else [],     # tvr: nothing would ever show it done
                     "finished": f"Next is {(after[2] or after[1]).strip()}." if after else "This was the last mission.",
                     "steps": [self.step(*self.walk(text))]}
            if series in NATIONS:
                quest["completed"] = {"log": 208, "bit": NATIONS.index(series) * 64 + mission}
            self.write(ident, quest)
            previous = ident

    def listed(self, series):
        """Names of the quests BG Wiki lists for this log. Adoulin has one list, Aht Urhgan has categories on the pages."""
        if series == "adoulin":
            return [field(row, "Name") for row in re.findall(r"\{\{Quest List Row(.*?)\n\}\}", self.page("Category:Adoulin Quests"), re.S)]
        if series == "abyssea":
            # The category lists the quests, and the zones' and storyline's own pages, which are not quests.
            return sorted({m[1].strip() for m in LINK.finditer(self.page("Category:Abyssea Quests"))
                           if not m[1].startswith(("Category:", "Image:", "File:", "Abyssea", "Fame#")) and not m[1].startswith(":")})
        found = {p["title"] for p in pages(FOLDER) if not p["title"].startswith("Category:") and AHT_URHGAN.search(p["wikitext"])}
        # Some pages lack their category; the three zones' lists name them.
        have = {key(name) for name in found}
        for zone in ("Aht Urhgan Whitegate", "Al Zahbi", "Nashmau"):
            found |= {m[1].strip() for m in LINK.finditer(self.page(f"Category:{zone} Quests"))
                      if not m[1].startswith("Category") and key(m[1]) not in have}
        return sorted(found)

    def headed(self, log):
        """{name without spaces: title} of the quest pages. A title like "X (Quest)" also counts as "X";
        of "X (Bastok)" and "X (Windurst)" the one of this log."""
        titles = [title for title, text in ((p["title"], p["wikitext"]) for p in pages(FOLDER))
                  if re.search(r"\{\{\s*Quest Header", text) and not title.startswith(("Category:", "Template:", "User", "BGWiki"))]
        short = {}
        for title in sorted(titles):
            short.setdefault(key(re.sub(r" \([^)]*\)$", "", title)).replace("_", ""), []).append(title)
        # Of several "X (...)" none is taken for plain "X", but the one of this log comes before a page plainly "X".
        own = {name: t for name, found in short.items() for t in found if t.endswith(f"({PLACES.get(log)})")}
        out = {name: found[0] for name, found in short.items() if len(found) == 1}
        return out | {key(t).replace("_", ""): t for t in titles} | own

    def matched(self, series):
        """[(name, page, bit)] of the server's quests of a log that have a page."""
        log = QUEST_LOGS[series][0]
        found, rows = self.headed(log), []
        for bit, server_name in sorted(self.server.numbers("scripts/globals/quests.lua", f"xi.questLog.{log}").items()):
            alias = ALIASES.get((log, server_name))
            title = alias if alias and self.page(alias) else found.get(server_name.replace("_", ""))
            if not title:
                self.notes.append(f"{series}: no wiki page for {server_name} ({bit})")
                continue
            short = re.sub(r" \([^)]*\)$", "", title)
            name = short if key(short) == key(server_name) else title
            if job := next((j for j in JOBS if server_name == f"UNLOCKING_A_MYTH_{j.upper().replace(' ', '_')}"), None):
                name = f"Unlocking a Myth ({job})"
            elif title == "The Rivalry/The Competition":
                name = server_name.replace("_", " ").title()
            rows.append((name, title, bit))
        return rows

    def listed_rows(self, series):
        """The same from the wiki's list of this log, for the logs whose list is the guide."""
        table = {name.replace("_", ""): bit for bit, name in self.server.numbers("scripts/globals/quests.lua", f"xi.questLog.{QUEST_LOGS[series][0]}").items()}
        rows = []
        names = self.listed(series)
        # A few pages are in no list of this log (job artifact quests): take those titled like a quest of the server.
        unnamed = set(table) - {key(name).replace("_", "") for name in names}
        titles = {m[1].strip() for text in self.pages.values() for m in LINK.finditer(text) if key(m[1]).replace("_", "") in unnamed}
        names += sorted({key(t): t for t in titles if self.page(t)}.values())
        for name in names:
            bit = table.pop(key(name).replace("_", ""), None)
            if bit is None:
                self.notes.append(f"{series}: no server number for {name}")
            elif not self.page(name):
                self.notes.append(f"{series}: no wiki page for {name}")
            else:
                rows.append((name, name, bit))
        self.notes += [f"{series}: not in the wiki's list: {name}" for name in table]
        return rows

    def quests(self, series):
        _, first, current, completed, label = QUEST_LOGS[series]
        for ident, quest in self.files.items():
            if series in OLD_LOGS and quest.get("stub") and "mission" not in quest and quest["current"]["log"] == OLD_LOGS[series]:
                quest["current"]["log"], quest["completed"]["log"] = current, completed
                self.made_again.append(ident)
        rows = self.matched(series) if series in BY_PAGE else self.listed_rows(series)
        have = {q["current"]["bit"]: ident for ident, q in self.files.items() if "mission" not in q and q.get("current", {}).get("log") == current}
        idents, taken = {}, set(self.files) | RESERVED
        for name, page, bit in rows:
            ident = have.get(bit)
            if not ident:
                ident = slug(name)
                ident = f"{ident}-{series}" if ident in taken else ident
                taken.add(ident)
            idents[bit] = ident
        # The list is sorted by zone and fame; the story needs each quest after the one before it.
        bits = {}
        for _, page, bit in rows:
            bits.setdefault(page.lower(), bit)
        previous = {bit: [bits[m[1].strip().lower()] for m in LINK.finditer(field(self.page(page), "Previous"))
                          if bits.get(m[1].strip().lower(), bit) != bit][:1] for _, page, bit in rows}
        ordered, seen = [], set()

        def place(bit):
            if bit not in seen:
                seen.add(bit)
                for earlier in previous[bit]:
                    place(earlier)
                ordered.append(bit)
        for _, _, bit in rows:
            place(bit)
        by_bit = {bit: (name, page) for name, page, bit in rows}
        for i, bit in enumerate(ordered):
            if bit in have:
                continue
            name, page = by_bit[bit]
            text = self.page(page)
            found = self.start(field(text, "Start"))
            if not found[1]:
                walked = self.walk(text)
                found = walked if walked[1] or not found[0] else found
            # A name of one word is no link: it would mark ordinary words.
            own = {"page": page} if page != name or " " not in name else {}
            quest = {"name": name, "label": label, **own, "order": first + i, "about": f"{label}.", "checked": False, "stub": True,
                     "current": {"log": current, "bit": bit}, "completed": {"log": completed, "bit": bit},
                     "requires": [idents[b] for b in previous[bit]], "finished": "Quest complete.", "steps": [self.step(*found)]}
            self.write(idents[bit], quest)

    def save(self):
        for ident in self.made + self.made_again:
            (QUESTS / f"{ident}.json").write_text(json.dumps(self.files[ident], indent=2, ensure_ascii=False) + "\n", encoding="utf8")
        # Keep the layout of places.json: new spots go at the end of their zone, new zones at the end.
        text = self.raw
        for zone in sorted(self.new_spots, key=int):
            spots = self.places["zones"][zone]["spots"]
            body = ",\n      ".join(f"{json.dumps(n)}: {json.dumps(spots[n], ensure_ascii=False)}" for n in self.new_spots[zone])
            if f'    "{zone}": {{' in text:
                start = text.index(f'    "{zone}": {{')
                at = text.index("{", text.index('"spots"', start))
                depth = 0
                for end in range(at, len(text)):
                    depth += (text[end] == "{") - (text[end] == "}")
                    if depth == 0:
                        break
                text = f"{text[:end].rstrip()},\n      {body}{text[end:]}"
            else:
                end = text.index('\n  },\n  "sources"')
                text = f'{text[:end]},\n    "{zone}": {{"spots": {{\n      {body}}}}}{text[end:]}'
        if json.loads(text) != self.places:
            sys.exit("places.json came out wrong")
        (QUESTS / "places.json").write_text(text, encoding="utf8")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("server", type=Path)
    parser.add_argument("series", nargs="+", choices=[*MISSIONS, *QUEST_LOGS])
    parser.add_argument("--drive-c", type=Path)
    options = parser.parse_args()
    drive_c = options.drive_c
    config = Path("~/.config/quest-compass/config.json").expanduser()
    if not drive_c and config.exists():
        found = json.loads(config.read_text(encoding="utf8")).get("drive_c")
        drive_c = Path(found) if found else None
    made = Import(Server(options.server), drive_c)
    for series in options.series:
        made.quests(series) if series in QUEST_LOGS else made.missions(series)
    made.save()
    print("\n".join(made.notes))
    steps = [made.files[i]["steps"][0] for i in made.made]
    zone_only, without = sum("zone" in s and "spot" not in s for s in steps), sum("zone" not in s for s in steps)
    print(f"{len(steps)} files, {zone_only} with only a zone, {without} without a place, {sum(map(len, made.new_spots.values()))} new spots")


if __name__ == "__main__":
    main()

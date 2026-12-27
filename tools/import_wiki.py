#!/usr/bin/env python3
"""Add the missions and quests that have no file yet, one step each, from the local copy of BG Wiki and LandSandBoat.

    tools/import_wiki.py SERVER [--drive-c FOLDER] rov soa adoulin     then: tools/build_wiki.py

SERVER is a checkout as in tools/check_quest.py, with scripts/missions/soa too. Names, order and the start come from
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
    "rov": ("ROV", "Category:Rhapsodies of Vanadiel Missions", "Rhapsodies of Vanadiel Mission {}", "Rhapsodies", 72, {"log": 65535}),
    "soa": ("SOA", "Category:Seekers of Adoulin Missions", "Seekers of Adoulin Mission {}", "Adoulin", 1000, {"log": 65535, "series": "soa"}),
}
ABOUT = {"rov": "Rhapsodies of Vana'diel mission.", "soa": "Seekers of Adoulin mission."}
ADOULIN = 2000, 240, 248        # order of the first quest, the logs of current and completed quests
LINK = re.compile(r"\[\[:?([^\]|{}]+)(?:(?:\||\{\{!\}\})([^\]]*))?\]\]")
WALK = "Follow BG Wiki's walkthrough"
TRAVEL = {"Waypoint", "Home Point", "Survival Guide", "Dimensional Portal"}        # named as the way there, not the goal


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
        self.maps = gamemaps.GameMaps(drive_c, tempfile.mkdtemp()) if drive_c else None
        self.zones = {key(name): number for number, name in server.zones.items()}
        self.places = json.loads((QUESTS / "places.json").read_text(encoding="utf8"))
        self.people = json.loads((QUESTS / "search.json").read_text(encoding="utf8"))["people"]
        self.raw = (QUESTS / "places.json").read_text(encoding="utf8")
        self.files = {p.stem: json.loads(p.read_text(encoding="utf8")) for p in QUESTS.glob("*.json")}
        self.new_spots, self.made, self.notes = {}, [], []

    def page(self, title):
        text = self.pages.get(title.lower(), "")
        if redirect := re.match(r"#REDIRECT\s*\[\[([^\]|#]+)", text, re.I):
            return self.page(redirect[1])
        return text

    def spot(self, zone, who):
        """Name of the spot of this person or thing in places.json, adding it when needed. None when not known."""
        found = self.server.things(zone).get(who.lower())
        if not found or not self.maps:
            return None
        x, north, height = found[0]
        maps = self.maps.zones.get(zone, [])
        number = 0 if len(maps) == 1 else self.maps.floor(zone, x, north, height) if maps else None
        if number is None and maps:
            number = self.maps.floor(zone, x, north, height - 3)
        if number is None:
            return None
        square = gamemaps.cell_name(*gamemaps.to_map(maps[number], x, north))
        spots = self.places["zones"].setdefault(str(zone), {"spots": {}})["spots"]
        for name, old in spots.items():
            if old["label"].split(",")[0] == who and abs(old["world"][0] - x) < 3 and abs(old["world"][1] - north) < 3:
                return name
        name = base = slug(who)
        more = 2
        while name in spots:
            name, more = f"{base}-{more}", more + 1
        spots[name] = {"world": [round(v, 1) for v in (x, north, height)], "label": f"{who}, {square}" if square else who}
        if number:
            spots[name]["map"] = number
        self.new_spots.setdefault(str(zone), []).append(name)
        return name

    def start(self, text):
        """(zone, spot, person) named in this line of wiki text. The zone or the spot can be None."""
        links = [(m[1].strip(), (m[2] or m[1]).strip()) for m in LINK.finditer(text)]
        zones = [self.zones[key(target)] for target, _ in links if key(target) in self.zones]
        for zone in zones:
            for target, shown in links:
                for who in (target, shown):
                    if key(who) not in self.zones and who not in TRAVEL and (name := self.spot(zone, who)):
                        return zone, name, who
        # No zone on the line: a person who is only in one zone needs none.
        for target, _ in links:
            found = self.people.get(target, {})
            if not zones and target not in TRAVEL and len(found) == 1 and (name := self.spot(zone := int(next(iter(found))), target)):
                return zone, name, target
        return None, None, None

    def step(self, zone, spot, who):
        title = f"Go to {who}" if spot else WALK
        note = f"{self.places['zones'][str(zone)]['spots'][spot]['label']}." if spot else "BG Wiki says what to do."
        step = {"title": title, "note": note, "done": [{"completed": True}], "head": title, "text": ""}
        if spot:
            step |= {"zone": zone, "spot": spot}
        return step

    def write(self, ident, quest):
        self.files[ident] = quest
        self.made.append(ident)

    def missions(self, series):
        log, category, page_name, label, first, current = MISSIONS[series]
        table = self.server.numbers("scripts/globals/missions.lua", f"xi.mission.log_id.{log}")
        rows = re.findall(r"^\|[ \t]*(\d(?:-\d+)+)[ \t]*\n\|[ \t]*\[\[([^\]|]*)(?:\|([^\]]*))?\]\]", self.page(category), re.M)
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
            walk = text.split("Walkthrough", 1)[-1]
            line = next((s for s in walk.splitlines() if s.startswith("*")), "")
            after = rows[i + 1] if i + 1 < len(rows) else None
            quest = {"name": name, "label": f"{label} {number}", "page": page, "order": first + i, "about": ABOUT[series],
                     "checked": False, "stub": True, "mission": mission, "current": current,
                     "requires": [previous] if previous else [],
                     "finished": f"Next is {(after[2] or after[1]).strip()}." if after else "This was the last mission.",
                     "steps": [self.step(*self.start(line))]}
            self.write(ident, quest)
            previous = ident

    def adoulin(self):
        first, current, completed = ADOULIN
        table = {name.replace("_", ""): bit for bit, name in self.server.numbers("scripts/globals/quests.lua", "xi.questLog.ADOULIN").items()}
        listed = re.findall(r"\{\{Quest List Row(.*?)\n\}\}", self.page("Category:Adoulin Quests"), re.S)
        rows = []
        for row in listed:
            name = field(row, "Name")
            bit = table.pop(key(name).replace("_", ""), None)
            if bit is None:
                self.notes.append(f"adoulin: no server number for {name}")
            elif not self.page(name):
                self.notes.append(f"adoulin: no wiki page for {name}")
            else:
                rows.append((name, bit))
        self.notes += [f"adoulin: not in the wiki's list: {name}" for name in table]
        have = {q["current"]["bit"]: ident for ident, q in self.files.items() if q.get("current", {}).get("log") == current}
        idents, taken = {}, set(self.files)
        for name, bit in rows:
            ident = have.get(bit)
            if not ident:
                ident = slug(name)
                ident = f"{ident}-adoulin" if ident in taken else ident
                taken.add(ident)
            idents[name.lower()] = ident
        # The list is sorted by zone and fame; the story needs each quest after the one before it.
        previous = {name.lower(): [m[1].strip().lower() for m in LINK.finditer(field(self.page(name), "Previous")) if m[1].strip().lower() in idents][:1]
                    for name, _ in rows}
        ordered, seen = [], set()

        def place(name):
            if name not in seen:
                seen.add(name)
                for earlier in previous[name]:
                    place(earlier)
                ordered.append(name)
        for name, _ in rows:
            place(name.lower())
        by_name = {name.lower(): (name, bit) for name, bit in rows}
        for i, (name, bit) in enumerate(by_name[n] for n in ordered):
            if bit in have:
                continue
            text = self.page(name)
            before = [idents[n] for n in previous[name.lower()]]
            quest = {"name": name, "label": "Adoulin quest", "order": first + i, "about": "Adoulin quest.", "checked": False, "stub": True,
                     "current": {"log": current, "bit": bit}, "completed": {"log": completed, "bit": bit},
                     "requires": before[:1], "finished": "Quest complete.", "steps": [self.step(*self.start(field(text, "Start")))]}
            self.write(idents[name.lower()], quest)

    def save(self):
        for ident in self.made:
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
    parser.add_argument("series", nargs="+", choices=[*MISSIONS, "adoulin"])
    parser.add_argument("--drive-c", type=Path)
    options = parser.parse_args()
    drive_c = options.drive_c
    config = Path("~/.config/quest-compass/config.json").expanduser()
    if not drive_c and config.exists():
        found = json.loads(config.read_text(encoding="utf8")).get("drive_c")
        drive_c = Path(found) if found else None
    made = Import(Server(options.server), drive_c)
    for series in options.series:
        made.adoulin() if series == "adoulin" else made.missions(series)
    made.save()
    print("\n".join(made.notes))
    without = sum("zone" not in made.files[i]["steps"][0] for i in made.made)
    print(f"{len(made.made)} files, {without} without a spot, {sum(map(len, made.new_spots.values()))} new spots")


if __name__ == "__main__":
    main()

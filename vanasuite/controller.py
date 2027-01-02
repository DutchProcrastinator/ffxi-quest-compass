"""What the window does, whichever toolkit draws it: the page's messages, following the game, the saved state. No GUI code.

The window (front) gives: evaluate(script), load_page(), show_screen("loading" or "guide"), ask_folder(problem),
choose_folder(), toast(text, sticky=False), subtitle(text), later(function, value) to run on the thread that calls us,
locate(folder) returning what to keep in the config for it, and add_menu_entry()."""
import json
import math
import os
import re
import struct
import sys
import threading
import time
from pathlib import Path
from typing import NamedTuple

from . import banners, currencies, demo, gathering, items, models, pace, prices, profile, records, setup, upgrades
from .gamemaps import ADDON_DATA, SUPERWARP, GameMaps, OfflineMaps, SavedMaps, find_ignoring_case, grid_shift
from .collect import DEFAULT
from . import report
from .floors import REACH
from .guide import CAMPAIGNS, EXPANSIONS, Guide, last_seen, series_of, set_game_clock, MOUNTS, MARKER
from .shapes import checked
from .travel import CLAIM, KINDS, WARP

ROOT = Path(__file__).resolve().parent.parent
TICK_MS, SILENT_AFTER, LOOK_AGAIN = 200, 8, 5      # seconds, the last two
BONUSES = {249: "experience point", 579: "capacity point"}     # the game's status effects for them: Dedication, Commitment
GONE_AFTER = 10                                                 # seconds: after a zone change the game may send the effects late
SETTLE = 5                                                      # seconds after arriving, for the game to send what you wear
STYLES = ("mythril", "crystal", "cartographer")                  # the looks of the window, as the add-on's
PAGES = ("log", "ports", "tour", "currencies", "guides", "settings", "profile", "inventory", "equipment", "upgrades")
# The only commands the page may copy or send: what travel.superwarp() makes, FastCS off or on, and
# the in-game version's own. The add-on checks again.
# A first word such as "missing" or "return" makes Superwarp do something else than travel to a place.
COMMAND = re.compile(r"//(?:ca port|po return|ew (?:enter|exit)|lua (?:un)?load fastcs|vanasuite|"
                     r"(?!.* (?i:all|a|party|p|set)(?: |$))(?!ca (?i:port)(?: |$))(?:hp|sg|wp|po|ca|un) "
                     r"(?!(?i:missing|help|warp|w|return|assault|domain|enter|exit)(?: |$))[A-Za-z][A-Za-z0-9 '\[\]().#-]*)")
OPEN_INGAME = "//vanasuite"        # About's button: the add-on loads the in-game version and opens it
INGAME = "addons/vanasuite/vanasuite.lua"
PICKUP = 3          # seconds for the add-on to take a command
TYPES = {".html": "text/html", ".css": "text/css", ".js": "text/javascript", ".png": "image/png", ".webp": "image/webp"}


class Dirs(NamedTuple):
    config: Path    # config.json: where the game is
    state: Path     # state.json: what the game does not keep
    cache: Path
    saved: Path     # maps kept for offline use


def load(path):
    try:
        data = json.loads(path.read_text(encoding="utf8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_suffix(".part")
    part.write_text(json.dumps(data, indent=1), encoding="utf8")
    os.replace(part, path)

SQUARE_COLOURS = 3


class GameFiles:
    """The add-on's two files. A file caught half-written is ignored until the next look."""
    def __init__(self, folder):
        self.folder, self.stamps, self.data = folder, {}, {name: {} for name in ("position", "progress", "profile", "items")}

    def read(self):
        for name in self.data:
            path = self.folder / f"{name}.json"
            try:
                stamp = path.stat().st_mtime_ns
            except OSError:
                continue
            if stamp != self.stamps.get(name):
                found = load(path)
                if found:
                    self.data[name], self.stamps[name] = checked(name, found), stamp
        age = time.time() - self.stamps.get("position", 0) / 1e9
        return self.data["position"], self.data["progress"], age < SILENT_AFTER

    def about(self, name):
        """The add-on's profile or bags, only when they are of the character who is playing."""
        found, character = self.data[name], self.data["progress"].get("character")
        return found if found.get("character") == character else {}


class Controller:
    def __init__(self, front, dirs, config, is_demo, notifier):
        self.front, self.dirs = front, dirs
        self.report_note = ""
        self.config, self.is_demo = config, is_demo
        self.state = load(dirs.state)
        self.option, self.number, self.place, self.last = None, None, None, None
        self.floor = None, None     # zone, and which of its maps the player is on
        self.height = None          # the player's, of the ground below a marker that has none of its own
        self.page, self.page_shown = "", None       # "ports", "tour", "currencies", "guides", "settings" or "" for the main page, and what it showed last
        self.res, self.icons, self.banners = None, {}, {}    # Windower's lists, and the pictures read so far
        self.grids = {}     # a map's file to where its grid lines are
        self.pictures = {}          # model number -> picture of a monster
        self.has_superwarp = self.has_fastcs = False
        self.fastcs_off = False     # unloaded with our button, and not loaded again since
        self.sent = None            # (when, file) of a command the add-on has not taken yet
        self.tour_key, self.tour_plan, self.tour_to = None, None, None      # what the plan was made for; (rows, lost); its next stop
        self.seen = None            # (progress, events) the page was last filled with
        self.destination = None     # (zone, spot or teleporter) of a route the player asked for, or the name of an item to buy
        self.back = []              # where the player was before each click on a link, for "Go back"
        self.words = ""             # what is typed in the search field of the records
        self.peek = None            # index of a step the player is reading, not the current one
        self.left = None            # which progress file was there at the title screen: the character before
        self.ready = False
        self.saved, self.offline, self.looked = SavedMaps(dirs.saved), False, 0      # offline: the game's folder is not there
        self.running, self.finished = None, None    # the quest under way; the one just finished
        self.gone = {}              # (character, bonus) -> since when it is missing
        self.arrival, self.warp = None, False       # the arrival looked at; the Warp Ring warning is showing
        self.notifier = notifier
        self.maps, self.install = None, None
        self.prices = {}            # server -> what was read of its Auction House: {"when", "items"}
        self.pricing, self.price_failed = None, {}      # the server being read; server -> (when, why) it failed

    def use_folder(self, folder):
        """A folder the player chose: opens the game when it is complete, and adds the app to the menu."""
        found = self.front.locate(folder)
        if not found:
            self.front.toast("No FFXI with Windower 4 in that folder")
            return
        self.config.update(found)
        self.open_game()
        save_wanted = self.maps or not setup.installed(self.config)     # half an answer is kept too
        if save_wanted and not self.is_demo:
            save(self.dirs.config, self.config)
        if self.maps and not self.is_demo:
            try:
                self.front.add_menu_entry()
            except OSError as error:
                self.front.toast(f"No app menu entry: {error.strerror or error}")

    def install_addon(self):
        """Puts the add-on in Windower when it is missing or old. Returns whether it is new there."""
        try:
            done = setup.install_addon(self.install[1])
        except OSError as error:
            self.front.toast(f"Can't copy the add-on: {error.strerror}", sticky=True)
            return False
        if done == "updated":
            self.front.toast("Add-on updated. In the game: //lua reload vanasuitelink", sticky=True)
        return done == "new"

    def open_game(self):
        self.maps, self.offline, problem = None, False, None
        self.install = setup.installed(self.config)
        if self.install:
            try:
                self.maps = GameMaps(*self.install, self.dirs.cache, self.saved if self.saving() else None)
            except (OSError, ValueError) as error:
                problem = f"This folder doesn't work: {error}."
                if isinstance(error, OSError) and not self.is_demo:
                    self.open_saved()
        if self.maps:
            game, windower = self.install or (None, None)
            self.guide = Guide(ROOT / "quests", self.maps.zones, self.maps.names)
            self.guide.floor = self.maps.floor
            self.guide.dialog = self.maps.dialog
            self.has_superwarp = bool(windower) and (windower / SUPERWARP).is_file()
            self.has_fastcs = bool(windower) and find_ignoring_case(windower, "addons/fastcs/fastcs.lua") is not None
            self.files = GameFiles(self.saved.folder if self.offline else windower / ADDON_DATA)
            self.res, self.icons, self.banners, self.pictures = profile.Resources(windower or Path()), {}, {}, {}
            self.keep_table()
            self.trip = self.seen = None
            self.front.load_page()
            new = not self.is_demo and not self.offline and self.install_addon()
            self.front.show_screen("loading" if new else "guide")
        else:
            self.front.ask_folder(problem)

    # Maps for when the game's folder is not there

    def saving(self):
        """On unless the player turned it off. The demo saves nothing."""
        return not self.is_demo and self.state.get("save_maps", True) is not False

    def settings(self):
        """What the settings page shows."""
        return {"version": report.version(ROOT), "reportNote": self.report_note,
                "style": self.state.get("style") if self.state.get("style") in STYLES else "mythril",
                "wording": "wiki" if self.state.get("wording") == "wiki" else "own",
                "saveMaps": self.state.get("save_maps", True) is not False, "notify": self.state.get("notify", True) is not False,
                "dangers": self.state.get("dangers", True) is not False, "stepIcons": self.state.get("step_icons") is True,
                "dangersOnFoot": self.state.get("dangers_on_foot") is True, "zoomRoute": self.state.get("zoom_route") is True,
                "zoomClose": self.state.get("zoom_close") is True, "superwarp": self.state.get("superwarp", True) is not False,
                "fastcs": self.state.get("fastcs", True) is not False,
                "sendCommands": self.state.get("send_commands") is True, "warpRing": self.state.get("warp_ring", True) is not False,
                "rings": self.state.get("rings", True) is not False,
                "timing": self.state.get("timing", True) is not False,
                "wpm": pace.own(self.state.get("reading_wpm")),
                "countSlow": self.state.get("count_slow") is True, "countFast": self.state.get("count_fast") is True,
                "speedNote": pace.note(self.state.get("reading", {}), self.state.get("timing", True) is not False,
                                       pace.own(self.state.get("reading_wpm")), *self.limits())}

    def limits(self):
        """Whether cutscenes read slower, and faster, than the limits count too."""
        return self.state.get("count_slow") is True, self.state.get("count_fast") is True

    def change_settings(self, change):
        if change.get("style") in STYLES:
            self.state["style"] = change["style"]
        if change.get("wording") in ("own", "wiki"):
            self.state["wording"] = change["wording"]
        for name, key in (("dangersOnFoot", "dangers_on_foot"), ("zoomRoute", "zoom_route"), ("zoomClose", "zoom_close"),
                          ("superwarp", "superwarp"), ("fastcs", "fastcs"), ("sendCommands", "send_commands"),
                          ("warpRing", "warp_ring"), ("rings", "rings"), ("timing", "timing"),
                          ("countSlow", "count_slow"), ("countFast", "count_fast")):
            if name in change:
                self.state[key] = bool(change[name])
        if "wpm" in change:     # empty or not a speed: measured again
            self.state["reading_wpm"] = pace.own(change["wpm"])
        if "stepIcons" in change:
            self.state["step_icons"] = bool(change["stepIcons"])
        if "dangers" in change:
            self.state["dangers"] = bool(change["dangers"])
        if "notify" in change:
            self.state["notify"] = bool(change["notify"])
        if "saveMaps" in change:
            self.state["save_maps"] = bool(change["saveMaps"])
            if isinstance(self.maps, GameMaps):
                self.maps.saved = self.saved if self.saving() else None
                self.keep_table()
                if self.place:
                    self.maps.save_zone(self.place[0])
        self.keep()

    def open_saved(self):
        """Shows the saved maps and the last known state."""
        try:
            self.maps = OfflineMaps(self.saved)
        except (OSError, ValueError, KeyError):
            return          # nothing saved yet
        self.offline = True
        self.floor = tuple(self.state.get("floor", (None, None)))

    def keep_table(self):
        if self.saving() and not self.offline:
            try:
                self.saved.keep_table(self.maps.zones, self.maps.names)
            except OSError as error:
                print(f"Can't save the zones: {error}", file=sys.stderr)

    def keep_reports(self):
        if self.maps and self.saving() and not self.offline:
            try:
                self.saved.keep_reports(self.files.folder)
            except OSError as error:
                print(f"Can't save the last state: {error}", file=sys.stderr)

    def look_for_game(self):
        """Goes back to the game's own files as soon as they are there again."""
        if time.monotonic() - self.looked > LOOK_AGAIN:
            self.looked = time.monotonic()
            if (self.install[0] / "FFXiMain.dll").exists():
                self.ready = False
                self.open_game()

    def on_message(self, message):
        if message.get("ready"):
            self.ready, self.last, self.page, self.page_shown = True, None, "", None     # a new page shows the main one
            routes = {name: [self.guide.destination_label(*to) for to in found] for name, found in self.guide.routes.items()}
            self.front.evaluate(f"setLinks({json.dumps(self.guide.links)}, {json.dumps(routes)}, {json.dumps(self.guide.spawns)}, {json.dumps(self.guide.quest_links)}, {json.dumps(list(self.guide.sellers))}, {json.dumps(self.guide.longer)})")
        if "search" in message and self.maps:       # needs nothing from the rest of the page
            text = str(message["search"])
            self.call("showFound", text, self.guide.search.find(text, self.place and self.place[0]))
            return
        if "grid" in message and self.maps:
            zone, number = message["grid"]
            self.call("setGrid", f"{zone}-{number}", self.grid(zone, number))
            return
        if "look" in message and self.maps:
            kind, name, zone = message["look"]
            found = self.guide.search.show(kind, name, zone, self.place and self.place[0])
            if found:
                self.call("showPlace", found)
            return
        if "maps" in message and self.maps:
            name = str(message["maps"])
            # A link in the list of steps means that step, elsewhere the one in view.
            view, number = self.last or {}, message.get("step")
            steps = view.get("steps", []) + view.get("extras", [])      # as listed
            step = steps[number] if isinstance(number, int) and 0 <= number < len(steps) else view
            words = ". ".join(step.get(key, "") for key in ("title", "note", "text"))
            found = self.guide.link_maps(name, step.get("spots", ()), *(self.place or (None, None))[:2], words=words)
            if found:
                self.call("showMaps", name, found)
            return
        if "command" in message:
            self.command(str(message["command"]))
            return
        if "square" in message and self.maps:
            self.mark_square(*message["square"])
        moved = any(k in message for k in ("quest", "expansion", "destination", "go", "claim", "tour", "rewind", "peek", "nation", "marker"))
        sought = "seller" in message and self.maps and bool(self.guide.sold(str(message["seller"])))
        if sought or moved and message.get("link") and message.get("destination", True) is not None:
            self.remember()
        elif moved:
            self.back = []      # gone elsewhere: nothing to go back to
        if any(k in message for k in ("quest", "expansion", "destination", "go", "claim", "tour", "rewind", "marker")):
            self.peek = None
        if "peek" in message and self.maps:
            self.peek = None if message["peek"] is None else int(message["peek"])
            self.option, self.number = None, None
            if self.peek is not None:
                self.destination = None
        if "rewind" in message and self.maps and self.seen:
            memory, quest = self.memory(), self.shown
            memory["manual"][quest], memory["undone"][quest] = self.guide.rewind(
                self.guide.by_id[quest], *self.seen, int(message["rewind"]), memory["manual"].get(quest, 0), memory["undone"].get(quest, ()))
            self.keep()
        if sought:
            self.destination, self.peek, self.option, self.number = str(message["seller"]), None, None, None
        if message.get("back") and self.back and self.maps:
            self.go_back()
        if "records" in message:
            self.words, self.page_shown = str(message["records"]), None
        if "keep" in message and self.maps:
            for place, on in message["keep"].items():
                if place in ("inventory", "storage"):
                    self.memory()[f"keep_{place}"] = bool(on)
            self.keep()
        if "prices" in message and self.maps:
            wanted = message["prices"]
            server, limit = wanted.get("server"), wanted.get("limit")
            self.state["ah_server"] = server if server in prices.SERVERS else None
            if limit in prices.LIMITS:
                self.state["ah_limit"] = limit
            self.state["ah_daily"] = bool(wanted.get("daily"))
            self.price_failed.pop(server, None)      # chosen again: try again now
            self.keep()
        if "junk" in message and self.maps:
            self.state["junk"] = bool(message["junk"])
            self.keep()
        if "option" in message:
            self.option = str(message["option"])
        if "destination" in message and self.maps:
            name, number = message["destination"] or (None, 0)
            if name is None and not self.destination:       # back from the teleports route, not from a route asked during it
                self.tour()["on"] = False
                self.keep()
            self.destination = self.guide.routes[name][number] if name in self.guide.routes else None
            self.option, self.number = None, None
        if "go" in message and self.maps:           # a place from the search
            zone, name = message["go"]
            if zone in self.guide.ways.by_zone and (name is None or self.guide.search.spot(zone, name)):
                self.destination, self.option, self.number = (zone, name), None, None
        if "marker" in message and self.maps:
            self.place_marker(*message["marker"])
        if "claim" in message and self.maps:
            zone, name = message["claim"]
            self.destination = (zone, name) if self.guide.claim_spot(zone, name) else None
            self.option, self.number = None, None
        if message.get("nation") in CAMPAIGNS and self.maps and self.seen:
            self.change_nation(message["nation"])
        if "page" in message:
            self.show_page(message["page"])
        if "tour" in message and self.maps:
            self.change_tour(message["tour"])
        if "settings" in message:
            self.change_settings(message["settings"])
        if message.get("report"):
            self.report()
        if message.get("warpSeen"):
            self.warp = False
        if message.get("resetSpeed"):      # what was timed; the answers already seen stay seen
            self.state.setdefault("reading", {})["samples"] = []
            self.keep()
        if "bonusSeen" in message and self.maps:
            self.memory()["lost"] = []
            self.keep()
        if message.get("folder"):
            self.front.choose_folder()
        if "marks" in message and self.maps:
            self.mark(message["marks"])
        if "use" in message and self.maps:
            self.use(*message["use"])
        if "map" in message:
            self.number = int(message["map"])
        if "extra" in message and self.maps:
            self.guide.tick_extra(self.guide.by_id[self.shown], self.memory(), int(message["extra"]))
            self.keep()
        if "manual" in message and self.maps:
            self.memory()["manual"][self.shown] = int(message["manual"])
            if not self.is_demo:
                save(self.dirs.state, self.state)
        if "undo" in message and self.maps and self.seen:
            memory, quest = self.memory(), self.shown
            memory["manual"][quest], memory["undone"][quest] = self.guide.undo(
                self.guide.by_id[quest], *self.seen, memory["manual"].get(quest, 0), memory["undone"].get(quest, ()))
            if not self.is_demo:
                save(self.dirs.state, self.state)
        if ("quest" in message or "expansion" in message) and self.maps:
            memory = self.memory()
            memory["quest"] = message.get("quest") if message.get("quest") in self.guide.by_id else None
            if message.get("expansion") in [e[0] for e in EXPANSIONS]:
                memory["expansion"] = message["expansion"]
            elif "expansion" in message and message["expansion"] is None:     # the whole story
                memory.pop("expansion", None)
            self.tour()["on"] = False
            self.running, self.finished, self.destination = None, None, None
            memory.pop("running", None)
            if not self.is_demo:
                save(self.dirs.state, self.state)
        self.tick()

    def command(self, text):
        """A command's button: copies it, or, when the player chose so in Settings, sends it to the game through the add-on.
        About's button for the in-game version always sends: it is there for nothing else."""
        if not COMMAND.fullmatch(text):
            return
        opens = text == OPEN_INGAME
        if not opens and self.state.get("send_commands") is not True:
            self.front.copy(text)
            return
        if self.is_demo:
            self.front.toast("The demo sends nothing")
            return
        alive = False
        if self.maps and not self.offline:
            position, progress, alive = self.files.read()
        if not alive or not progress.get("character"):
            self.front.toast("The game is not running")
            return
        if position.get("logged_in") is False:      # the character is the last one's: nothing is left for the next login
            self.front.toast("Log in to a character first")
            return
        if opens and not find_ignoring_case(self.install[1], INGAME):
            self.front.toast("The in-game version is not in Windower's addons folder: get it under Releases")
            return
        try:
            self.sent = time.monotonic(), setup.send_command(self.install[1], progress["character"], text)
        except OSError as error:
            self.front.toast(f"Can't send the command: {error.strerror or error}")
            return
        if text.endswith(" fastcs"):
            self.fastcs_off = text == "//lua unload fastcs"
        self.front.toast("Opening the companion in the game" if opens else f"Sent {text}")

    def report(self):
        """Saves the list of completed quests and opens a new GitHub issue with it, for the player to submit."""
        if self.is_demo:
            self.report_note = "The demo has no quests of yours to report."
            return
        progress = self.seen[0] if self.seen else {}
        if not self.maps or not progress.get("quests"):
            self.report_note = "The game has not sent your quest logs yet: change zones once."
            return
        rows = [(q["id"], q["name"], report.checksum(ROOT / "quests" / f"{q['id']}.json"))
                for q in sorted(self.guide.quests, key=lambda q: (q["order"], q["id"])) if self.guide.completed(q, progress)]
        if not rows:
            self.report_note = "No completed quests found."
            return
        text = report.listing(rows, f"the app, version {report.version(ROOT)}")
        path = self.dirs.saved.parent / report.FILE
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf8")
        except OSError as error:
            self.report_note = f"Can't save the list: {error.strerror or error}"
            return
        link, filled = report.address(text)
        if not filled:
            self.front.open_url(path.parent.as_uri())
        self.front.open_url(link)
        self.report_note = (f"{len(rows)} quests, saved as {path}. " +
                            ("Submit the issue in your browser." if filled else
                             "Drag that file into the issue in your browser, then submit it."))

    def check_sent(self):
        """Says when the add-on did not take a command, and takes it back."""
        if not self.sent or time.monotonic() - self.sent[0] < PICKUP:
            return
        file, self.sent = self.sent[1], None
        try:
            file.unlink()
        except OSError:
            return          # taken
        self.front.toast("The add-on did not take the command. In the game: //lua reload vanasuitelink", sticky=True)

    def remember(self):
        """Keeps where the player is, for "Go back" after a click on a link."""
        if not self.maps:
            return
        memory = self.memory()
        self.back.append({"destination": self.destination, "peek": self.peek, "option": self.option, "number": self.number,
                          "page": self.page, "place": self.place, "quest": memory.get("quest"), "running": memory.get("running"),
                          "tour": self.tour()["on"]})

    def go_back(self):
        was, memory = self.back.pop(), self.memory()
        memory["quest"], memory["running"], self.tour()["on"] = was["quest"], was["running"], was["tour"]
        self.running, self.finished, self.place = was["running"], None, was["place"]
        self.destination, self.peek, self.option, self.number = was["destination"], was["peek"], was["option"], was["number"]
        self.keep()
        self.show_page(was["page"])

    def change_nation(self, name):
        """The dropdown under the steps: whose quests in Wings of the Goddess, or whose missions in the original story."""
        memory, progress = self.memory(), self.seen[0]
        if self.guide.expansion(self.guide.by_id[self.shown]) == "wotg":
            memory["campaign"] = name
            self.guide.join(name)
            memory["quest"], memory["expansion"] = None, "wotg"
        else:
            self.guide.home = None
            memory["home"] = None if name == self.guide.home_of(progress) else name
            self.guide.home = memory["home"]
            missions = [q for q in self.guide.quests if "mission" in q and series_of(q) == name]
            after = next((q for q in missions if not self.guide.completed(q, progress)), missions[-1])
            memory["quest"], memory["expansion"] = after["id"], "original"
        memory.pop("running", None)
        self.running = self.finished = self.destination = None
        self.tour()["on"] = False
        self.keep()

    def call(self, function, *values):
        """Runs a function of the page."""
        self.front.evaluate(f"{function}({', '.join(map(json.dumps, values))})")

    def mark(self, changes):
        """Remember which teleporters the player has. None goes back to what the game says."""
        marks = self.memory().setdefault("marks", {})
        known = {p["own"] for p in [*self.guide.ways.points.values(), *self.guide.ways.ships]}
        for name, value in changes.items():
            if name == WARP and value in self.guide.ways.arrive or name in known and isinstance(value, bool):
                marks[name] = value
            elif value in (None, ""):
                marks.pop(name, None)
        if not self.is_demo:
            save(self.dirs.state, self.state)

    def use(self, kind, on):
        """Whether routes may go by this kind of travel, or Warp. Off stays off until switched on again."""
        if kind == WARP or kind in KINDS:
            memory = self.memory()
            unused = set(memory.get("unused", ())) - {kind} | (set() if on else {kind})
            memory["unused"] = sorted(unused)
            self.keep()

    def marks(self, memory):
        """What the player says about teleporters, and the ways of travel they switched off."""
        return memory.get("marks", {}) | {"unused": memory.get("unused", [])}

    def show_page(self, page):
        self.page, self.page_shown = page if page in PAGES else "", None
        if self.page == "tour" and self.maps and not self.tour()["on"]:
            self.tour_key = None        # from where the player is now
        if self.maps and self.ready:
            self.front.evaluate(f"openPage({json.dumps(self.page)})")
            self.tick()

    def keep(self):
        if not self.is_demo:
            save(self.dirs.state, self.state)

    # The fastest missing teleports route

    def tour(self):
        """The player's choices for it, per character."""
        return self.memory().setdefault("tour", {"on": False, "kinds": list(DEFAULT), "skip": []})

    def change_tour(self, change):
        choice = self.tour()
        if "on" in change:
            choice["on"], self.destination = bool(change["on"]), None
        if change.get("kind") in CLAIM:
            choice["kinds"] = [k for k in CLAIM if (change["value"] if k == change["kind"] else k in choice["kinds"])]
        if change.get("skip") in self.guide.ways.points:
            choice["skip"] = [*choice["skip"], change["skip"]]
        if "unskip" in change:
            choice["skip"] = [i for i in choice["skip"] if i not in change["unskip"]]
        if "again" in change:
            self.tour_key = None
        self.keep()

    def plan_tour(self, position, progress, marks):
        """Every missing teleporter. Makes a new plan when what is missing, chosen or owned changed; until it is ready the old one goes on."""
        guide, choice = self.guide, self.tour()
        missing = guide.collector.missing(CLAIM, progress, marks)
        stops = [p for p in missing if p["kind"] in choice["kinds"] and p["id"] not in choice["skip"]]
        have = frozenset(name for name, (state, _) in guide.ways.owned(progress, marks).items() if state)
        start = self.start(position)
        # A place that becomes known, or another home point to warp to: plan again.
        key = getattr(self, "character", None), frozenset(p["id"] for p in stops), have, start is None, marks.get(WARP), tuple(marks["unused"])
        if key != self.tour_key:
            if self.tour_key and self.tour_key[0] == key[0] and self.tour_plan:
                self.tour_plan = tuple([r for r in part if (r[0] if isinstance(r, tuple) else r)["id"] in key[1]] for part in self.tour_plan)
            else:
                self.tour_plan = None
            self.tour_key = key
            order = guide.collector.prepare(start, stops, progress, marks)

            def ready(found):
                if key is self.tour_key:        # else something changed meanwhile, and a newer plan is on its way
                    self.tour_plan = [(stops[i], seconds) for i, seconds in found[0]], [stops[i] for i in found[1]]
                    self.tick()
            threading.Thread(target=lambda: self.front.later(ready, order.best()), daemon=True).start()
        return missing

    def start(self, position):
        """(zone, x, north) to plan from: where the player is, or was before logging out. None when never seen."""
        if position.get("zone") and position.get("logged_in") is not False:
            return position["zone"], position.get("x"), position.get("y")
        last = self.memory().get("last")
        return tuple(last) if last else None

    def remember_place(self, position, memory):
        """Keeps where this character is, for planning after a logout. Written on a new zone, and when the window closes."""
        written = self.files.stamps.get("progress")
        if position.get("logged_in") is False:
            self.left = written
        elif position.get("zone") and "x" in position and written and written != self.left:   # else the file may still be another character's
            before, memory["last"] = memory.get("last"), [position["zone"], position["x"], position["y"]]
            if not before or before[0] != position["zone"]:
                save(self.dirs.state, self.state)

    def mark_square(self, zone, number, column, row):
        """A click on a square: the next colour, and after the last one none."""
        if not (0 <= column < 15 and 0 <= row < 15):
            return
        squares = self.memory().setdefault("squares", {})
        marked = squares.setdefault(f"{zone}-{number}", {})
        name = f"{chr(65 + column)}-{row + 1}"
        marked[name] = (marked.get(name, 0) + 1) % (SQUARE_COLOURS + 1)
        if not marked[name]:
            del marked[name]
        if not marked:
            del squares[f"{zone}-{number}"]
        self.keep()

    def place_marker(self, zone, number, px, py, near):
        """A double click at px, py of a map: the marker goes there, with a route to it. On the marker itself
        (near: how close counts) it is removed, or when the route goes elsewhere it leads there again."""
        if number not in range(len(self.guide.zones.get(zone, ()))):
            return
        memory = self.memory()
        marker = memory.get("marker")
        mine = (zone, MARKER)
        if marker and (marker["zone"], marker["map"]) == (zone, number) and math.dist(marker["at"], (px, py)) <= near:
            if self.destination == mine:
                del memory["marker"]
                self.destination = None
            else:
                self.destination = mine
        else:
            _, scale, dx, dy, _ = self.guide.zones[zone][number]
            height = self.maps.height(zone, (px + dx) / scale, -(py + dy) / scale, number)
            if height is None and self.place and self.floor == (zone, number):
                height = self.height      # no ground found: about as high as you are on that map
            memory["marker"] = self.guide.marker_spot(zone, number, px, py, height)
            self.destination = mine
        self.guide.marker = memory.get("marker")
        self.option = None
        if self.place and zone == self.place[0]:
            self.number = number        # the map it was placed on stays in view
        self.keep()

    def memory(self, character=None):
        """What the game does not keep: finished cutscenes, steps ticked by hand and ticks taken back."""
        if character is not None and str(character) != getattr(self, "character", None):
            self.character = str(character)
            self.running, self.finished, self.destination, self.back = None, None, None, []
            self.peek, self.number, self.option = None, None, None
        key = "demo" if self.is_demo else getattr(self, "character", "0")
        memory = self.state.setdefault("characters", {}).setdefault(key, {"events": [], "manual": {}})
        if not isinstance(memory["manual"], dict):      # before 2026-12-27 there was one quest
            memory["manual"] = {"better-part-of-valor": memory["manual"]}
        memory.setdefault("undone", {})
        return memory

    def watch_bonus(self, progress, memory, playing):
        """The warning for a ring's bonus that ran out, or "". Also one that ran out while the app was closed."""
        had, lost = set(memory.get("bonus", [])), set(memory.get("lost", []))
        if playing and "bonus" in progress:     # else an older add-on, or nobody is playing: nothing can be told
            have = set(progress["bonus"]) & BONUSES.keys()
            now, before = time.monotonic(), (had, lost)
            gone = {(self.character, b): self.gone.get((self.character, b), now) for b in had - have}
            ended = {b for (_, b), since in gone.items() if now - since >= GONE_AFTER}
            self.gone = gone
            had, lost = had - ended | have, lost | ended - have
            lost -= have
            if (had, lost) != before:
                memory["bonus"], memory["lost"] = sorted(had), sorted(lost)
                self.keep()
        else:
            self.gone = {}
        names = " and ".join(BONUSES[b] for b in sorted(lost))
        ran = "bonuses have" if len(lost) > 1 else "bonus has"
        return f"Your {names} {ran} run out. Use your ring again if you want it." if names and self.state.get("rings", True) is not False else ""

    def watch_warp(self, progress, playing, now):
        """The warning for a Warp Ring still on after you arrived somewhere, or ""."""
        arrival = playing and "arrived" in progress and (progress.get("character"), progress["arrived"]) or None
        if arrival != self.arrival:
            self.warp = False
            if not arrival or now - arrival[1] >= SETTLE:
                self.arrival, self.warp = arrival, bool(arrival) and progress.get("warp_ring") is True
        elif not progress.get("warp_ring"):
            self.warp = False
        return "Your Warp Ring is still equipped." if self.warp and self.state.get("warp_ring", True) is not False else ""

    def new_session(self, progress, memory):
        """A quest or expansion you picked lasts until you log out, or the add-on is loaded again."""
        session = progress.get("session")
        if not session or memory.get("session") == session:
            return
        if "session" in memory:
            memory.pop("quest", None)
            memory.pop("expansion", None)
            self.back = []
            self.peek, self.number, self.option = None, None, None
            self.fastcs_off = False     # a restart of the game loads it again
        memory["session"] = session
        self.keep()

    def read_speed(self, progress):
        """Takes over the cutscenes the add-on timed, and gives the guide your reading speed."""
        timing, kept = self.state.get("timing", True) is not False, self.state.setdefault("reading", {})
        if pace.take(kept, progress.get("timed", []), self.guide.dialog, timing, *self.limits()):
            self.keep()
        self.guide.speed = pace.own(self.state.get("reading_wpm")) or (pace.speed(kept, *self.limits()) if timing else None)

    def gathered(self, zone, position):
        """The gathering points seen in this zone, with those loaded now."""
        kept = self.state.setdefault("gathered", {})
        added, live = gathering.spots(kept, zone, position.get("points", []) if position.get("zone") == zone else [], self.maps.floor)
        if added:
            self.keep()
        return gathering.listing(kept, zone, live)

    def follow(self, progress, memory, events=()):
        """The quest to show: the player's choice until it is finished, else the next one in the expansion they chose, or in the whole story."""
        guide = self.guide
        running = self.running or memory.get("running")     # also one finished while the app was closed
        running = running if running in guide.by_id else None
        if running and memory.get("quest") == running and guide.completed(guide.by_id[running], progress):
            after = guide.following(guide.by_id[running], progress)
            memory["quest"] = after and after["id"]
        held = guide.hold(running, progress, events, memory) if progress.get("quests") else None
        quest = guide.by_id.get(memory.get("quest")) or held or guide.current(progress, memory.get("expansion"))
        if running and running != quest["id"] and guide.completed(guide.by_id[running], progress):
            self.finished = guide.by_id[running]
        if progress.get("quests"):      # without the logs nothing can be told
            self.running = None if guide.completed(quest, progress) else quest["id"]
            if memory.get("running") != self.running:
                memory["running"] = self.running
                self.keep()
        self.shown = quest["id"]
        return quest

    def tick(self):
        self.check_sent()
        if self.offline:
            self.look_for_game()
        if self.maps and self.ready:
            self.update()
        return True

    def update(self):
        if self.is_demo:
            try:
                position, progress = next(self.trip)
            except (TypeError, StopIteration):
                self.trip = demo.states(self.maps.zones)
                position, progress = next(self.trip)
            alive, memory, events = True, self.memory(), progress["events"]
        else:
            position, progress, alive = self.files.read()
            memory = self.memory(progress.get("character"))
            self.remember_place(position, memory)
            if alive and "time" in position:        # else keep what was last seen
                set_game_clock(position["time"], self.files.stamps["position"] / 1e9)
            events = memory["events"]
            new = [e for e in progress.get("events", []) if e not in events]
            if new:
                events += new
                save(self.dirs.state, self.state)

        playing = alive and not self.is_demo and bool(position.get("zone")) and position.get("logged_in") is not False
        bonus = self.watch_bonus(progress, memory, playing)
        warp = self.watch_warp(progress, playing, time.time())
        if not self.is_demo:
            self.new_session(progress, memory)
            self.read_speed(progress)
        gathered = self.gathered(position["zone"], position) if playing else None
        logged_out = alive and position.get("logged_in") is False      # at the title screen or the character list
        if not alive or logged_out:      # the last map stays in view until a character is in the game
            position = last_seen({"zone": 0} if logged_out else position, memory.get("last"))
        if not playing and not self.is_demo:       # the spots seen stay on that map, none of them loaded
            gathered = gathering.listing(self.state.get("gathered", {}), position.get("zone"), {})
        if isinstance(self.destination, tuple) and not self.guide.to_claim(self.destination, progress, memory.get("marks", {})):
            self.destination, self.option, self.number = None, None, None      # claimed: back to the quest
        self.guide.join(memory.get("campaign") or self.guide.campaign_of(progress))
        self.guide.home = memory.get("home")
        self.guide.marker = memory.get("marker")
        marks, choice = self.marks(memory), self.tour()
        missing = self.plan_tour(position, progress, marks) if choice["on"] or self.page == "tour" else []
        stop = self.guide.tour_stop(self.tour_plan) if choice["on"] else None
        destination = self.destination or stop and stop["to"]
        if (stop and stop["to"]) != self.tour_to:
            self.tour_to, self.option, self.number = stop and stop["to"], None, None
        if playing:
            progress = {**progress, "zone": position["zone"]}      # for steps done by being somewhere
        before = self.running
        quest = self.follow(progress, memory, events)
        self.seen = progress, events
        manual, undone = memory["manual"].get(quest["id"], 0), memory["undone"].get(quest["id"], ())
        place = (position.get("zone"), quest["id"], self.guide.step(quest, progress, events, manual, undone)[0])
        if place != self.place:
            # What you got for the last quest stays in view until the first step of the next one is done.
            if self.place and place[1:] != self.place[1:] and before == quest["id"]:
                self.finished = None
            if not self.place or place[0] != self.place[0]:
                self.number = None
                self.maps.save_zone(place[0])
                self.keep_reports()
            if self.place and place[1:] != self.place[1:]:
                self.peek = None        # the quest moved on: show where it is now
            self.place, self.option = place, None
        floor = self.floor_of(place[0], position)
        self.height = position.get("z")
        if (place[0], floor) != self.floor:
            self.floor, self.number = (place[0], floor), None
            if not self.is_demo and place[0]:
                self.state["floor"] = list(self.floor)
        times, written = memory.setdefault("waits", {}), self.files.stamps.get("progress") if not self.is_demo else None
        if self.guide.time_waits(times, progress, events, memory["manual"], memory["undone"], time.time(), written and written / 1e9):
            self.keep()
        if not self.is_demo:
            now = time.time()
            # Hours that have come were told; a game night comes back every hour.
            soon = memory.get("hours")
            if soon and now >= soon[1]:
                memory["told"] = memory.pop("hours")[0]
                self.keep()
            due = self.guide.due(quest, place[2], times, now, memory.get("told"))
            step = quest["steps"][place[2]] if place[2] < len(quest["steps"]) else {}
            if due and "from" in step.get("wait", ()):
                wanted = [f"{quest['id']}:{place[2]}", due[0]]
                if memory.get("hours") != wanted:
                    memory["hours"] = wanted
                    self.keep()
            self.notifier.update(self.state.get("notify", True) is not False, quest["id"], place[2], due)
        timer = self.guide.timer(memory.get("timer"), quest, place[2], position, time.time())
        if timer != memory.get("timer"):
            memory["timer"] = timer
            self.keep()
        self.guide.superwarp = self.has_superwarp and self.state.get("superwarp", True) is not False
        self.guide.fastcs = self.has_fastcs and self.state.get("fastcs", True) is not False
        on_foot = self.state.get("dangers_on_foot") is True and place[0] in MOUNTS
        view = self.guide.view(position, progress, events, manual, self.option, self.number, marks, quest["id"],
                               None if self.peek is not None else destination, self.state.get("wording"), undone, floor, times=times, peek=self.peek,
                               ticked=self.guide.extras_ticked(quest, memory),
                               dangers=self.state.get("dangers", True) is not False and not on_foot, bags=self.about("items").get("bags"),
                               icons=self.state.get("step_icons") is True, gathered=gathered, timer=timer)
        view["sendCommands"] = self.state.get("send_commands") is True
        view["fastcsOff"] = self.fastcs_off and view["sendCommands"]
        view["zoomRoute"], view["zoomClose"] = self.state.get("zoom_route") is True, self.state.get("zoom_close") is True
        view["back"] = bool(self.back)
        view["squares"] = {key: dict(value) for key, value in memory.get("squares", {}).items()}      # a copy, to see it change
        view["marker"] = memory.get("marker")
        view["picked"] = memory.get("quest") == quest["id"]
        view["expansion"] = memory.get("expansion")     # None: the whole story
        view["bonus"], view["warp"] = bonus, warp
        view["finished"] = f"{self.finished['name']} is finished. {self.finished['finished']}" if self.finished else ""
        view["tour"] = None if self.peek is not None else stop and stop | {"aside": bool(self.destination)}
        if self.page:
            if self.page == "tour":
                listing = self.guide.tour_page(choice, missing, self.tour_plan, progress, marks) | {"anywhere": self.start(position) is None}
            elif self.page == "settings":
                listing = self.settings()
            elif self.page == "currencies":
                listing = currencies.listing(progress)
            elif self.page in ("profile", "inventory", "equipment"):
                listing = self.character_page(progress)
            elif self.page == "upgrades":
                places = {place: memory.get(f"keep_{place}", True) for place in ("inventory", "storage")}
                listing = upgrades.upgrades(self.guide, self.res, progress, self.about("profile"), self.about("items"), places)
            elif self.page == "log":
                listing = {"quests": records.quests_page(self.guide, EXPANSIONS, progress),
                           "records": records.records_page(self.res, progress, self.words)}
            elif self.page == "guides":
                listing = None      # the page is all in index.html
            else:
                listing = self.guide.ways.listing(progress, marks)
                listing["read"] = bool(progress.get("teleports"))
            if listing != self.page_shown:
                self.page_shown = listing
                self.front.evaluate(f"show{self.page.title()}({json.dumps(listing)})")
        view["image"] = f"map/{place[0]}-{view['map']}.png" if view["maps"] and self.map_file(place[0], view["map"]) else None
        view["notice"] = (
            "Demo: a made-up trip, not your game." if self.is_demo else
            "The game's folder is not there. These are your saved maps and the last known state." if self.offline else
            "Waiting for the game. In FFXI, type: //lua load vanasuitelink" if not self.files.stamps.get("position") else
            "The game stopped reporting. This is the last known state." if not alive else
            "Log in to a character to start." if not place[0] else
            "Log in to a character. This is the last known state." if logged_out else
            "The game does not tell how far you are in this one: tick steps yourself."
            if not view["logKnown"] and self.guide.by_id[view["id"]].get("series") == "tvr" else
            "Change zones once, so the game sends your quest log." if not view["logKnown"] else
            "Showing what was known before the add-on was reloaded. Change zones to refresh." if progress.get("kept") else "")
        if view == self.last:
            return
        self.last = view
        cell = f" ({view['cell']})" if view["cell"] else ""
        self.front.subtitle(view["zoneName"] + cell)
        self.front.evaluate(f"show({json.dumps(view)})")

    def floor_of(self, zone, position):
        """The map the player is on, None when not known. At the edge of a ledge there can be no ground right under them,
        only that of another floor far down: then they are still on the map they were on."""
        at = [position[k] for k in "xyz"] if all(k in position for k in "xyz") else None
        floor = self.maps.floor(zone, *at, REACH) if at else None
        if floor is not None:
            return floor
        if self.floor[0] == zone and self.floor[1] is not None:
            return self.floor[1]
        if self.state.get("floor", [None])[0] == zone and self.state["floor"][1] is not None:
            return self.state["floor"][1]      # back in view after logging out
        return self.maps.floor(zone, *at) if at else None      # without one to keep, what lies below has to do

    def character_page(self, progress):
        """What the profile, inventory or equipment page shows."""
        held = self.about("profile" if self.page == "profile" else "items")
        page = getattr(profile, self.page)(self.res, held)
        if self.page != "inventory":
            return page
        return self.priced(upgrades.mark_kept(page, self.guide, self.res, progress, held))

    def priced(self, page):
        """The inventory page with the Auction House's prices, when the player chose a server."""
        server, limit = self.state.get("ah_server"), self.state.get("ah_limit", prices.LIMIT)
        if server not in prices.SERVERS:
            server = None
        daily, wanted = self.state.get("ah_daily") is True, self.state.get("junk") is True
        known, note = self.price_list(server) if server else (None, "")
        if known:
            page = prices.mark_sells(page, known, limit, daily)
        page["junk"] = upgrades.junk(page, self.res, self.about("profile"), known) if wanted else []
        return page | {"junkOn": wanted, "prices": {"server": server or "", "limit": limit, "daily": daily, "note": note,
                                  "servers": list(prices.SERVERS), "limits": list(prices.LIMITS)}}

    def price_list(self, server):
        """(prices or None, what to say about them). Reads FFXIAH in the background when the list is old."""
        if self.is_demo:
            return demo.PRICES, "Made-up prices."
        path = self.dirs.cache / f"prices-{prices.SERVERS[server]}.json"
        if server not in self.prices:
            self.prices[server] = load(path)
        known = self.prices[server]
        failed = self.price_failed.get(server)
        if (time.time() - known.get("when", 0) > prices.KEPT and not self.pricing
                and (not failed or time.time() - failed[0] > prices.RETRY)):
            self.pricing = server

            def ready(found):
                items, why = found
                self.pricing = None
                if items:
                    self.prices[server] = {"when": time.time(), "items": items}
                    self.price_failed.pop(server, None)
                    save(path, self.prices[server])
                else:
                    self.price_failed[server] = time.time(), why
                self.tick()

            def read():
                try:
                    found = prices.fetch(server), ""
                except (OSError, ValueError) as error:
                    found = None, str(error)
                self.front.later(ready, found)
            threading.Thread(target=read, daemon=True).start()
        note = f"Prices from FFXIAH, {time.strftime('%d %B', time.localtime(known['when']))}." if known.get("items") else ""
        if self.pricing == server:
            note = f"{note} Getting prices from FFXIAH, about a minute.".strip()
        elif server in self.price_failed:
            note = f"{note} Could not get prices: {self.price_failed[server][1]}".strip()
        elif self.pricing:
            note = f"{note} Waiting for the prices of {self.pricing} first.".strip()
        return known.get("items"), note

    def about(self, name):
        """The add-on's profile or bags, in the demo made-up ones."""
        return demo.about(name) if self.is_demo else self.files.about(name)

    def icon(self, number):
        """An item's icon from the game's files, as PNG, or None."""
        if number not in self.icons:
            try:
                self.icons[number] = items.icon(self.install[0], number) if self.install else None
            except (ValueError, KeyError, struct.error) as error:
                print(f"Icon of item {number}: {error}", file=sys.stderr)
                return None
        return self.icons[number]

    def picture(self, number):
        """A monster's model drawn from the game's files, as PNG, or None."""
        if number not in self.pictures:
            data = self.maps.dat(models.file_number(number)) if isinstance(self.maps, GameMaps) else None
            self.pictures[number] = data and models.picture(data)
        return self.pictures[number]

    def banner(self, expansion):
        """An expansion's banner from the game's files, as PNG, or None."""
        if expansion not in self.banners:
            try:
                self.banners[expansion] = banners.banner(self.install[0], expansion) if self.install else None
            except (ValueError, OSError, struct.error) as error:
                print(f"Banner of {expansion}: {error}", file=sys.stderr)
                return None
        return self.banners[expansion]

    def map_file(self, zone, number):
        try:
            return self.maps.image(zone, number)
        except (KeyError, IndexError, OSError, ValueError) as error:
            print(f"Map of zone {zone}: {error}", file=sys.stderr)
            return None

    def grid(self, zone, number):
        """Where the grid lines of the map shown are, as gamemaps.grid_shift says."""
        path = self.map_file(zone, number)
        if not path:
            return [0, 0]
        if path not in self.grids:
            from PIL import Image
            try:
                self.grids[path] = grid_shift(Image.open(path))
            except (OSError, ValueError) as error:
                print(f"Grid of zone {zone}: {error!r}", file=sys.stderr)
                return [0, 0]
        return self.grids[path]

    def close(self, **window):
        """window: what to remember of it (width, height, maximized)."""
        if self.is_demo:        # only the window is kept: the app may have run beside the demo
            self.state = load(self.dirs.state)
            self.state.get("characters", {}).pop("demo", None)
        self.state |= window
        save(self.dirs.state, self.state)
        self.keep_reports()

    def resource(self, path):
        """(data, content type) for a path of the page; raises OSError, ValueError or AttributeError when there is none."""
        if path.startswith("item/"):
            data = self.icon(int(path[5:].removesuffix(".png")))
            if data is None:
                raise ValueError("no icon")
            return data, TYPES[".png"]
        if path.startswith("model/"):
            data = self.picture(int(path[6:].removesuffix(".png")))
            if data is None:
                raise ValueError("no picture")
            return data, TYPES[".png"]
        if path.startswith("banner/"):
            data = self.banner(path[7:].removesuffix(".png"))
            if data is None:
                raise ValueError("no banner")
            return data, TYPES[".png"]
        if path.startswith("map/"):
            zone, number = path[4:].removesuffix(".png").split("-")
            file = self.map_file(int(zone), int(number))
        else:
            file = ROOT / "ui" / Path(path).name
        return file.read_bytes(), TYPES[file.suffix]

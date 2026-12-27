"""The Quest Compass window."""
import argparse
import json
import os
import sys
import threading
import time
from pathlib import Path

import gi
gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
gi.require_version("WebKit", "6.0")
from gi.repository import Adw, Gio, GLib, Gtk, WebKit   # noqa: E402

from . import demo   # noqa: E402
from .gamemaps import ADDON_DATA, GameMaps   # noqa: E402
from .collect import DEFAULT   # noqa: E402
from .guide import Guide   # noqa: E402
from .travel import CLAIM, WARP   # noqa: E402
from .wiki import BASE, LICENCE   # noqa: E402

APP_ID = "io.github.quest_compass.QuestCompass"
ROOT = Path(__file__).resolve().parent.parent
CONFIG = Path(GLib.get_user_config_dir()) / "quest-compass" / "config.json"
STATE = Path(GLib.get_user_state_dir()) / "quest-compass" / "state.json"
CACHE = Path(GLib.get_user_cache_dir()) / "quest-compass"
TICK_MS, SILENT_AFTER = 200, 8
TYPES = {".html": "text/html", ".css": "text/css", ".js": "text/javascript", ".png": "image/png"}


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


class GameFiles:
    """The add-on's two files. A file caught half-written is ignored until the next look."""
    def __init__(self, folder):
        self.folder, self.stamps, self.data = folder, {}, {"position": {}, "progress": {}}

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
                    self.data[name], self.stamps[name] = found, stamp
        age = time.time() - self.stamps.get("position", 0) / 1e9
        return self.data["position"], self.data["progress"], age < SILENT_AFTER


class Window(Adw.ApplicationWindow):
    def __init__(self, app, config, is_demo):
        super().__init__(application=app, title="Quest Compass")
        self.config, self.is_demo = config, is_demo
        self.state = load(STATE)
        self.option, self.number, self.place, self.last = None, None, None, None
        self.floor = None, None     # zone, and which of its maps the player is on
        self.page, self.page_shown = "", None       # "ports", "tour" or "" for the main page, and what it showed last
        self.tour_key, self.tour_plan, self.tour_to = None, None, None      # what the plan was made for; (rows, lost); its next stop
        self.destination = None     # (zone, spot or teleporter) of a route the player asked for
        self.left = None            # which progress file was there at the title screen: the character before
        self.ready = False
        self.running, self.finished = None, None    # the quest under way; the one just finished
        self.set_default_size(self.state.get("width", 480), self.state.get("height", 1000))
        if self.state.get("maximized"):
            self.maximize()
        self.set_size_request(320, 400)

        self.heading = Adw.WindowTitle(title="Quest Compass")
        header = Adw.HeaderBar(title_widget=self.heading)
        menu = Gio.Menu()
        menu.append("My teleporters", "win.teleporters")
        menu.append("Fastest missing teleports route", "win.tour")
        menu.append("Choose game folder…", "win.folder")
        wording = Gio.Menu()
        wording.append("Quest Compass's own", "win.wording::own")
        wording.append("BG Wiki's exact words", "win.wording::wiki")
        menu.append_section("Step text", wording)
        header.pack_end(Gtk.MenuButton(icon_name="open-menu-symbolic", menu_model=menu, tooltip_text="Menu"))
        action = Gio.SimpleAction(name="folder")
        action.connect("activate", self.choose_folder)
        self.add_action(action)
        for name, page in (("teleporters", "ports"), ("tour", "tour")):
            action = Gio.SimpleAction(name=name)
            action.connect("activate", lambda *_, page=page: self.show_page(page))
            self.add_action(action)

        now = "wiki" if self.state.get("wording") == "wiki" else "own"
        action = Gio.SimpleAction.new_stateful("wording", GLib.VariantType("s"), GLib.Variant("s", now))
        action.connect("activate", self.choose_wording)
        self.add_action(action)

        self.web = WebKit.WebView(vexpand=True)
        manager = self.web.get_user_content_manager()
        manager.connect("script-message-received::compass", self.on_message)
        manager.register_script_message_handler("compass", None)
        self.web.connect("context-menu", lambda *_: True)
        self.web.connect("decide-policy", self.on_policy)

        self.setup = Adw.StatusPage(title="Where is the game?", icon_name="folder-symbolic",
                                    description="Choose the drive_c folder of the Wine prefix with FFXI and Windower.")
        button = Gtk.Button(label="Choose Folder…", halign=Gtk.Align.CENTER, css_classes=["pill", "suggested-action"])
        button.connect("clicked", self.choose_folder)
        self.setup.set_child(button)
        self.stack = Gtk.Stack()
        self.stack.add_named(self.setup, "setup")
        self.stack.add_named(self.web, "guide")
        view = Adw.ToolbarView(content=self.stack)
        view.add_top_bar(header)
        self.set_content(view)
        self.connect("close-request", self.on_close)
        self.open_game()
        GLib.timeout_add(TICK_MS, self.tick)

    def open_game(self):
        self.maps = None
        folder = self.config.get("drive_c")
        if folder:
            try:
                self.maps = GameMaps(folder, CACHE)
            except (OSError, ValueError) as error:
                self.setup.set_description(f"This folder doesn't work: {error}. Choose the drive_c folder with FFXI and Windower.")
        if self.maps:
            self.guide = Guide(ROOT / "quests", self.maps.zones, self.maps.names)
            self.guide.floor = self.maps.floor
            self.files = GameFiles(Path(folder) / ADDON_DATA)
            self.trip = self.seen = None
            self.web.load_uri("compass://app/index.html")
        self.stack.set_visible_child_name("guide" if self.maps else "setup")

    def choose_folder(self, *_):
        def chosen(dialog, result):
            try:
                folder = dialog.select_folder_finish(result)
            except GLib.Error:
                return
            self.config["drive_c"] = folder.get_path()
            self.open_game()
            if self.maps:
                save(CONFIG, self.config)
        Gtk.FileDialog(title="Choose the drive_c folder").select_folder(self, None, chosen)

    def choose_wording(self, action, value):
        action.set_state(value)
        self.state["wording"] = value.get_string()
        save(STATE, self.state)
        self.tick()

    def on_policy(self, _web, decision, kind):
        if kind == WebKit.PolicyDecisionType.NAVIGATION_ACTION:
            uri = decision.get_navigation_action().get_request().get_uri()
            if not uri.startswith("compass://app/"):
                decision.ignore()
                if uri.startswith((BASE, LICENCE)):
                    Gtk.UriLauncher(uri=uri).launch(self, None, None)
                return True
        return False

    def on_message(self, _manager, value):
        message = json.loads(value.to_string())
        if message.get("ready"):
            self.ready, self.last, self.page_shown = True, None, None
            routes = {name: [self.guide.destination_label(*to) for to in found] for name, found in self.guide.routes.items()}
            self.web.evaluate_javascript(f"setLinks({json.dumps(self.guide.links)}, {json.dumps(routes)}, {json.dumps(self.guide.spawns)})", -1, None, None, None, None)
        if "option" in message:
            self.option = str(message["option"])
        if "destination" in message and self.maps:
            name, number = message["destination"] or (None, 0)
            if name is None and not self.destination:       # back from the teleports route, not from a route asked during it
                self.tour()["on"] = False
                self.keep()
            self.destination = self.guide.routes[name][number] if name in self.guide.routes else None
            self.option, self.number = None, None
        if "claim" in message and self.maps:
            zone, name = message["claim"]
            self.destination = (zone, name) if self.guide.claim_spot(zone, name) else None
            self.option, self.number = None, None
        if "page" in message:
            self.show_page(message["page"])
        if "tour" in message and self.maps:
            self.change_tour(message["tour"])
        if "marks" in message and self.maps:
            self.mark(message["marks"])
        if "map" in message:
            self.number = int(message["map"])
        if "manual" in message and self.maps:
            self.memory()["manual"][self.shown] = int(message["manual"])
            if not self.is_demo:
                save(STATE, self.state)
        if "undo" in message and self.maps and self.seen:
            memory, quest = self.memory(), self.shown
            memory["manual"][quest], memory["undone"][quest] = self.guide.undo(
                self.guide.by_id[quest], *self.seen, memory["manual"].get(quest, 0), memory["undone"].get(quest, ()))
            if not self.is_demo:
                save(STATE, self.state)
        if "quest" in message and self.maps:
            self.memory()["quest"] = message["quest"] if message["quest"] in self.guide.by_id else None
            self.tour()["on"] = False
            self.running, self.finished, self.destination = None, None, None
            if not self.is_demo:
                save(STATE, self.state)
        self.tick()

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
            save(STATE, self.state)

    def show_page(self, page):
        self.page, self.page_shown = page if page in ("ports", "tour") else "", None
        if self.page == "tour" and self.maps and not self.tour()["on"]:
            self.tour_key = None        # from where the player is now
        if self.maps and self.ready:
            self.web.evaluate_javascript(f"openPage({json.dumps(self.page)})", -1, None, None, None, None)
            self.tick()

    def keep(self):
        if not self.is_demo:
            save(STATE, self.state)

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
        key = getattr(self, "character", None), frozenset(p["id"] for p in stops), have
        start = self.start(position)
        if key != self.tour_key and start:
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
            threading.Thread(target=lambda: GLib.idle_add(ready, order.best()), daemon=True).start()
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
                save(STATE, self.state)

    def memory(self, character=None):
        """What the game does not keep: finished cutscenes, steps ticked by hand and ticks taken back."""
        if character is not None and str(character) != getattr(self, "character", None):
            self.character = str(character)
            self.running, self.finished, self.destination = None, None, None
        key = "demo" if self.is_demo else getattr(self, "character", "0")
        memory = self.state.setdefault("characters", {}).setdefault(key, {"events": [], "manual": {}})
        if not isinstance(memory["manual"], dict):      # before 2026-12-27 there was one quest
            memory["manual"] = {"better-part-of-valor": memory["manual"]}
        memory.setdefault("undone", {})
        return memory

    def follow(self, progress, memory):
        """The quest to show: the player's choice until it is finished, else the next one in the story."""
        guide = self.guide
        if self.running and memory.get("quest") == self.running and guide.completed(guide.by_id[self.running], progress):
            after = guide.following(guide.by_id[self.running], progress)
            memory["quest"] = after and after["id"]
        quest = guide.by_id.get(memory.get("quest")) or guide.current(progress)
        if self.running and self.running != quest["id"] and guide.completed(guide.by_id[self.running], progress):
            self.finished = guide.by_id[self.running]
        self.running = None if guide.completed(quest, progress) else quest["id"]
        self.shown = quest["id"]
        return quest

    def tick(self):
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
            events = memory["events"]
            new = [e for e in progress.get("events", []) if e not in events]
            if new:
                events += new
                save(STATE, self.state)

        if alive and position.get("logged_in") is False:
            position = {"zone": 0}
        if self.destination and not self.guide.to_claim(self.destination, progress, memory.get("marks", {})):
            self.destination, self.option, self.number = None, None, None      # claimed: back to the quest
        marks, choice = memory.get("marks", {}), self.tour()
        missing = self.plan_tour(position, progress, marks) if choice["on"] or self.page == "tour" else []
        stop = self.guide.tour_stop(self.tour_plan) if choice["on"] else None
        destination = self.destination or stop and stop["to"]
        if (stop and stop["to"]) != self.tour_to:
            self.tour_to, self.option, self.number = stop and stop["to"], None, None
        before = self.running
        quest = self.follow(progress, memory)
        self.seen = progress, events
        manual, undone = memory["manual"].get(quest["id"], 0), memory["undone"].get(quest["id"], ())
        place = (position.get("zone"), quest["id"], self.guide.step(quest, progress, events, manual, undone)[0])
        if place != self.place:
            # What you got for the last quest stays in view until the first step of the next one is done.
            if self.place and place[1:] != self.place[1:] and before == quest["id"]:
                self.finished = None
            if not self.place or place[0] != self.place[0]:
                self.number = None
            self.place, self.option = place, None
        floor = self.maps.floor(place[0], *(position[k] for k in "xyz")) if all(k in position for k in "xyz") else None
        if floor is None and self.floor[0] == place[0]:
            floor = self.floor[1]       # between floors, or on ground without a map: stay on the last one
        if (place[0], floor) != self.floor:
            self.floor, self.number = (place[0], floor), None
        view = self.guide.view(position, progress, events, manual, self.option, self.number, memory.get("marks"), quest["id"], destination,
                               self.state.get("wording"), undone, floor)
        view["picked"] = memory.get("quest") == quest["id"]
        view["finished"] = f"{self.finished['name']} is finished. {self.finished['finished']}" if self.finished else ""
        view["tour"] = stop and stop | {"aside": bool(self.destination)}
        if self.page:
            if self.page == "tour":
                listing = self.guide.tour_page(choice, missing, self.tour_plan, progress, marks)
            else:
                listing = self.guide.ways.listing(progress, marks)
                listing["read"] = bool(progress.get("teleports"))
            if listing != self.page_shown:
                self.page_shown = listing
                self.web.evaluate_javascript(f"show{self.page.title()}({json.dumps(listing)})", -1, None, None, None, None)
        view["image"] = f"map/{place[0]}-{view['map']}.png" if view["maps"] and self.map_file(place[0], view["map"]) else None
        view["notice"] = (
            "Demo: a made-up trip, not your game." if self.is_demo else
            "Waiting for the game. In FFXI, type: //lua load questcompass" if not self.files.stamps.get("position") else
            "The game stopped reporting. This is the last known state." if not alive else
            "Log in to a character to start." if not place[0] else
            "Change zones once, so the game sends your quest log." if not view["logKnown"] else "")
        if view == self.last:
            return
        self.last = view
        cell = f" ({view['cell']})" if view["cell"] else ""
        self.heading.set_subtitle(view["zoneName"] + cell)
        self.web.evaluate_javascript(f"show({json.dumps(view)})", -1, None, None, None, None)

    def map_file(self, zone, number):
        try:
            return self.maps.image(zone, number)
        except (KeyError, IndexError, OSError, ValueError) as error:
            print(f"Map of zone {zone}: {error}", file=sys.stderr)
            return None

    def on_close(self, *_):
        width, height = self.get_default_size()
        self.state |= {"width": width, "height": height, "maximized": self.is_maximized()}
        if self.is_demo:
            self.state.get("characters", {}).pop("demo", None)
        save(STATE, self.state)
        return False


class App(Adw.Application):
    def __init__(self, options):
        super().__init__(application_id=APP_ID, flags=Gio.ApplicationFlags.NON_UNIQUE if options.demo else Gio.ApplicationFlags.DEFAULT_FLAGS)
        self.options, self.window = options, None

    def do_startup(self):
        Adw.Application.do_startup(self)
        Adw.StyleManager.get_default().set_color_scheme(Adw.ColorScheme.FORCE_DARK)
        WebKit.WebContext.get_default().register_uri_scheme("compass", self.serve)

    def do_activate(self):
        if not self.window:
            config = load(CONFIG)
            if self.options.drive_c:
                config["drive_c"] = self.options.drive_c
            self.window = Window(self, config, self.options.demo)
        self.window.present()

    def serve(self, request):
        path = request.get_path().lstrip("/")
        try:
            if path.startswith("map/"):
                zone, number = path[4:].removesuffix(".png").split("-")
                file = self.window.map_file(int(zone), int(number))
            else:
                file = ROOT / "ui" / Path(path).name
            data = file.read_bytes()
        except (OSError, ValueError, AttributeError):
            request.finish_error(GLib.Error(f"Not found: {path}"))
            return
        request.finish(Gio.MemoryInputStream.new_from_data(data), len(data), TYPES[file.suffix])


def main():
    parser = argparse.ArgumentParser(prog="quest-compass", description="Live quest guide for Final Fantasy XI.")
    parser.add_argument("--demo", action="store_true", help="show a made-up trip, without the game")
    parser.add_argument("--drive-c", metavar="FOLDER", help="use this drive_c folder this time")
    return App(parser.parse_args()).run([sys.argv[0]])

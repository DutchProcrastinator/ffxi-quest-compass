"""The Quest Compass window."""
import argparse
import json
import os
import struct
import sys
import threading
import time
from pathlib import Path

import gi
gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
gi.require_version("WebKit", "6.0")
from gi.repository import Adw, Gio, GLib, Gtk, WebKit   # noqa: E402

from . import currencies, demo, items, profile, setup   # noqa: E402
from .gamemaps import ADDON_DATA, GAME, SUPERWARP, GameMaps, OfflineMaps, SavedMaps   # noqa: E402
from .collect import DEFAULT   # noqa: E402
from .guide import EXPANSIONS, Guide, last_seen, set_game_clock   # noqa: E402
from .notify import Notifier   # noqa: E402
from .travel import CLAIM, WARP   # noqa: E402
from .wiki import BASE, LICENCE   # noqa: E402

APP_ID = setup.APP_ID
ROOT = Path(__file__).resolve().parent.parent
CONFIG = Path(GLib.get_user_config_dir()) / "quest-compass" / "config.json"
STATE = Path(GLib.get_user_state_dir()) / "quest-compass" / "state.json"
CACHE = Path(GLib.get_user_cache_dir()) / "quest-compass"
SAVED = Path(GLib.get_user_data_dir()) / "quest-compass" / "maps"
TICK_MS, SILENT_AFTER, LOOK_AGAIN = 200, 8, 5      # seconds, the last two
PAGES = ("ports", "tour", "currencies", "settings", "profile", "inventory", "equipment")
TYPES = {".html": "text/html", ".css": "text/css", ".js": "text/javascript", ".png": "image/png", ".webp": "image/webp"}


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
                    self.data[name], self.stamps[name] = found, stamp
        age = time.time() - self.stamps.get("position", 0) / 1e9
        return self.data["position"], self.data["progress"], age < SILENT_AFTER

    def about(self, name):
        """The add-on's profile or bags, only when they are of the character who is playing."""
        found, character = self.data[name], self.data["progress"].get("character")
        return found if found.get("character") == character else {}


class Window(Adw.ApplicationWindow):
    def __init__(self, app, config, is_demo):
        super().__init__(application=app, title="Quest Compass")
        self.config, self.is_demo = config, is_demo
        self.state = load(STATE)
        self.option, self.number, self.place, self.last = None, None, None, None
        self.floor = None, None     # zone, and which of its maps the player is on
        self.page, self.page_shown = "", None       # "ports", "tour", "currencies", "settings" or "" for the main page, and what it showed last
        self.res, self.icons = None, {}     # Windower's lists, and the item icons read so far
        self.tour_key, self.tour_plan, self.tour_to = None, None, None      # what the plan was made for; (rows, lost); its next stop
        self.destination = None     # (zone, spot or teleporter) of a route the player asked for
        self.peek = None            # index of a step the player is reading, not the current one
        self.left = None            # which progress file was there at the title screen: the character before
        self.ready = False
        self.saved, self.offline, self.looked = SavedMaps(SAVED), False, 0      # offline: the game's folder is not there
        self.running, self.finished = None, None    # the quest under way; the one just finished
        self.notifier = Notifier()
        self.set_default_size(self.state.get("width", 480), self.state.get("height", 1000))
        if self.state.get("maximized"):
            self.maximize()
        self.set_size_request(320, 400)

        self.heading = Adw.WindowTitle(title="Quest Compass")
        header = Adw.HeaderBar(title_widget=self.heading)
        self.web = WebKit.WebView(vexpand=True)
        manager = self.web.get_user_content_manager()
        manager.connect("script-message-received::compass", self.on_message)
        manager.register_script_message_handler("compass", None)
        self.web.connect("context-menu", lambda *_: True)
        self.web.connect("decide-policy", self.on_policy)

        self.setup = Adw.StatusPage(title="Where is the game?", icon_name="folder-symbolic")
        self.stack = Gtk.Stack()
        self.stack.add_named(self.setup, "setup")
        self.stack.add_named(self.loading_page(), "loading")
        self.stack.add_named(self.web, "guide")
        self.toasts = Adw.ToastOverlay(child=self.stack)
        view = Adw.ToolbarView(content=self.toasts)
        view.add_top_bar(header)
        self.set_content(view)
        self.connect("close-request", self.on_close)
        self.open_game()
        GLib.timeout_add(TICK_MS, self.tick)

    # First start

    def ask_folder(self, problem=None):
        """Shows the games found on this computer, and a button for another folder."""
        found = [] if self.is_demo else setup.find_games(Path.home())
        what = "Choose the folder of the Wine prefix with FFXI and Windower."
        if not self.is_demo:
            what += " Quest Compass then copies its add-on to Windower4/addons/questcompass and adds itself to your app menu."
        self.setup.set_description(GLib.markup_escape_text(f"{problem} {what}" if problem else what))
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18)
        if found:
            games = Gtk.ListBox(selection_mode=Gtk.SelectionMode.NONE, css_classes=["boxed-list"])
            for drive in found:
                use = Gtk.Button(label="Use", valign=Gtk.Align.CENTER, css_classes=["suggested-action"])
                use.connect("clicked", lambda _, drive=drive: self.use_folder(drive))
                row = Adw.ActionRow(title="Found the game", subtitle=GLib.markup_escape_text(str(drive)), activatable_widget=use)
                row.add_suffix(use)
                games.append(row)
            box.append(games)
        button = Gtk.Button(label="Choose Another Folder…" if found else "Choose Folder…", halign=Gtk.Align.CENTER,
                            css_classes=["pill"] if found else ["pill", "suggested-action"])
        button.connect("clicked", self.choose_folder)
        box.append(button)
        self.setup.set_child(Adw.Clamp(child=box, maximum_size=600))
        self.stack.set_visible_child_name("setup")

    def loading_page(self):
        """What to type in the game, shown once after the add-on was copied."""
        lines = Gtk.ListBox(selection_mode=Gtk.SelectionMode.NONE, css_classes=["boxed-list"])
        for title, text in (("Now: type this in the game", f"//{setup.LOAD}"),
                            ("At every start: add this line at the end of Windower4/scripts/init.txt", setup.LOAD)):
            row = Adw.ActionRow(title=title, subtitle=text, subtitle_selectable=True, css_classes=["property"])
            copy = Gtk.Button(icon_name="edit-copy-symbolic", valign=Gtk.Align.CENTER, tooltip_text="Copy", css_classes=["flat"])
            copy.connect("clicked", self.copy, text)
            row.add_suffix(copy)
            lines.append(row)
        go = Gtk.Button(label="Continue", halign=Gtk.Align.CENTER, css_classes=["pill", "suggested-action"])
        go.connect("clicked", lambda *_: self.stack.set_visible_child_name("guide"))
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18)
        box.append(lines)
        box.append(go)
        return Adw.StatusPage(title="The add-on is in Windower", icon_name="object-select-symbolic", child=Adw.Clamp(child=box, maximum_size=600),
                              description="It tells Quest Compass where you are. It only reads: it sends nothing to the game.")

    def copy(self, _button, text):
        self.get_clipboard().set(text)
        self.toasts.add_toast(Adw.Toast(title="Copied"))

    def use_folder(self, folder):
        """A folder the player chose: opens the game in it, and adds the app to the menu."""
        drive = setup.drive_c(folder)
        if not drive:
            self.toasts.add_toast(Adw.Toast(title="No FFXI with Windower 4 in that folder"))
            return
        self.config["drive_c"] = str(drive)
        self.open_game()
        if self.maps:
            save(CONFIG, self.config)
            if not self.is_demo:
                try:
                    setup.add_menu_entry(GLib.get_user_data_dir())
                except OSError as error:
                    self.toasts.add_toast(Adw.Toast(title=f"No app menu entry: {error.strerror}", use_markup=False))

    def install_addon(self):
        """Puts the add-on in Windower when it is missing or old. Returns whether it is new there."""
        try:
            done = setup.install_addon(self.config["drive_c"])
        except OSError as error:
            self.toasts.add_toast(Adw.Toast(title=f"Can't copy the add-on: {error.strerror}", use_markup=False, timeout=0))
            return False
        if done == "updated":
            self.toasts.add_toast(Adw.Toast(title="Add-on updated. In the game: //lua reload questcompass", timeout=0))
        return done == "new"

    def open_game(self):
        self.maps, self.offline, problem = None, False, None
        folder = self.config.get("drive_c")
        if folder:
            try:
                self.maps = GameMaps(folder, CACHE, self.saved if self.saving() else None)
            except (OSError, ValueError) as error:
                problem = f"This folder doesn't work: {error}."
                if isinstance(error, OSError) and not self.is_demo:
                    self.open_saved()
        if self.maps:
            self.guide = Guide(ROOT / "quests", self.maps.zones, self.maps.names)
            self.guide.floor = self.maps.floor
            self.guide.superwarp = bool(folder) and (Path(folder) / SUPERWARP).is_file()
            self.files = GameFiles(SAVED if self.offline else Path(folder) / ADDON_DATA)
            self.res, self.icons = profile.Resources(folder), {}
            self.keep_table()
            self.trip = self.seen = None
            self.web.load_uri("compass://app/index.html")
            new = not self.is_demo and not self.offline and self.install_addon()
            self.stack.set_visible_child_name("loading" if new else "guide")
        else:
            self.ask_folder(problem)

    # Maps for when the game's folder is not there

    def saving(self):
        """On unless the player turned it off. The demo saves nothing."""
        return not self.is_demo and self.state.get("save_maps", True) is not False

    def settings(self):
        """What the settings page shows."""
        return {"wording": "wiki" if self.state.get("wording") == "wiki" else "own",
                "saveMaps": self.state.get("save_maps", True) is not False, "notify": self.state.get("notify", True) is not False,
                "dangers": self.state.get("dangers", True) is not False}

    def change_settings(self, change):
        if change.get("wording") in ("own", "wiki"):
            self.state["wording"] = change["wording"]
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
            if (Path(self.config["drive_c"]) / GAME / "FFXiMain.dll").exists():
                self.ready = False
                self.open_game()

    def choose_folder(self, *_):
        def chosen(dialog, result):
            try:
                folder = dialog.select_folder_finish(result)
            except GLib.Error:
                return
            self.use_folder(folder.get_path())
        Gtk.FileDialog(title="Choose the game folder").select_folder(self, None, chosen)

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
            self.web.evaluate_javascript(f"setLinks({json.dumps(self.guide.links)}, {json.dumps(routes)}, {json.dumps(self.guide.spawns)}, {json.dumps(self.guide.quest_links)})", -1, None, None, None, None)
        if "search" in message and self.maps:       # needs nothing from the rest of the page
            text = str(message["search"])
            self.call("showFound", text, self.guide.search.find(text, self.place and self.place[0]))
            return
        if "look" in message and self.maps:
            kind, name, zone = message["look"]
            found = self.guide.search.show(kind, name, zone, self.place and self.place[0])
            if found:
                self.call("showPlace", found)
            return
        if any(k in message for k in ("quest", "expansion", "destination", "go", "claim", "tour", "rewind")):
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
        if "claim" in message and self.maps:
            zone, name = message["claim"]
            self.destination = (zone, name) if self.guide.claim_spot(zone, name) else None
            self.option, self.number = None, None
        if "page" in message:
            self.show_page(message["page"])
        if "tour" in message and self.maps:
            self.change_tour(message["tour"])
        if "settings" in message:
            self.change_settings(message["settings"])
        if message.get("folder"):
            self.choose_folder()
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
        if ("quest" in message or "expansion" in message) and self.maps:
            memory = self.memory()
            memory["quest"] = message.get("quest") if message.get("quest") in self.guide.by_id else None
            if message.get("expansion") in [e[0] for e in EXPANSIONS]:
                memory["expansion"] = message["expansion"]
            self.tour()["on"] = False
            self.running, self.finished, self.destination = None, None, None
            if not self.is_demo:
                save(STATE, self.state)
        self.tick()

    def call(self, function, *values):
        """Runs a function of the page."""
        self.web.evaluate_javascript(f"{function}({', '.join(map(json.dumps, values))})", -1, None, None, None, None)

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
        self.page, self.page_shown = page if page in PAGES else "", None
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
        start = self.start(position)
        # A place that becomes known, or another home point to warp to: plan again.
        key = getattr(self, "character", None), frozenset(p["id"] for p in stops), have, start is None, marks.get(WARP)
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
        """The quest to show: the player's choice until it is finished, else the next one in the expansion they chose, or in the whole story."""
        guide = self.guide
        if self.running and memory.get("quest") == self.running and guide.completed(guide.by_id[self.running], progress):
            after = guide.following(guide.by_id[self.running], progress)
            memory["quest"] = after and after["id"]
        quest = guide.by_id.get(memory.get("quest")) or guide.current(progress, memory.get("expansion"))
        if self.running and self.running != quest["id"] and guide.completed(guide.by_id[self.running], progress):
            self.finished = guide.by_id[self.running]
        self.running = None if guide.completed(quest, progress) else quest["id"]
        self.shown = quest["id"]
        return quest

    def tick(self):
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
                save(STATE, self.state)

        if not alive:
            position = last_seen(position, memory.get("last"))
        elif position.get("logged_in") is False:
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
                self.maps.save_zone(place[0])
                self.keep_reports()
            if self.place and place[1:] != self.place[1:]:
                self.peek = None        # the quest moved on: show where it is now
            self.place, self.option = place, None
        floor = self.maps.floor(place[0], *(position[k] for k in "xyz")) if all(k in position for k in "xyz") else None
        if floor is None and self.floor[0] == place[0]:
            floor = self.floor[1]       # between floors, or on ground without a map: stay on the last one
        elif floor is None and self.state.get("floor", [None])[0] == place[0]:
            floor = self.state["floor"][1]      # back in view after logging out
        if (place[0], floor) != self.floor:
            self.floor, self.number = (place[0], floor), None
            if not self.is_demo and place[0]:
                self.state["floor"] = list(self.floor)
        times, written = memory.setdefault("waits", {}), self.files.stamps.get("progress") if not self.is_demo else None
        if self.guide.time_waits(times, progress, events, memory["manual"], memory["undone"], time.time(), written and written / 1e9):
            self.keep()
        if not self.is_demo:
            self.notifier.update(self.state.get("notify", True) is not False, quest["id"], place[2],
                                 self.guide.due(quest, place[2], times, time.time()))
        view = self.guide.view(position, progress, events, manual, self.option, self.number, memory.get("marks"), quest["id"],
                               None if self.peek is not None else destination, self.state.get("wording"), undone, floor, times=times, peek=self.peek,
                               dangers=self.state.get("dangers", True) is not False)
        view["picked"] = memory.get("quest") == quest["id"]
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
                listing = self.character_page()
            else:
                listing = self.guide.ways.listing(progress, marks)
                listing["read"] = bool(progress.get("teleports"))
            if listing != self.page_shown:
                self.page_shown = listing
                self.web.evaluate_javascript(f"show{self.page.title()}({json.dumps(listing)})", -1, None, None, None, None)
        view["image"] = f"map/{place[0]}-{view['map']}.png" if view["maps"] and self.map_file(place[0], view["map"]) else None
        view["notice"] = (
            "Demo: a made-up trip, not your game." if self.is_demo else
            "The game's folder is not there. These are your saved maps and the last known state." if self.offline else
            "Waiting for the game. In FFXI, type: //lua load questcompass" if not self.files.stamps.get("position") else
            "The game stopped reporting. This is the last known state." if not alive else
            "Log in to a character to start." if not place[0] else
            "Change zones once, so the game sends your quest log." if not view["logKnown"] else
            "Showing what was known before the add-on was reloaded. Change zones to refresh." if progress.get("kept") else "")
        if view == self.last:
            return
        self.last = view
        cell = f" ({view['cell']})" if view["cell"] else ""
        self.heading.set_subtitle(view["zoneName"] + cell)
        self.web.evaluate_javascript(f"show({json.dumps(view)})", -1, None, None, None, None)

    def character_page(self):
        """What the profile, inventory or equipment page shows."""
        name = "profile" if self.page == "profile" else "items"
        about = demo.about(name) if self.is_demo else self.files.about(name)
        return getattr(profile, self.page)(self.res, about)

    def icon(self, number):
        """An item's icon from the game's files, as PNG, or None."""
        if number not in self.icons:
            try:
                self.icons[number] = items.icon(Path(self.config["drive_c"]) / GAME, number)
            except (ValueError, KeyError, struct.error) as error:
                print(f"Icon of item {number}: {error}", file=sys.stderr)
                return None
        return self.icons[number]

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
        self.keep_reports()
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
        kind = ".png"
        try:
            if path.startswith("item/"):
                data = self.window.icon(int(path[5:].removesuffix(".png")))
                if data is None:
                    raise ValueError("no icon")
            elif path.startswith("map/"):
                zone, number = path[4:].removesuffix(".png").split("-")
                file = self.window.map_file(int(zone), int(number))
            else:
                file = ROOT / "ui" / Path(path).name
            if not path.startswith("item/"):
                data, kind = file.read_bytes(), file.suffix
        except (OSError, ValueError, AttributeError):
            request.finish_error(GLib.Error(f"Not found: {path}"))
            return
        request.finish(Gio.MemoryInputStream.new_from_data(data), len(data), TYPES[kind])


def main():
    parser = argparse.ArgumentParser(prog="quest-compass", description="Live quest guide for Final Fantasy XI.")
    parser.add_argument("--demo", action="store_true", help="show a made-up trip, without the game")
    parser.add_argument("--drive-c", metavar="FOLDER", help="use this drive_c folder this time")
    return App(parser.parse_args()).run([sys.argv[0]])

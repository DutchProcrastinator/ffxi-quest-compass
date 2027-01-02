"""The Vana'Suite window on Linux (GTK 4). What it does is in controller.py."""
import argparse
import json
import sys
import traceback
from pathlib import Path

import gi
gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
gi.require_version("WebKit", "6.0")
from gi.repository import Adw, Gio, GLib, Gtk, WebKit   # noqa: E402

from . import report, setup   # noqa: E402
from .controller import TICK_MS, Controller, Dirs, load   # noqa: E402
from .notify import Notifier   # noqa: E402
from .wiki import BASE, LICENCE   # noqa: E402

APP_ID = setup.APP_ID
DIRS = Dirs(Path(GLib.get_user_config_dir()) / "vana-suite" / "config.json",
            Path(GLib.get_user_state_dir()) / "vana-suite" / "state.json",
            Path(GLib.get_user_cache_dir()) / "vana-suite",
            Path(GLib.get_user_data_dir()) / "vana-suite" / "maps")


class Window(Adw.ApplicationWindow):
    def __init__(self, app, config, is_demo):
        super().__init__(application=app, title="Vana'Suite")
        self.control = Controller(self, DIRS, config, is_demo, Notifier())
        state = self.control.state
        self.set_default_size(state.get("width", 480), state.get("height", 1000))
        if state.get("maximized"):
            self.maximize()
        self.set_size_request(320, 400)

        self.heading = Adw.WindowTitle(title="Vana'Suite")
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
        self.control.open_game()
        GLib.timeout_add(TICK_MS, self.tick)

    def tick(self):
        try:        # an error that gets out ends the timer, and the window stops following the game
            self.control.tick()
        except Exception:
            traceback.print_exc()
        return True

    # First start

    def ask_folder(self, problem=None):
        """Shows the games found on this computer, and a button for another folder."""
        found = [] if self.control.is_demo else setup.find_games(Path.home())
        what = "Choose the folder of the Wine prefix with FFXI and Windower."
        if not self.control.is_demo:
            what += " Vana'Suite then copies its add-on to Windower4/addons/vanasuitelink and adds itself to your app menu."
        self.setup.set_description(GLib.markup_escape_text(f"{problem} {what}" if problem else what))
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18)
        if found:
            games = Gtk.ListBox(selection_mode=Gtk.SelectionMode.NONE, css_classes=["boxed-list"])
            for drive in found:
                use = Gtk.Button(label="Use", valign=Gtk.Align.CENTER, css_classes=["suggested-action"])
                use.connect("clicked", lambda _, drive=drive: self.control.use_folder(drive))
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
            copy.connect("clicked", lambda _, text=text: self.copy(text))
            row.add_suffix(copy)
            lines.append(row)
        go = Gtk.Button(label="Continue", halign=Gtk.Align.CENTER, css_classes=["pill", "suggested-action"])
        go.connect("clicked", lambda *_: self.stack.set_visible_child_name("guide"))
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18)
        box.append(lines)
        box.append(go)
        return Adw.StatusPage(title="The add-on is in Windower", icon_name="object-select-symbolic", child=Adw.Clamp(child=box, maximum_size=600),
                              description="It tells Vana'Suite where you are. It sends nothing to the game unless you switch that on in Settings.")

    def copy(self, text):
        self.get_clipboard().set(text)
        self.toasts.add_toast(Adw.Toast(title="Copied"))

    def choose_folder(self, *_):
        def chosen(dialog, result):
            try:
                folder = dialog.select_folder_finish(result)
            except GLib.Error:
                return
            self.control.use_folder(folder.get_path())
        Gtk.FileDialog(title="Choose the game folder").select_folder(self, None, chosen)

    def on_policy(self, _web, decision, kind):
        if kind == WebKit.PolicyDecisionType.NAVIGATION_ACTION:
            uri = decision.get_navigation_action().get_request().get_uri()
            if not uri.startswith("compass://app/"):
                decision.ignore()
                if uri.startswith((BASE, LICENCE, report.PROJECT)):
                    self.open_url(uri)
                return True
        return False

    # What the controller asks of its window

    def locate(self, folder):
        drive = setup.drive_c(folder)
        return drive and {"drive_c": str(drive)}

    def add_menu_entry(self):
        setup.add_menu_entry(GLib.get_user_data_dir())

    def open_url(self, address):
        Gtk.UriLauncher(uri=address).launch(self, None, None)

    def evaluate(self, script):
        self.web.evaluate_javascript(script, -1, None, None, None, None)

    def load_page(self):
        self.web.load_uri("compass://app/index.html")

    def show_screen(self, name):
        self.stack.set_visible_child_name(name)

    def toast(self, text, sticky=False):
        self.toasts.add_toast(Adw.Toast(title=text, use_markup=False, timeout=0 if sticky else 5))

    def subtitle(self, text):
        self.heading.set_subtitle(text)

    def later(self, function, value):
        GLib.idle_add(function, value)

    def on_message(self, _manager, value):
        self.control.on_message(json.loads(value.to_string()))

    def on_close(self, *_):
        width, height = self.get_default_size()
        self.control.close(width=width, height=height, maximized=self.is_maximized())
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
            config = load(DIRS.config)
            if self.options.drive_c:
                config["drive_c"] = self.options.drive_c
            self.window = Window(self, config, self.options.demo)
        self.window.present()

    def serve(self, request):
        path = request.get_path().lstrip("/")
        try:
            data, kind = self.window.control.resource(path)
        except (OSError, ValueError, AttributeError, KeyError):
            request.finish_error(GLib.Error(f"Not found: {path}"))
            return
        request.finish(Gio.MemoryInputStream.new_from_data(data), len(data), kind)


def main():
    parser = argparse.ArgumentParser(prog="vana-suite", description="Live quest guide for Final Fantasy XI.")
    parser.add_argument("--demo", action="store_true", help="show a made-up trip, without the game")
    parser.add_argument("--drive-c", metavar="FOLDER", help="use this drive_c folder this time")
    options = parser.parse_args()
    if not options.demo:
        setup.move_old(DIRS.config.parent, DIRS.state.parent, DIRS.cache, DIRS.saved.parent,
                       Path(GLib.get_user_data_dir()) / "vana-suite")
        try:
            setup.replace_old_entry(GLib.get_user_data_dir())
        except OSError:
            pass
    return App(options).run([sys.argv[0]])

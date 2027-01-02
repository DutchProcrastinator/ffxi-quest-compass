"""The Vana'Suite window on Windows (WebView2, through pywebview). What it does is in controller.py."""
import argparse
import ctypes
import json
import queue
import sys
import threading
import time
import traceback
import webbrowser
from pathlib import Path

import webview

from . import report, setup, windows
from .controller import TICK_MS, Controller, load
from .notify import WindowsNotifier
from .server import Server
from .wiki import BASE, LICENCE

TITLE = "Vana'Suite"


class Window:
    """The controller's front. Everything that changes something runs on one thread, the worker."""
    def __init__(self, config, is_demo, check=None):
        self.dirs = windows.dirs()
        self.control = Controller(self, self.dirs, config, is_demo, WindowsNotifier())
        self.jobs, self.window, self.check = queue.Queue(), None, check
        self.screen, self.screen_data, self.toasts, self.up = None, None, [], False     # up: the page said hello
        self.size, self.maximized, self.title = None, False, TITLE
        self.server = Server(self.control.resource)

    # What the page calls

    def post(self, text):
        self.jobs.put((self.receive, json.loads(text)))

    def receive(self, message):
        if message.get("hello"):
            self.up = True
            self.show()
        elif "open" in message:
            if str(message["open"]).startswith((BASE, LICENCE, report.PROJECT)):
                webbrowser.open(message["open"])
        elif "top" in message:
            self.control.state["on_top"] = self.window.on_top = bool(message["top"])
            self.control.keep()
        elif "use" in message:
            self.control.use_folder(message["use"])
        elif message.get("screen") == "guide":
            self.show_screen("guide")
        elif message.get("folder"):
            self.choose_folder()
        else:
            self.control.on_message(message)

    # What the controller asks of its window

    def locate(self, folder):
        return windows.locate(folder, self.control.config)

    def add_menu_entry(self):
        if getattr(sys, "frozen", False):
            windows.add_menu_entry(sys.executable)

    def open_url(self, address):
        webbrowser.open(address)

    def evaluate(self, script):
        if self.up and self.screen == "guide":
            self.window.evaluate_js(script)

    def load_page(self):
        pass        # show_screen("guide") follows, and loads it

    def show_screen(self, name, data=None):
        self.screen, self.screen_data, self.up = name, data, False
        self.control.ready = False
        self.window.load_url(self.server.base + ("index.html" if name == "guide" else "setup.html"))

    def show(self):
        """Fills the page that just loaded."""
        if self.screen == "setup":
            self.window.evaluate_js(f"showSetup({json.dumps(self.screen_data)})")
        elif self.screen == "loading":
            self.window.evaluate_js(f"showLoading({json.dumps(setup.LOAD)})")
        else:
            self.window.evaluate_js(f"showOnTop({json.dumps(bool(self.control.state.get('on_top')))})")
        for text, sticky in self.toasts:
            self.window.evaluate_js(f"toast({json.dumps(text)}, {json.dumps(sticky)})")
        self.toasts = []

    def ask_folder(self, problem=None):
        config, demo = self.control.config, self.control.is_demo
        if config.get("windower") and not config.get("game"):
            text = "Windower is found. Now choose the folder of FINAL FANTASY XI."
        else:
            text = "Choose Windower's folder, the one with Windower.exe."
            if not demo:
                text += " Vana'Suite then copies its add-on to addons\\vanasuitelink there and adds itself to the Start menu."
        found = [] if demo else [str(folder) for folder in windows.find_windowers()]
        self.show_screen("setup", {"text": f"{problem} {text}" if problem else text, "found": found})

    def choose_folder(self):
        chosen = self.window.create_file_dialog(webview.FileDialog.FOLDER)
        if chosen:
            self.control.use_folder(chosen[0])

    def toast(self, text, sticky=False):
        if self.up:
            self.window.evaluate_js(f"toast({json.dumps(text)}, {json.dumps(sticky)})")
        else:
            self.toasts.append((text, sticky))

    def subtitle(self, text):
        title = f"{TITLE} - {text}" if text else TITLE
        if title != self.title:
            self.title = title
            self.window.set_title(title)

    def later(self, function, value):
        self.jobs.put((function, value))

    # Running

    def work(self):
        self.attempt(lambda _: self.control.open_game(), None)
        next_tick = time.monotonic()
        while True:
            try:
                job = self.jobs.get(timeout=max(0, next_tick - time.monotonic()))
                if job is None:
                    return
                self.attempt(*job)
            except queue.Empty:
                pass
            if time.monotonic() >= next_tick:
                next_tick = time.monotonic() + TICK_MS / 1000
                if self.screen == "guide" and self.up:
                    self.attempt(lambda _: self.control.tick(), None)

    def attempt(self, function, value):
        """One thing going wrong must not stop the window."""
        try:
            function(value)
        except Exception:
            traceback.print_exc()

    def on_resized(self, *_):
        if not self.maximized and self.window.width >= 320 and self.window.height >= 400:
            self.size = self.window.width, self.window.height

    def on_shown(self):
        self.on_resized()       # also kept when it is never resized
        try:        # a dark title bar
            on = ctypes.c_int(1)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(ctypes.c_void_p(self.window.native.Handle.ToInt64()), 20, ctypes.byref(on), 4)
        except (AttributeError, OSError):
            pass

    def run(self):
        state = self.control.state
        api = type("Api", (), {"post": lambda _, text: self.post(text)})()      # only this is offered to the page
        self.maximized = bool(state.get("maximized"))
        self.window = webview.create_window(
            TITLE, html="<body style='background:#14181d'>", js_api=api, width=state.get("width", 480), height=state.get("height", 900),
            min_size=(320, 400), maximized=self.maximized, on_top=bool(state.get("on_top")), background_color="#14181d",
            text_select=True)
        self.window.events.resized += self.on_resized
        self.window.events.maximized += lambda *_: setattr(self, "maximized", True)
        self.window.events.restored += lambda *_: setattr(self, "maximized", False)
        self.window.events.shown += self.on_shown
        worker = threading.Thread(target=self.work, daemon=True)
        webview.settings["ALLOW_DOWNLOADS"] = False

        def started():
            if webview.renderer != "edgechromium":      # an older engine can't show the page
                ctypes.windll.user32.MessageBoxW(None, "Vana'Suite needs the Microsoft Edge WebView2 Runtime. "
                                                 "Get it from Microsoft, then start Vana'Suite again.", TITLE, 0x10)
                self.window.destroy()
                return
            worker.start()
            if self.check:
                threading.Thread(target=self.self_check, daemon=True).start()

        webview.start(started, gui="edgechromium", icon=str(Path(__file__).parent.parent / "ui/icon.ico"),
                      storage_path=str(self.dirs.cache / "webview"))
        self.jobs.put(None)
        if worker.ident:
            worker.join(5)
        size = dict(zip(("width", "height"), self.size)) if self.size else {}
        self.control.close(maximized=self.maximized, **size)
        self.server.close()

    # For the build: tools/check_windows.ps1

    def self_check(self):
        """Waits for the page, notes what it shows and a picture of the screen, and closes."""
        report = {"ok": False}
        try:
            for _ in range(120):
                time.sleep(0.5)
                if self.up and (self.screen != "guide" or self.control.last):
                    break
            self.window.resize(520, 640)        # as a player would: the next start opens like this
            time.sleep(5)       # the demo walks, maps are made
            report |= {"screen": self.screen, "page": json.loads(self.window.evaluate_js("""JSON.stringify({
                errors: window.qcErrors, text: document.body.innerText.slice(0, 2000), width: innerWidth, height: innerHeight,
                map: document.getElementById('img')?.getAttribute('href') || ''})"""))}
            if report["page"]["map"]:
                data, kind = self.control.resource(report["page"]["map"])
                report["map"] = [kind, len(data)]
            report["window"] = [self.window.width, self.window.height]
            report["ok"] = self.up and not report["page"]["errors"]
            from PIL import ImageGrab
            ImageGrab.grab().save(Path(self.check).with_suffix(".png"))
        except Exception:
            report["error"] = traceback.format_exc()
        Path(self.check).write_text(json.dumps(report, indent=1), encoding="utf8")
        self.window.destroy()


def already_running():
    """Holds a name for as long as the app runs."""
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateMutexW(None, False, "Local\\VanaSuite")
    return ctypes.get_last_error() == 183       # ERROR_ALREADY_EXISTS


def main():
    dirs = windows.dirs()
    if sys.stderr is None:      # started without a console: keep what goes wrong
        dirs.cache.mkdir(parents=True, exist_ok=True)
        sys.stdout = sys.stderr = open(dirs.cache / "log.txt", "w", encoding="utf8", buffering=1)
    parser = argparse.ArgumentParser(prog="vana-suite", description="Live quest guide for Final Fantasy XI.")
    parser.add_argument("--demo", action="store_true", help="show a made-up trip, without the game")
    parser.add_argument("--game", metavar="FOLDER", help="use this FINAL FANTASY XI folder this time")
    parser.add_argument("--windower", metavar="FOLDER", help="use this Windower folder this time")
    parser.add_argument("--check", metavar="FILE", help=argparse.SUPPRESS)
    options = parser.parse_args()
    if not options.demo and already_running():
        ctypes.windll.user32.MessageBoxW(None, "Vana'Suite is already running.", TITLE, 0x40)
        return 0
    if not options.demo:
        setup.move_old(dirs.config.parent, dirs.state.parent)
        windows.replace_old_entry(sys.executable)
    config = load(dirs.config)
    config |= {name: value for name, value in (("game", options.game), ("windower", options.windower)) if value}
    if not config.get("game") and (game := windows.find_game()):
        config["game"] = str(game)
    Window(config, options.demo, options.check).run()
    return 0

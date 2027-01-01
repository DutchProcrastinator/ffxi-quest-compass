"""The Windows side that needs no Windows: finding folders, the page's server, the controller and the notification."""
import json
import os
import sys
import tempfile
import time
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
import fake_game                                        # noqa: E402
from questcompass import setup, windows                  # noqa: E402
from questcompass.controller import Controller           # noqa: E402
from questcompass.currencies import day                  # noqa: E402
from questcompass.gamemaps import SavedMaps             # noqa: E402
from questcompass.notify import WindowsNotifier          # noqa: E402
from questcompass.server import Server                   # noqa: E402


class Front:
    """A window that notes what it is asked."""
    def __init__(self):
        self.scripts, self.screens, self.toasts, self.config = [], [], [], None

    def evaluate(self, script):
        self.scripts.append(script)

    def load_page(self):
        pass

    def show_screen(self, name):
        self.screens.append(name)

    def ask_folder(self, problem=None):
        self.screens.append("setup")

    def choose_folder(self):
        pass

    def toast(self, text, sticky=False):
        self.toasts.append(text)

    def subtitle(self, text):
        self.title = text

    def later(self, function, value):
        function(value)

    def locate(self, folder):
        return windows.locate(folder, self.config, find=lambda: None)

    def add_menu_entry(self):
        self.menu = True


class Folders(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.game, self.windower = fake_game.make(self.root)


class Locate(Folders):
    def test_windower_and_game(self):
        nothing = lambda: None
        self.assertEqual(windows.locate(self.windower / "addons", {}, nothing), {"windower": str(self.windower)})
        self.assertEqual(windows.locate(self.windower, {}, lambda: self.game), {"windower": str(self.windower), "game": str(self.game)})
        self.assertEqual(windows.locate(self.game, {}, nothing), {"game": str(self.game)})
        self.assertIsNone(windows.locate(self.root / "nothing", {}, nothing))

    def test_usual_places(self):
        programs = self.root / "Program Files (x86)"
        installed = programs / "PlayOnline/SquareEnix/FINAL FANTASY XI"
        installed.mkdir(parents=True)
        (installed / "FFXiMain.dll").touch()
        env = {"ProgramFiles(x86)": str(programs), "USERPROFILE": str(self.root)}
        self.assertEqual(windows.find_game(env, noted=lambda: []), installed)
        self.assertEqual(windows.find_game(env, noted=lambda: [str(self.game)]), self.game)
        self.assertEqual(windows.find_windowers(env), [self.windower])

    def test_folders(self):
        dirs = windows.dirs({"APPDATA": "a", "LOCALAPPDATA": "b"})
        self.assertEqual((dirs.config, dirs.state), (Path("a/quest-compass/config.json"), Path("b/quest-compass/state.json")))


class WholeApp(Folders):
    def controller(self, config, is_demo=False):
        front = Front()
        dirs = windows.dirs({"APPDATA": str(self.root / "roaming"), "LOCALAPPDATA": str(self.root / "local")})
        control = Controller(front, dirs, config, is_demo, WindowsNotifier(lambda *_: True))
        front.config = control.config
        return front, control

    def test_first_start_in_two_steps(self):
        front, control = self.controller({})
        control.open_game()
        control.use_folder(str(self.windower))
        self.assertEqual(front.screens, ["setup", "setup"])
        control.use_folder(str(self.game))
        self.assertEqual(front.screens[-1], "loading")
        self.assertTrue(front.menu)
        self.assertEqual(json.loads(control.dirs.config.read_text()), {"windower": str(self.windower), "game": str(self.game)})
        self.assertTrue((self.windower / "addons/questcompass/questcompass.lua").is_file())

    def test_follows_the_add_ons_files(self):
        front, control = self.controller({"windower": str(self.windower), "game": str(self.game)})
        control.open_game()
        data = self.windower / "addons/questcompass/data"
        (data / "position.json").write_text(json.dumps({"logged_in": True, "zone": 87, "x": 0, "y": 0, "z": 0, "facing": 0}))
        (data / "progress.json").write_text(json.dumps({"character": 1}))
        control.on_message({"ready": True})
        self.assertTrue(any(script.startswith("show(") for script in front.scripts), front.scripts)
        self.assertIn("North Gustaberg", front.title)
        image, kind = control.resource(control.last["image"])
        self.assertEqual(kind, "image/webp")
        control.close(width=500, height=800, maximized=False)
        self.assertEqual(json.loads(control.dirs.state.read_text())["width"], 500)

    def test_keeps_the_map_until_a_character_is_in_the_game(self):
        front, control = self.controller({"windower": str(self.windower), "game": str(self.game)})
        control.open_game()
        data = self.windower / "addons/questcompass/data"
        (data / "position.json").write_text(json.dumps({"logged_in": True, "zone": 87, "x": 0, "y": 0, "z": 0, "facing": 0}))
        (data / "progress.json").write_text(json.dumps({"character": 1}))
        control.on_message({"ready": True})
        control.update()
        image = control.last["image"]
        (data / "position.json").write_text(json.dumps({"logged_in": False, "zone": 0}))
        os.utime(data / "position.json", ns=(time.time_ns(), time.time_ns() + 1))       # a new stamp, however coarse the clock
        control.update()
        self.assertEqual(control.last["image"], image)
        self.assertIn("Log in", control.last["notice"])

    def test_keeps_the_gathering_marks_after_logout(self):
        front, control = self.controller({"windower": str(self.windower), "game": str(self.game)})
        control.open_game()
        data = self.windower / "addons/questcompass/data"
        (data / "position.json").write_text(json.dumps({"logged_in": True, "zone": 87, "x": 0, "y": 0, "z": 0, "facing": 0,
                                                        "points": [["Mining Point", 10, 20, 0]]}))
        (data / "progress.json").write_text(json.dumps({"character": 1}))
        control.on_message({"ready": True})
        with mock.patch.object(control.guide, "view", wraps=control.guide.view) as view:
            control.update()
            self.assertEqual([spot[3] for spot in view.call_args.kwargs["gathered"]["Mining Point"]], [True])
            (data / "position.json").write_text(json.dumps({"logged_in": False, "zone": 0}))
            os.utime(data / "position.json", ns=(time.time_ns(), time.time_ns() + 1))
            control.update()
            self.assertEqual([spot[3] for spot in view.call_args.kwargs["gathered"]["Mining Point"]], [False])

    def test_warns_when_a_ring_bonus_runs_out(self):
        front, control = self.controller({"windower": str(self.windower), "game": str(self.game)})
        control.open_game()
        data = self.windower / "addons/questcompass/data"
        (data / "position.json").write_text(json.dumps({"logged_in": True, "zone": 87, "x": 0, "y": 0, "z": 0, "facing": 0}))
        control.on_message({"ready": True})
        progress = {"character": 1, "bonus": [249]}
        memory = control.memory(1)
        with mock.patch("time.monotonic", return_value=100):
            self.assertEqual(control.watch_bonus(progress, memory, True), "")
            progress["bonus"] = []
            self.assertEqual(control.watch_bonus(progress, memory, True), "")      # perhaps only late
        with mock.patch("time.monotonic", return_value=111):
            self.assertEqual(control.watch_bonus(progress, memory, False), "")     # nobody playing
            self.assertEqual(control.watch_bonus(progress, memory, True), "")      # so the wait starts again
        with mock.patch("time.monotonic", return_value=122):
            self.assertIn("experience point bonus has run out", control.watch_bonus(progress, memory, True))
        control.on_message({"bonusSeen": True})
        self.assertEqual(control.watch_bonus(progress, control.memory(), True), "")

    def test_a_choice_finished_while_the_app_was_closed_is_let_go(self):
        config = {"windower": str(self.windower), "game": str(self.game)}
        front, control = self.controller(config)
        control.open_game()
        quest = control.guide.quests[0]
        flags = lambda done: {"quests": {str(quest["current"]["log"]): "00" * 32,
                                         str(quest["completed"]["log"]): (done << quest["completed"]["bit"]).to_bytes(32, "little").hex()}}
        memory = control.memory(1)
        memory["quest"] = quest["id"]
        self.assertEqual(control.follow(flags(0), memory)["id"], quest["id"])
        control.close()
        front, again = self.controller(config)
        again.open_game()
        self.assertNotEqual(again.follow(flags(1), again.memory(1))["id"], quest["id"])
        self.assertEqual(again.finished["id"], quest["id"])
        # A finished quest the player chooses to read stays.
        again.on_message({"quest": quest["id"]})
        self.assertEqual(again.follow(flags(1), again.memory())["id"], quest["id"])
        self.assertEqual(again.follow(flags(1), again.memory())["id"], quest["id"])

    def test_the_demo_keeps_only_the_window(self):
        front, control = self.controller({"windower": str(self.windower), "game": str(self.game)}, is_demo=True)
        control.dirs.state.parent.mkdir(parents=True)
        control.dirs.state.write_text(json.dumps({"characters": {}, "notify": True}))
        control.state = {"characters": {}, "notify": True}
        control.dirs.state.write_text(json.dumps({"characters": {"1": {}}, "notify": True}))     # written by the app meanwhile
        control.on_message({"settings": {"notify": False}})
        control.close(width=500)
        self.assertEqual(json.loads(control.dirs.state.read_text()), {"characters": {"1": {}}, "notify": True, "width": 500})

    def test_a_half_written_report_is_not_saved(self):
        saved, data = SavedMaps(self.root / "saved"), self.root / "data"
        data.mkdir()
        (data / "progress.json").write_text('{"character": 1}')
        saved.keep_reports(data)
        (data / "progress.json").write_text('{"chara')
        saved.keep_reports(data)
        self.assertEqual((self.root / "saved/progress.json").read_text(), '{"character": 1}')

    def test_demo(self):
        front, control = self.controller({"windower": str(self.windower), "game": str(self.game)}, is_demo=True)
        control.open_game()
        control.on_message({"ready": True})
        self.assertIn("Demo", control.last["notice"])
        for page in ("ports", "tour", "currencies", "settings", "profile", "inventory", "equipment"):
            control.on_message({"page": page})


class Page(unittest.TestCase):
    def test_server_needs_the_secret(self):
        server = Server(lambda path: ((ROOT / "ui" / Path(path).name).read_bytes(), "text/html"))
        self.addCleanup(server.close)
        page = urllib.request.urlopen(server.base + "index.html").read()
        self.assertLess(page.index(b'src="windows.js"'), page.index(b'src="app.js"'))
        origin = server.base.rsplit("/", 2)[0]
        for wrong in ("/index.html", "/x/index.html", "/", server.base[len(origin):] + "missing.html"):
            with self.assertRaises(urllib.error.HTTPError):
                urllib.request.urlopen(origin + wrong)


class Notification(unittest.TestCase):
    def test_text_stays_out_of_the_script(self):
        ran = []
        notifier = WindowsNotifier(lambda command, env: ran.append((command, env)) or True)
        due = (1_800_000_000, "Title'; rm", "Text $x")
        notifier.update(True, "a", 1, due)
        command, env = ran[-1]
        self.assertEqual((env["QC_AT"], env["QC_TITLE"], env["QC_TEXT"]), ("1800000000", due[1], due[2]))
        self.assertNotIn(due[1], " ".join(command) + env["QC_SCRIPT"])
        notifier.update(True, "a", 2, None)
        self.assertEqual(ran[-1][1]["QC_AT"], "")

    def test_day(self):
        self.assertRegex(day(time.time()), r"^[1-9]\d? \w+, \d\d:\d\d$")


if __name__ == "__main__":
    unittest.main()

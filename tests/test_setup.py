import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path

from vanasuite import setup
from vanasuite.gamemaps import GAME


class Setup(unittest.TestCase):
    def setUp(self):
        self.home = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.home)

    def game(self, folder):
        drive = self.home / folder
        (drive / "Windower4/addons").mkdir(parents=True)
        (drive / GAME).mkdir(parents=True)
        (drive / GAME / "FFXiMain.dll").touch()
        return drive

    def addon(self, drive):
        return drive / "Windower4/addons/vanasuitelink/vanasuitelink.lua"

    def test_finds_games(self):
        lumoria, wine = self.game("disk/ffxi/pfx/drive_c"), self.game(".wine/drive_c")
        (self.home / "Games/other/drive_c").mkdir(parents=True)
        self.assertEqual(setup.find_games(self.home), [wine])
        config = self.home / setup.LUMORIA[0]
        config.parent.mkdir(parents=True)
        paths = [self.home / "disk/ffxi", self.home / ".wine", self.home / "gone"]
        config.write_text(json.dumps({"prefixes": [{"path": str(p)} for p in paths]}))
        self.assertEqual(setup.find_games(self.home), [lumoria, wine])      # each once
        config.write_text('{"prefixes": [3]}')
        self.assertEqual(setup.find_games(self.home), [wine])

    def test_accepts_folders_around_drive_c(self):
        drive = self.game("ffxi/pfx/drive_c")
        for folder in drive, drive.parent, drive.parent.parent, drive / "Windower4":
            self.assertEqual(setup.drive_c(folder), drive)
        self.assertIsNone(setup.drive_c(self.home))

    def test_installs_and_updates_addon(self):
        drive = self.game("drive_c")
        windower = drive / "Windower4"
        ours = (setup.ROOT / setup.ADDON).read_bytes()
        self.assertTrue(setup.version(ours))
        self.assertEqual(setup.install_addon(windower), "new")
        self.assertEqual(self.addon(drive).read_bytes(), ours)
        self.assertTrue((self.addon(drive).parent / "data").is_dir())
        self.assertIsNone(setup.install_addon(windower))
        self.addon(drive).write_bytes(ours.replace(b"\n", b"\r\n"))          # the same version, as a launcher may ship it
        self.assertIsNone(setup.install_addon(windower))
        self.addon(drive).write_text("_addon.version = '0.1'")
        self.assertEqual(setup.install_addon(windower), "updated")
        self.assertEqual(self.addon(drive).read_bytes(), ours)
        self.addon(drive).write_text("_addon.version = '99.10'")
        self.assertIsNone(setup.install_addon(windower))
        self.assertIn("99.10", self.addon(drive).read_text())
        self.assertEqual({p.name for p in self.addon(drive).parent.iterdir()}, {"data", "vanasuitelink.lua"})

    def test_takes_over_the_old_names(self):
        drive = self.game("drive_c")
        old = drive / "Windower4/addons/questcompass/data"
        old.mkdir(parents=True)
        (old / "menus-Someone.txt").write_text("1")
        (old / "command.txt").write_text("2")
        setup.install_addon(drive / "Windower4")
        data = self.addon(drive).parent / "data"
        self.assertEqual([p.name for p in data.iterdir()], ["menus-Someone.txt"])

        kept, new = self.home / "c" / setup.OLD_NAME, self.home / "c/vana-suite"
        kept.mkdir(parents=True)
        (kept / "config.json").write_text("old")
        setup.move_old(new)
        self.assertEqual(((new / "config.json").read_text(), kept.exists()), ("old", False))
        kept.mkdir()
        (kept / "config.json").write_text("older")
        setup.move_old(new)
        self.assertEqual((new / "config.json").read_text(), "old")

    @unittest.skipIf(os.name == "nt", "the Linux app menu")
    def test_menu_entry(self):
        theme = self.home / "icons/hicolor"
        (theme / "scalable/apps").mkdir(parents=True)
        os.utime(theme, (1, 1))
        setup.add_menu_entry(self.home)
        self.assertGreater(theme.stat().st_mtime, 1)  # or an old icon cache hides the icon
        entry = (self.home / f"applications/{setup.APP_ID}.desktop").read_text()
        self.assertIn(f'Exec="{setup.ROOT}/vana-suite"\n', entry)
        self.assertTrue((self.home / f"icons/hicolor/scalable/apps/{setup.APP_ID}.svg").stat().st_size)
        self.assertEqual(setup.quoted("/a b/100%/$x"), r'"/a b/100%%/\\$x"')


if __name__ == "__main__":
    unittest.main()

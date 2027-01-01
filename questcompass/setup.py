"""First start: find the game, put the add-on in Windower, add an app menu entry. No GUI code."""
import json
import os
import re
import time
from pathlib import Path

from .gamemaps import ADDON_DATA, GAME, WINDOWER

ROOT = Path(__file__).resolve().parent.parent
APP_ID = "io.github.quest_compass.QuestCompass"
ADDON = Path("addon/questcompass/questcompass.lua")
LOAD = "lua load questcompass"
LUMORIA = ".var/app/net.windower.Lumoria/config/lumoria/prefixes.json", ".config/lumoria/prefixes.json"
PREFIXES = (".wine", "Games/*", ".local/share/wineprefixes/*", ".local/share/bottles/bottles/*",
            ".var/app/com.usebottles.bottles/data/bottles/bottles/*", ".local/share/Steam/steamapps/compatdata/*",
            ".var/app/net.windower.Lumoria/data/prefixes/*")


def drive_c(folder):
    """The drive_c with FFXI and Windower for a folder the player chose: itself, the prefix around it, or Windower's folder in it."""
    folder = Path(folder)
    for drive in (folder, folder / "drive_c", folder / "pfx/drive_c", folder.parent):
        if (drive / "Windower4/addons").is_dir() and (drive / GAME / "FFXiMain.dll").is_file():
            return drive
    return None


def find_games(home):
    """Every drive_c with the game in the places where Lumoria, Wine, Bottles and Steam keep them. Looks nowhere else."""
    home, places = Path(home), []
    for name in LUMORIA:
        try:
            places += [Path(p["path"]) for p in json.loads((home / name).read_text(encoding="utf8"))["prefixes"]]
        except (OSError, ValueError, KeyError, TypeError):
            pass
    for pattern in PREFIXES:
        places += sorted(home.glob(pattern))
    found = {}
    for place in places:
        try:
            drive = drive_c(place)
            if drive:
                found.setdefault(drive.resolve(), drive)
        except OSError:
            pass
    return list(found.values())


def installed(config):
    """(the game's folder, Windower's folder) as the config names them, or None. drive_c: a Wine prefix; else both, as on Windows."""
    if config.get("drive_c"):
        drive = Path(config["drive_c"])
        return drive / GAME, drive / WINDOWER
    if config.get("game") and config.get("windower"):
        return Path(config["game"]), Path(config["windower"])
    return None


def version(text):
    found = re.search(rb"_addon\.version\s*=\s*'([\d.]+)'", text)
    return tuple(int(n) for n in found[1].split(b".") if n) if found else ()


def install_addon(windower):
    """Puts the app's add-on in Windower. Says "new", "updated", or None. The same or a newer version is left alone: Windower's
    launcher may have put it there, with other line ends."""
    ours = (ROOT / ADDON).read_bytes()
    folder = (Path(windower) / ADDON_DATA).parent
    target = folder / ADDON.name
    try:
        there = target.read_bytes()
    except FileNotFoundError:
        there = None
    (folder / "data").mkdir(parents=True, exist_ok=True)
    if there is not None and (version(there) >= version(ours)):
        return None
    part = folder / f".{ADDON.name}.part"
    part.write_bytes(ours)
    os.replace(part, target)
    return "new" if there is None else "updated"


def send_command(windower, character, text):
    """Leaves a command for the add-on of this character to run, in its own folder. Returns the file; the add-on removes it."""
    file = Path(windower) / ADDON_DATA / "command.txt"
    part = file.with_suffix(".part")
    part.write_text(f"{int(time.time())} {character} {text}\n", encoding="utf8")
    os.replace(part, file)
    return file


def quoted(path):
    """A path as the Exec line of a menu entry wants it."""
    text = re.sub(r'(["`$\\])', r"\\\1", str(path))
    return '"' + text.replace("\\", "\\\\").replace("%", "%%") + '"'


def add_menu_entry(data):
    """Adds Quest Compass, as it stands in this folder, to the app menu. data is the user's data folder."""
    data = Path(data)
    icon = data / f"icons/hicolor/scalable/apps/{APP_ID}.svg"
    entry = data / f"applications/{APP_ID}.desktop"
    for file in icon, entry:
        file.parent.mkdir(parents=True, exist_ok=True)
    icon.write_bytes((ROOT / "ui/icon.svg").read_bytes())
    os.utime(data / "icons/hicolor")  # an icon-theme.cache older than this folder is ignored; otherwise it hides the new icon
    entry.write_text(f"""[Desktop Entry]
Type=Application
Name=Quest Compass
Comment=Live quest guide for Final Fantasy XI
Exec={quoted(ROOT / "quest-compass")}
Icon={APP_ID}
Categories=Game;
StartupWMClass={APP_ID}
""", encoding="utf8")

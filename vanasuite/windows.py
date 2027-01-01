"""What is particular to Windows: the folders, where the game and Windower are, the Start menu. No GUI code."""
import os
import sys
from pathlib import Path

from .controller import Dirs
from .notify import POWERSHELL, run

# Where the game's installer notes its folder; "0001" is Final Fantasy XI.
KEYS = [rf"SOFTWARE\PlayOnline{region}\InstallFolder" for region in ("US", "EU", "")]
GAME_BELOW = ("", "FINAL FANTASY XI", "SquareEnix/FINAL FANTASY XI", "PlayOnline/SquareEnix/FINAL FANTASY XI",
              "FFXINA/SquareEnix/FINAL FANTASY XI")


def dirs(env=os.environ):
    roaming = Path(env.get("APPDATA") or Path.home() / "AppData/Roaming") / "vana-suite"
    local = Path(env.get("LOCALAPPDATA") or Path.home() / "AppData/Local") / "vana-suite"
    return Dirs(roaming / "config.json", local / "state.json", local / "cache", local / "maps")


def registry():
    """The game folders the registry names."""
    try:
        import winreg
    except ImportError:
        return []
    found = []
    for key in KEYS:
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key, 0, winreg.KEY_READ | winreg.KEY_WOW64_32KEY) as opened:
                found.append(winreg.QueryValueEx(opened, "0001")[0])
        except OSError:
            pass
    return found


def game_in(folder):
    """The folder of FINAL FANTASY XI in or below this one, or None."""
    for below in GAME_BELOW:
        place = Path(folder) / below
        if (place / "FFXiMain.dll").is_file():
            return place
    return None


def windower_in(folder):
    """Windower's folder, when the player chose it, a folder in it, or the one around it."""
    folder = Path(folder)
    for place in (folder, folder / "Windower4", folder / "Windower", folder.parent):
        if (place / "addons").is_dir() and (place / "res").is_dir():
            return place
    return None


def find_game(env=os.environ, noted=registry):
    """From the registry, else the installer's usual folders."""
    places = [*noted(), *(env[name] for name in ("ProgramFiles(x86)", "ProgramFiles") if env.get(name))]
    return next((game for game in map(game_in, places) if game), None)


def find_windowers(env=os.environ):
    """Windower can be unpacked anywhere; these are the usual places. Looks nowhere else."""
    home = env.get("USERPROFILE")
    places = [env.get("ProgramFiles(x86)"), env.get("ProgramFiles"), env.get("SystemDrive") and env["SystemDrive"] + os.sep]
    places += [home and Path(home) / below for below in ("", "Desktop", "Documents", "Games")]
    places.append(env.get("SystemDrive") and Path(env["SystemDrive"] + os.sep) / "Games")
    found = []
    for place in filter(None, places):
        for name in ("Windower4", "Windower"):
            folder = Path(place) / name
            if (folder / "addons").is_dir() and (folder / "res").is_dir() and folder not in found:
                found.append(folder)
    return found


def locate(folder, config, find=find_game):
    """What to keep in the config for a folder the player chose: Windower's folder, the game's, or both. None when it is neither."""
    found = {}
    windower, game = windower_in(folder), game_in(folder)
    if windower:
        found["windower"] = str(windower)
        game = game or (None if config.get("game") else find())
    if game:
        found["game"] = str(game)
    return found or None


SHORTCUT = """
$ErrorActionPreference = 'Stop'
$menu = [Environment]::GetFolderPath('Programs')
$link = (New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path $menu 'Vana''Suite.lnk'))
$link.TargetPath = $env:QC_TARGET
$link.WorkingDirectory = Split-Path $env:QC_TARGET
$link.Description = 'Live quest guide for Final Fantasy XI'
$link.Save()
"""


def add_menu_entry(target):
    """Adds Vana'Suite, as it stands in its folder, to the Start menu."""
    if not run(POWERSHELL, {"QC_SCRIPT": SHORTCUT, "QC_TARGET": str(target)}):
        raise OSError("can't make the Start menu shortcut")


def replace_old_entry(target):
    """The Start menu shortcut under the old name becomes one under the new."""
    old = Path(os.environ.get("APPDATA") or Path.home() / "AppData/Roaming") / "Microsoft/Windows/Start Menu/Programs/Quest Compass.lnk"
    if old.is_file() and getattr(sys, "frozen", False):
        try:
            add_menu_entry(target)
            old.unlink()
        except OSError:
            pass

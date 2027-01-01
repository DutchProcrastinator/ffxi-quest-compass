#!/usr/bin/env python3
"""tools/build_windows.py [FOLDER]   make the Windows package: FOLDER/quest-compass-windows.zip and its checksum.

Run on Windows, after pip install -r requirements-windows.txt. Takes the files as they are, so build from a clean checkout."""
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = "quests", "ui", "addon", "bg-wiki", "questcompass/currencies.json", "questcompass/superwarp.json", "questcompass/skills.json", "questcompass/shops.json", "questcompass/longer.json", "questcompass/maps.json", "questcompass/locks.json", "questcompass/models.json", "questcompass/mounts.json", "questcompass/junk.json"
# Windows marks what came from the internet, and .NET then won't load it without this.
CONFIG = """<?xml version="1.0" encoding="utf-8"?>
<configuration><runtime><loadFromRemoteSources enabled="true"/></runtime></configuration>
"""


def main(out):
    out, work = Path(out).resolve(), ROOT / "build"
    version = subprocess.check_output(["git", "log", "-1", "--date=format-local:%Y.%m.%d", "--format=%cd-%h", "--abbrev=7"],
                                      cwd=ROOT, text=True, env={**__import__("os").environ, "TZ": "UTC"}).strip()
    data = []
    for name in DATA:
        source = ROOT / name
        data += ["--add-data", f"{source};{name if source.is_dir() else Path(name).parent}"]
    subprocess.run([sys.executable, "-m", "PyInstaller", "--noconfirm", "--onedir", "--windowed", "--name", "quest-compass",
                    "--icon", str(ROOT / "ui/icon.ico"), "--paths", str(ROOT), "--distpath", str(work / "dist"),
                    "--workpath", str(work / "work"), "--specpath", str(work), *data, str(ROOT / "tools/start_windows.py")], check=True)
    folder = work / "dist/quest-compass"
    for name in "README.md", "LICENSE":
        shutil.copy2(ROOT / name, folder)
    (folder / "VERSION").write_text(version, encoding="utf8")
    (folder / "quest-compass.exe.config").write_text(CONFIG, encoding="utf8")
    out.mkdir(parents=True, exist_ok=True)
    package = Path(shutil.make_archive(str(out / "quest-compass-windows"), "zip", folder.parent, folder.name))
    digest = hashlib.sha256(package.read_bytes()).hexdigest()
    (out / f"{package.name}.sha256").write_text(f"{digest}  {package.name}\n", encoding="utf8", newline="\n")
    print(version)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "dist")

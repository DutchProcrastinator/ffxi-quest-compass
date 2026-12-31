#!/usr/bin/env python3
"""Make the release zip, dist/questcompanion-VERSION.zip (not committed). Publishes nothing.

  python3 tools/build_release.py
"""
import re
import shutil
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ADDON = ROOT / "questcompanion"
DIST = ROOT / "dist"


def files():
    """The add-on's files in git: nothing else that lies in the folder, and never its data/ folder."""
    listed = subprocess.run(["git", "-C", str(ADDON), "ls-files", "-z"], capture_output=True, text=True, check=True).stdout
    return sorted(ADDON / name for name in listed.split("\0") if name and not name.startswith("data/"))


def main():
    version = re.search(r"_addon\.version = '([^']+)'", (ADDON / "questcompanion.lua").read_text()).group(1)
    shutil.rmtree(DIST, ignore_errors=True)
    DIST.mkdir()
    with zipfile.ZipFile(DIST / f"questcompanion-{version}.zip", "w", zipfile.ZIP_DEFLATED) as release:
        for path in files():
            release.write(path, Path("questcompanion") / path.relative_to(ADDON))
    print(f"{version}: {DIST.relative_to(ROOT)}/")


if __name__ == "__main__":
    main()

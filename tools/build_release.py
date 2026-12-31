#!/usr/bin/env python3
"""Make what is published, in dist/ (not committed). Publishes nothing.

  python3 tools/build_release.py

dist/questcompanion-VERSION.zip   the GitHub release: the add-on folder as it is, GPL-3.0.
dist/windower/addons/             for a pull request to Windower/Lua (branch dev): the add-on folder with its code
                                  under BSD 3-clause, which Windower requires, without bg-wiki/ (noncommercial),
                                  and the entry for addons.xml.
"""
import re
import shutil
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ADDON = ROOT / "questcompanion"
DIST = ROOT / "dist"
HOLDER = "2026, DutchProcrastinator"
BSD = f"""Copyright (c) {HOLDER}
All rights reserved.

Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are met:

    * Redistributions of source code must retain the above copyright
      notice, this list of conditions and the following disclaimer.
    * Redistributions in binary form must reproduce the above copyright
      notice, this list of conditions and the following disclaimer in the
      documentation and/or other materials provided with the distribution.
    * Neither the name of quest-companion nor the names of its contributors
      may be used to endorse or promote products derived from this software
      without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE
ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER BE LIABLE FOR ANY
DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES
(INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES;
LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND
ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT
(INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS
SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
"""
ENTRY = """  <addon>
    <name>QuestCompanion</name>
    <author>DutchProcrastinator</author>
    <description>Quest and mission guide in the game: the current step, its place on the map and the way there.</description>
    <bugtracker>https://github.com/DutchProcrastinator/quest-companion/issues</bugtracker>
    <support>https://github.com/DutchProcrastinator/quest-companion/issues</support>
  </addon>
"""


def files():
    """The add-on's files in git: nothing else that lies in the folder, and never its data/ folder."""
    listed = subprocess.run(["git", "-C", str(ADDON), "ls-files", "-z"], capture_output=True, text=True, check=True).stdout
    return sorted(ADDON / name for name in listed.split("\0") if name and not name.startswith("data/"))


# Windower's copy says in its readme what it has instead of BG Wiki's credit.
WIKI_CREDIT = """The text in `bg-wiki/` is from [BG Wiki](https://www.bg-wiki.com), CC BY-NC-SA 3.0 (noncommercial). Positions come
from"""
NO_WIKI_CREDIT = """The release on GitHub also has BG Wiki's words for each step and lists of items not to sell. Positions come
from"""


def code(path):
    """Code gets the licence on top; Windower asks none for data."""
    where = path.relative_to(ADDON)
    return path.suffix == ".lua" and (len(where.parts) == 1 or where.parts[0] == "lib")


def main():
    version = re.search(r"_addon\.version = '([^']+)'", (ADDON / "questcompanion.lua").read_text()).group(1)
    shutil.rmtree(DIST, ignore_errors=True)
    out = DIST / "windower/addons/questcompanion"
    DIST.mkdir()
    with zipfile.ZipFile(DIST / f"questcompanion-{version}.zip", "w", zipfile.ZIP_DEFLATED) as release:
        for path in files():
            where = path.relative_to(ADDON)
            release.write(path, Path("questcompanion") / where)
            if where.parts[0] == "bg-wiki":
                continue
            to = out / where
            to.parent.mkdir(parents=True, exist_ok=True)
            if where.name == "LICENSE":
                to.write_text(BSD)
            elif where.name == "readme.md":
                text = path.read_text()
                assert WIKI_CREDIT in text, "the readme's BG Wiki credit changed"
                to.write_text(text.replace(WIKI_CREDIT, NO_WIKI_CREDIT))
            elif code(path):
                to.write_text(f"--[[\n{BSD}]]\n\n" + path.read_text())
            else:
                shutil.copyfile(path, to)
    (out.parent / "addons.xml.entry").write_text(ENTRY)
    print(f"{version}: {DIST.relative_to(ROOT)}/")


if __name__ == "__main__":
    main()

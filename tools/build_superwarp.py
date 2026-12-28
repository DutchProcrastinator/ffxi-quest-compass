#!/usr/bin/env python3
"""tools/build_superwarp.py SUPERWARP_FOLDER

Writes questcompass/superwarp.json: the shortest part of each zone name that the Superwarp add-on still takes for that
zone, per teleport system. Reads the zone names from the add-on's own map files. Needs luajit.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

SYSTEMS = {"hp": "homepoints", "sg": "survivalguides", "wp": "waypoints", "po": "portals", "ca": "campaign", "un": "unity"}
# Words Superwarp reads as something else than a zone: everyone, the party, or another command.
TAKEN = {"all", "party", "set", "port", "return", "enter", "exit", "assault"}
# Prints "zone<TAB>1 or 0 (it has one point)" for a map file. The stubs stand in for Windower.
DUMP = r"""
local function any() return setmetatable({}, {__index = any, __call = any, __sub = any}) end
T = function(t) return t end
S = T
require = any
string.endswith, table.get = any(), any()
-- Windower's Lua takes \[ in a string, LuaJIT doesn't.
local source = io.open(arg[1]):read("*a"):gsub("\\([%[%]])", "%1")
for name, zone in pairs(loadstring(source)().warpdata) do
    if type(zone) == "table" then print(name .. "\t" .. ((zone.index or zone.shortcut) and 1 or 0)) end
end
"""


def plain(name):
    """A name the way Superwarp compares it."""
    return re.sub(r"[^a-z0-9\s]", "", name.lower())


def shortest(name, names):
    """The shortest part of name, from the start of a word, that Superwarp takes for it. At least three characters.

    When other names contain that part too, Superwarp picks the shortest name, so each of those must be longer.
    """
    own = plain(name)
    starts = [0] + [m.end() for m in re.finditer(r"\s+", own)]
    for length in range(3, len(own)):
        for start in starts:
            part = own[start:start + length]
            if len(part) == length and part == part.strip() and not TAKEN & set(part.split()) \
                    and all(len(plain(n)) > len(name) for n in names if n != name and part in plain(n)):
                return part
    return name


def main():
    maps = Path(sys.argv[1]) / "map"
    out = {}
    for system, file in SYSTEMS.items():
        text = subprocess.run(["luajit", "-e", DUMP.replace("arg[1]", json.dumps(str(maps / f"{file}.lua")))],
                              capture_output=True, text=True, check=True).stdout
        zones = dict(line.split("\t") for line in text.splitlines())
        out[system] = {plain(name): [shortest(name, list(zones)), one == "1"] for name, one in sorted(zones.items())}
    target = Path(__file__).resolve().parent.parent / "questcompass/superwarp.json"
    target.write_text(json.dumps(out, separators=(",", ":"), sort_keys=True) + "\n", encoding="utf8")


if __name__ == "__main__":
    main()

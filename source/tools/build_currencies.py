#!/usr/bin/env python3
"""Writes questcompass/currencies.json: where each currency stands in the two packets the game sends for its Currencies menus.
The layout comes from Windower's packet library (addons/libs/packets/fields.lua, BSD licence).

tools/build_currencies.py FOLDER-OF-WINDOWER
"""
import json
import re
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "questcompass" / "currencies.json"
SIZES = {"signed int": 4, "unsigned short": 2, "unsigned char": 1, "char": 1}
LENGTHS = {"1": (0x113, 0xFC), "2": (0x118, 0xA0)}     # menu: packet, its length
SKIP = ("_", "Daily Tally")
# The first group whose pattern fits a name, in the order the page shows them.
GROUPS = [("Guild and crafting", r"Guild Points|Crafter|Fewell|Cinders"),
          ("Seals, crests and coins", r"Seals|Crests|Beastcoins"),
          ("Nations and conquest", r"Conquest|Imperial|Allied|Chocobucks"),
          ("Adoulin and Escha", r"Bayld|Kinetic|Coalition|Canteens|Obsidian|Plasm|Escha|Reclamation"),
          ("Records, Unity and events", r"Sparks|Shining|Unity|Login|Deeds|A\.M\.A\.N|Domain|Potpourri|Hallmarks|Gallantry"),
          ("Stored crystals", r"^\w+ Crystals$"),
          ("Set aside", r" Set$"),
          ("Stored stones, wings and chapters", r"Stored|Rems Tale"),
          ("Other", r"")]


def fields(text, packet):
    block = re.search(rf"^fields\.incoming\[0x{packet:03X}\] = L\{{$(.*?)^\}}", text, re.M | re.S).group(1)
    at = 4          # behind the packet's header
    for ctype, label in re.findall(r"""ctype='([^']+)',\s*label=("(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*')""", block):
        name = label[1:-1].replace("\\'", "'")
        data = re.fullmatch(r"data\[(\w+)\]", ctype)
        size = int(data.group(1), 0) if data else SIZES[ctype]
        if not data and not name.startswith(SKIP):
            yield at, size, name
        at += size
    yield at, 0, None


def main(windower):
    text = (Path(windower) / "addons" / "libs" / "packets" / "fields.lua").read_text(encoding="utf8")
    out = {"groups": [g for g, _ in GROUPS], "menus": {}}
    for menu, (packet, length) in LENGTHS.items():
        *found, (end, _, _) = fields(text, packet)
        if end != length:
            sys.exit(f"Packet 0x{packet:03X} is {end} bytes in this library, not {length}: check the layout.")
        out["menus"][menu] = [[at, size, name, next(i for i, (_, pattern) in enumerate(GROUPS) if re.search(pattern, name))]
                              for at, size, name in found]
    OUT.write_text(json.dumps(out, separators=(",", ":")) + "\n", encoding="utf8")
    print({menu: len(rows) for menu, rows in out["menus"].items()})


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])

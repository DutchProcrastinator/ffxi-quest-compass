"""What the character has, from the two packets the game sends when its Currencies menus are opened."""
import json
import time
from pathlib import Path

from .hexes import unhex

TABLE = json.loads((Path(__file__).parent / "currencies.json").read_text(encoding="utf8"))
MENUS = {"1": "Currencies", "2": "Currencies 2"}        # their names in the game


def read(data, at, size):
    """One number, None when the packet is too short for it. Only the four-byte ones can be negative."""
    return int.from_bytes(data[at:at + size], "little", signed=size == 4) if at + size <= len(data) else None


def day(when):
    """The player's day and time, as in "5 March, 18:04". Without %-d, which Windows doesn't know."""
    at = time.localtime(when)
    return f"{at.tm_mday} {time.strftime('%B, %H:%M', at)}"


def listing(progress):
    """For the page: when each menu was last seen, and the amounts by group. A menu never seen has no amounts."""
    seen, groups = [], [[] for _ in TABLE["groups"]]
    for menu, title in MENUS.items():
        when, packet = progress.get("currencies", {}).get(menu, (None, ""))
        seen.append({"menu": title, "at": when and day(when)})
        data = unhex(packet)
        for at, size, name, group in TABLE["menus"][menu]:
            amount = read(data, at, size)
            if amount is not None:
                groups[group].append([name, amount])
    return {"gil": progress.get("gil"), "seen": seen,
            "groups": [{"name": name, "rows": rows} for name, rows in zip(TABLE["groups"], groups) if rows]}

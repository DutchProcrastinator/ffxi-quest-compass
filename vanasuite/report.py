"""The "Data gathering" list (the quests a player has completed, to hand in as a GitHub issue) and what About says.
No GUI code. The list holds no character name or id."""
import hashlib
import json
from pathlib import Path
from urllib.parse import urlencode

PROJECT = "https://github.com/DutchProcrastinator/vana-suite"
BUG = f"{PROJECT}/issues/new"
FILE = "completed-quests.txt"
LONGEST = 2000          # characters: what Windows passes on to a browser; a longer list goes along as the file
TITLE = "Completed quests"


def checksum(path):
    """Which version of a quest's steps this is: eight characters, the same in the app and the add-on."""
    steps = json.loads(Path(path).read_text(encoding="utf8"))["steps"]
    text = json.dumps(steps, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(text.encode("utf8")).hexdigest()[:8]


def listing(rows, made_by):
    """rows: (id, name, checksum)."""
    lines = [f"Made by {made_by}. Completed: {len(rows)}.", "", "id | name | checksum"]
    return "\n".join(lines + [" | ".join(row) for row in rows]) + "\n"


def address(text):
    """The new issue's address, and whether the list is in it."""
    link = f"{BUG}?{urlencode({'title': TITLE, 'body': text})}"
    if len(link) <= LONGEST:
        return link, True
    body = f"The list is too long to fill in here. Drag the file {FILE} into this box, then submit."
    return f"{BUG}?{urlencode({'title': TITLE, 'body': body})}", False


def version(root):
    """The release's version, which build_release.sh writes; a clone has none."""
    try:
        return (Path(root) / "VERSION").read_text(encoding="utf8").strip()
    except OSError:
        return "from source"

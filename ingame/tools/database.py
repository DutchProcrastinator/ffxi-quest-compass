"""The add-on's data is in SQLite databases, one Lua table per row: questcompanion/guide.db and, for BG Wiki's text
with its own licence, questcompanion/bg-wiki/words.db. lib/db.lua reads them.

  python3 tools/database.py GUIDE_ROW < table.lua     puts one row in guide.db
"""
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

ADDON = Path(__file__).resolve().parent.parent / "questcompanion"
GUIDE, WORDS = ADDON / "guide.db", ADDON / "bg-wiki" / "words.db"


def read(path):
    if not path.exists():
        return {}
    with closing(sqlite3.connect(path)) as db:
        return dict(db.execute("SELECT name, body FROM data"))


def put(path, rows, keep=None):
    """Adds or replaces these rows. keep: the names of the other rows that stay, None for all of them. The file is made
    anew, so the same data gives the same bytes."""
    old = {name: body for name, body in read(path).items() if keep is None or name in keep}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.unlink(missing_ok=True)
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE data (name TEXT PRIMARY KEY, body TEXT NOT NULL)")
        db.executemany("INSERT INTO data VALUES (?, ?)", sorted({**old, **rows}.items()))


if __name__ == "__main__":
    put(GUIDE, {sys.argv[1]: sys.stdin.buffer.read().decode("utf8")})

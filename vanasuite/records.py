"""The Log page: the quests and missions under way, and Records of Eminence. No GUI code.

progress["records"] is what the add-on keeps of the game's packets, as hex: "active" (0x111, 64 slots), "done" (0x112,
1024 records per quarter), "bytes" (0x110) and "of_unity" (0x061). Names and rewards come from Windower's resources;
what a record waits for is in locks.json, made by companion/tools/build_locks.lua from the Chronicle add-on."""
import json
import re
from pathlib import Path

from .hexes import unhex

LOCKS = Path(__file__).resolve().parent / "locks.json"
# Of the 64 slots of the active ones, those the game lists: the limited-time one, one special and your own 30.
SLOTS = [63, 42, *range(30)]
QUARTER = 1024
BASICS, COMBAT = 48, 50     # categories of records, as Windower's roe_categories numbers them
FOUND = 40                  # records a search shows


def lock_data(path=LOCKS):
    try:
        data = json.loads(path.read_text(encoding="utf8"))
    except (OSError, ValueError):
        return {"gates": {}, "hidden": {}}
    return {part: {int(key): value for key, value in data[part].items()} for part in ("gates", "hidden")}


def active(records):
    """[{"id", "count", "timed"}] of the records you have set, the limited-time one first. None while not sent."""
    if not records.get("active"):
        return None
    data = unhex(records["active"])
    found = []
    for slot in SLOTS:
        value = int.from_bytes(data[slot * 4:slot * 4 + 4], "little")
        if value % 4096:
            found.append({"id": value % 4096, "count": value // 4096, "timed": slot == SLOTS[0]})
    return found


def done(records, number):
    """Whether a record was ever completed, None while the game has not sent that part."""
    flags = unhex((records.get("done") or {}).get(str(number // QUARTER)))
    at = number % QUARTER
    return bool(flags[at // 8] >> at % 8 & 1) if at // 8 < len(flags) else None


def locked(records, gates):
    """(kind, value) of the first thing a record waits for, None when the game offers it. A gate that can't be checked
    yet, as the game has not sent that part, locks nothing."""
    if not records:
        return None
    for gate in gates or ():
        kind, value = divmod(gate, 65536)
        opened = True
        if kind == 1:
            opened = done(records, value) is not False
        elif kind == 6 and len(data := unhex(records.get("bytes"))) > value // 256:
            opened = data[value // 256] == value % 256
        elif kind == 7 and records.get("of_unity") is not None:
            opened = records["of_unity"] == value
        if not opened:
            return kind, value
    return None


def reason(names, hidden, lock):
    """Why the game doesn't offer a record."""
    kind, value = lock
    if kind == 7:
        return "Locked: it is for another Unity."
    if kind == 6:
        return "Locked: the game does not offer it to you now."
    if value in hidden:
        return "Locked. To open it: " + hidden[value]
    return f"Locked: first complete {names.get(value, {}).get('en') or f'record {value}'}."


def reward(record):
    parts = [f"{record[key]:,} {word}" for key, word in (("sparks", "sparks"), ("exp", "experience"), ("accolades", "accolades"))
             if record.get(key)]
    if not parts:
        return ""
    return f"Reward: {', '.join(parts)}" + (". Can be done again." if record.get("repeatable") else ".")


def plain(text):
    return re.sub(r"[^a-z0-9 ]", "", text.lower())


def row(names, number, right="", lock=None, hidden=None):
    """A record as a part that folds open to say what to do and what it gives."""
    record = names.get(number) or {}
    return {"id": number, "name": record.get("en") or f"Record {number}", "right": right,
            "locked": reason(names, hidden or {}, lock) if lock else "",
            "lines": [line for line in record.get("endesc", "").split("\n") if line], "gives": reward(record)}


def group(name, rows, note=""):
    return {"name": f"{name} ({len(rows)})" if name else "", "rows": rows, "note": note}


def search(res, records, words, locks):
    """The records with all of the words in their name, with how each stands for you."""
    names, hidden = res("roe_objectives"), locks["hidden"]
    wanted = plain(words).split()
    found = sorted((record["en"], number) for number, record in names.items()
                   if record.get("en") and number not in hidden and wanted and all(w in plain(record["en"]) for w in wanted))
    on = {slot["id"] for slot in active(records) or ()}
    rows = []
    for _, number in found[:FOUND]:
        finished = done(records, number)
        lock = locked(records, locks["gates"].get(number)) if number not in on and not finished else None
        state = "active" if number in on else "done" if finished else "locked" if lock else ""
        rows.append(row(names, number, state, lock, hidden))
    note = "No record is called that." if not found else \
        f"{len(found) - FOUND} more: type more of the name." if len(found) > FOUND else ""
    return [group("", rows, note)]


def overview(res, records, locks):
    """What is complete but not claimed, what is active, and two kinds of suggestion."""
    names, categories = res("roe_objectives"), res("roe_categories")
    slots = active(records)
    claim, going, on = [], [], set()
    for slot in slots or ():
        number, count = slot["id"], slot["count"]
        on.add(number)
        goal = names.get(number, {}).get("count")
        shown = f"{min(count, goal):,}/{goal:,}" if goal else f"{count:,}"
        (claim if goal and count >= goal else going).append(row(names, number, ("limited time, " if slot["timed"] else "") + shown))
    groups = []
    if claim:
        groups.append(group("Complete, not claimed", claim, "Claim these in the game's Records of Eminence menu."))
    if going:
        groups.append(group("Active", going))
    if slots is not None and not claim and not going:
        groups.append(group("", [], "No record is active."))

    def offered(title, about, category, wanted):
        rows = []
        for number in categories.get(category, {}).get("objectives", ()):
            record = names.get(number)
            if record and number not in on and done(records, number) is not None and wanted(record, number) \
                    and not locked(records, locks["gates"].get(number)):
                rows.append(row(names, number, f"{record['sparks']:,} sparks" if record.get("sparks") else ""))
        if rows:
            groups.append(group(title, rows, about))

    offered("Easy ones not done yet", "From Basics, the game's first records: most are quick.", BASICS,
            lambda record, number: not done(records, number))
    offered("Fill up while you fight", "Repeatable combat records you have not set. Set them in the game.", COMBAT,
            lambda record, number: record.get("repeatable"))
    return groups


def records_page(res, progress, words="", locks=None):
    records, locks = progress.get("records") or {}, locks or lock_data()
    notes = []
    if not res("roe_objectives"):
        notes.append("Windower has no list of records: update Windower.")
    if not records.get("active"):
        notes.append("The game has not sent your records yet: change zones once.")
    groups = search(res, records, words, locks) if words.strip() else overview(res, records, locks)
    return {"notes": notes, "words": words, "groups": groups}


def quests_page(guide, expansions, progress):
    """The quests and missions under way, as the game's logs say, by expansion: missions first. expansions: guide.EXPANSIONS."""
    logs = progress.get("quests")
    if not logs:
        return {"note": "The game has not sent your quest logs yet: change zones once.", "groups": []}
    under = [q for q in sorted(guide.quests, key=lambda q: (q["order"], q["id"]))
             if guide.active(q, logs) and not guide.completed(q, progress)]
    groups = []
    for expansion, name, *_ in expansions:
        rows = [{"id": q["id"], "name": q["name"], "mission": "mission" in q}
                for q in sorted((q for q in under if guide.expansion(q) == expansion), key=lambda q: "mission" not in q)]
        if rows:
            groups.append({"name": name, "rows": rows})
    return {"note": "" if groups else "Nothing under way.", "groups": groups}

"""The pages about the character: profile, inventories and equipment. Names come from Windower's resource files."""
import re
import time
from pathlib import Path

from .hexes import unhex


BAGS = [("inventory", "Inventory"), ("satchel", "Mog Satchel"), ("sack", "Mog Sack"), ("case", "Mog Case"),
        ("wardrobe", "Mog Wardrobe"), *[(f"wardrobe{n}", f"Mog Wardrobe {n}") for n in range(2, 9)],
        ("safe", "Mog Safe"), ("safe2", "Mog Safe 2"), ("storage", "Storage"), ("locker", "Mog Locker"), ("temporary", "Temporary items")]
# As the game's equipment window lays them out, four in a row.
SLOTS = [("main", "Main"), ("sub", "Sub"), ("range", "Range"), ("ammo", "Ammo"),
         ("head", "Head"), ("neck", "Neck"), ("left_ear", "Left ear"), ("right_ear", "Right ear"),
         ("body", "Body"), ("hands", "Hands"), ("left_ring", "Left ring"), ("right_ring", "Right ring"),
         ("back", "Back"), ("waist", "Waist"), ("legs", "Legs"), ("feet", "Feet")]
SKILLS = [("Combat", "Combat skills"), ("Magic", "Magic skills"), ("Synthesis", "Craft skills"), ("Puppet", "Automaton skills")]
NATION_NAMES = ("San d'Oria", "Bastok", "Windurst")       # as the game numbers them
UNITIES = [None, "Pieuje", "Ayame", "Invincible Shield", "Apururu", "Maat", "Aldo", "Jakoh Wahcondalo", "Naja Salaheem", "Flavira"]
# Records of Eminence that open or raise a Trust Ascension slot: slot, then what each one done adds.
ASCENSION = {1: (None, (1102, 1103)), 2: (1093, (1109, 1110)), 3: (1094, (1116,)), 4: (1095, ())}
EMINENCE_FIRST = 1024       # the number of the first record in the part the add-on keeps
MOST_PLAYED = 30 * 365 * 86400      # anything longer is not a play time
ROW = re.compile(r'^\s*\[(\d+)\] = \{(.*)\},?\s*$', re.M)
TEXT = re.compile(r'(\w+)="((?:[^"\\]|\\.)*)"')
NUMBER = re.compile(r'(\w+)=(-?\d+)')
LEVELS = re.compile(r'\blevels=\{([^}]*)\}')        # of a spell: {[job]=level}
PAIR = re.compile(r'\[(\d+)\]=(\d+)')
OBJECTIVES = re.compile(r'\bobjectives=S?\{([^}]*)\}')     # of a record category


def unescape(text):
    return re.sub(r"\\(.)", lambda m: "\n" if m[1] == "n" else m[1], text)


class Resources:
    """Windower's lists, read when first asked for."""
    def __init__(self, windower):
        self.folder, self.lists = Path(windower) / "res", {}

    def __call__(self, name):
        if name not in self.lists:
            try:
                text = (self.folder / f"{name}.lua").read_text(encoding="utf8")
            except OSError:
                return {}
            found = {}
            for number, body in ROW.findall(text):
                entry = {key: unescape(value) for key, value in TEXT.findall(body)}
                entry |= {key: int(value) for key, value in NUMBER.findall(TEXT.sub("", body))}
                levels = LEVELS.search(body)
                if levels:
                    entry["levels"] = {int(job): int(level) for job, level in PAIR.findall(levels[1])}
                listed = OBJECTIVES.search(body)
                if listed:
                    entry["objectives"] = [int(number) for number in re.findall(r"\d+", listed[1])]
                for flag in ("unlearnable", "repeatable"):
                    if f"{flag}=true" in body:
                        entry[flag] = True
                found[int(number)] = entry
            self.lists[name] = found
        return self.lists[name]

    def name(self, name, number):
        return self(name).get(number, {}).get("en")


def plain(key):
    return re.sub(r"[^a-z0-9]", "", key.lower())


def duration(seconds):
    days, rest = divmod(seconds, 86400)
    return f"{days} days, {rest // 3600} hours" if days else f"{rest // 3600} hours, {rest % 3600 // 60} minutes"


def ascension(eminence):
    """[(slot, level)] from the finished records; level 0 is a slot still closed. None when the game has not sent them."""
    if not eminence:
        return None
    data = unhex(eminence)

    def done(record):
        at, bit = divmod(record - EMINENCE_FIRST, 8)
        return at < len(data) and bool(data[at] >> bit & 1)
    return [(slot, 0 if opens and not done(opens) else 1 + sum(map(done, raises))) for slot, (opens, raises) in ASCENSION.items()]


def jobs(res, about):
    by_key = {plain(key): value for key, value in (about.get("jobs") or {}).items()}
    points = {plain(key): value for key, value in (about.get("job_points") or {}).items()}
    masters = about.get("masters") or {}
    status, rows = about.get("status") or {}, []
    for number, job in sorted(res("jobs").items()):
        short = plain(job.get("ens", ""))
        level = by_key.get(short, 0)
        if not number or not level:
            continue
        master = masters.get(str(number), 0)
        if number == about.get("main_job"):
            master = status.get("master", master)
        spent = points.get(short) or {}
        rows.append({"name": job["en"], "level": level, "master": master, "points": spent.get("jp", 0), "spent": spent.get("jp_spent", 0),
                     "capacity": spent.get("cp", 0), "now": "main" if number == about.get("main_job") else "support" if number == about.get("sub_job") else ""})
    return rows


def skills(res, about):
    have = {plain(key): value for key, value in (about.get("skills") or {}).items()}
    groups = []
    for category, title in SKILLS:
        rows = [[s["en"], have[plain(s["en"])]] for _, s in sorted(res("skills").items()) if s.get("category") == category and have.get(plain(s["en"]))]
        if rows:
            groups.append({"name": title, "rows": rows})
    return groups


def profile(res, about, now=None):
    """What the profile page shows. about: the add-on's profile.json."""
    if not about:
        return {"known": False}
    status = about.get("status") or {}
    facts = []
    main = next((j for j in jobs(res, about) if j["now"] == "main"), None)
    if main:
        sub = next((f" / {j['name']}" for j in jobs(res, about) if j["now"] == "support"), "")
        facts.append(["Job", f"{main['name']}{sub}"])
    played = about.get("played")
    if played and played < MOST_PLAYED:
        facts.append(["Play time", duration(played)])
    if "nation" in status:
        nation = NATION_NAMES[status["nation"]] if status["nation"] < len(NATION_NAMES) else "?"
        facts.append(["Nation", f"{nation}, rank {status.get('rank', '?')}"])
        facts.append(["Rank points", f"{status.get('rank_points', 0):,}"])
    home = res.name("zones", status.get("home"))
    if home:
        facts.append(["Home point", home])
    if status.get("item_level"):
        facts.append(["Highest item level", str(status["item_level"])])
    if 0 < status.get("unity", 0) < len(UNITIES):
        facts.append(["Unity", f"{UNITIES[status['unity']]}, rank {status.get('unity_rank', 0)}, {status.get('unity_points', 0):,} points"])
    merit = about.get("merit_points")
    if merit:
        facts.append(["Merit points", f"{merit['points']} of {merit['max']}"])
        facts.append(["Limit points", f"{merit['limit']:,}"])
    if status.get("exemplar_needed") and status.get("master"):
        facts.append(["Exemplar points", f"{status['exemplar']:,} of {status['exemplar_needed']:,}"])
    title = res.name("titles", status.get("title")) if status.get("title") else None
    trusts = sorted(filter(None, (res.name("spells", i) for i in about.get("trusts") or [])))
    merits = sorted([key.replace("_", " ").capitalize(), value] for key, value in (about.get("merits") or {}).items() if value)
    slots = ascension(about.get("eminence"))
    return {"known": True, "name": about.get("name", ""), "title": title or "", "facts": facts, "jobs": jobs(res, about),
            "skills": skills(res, about), "merits": merits, "trusts": trusts,
            "ascension": slots and [[f"Slot {slot}", f"level {level}" if level else "closed"] for slot, level in slots],
            "missing": [what for what, have in (("status", status), ("merit points", merit), ("master levels", "masters" in about),
                                                 ("play time", played), ("Trust Ascension", slots)) if not have]}


def item(res, number, count=1):
    entry = res("items").get(number, {})
    text = res("item_descriptions").get(number, {}).get("en", "")
    return {"id": number, "name": entry.get("en", f"Item {number}"), "count": count, "text": text}


def inventory(res, held):
    """Every bag the character has. held: the add-on's items.json."""
    bags = held.get("bags") or {}
    found = []
    for key, title in BAGS:
        bag = bags.get(key)
        if bag:
            rows = bag.get("items") or []
            found.append({"key": key, "name": title, "used": len(rows), "size": bag.get("size", 0),
                          "items": [item(res, number, count) for number, count in rows]})
    return {"bags": found, "split": split(res, found)}


def split(res, bags):
    """The items whose stacks in different bags fit in fewer slots. Temporary items stay put."""
    held = {}
    for bag in bags:
        if bag["key"] == "temporary":
            continue
        for entry in bag["items"]:
            where = held.setdefault(entry["id"], (entry, {}))[1]
            where[bag["name"]] = where.get(bag["name"], 0) + entry["count"]
    out = []
    for number, (entry, where) in held.items():
        stack = res("items").get(number, {}).get("stack", 1)
        # Each bag on its own after sorting, against all of it together.
        slots = sum(-(-count // stack) for count in where.values()) - -(-sum(where.values()) // stack)
        if stack > 1 and slots > 0:
            out.append(entry | {"count": sum(where.values()), "slots": slots,
                                "where": ", ".join(f"{count} in {name}" for name, count in where.items())})
    return sorted(out, key=lambda entry: entry["name"])


def equipment(res, held):
    worn = held.get("equipment") or {}
    return {"known": bool(held), "slots": [{"slot": title, "item": item(res, worn[key]) if key in worn else None} for key, title in SLOTS]}

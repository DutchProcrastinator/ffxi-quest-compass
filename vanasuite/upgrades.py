"""The Upgrades page: what the character can still get, with the next step for each. No GUI code.

A row: {"name", "done": True, False or None (the game has not said), "note", "need", "items": [[name, carried]],
"quest": id of the quest that gives it, or None, "wiki": address or None}."""
import json
import re
from pathlib import Path
from urllib.parse import quote

from . import prices
from .guide import BAGS, has_bit
from .profile import plain
from .wiki import BASE, url

SKILL_TABLE = Path(__file__).resolve().parent / "skills.json"
# What quests and upgrades ask for each item, from BG Wiki (its licence, not GPL); companion/tools/build_uses.py.
USES = Path(__file__).resolve().parent.parent / "bg-wiki" / "items" / "uses.json"
JUNK = Path(__file__).resolve().parent / "junk.json"
SCROLL, NO_SALE = 0x80, 0x1000      # item flags in Windower's list

# Gear sets by job, from BG Wiki (its licence, not GPL); companion/tools/build_gearsets.py.
GEAR = Path(__file__).resolve().parent.parent / "bg-wiki" / "items" / "gearsets.json"

# Storage (BG Wiki, Inventory 101 and Mog Locker).
GOBBIEBAG = [("i", ["Dhalmel Leather", "Steel Ingot", "Linen Cloth", "Peridot"]),
             ("ii", ["Ram Leather", "Mythril Ingot", "Wool Cloth", "Turquoise"]),
             ("iii", ["Tiger Leather", "Gold Ingot", "Velvet Cloth", "Painite"]),
             ("iv", ["Cermet Chunk", "Darksteel Ingot", "Silk Cloth", "Goshenite"]),
             ("v", ["Bugard Leather", "Paktong Ingot", "Moblinweave", "Rhodonite"]),
             ("vi", ["Balloon Cloth", "Shakudo Ingot", "H.Q. Eft Skin", "Iolite"]),
             ("vii", ["Lynx Leather", "Adaman Ingot", "Rainbow Cloth", "Deathstone"]),
             ("viii", ["Smilodon Leather", "Electrum Ingot", "Cilice", "Angelstone"]),
             ("ix", ["Orichalcum Ingot", "Peiste Leather", "Oil-Soaked Cloth", "Oxblood Orb"]),
             ("x", ["Molybdenum Ingot", "Griffon Leather", "Foulard", "Angel Skin Orb"])]
MOG_SAFE = [("give-a-moogle-a-break", ["Bronze Bed", "Power Bow", "Beetle Ring"]),
            ("the-moogles-picnic", ["Mahogany Bed", "Shrimp Lure", "Selbina Butter"]),
            ("moogles-in-the-wild", ["Noble's Bed", "Raptor Mantle", "Wool Hat"])]
SECOND_FLOOR = [("growing-flowers", "Marguerite"), ("a-ladys-heart", "Amaryllis"), ("flower-child", "Lilac")]
LOCKER = {30: "4 Imperial Mythril Pieces", 40: "2 Imperial Gold Pieces", 50: "3 Imperial Gold Pieces",
          60: "5 Imperial Gold Pieces", 70: "10 Imperial Gold Pieces"}
# Names that the game's list shortens.
ALIASES = {"Smilodon Leather": "Smildn. Leather", "Oil-Soaked Cloth": "Oil-Soaked Clth."}

# Jobs that have to be unlocked: the quest that does it. Its earlier quests are found through "requires".
JOB_QUESTS = {"PLD": "a-knights-test", "DRK": "blade-of-darkness", "BST": "path-of-the-beastmaster", "BRD": "path-of-the-bard",
              "RNG": "the-fanged-one", "SAM": "forge-your-destiny", "NIN": "ayame-and-kaede", "DRG": "the-holy-crest",
              "SMN": "i-can-hear-a-rainbow", "BLU": "an-empty-vessel", "COR": "luck-of-the-draw", "PUP": "no-strings-attached",
              "DNC": "lakeside-minuet", "SCH": "a-little-knowledge", "GEO": "dances-with-luopans", "RUN": "children-of-the-rune"}
SUPPORT_QUESTS = ["the-old-lady", "elder-memories"]     # either one opens the support job
LIMITS = [(55, "in-defiant-challenge"), (60, "atop-the-highest-mountains"), (65, "whence-blows-the-wind"),
          (70, "riding-on-the-clouds"), (75, "shattering-stars"), (80, "new-worlds-await"), (85, "expanding-horizons"),
          (90, "beyond-the-stars"), (95, "dormant-powers-dislodged"), (99, "beyond-infinity")]
BREAKERS = [(606, "Merit Points", "Limit breaker", "From the Nomad Moogle in Ru'Lude Gardens, at level 75."),
            (2544, "Job Points", "Job breaker", "From the same Nomad Moogle, at level 99, after the Limit breaker."),
            (3262, "Master Levels", "Master breaker", "From the same Nomad Moogle, at level 99 with the job mastered (2100 job points).")]
# Quested weapon skills: weapon skill, quest, combat skill, the skill level the quest asks for. All ask level 71.
WEAPON_SKILLS = [("Asuran Fists", "the-walls-of-your-mind", "Hand-to-Hand", 250), ("Evisceration", "cloak-and-dagger", "Dagger", 230),
                 ("Savage Blade", "old-wounds", "Sword", 240), ("Ground Strike", "inheritance", "Great Sword", 250),
                 ("Decimation", "axe-the-competition", "Axe", 240), ("Steel Cyclone", "the-weight-of-your-limits", "Great Axe", 240),
                 ("Spiral Hell", "souls-in-shadow", "Scythe", 240), ("Impulse Drive", "methods-create-madness", "Polearm", 240),
                 ("Blade: Ku", "bugi-soden", "Katana", 250), ("Tachi: Kasha", "the-potential-within", "Great Katana", 250),
                 ("Black Halo", "orastery-woes", "Club", 230), ("Retribution", "blood-and-glory", "Staff", 230),
                 ("Empyreal Arrow", "from-saplings-grow", "Archery", 250),
                 ("Detonator", "shoot-first-ask-questions-later", "Marksmanship", 250)]
MOUNT_QUESTS = {"Raptor companion": "full-speed-ahead"}
# Maps that are only there while you are in an instance (BG Wiki, Category:Magical Maps).
TEMPORARY_MAPS = {f"map of {name}".lower() for name in (
    "Leujaoam Sanctum", "the Training Grounds", "Lebros Cavern", "Ilrusi Atoll", "Periqia", "Zhayolm Remnants",
    "Arrapago Remnants", "Bhaflau Remnants", "Silver Sea Remnants", "Everbloom Hollow", "Ruhotz Silvermines", "Ghoyu's Reverie",
    "Rala Waterways [U]", "Yorcia Weald [U]", "Cirdas Caverns [U]", "Outer Ra'Kaznar [U]")}
SPELL_KINDS = [("WhiteMagic", "White magic"), ("BlackMagic", "Black magic"), ("BardSong", "Songs"), ("Ninjutsu", "Ninjutsu"),
               ("SummonerPact", "Avatars and spirits"), ("BlueMagic", "Blue magic"), ("Geomancy", "Geomancy")]
TOP_LEVEL = 99


def search(words):
    """BG Wiki jumps to the page of that name, or else lists what it found. For names that may have no page."""
    return f"{BASE}Special:Search?search={quote(words)}"


def row(name, done, note="", need="", items=(), quest=None, wiki=None):
    return {"name": name, "done": done, "note": note, "need": "" if done else need, "items": [] if done else list(items),
            "quest": None if done else quest, "wiki": wiki}


def section(key, name, rows, note="", counted=True):
    """counted: False for a list without done and missing, such as craft levels."""
    return {"id": key, "name": name, "rows": rows, "note": note, "counted": counted}


class Character:
    """What is known about the character, and the lookups the sections share."""
    def __init__(self, guide, res, progress, about, held):
        self.guide, self.res, self.progress, self.about, self.held = guide, res, progress, about, held
        self.keys = set(progress["key_items"]) if "key_items" in progress else None
        self.bags = held.get("bags")
        self.levels = {plain(job): level for job, level in (about.get("jobs") or {}).items()}
        self.item_ids = None

    def finished(self, quest):
        """True or False, or None while the game has not sent that quest log."""
        found = self.guide.by_id[quest]
        if "mission" in found:
            number = self.guide.completed(found, self.progress)
            return number if number or self.guide.active(found, self.progress.get("quests", {})) is not None else None
        return has_bit(self.progress.get("quests", {}), **found["completed"])

    def next_quest(self, quest):
        """The quest to do now on the way to this one: the first of those it requires that is not finished."""
        for need in self.guide.by_id[quest].get("requires", []):
            if need in self.guide.by_id and "completed" in self.guide.by_id[need] and self.finished(need) is False:
                return self.next_quest(need)
        return quest

    def quest_row(self, name, done, quest, note="", need="", items=(), wiki=None, first=True):
        """A row whose next step is this quest or, when first, one that it requires. Not first: the chain is already known."""
        now = self.next_quest(quest) if first else quest
        title = self.guide.by_id[now]["name"]
        said = f"Quest: {title}" + ("" if title[-1] in "!?." else ".")
        return row(name, done, note, " ".join(filter(None, [said, need])), items if now == quest else (), now,
                   wiki or url(self.guide.by_id[now].get("page", title)))

    def carried(self, names):
        """[[item name, whether it is in the inventory]]"""
        if self.item_ids is None:
            self.item_ids = {}
            for number, entry in self.res("items").items():
                for key in ("en", "enl"):
                    self.item_ids.setdefault(plain(entry.get(key, "")), number)
        have = self.progress.get("items") or {}
        return [[name, str(self.item_ids.get(plain(ALIASES.get(name, name)), self.item_ids.get(plain(name)))) in have] for name in names]

    def size(self, bag):
        """Slots of a bag, 0 when the character doesn't have it, None when unknown."""
        if self.bags is None:
            return None
        return (self.bags.get(bag) or {}).get("size", 0)


def storage(who):
    rows = []
    size = who.size("inventory") or (who.progress.get("bag") or [None, None])[1]
    done = [who.finished(f"the-gobbiebag-part-{part}") for part, _ in GOBBIEBAG]
    # The size says it best: a Goblin Stew also does a part.
    parts = min(10, max(0, (size - 30) // 5)) if size else None if None in done else sum(1 for d in done if d)
    if parts is None:
        rows.append(row("Gobbiebag", None, wiki=url("Inventory 101")))
    else:
        numeral, wanted = GOBBIEBAG[min(parts, 9)]
        rows.append(who.quest_row("Gobbiebag", parts == 10, f"the-gobbiebag-part-{numeral}", f"{30 + 5 * parts} of 80 slots",
                                  "Give Bluffnix these, or a Goblin Stew 880 (150,000 gil).", who.carried(wanted), first=False))

    done = [who.finished(quest) for quest, _ in MOG_SAFE]
    safe = who.size("safe")          # not always sent outside the Mog House
    steps = min(3, max(0, (safe - 50) // 10)) if safe else None if None in done else sum(1 for d in done if d)
    if steps is None:
        rows.append(row("Mog Safe", None, wiki=url("Inventory 101")))
    else:
        quest, wanted = MOG_SAFE[min(steps, 2)]
        rows.append(who.quest_row("Mog Safe", steps == 3, quest, f"{50 + 10 * steps} of 80 slots",
                                  "The bed goes in your house.", who.carried(wanted), first=False))

    done = [who.finished(quest) for quest, _ in SECOND_FLOOR]
    left = [(quest, flower) for (quest, flower), d in zip(SECOND_FLOOR, done) if not d]
    if None in done:
        rows.append(row("Mog Safe 2", None, wiki=url("Mog Safe 2")))
    else:
        quest, flower = left[0] if left else SECOND_FLOOR[0]
        rows.append(who.quest_row("Mog Safe 2", not left, quest, f"{3 - len(left)} of 3 flower quests",
                                  "All three open the second floor of your Mog House.", who.carried([flower for _, flower in left])))

    sack, wiki = who.size("sack"), url("Inventory 101")
    if sack is None:
        rows.append(row("Mog Sack", None, wiki=wiki))
    elif not sack:
        rows.append(row("Mog Sack", False, need="Buy it from any Artisan Moogle for 9,980 gil.", wiki=wiki))
    else:
        small = bool(size) and sack < size
        rows.append(row("Mog Sack", not small, f"{sack} slots", "Talk to an Artisan Moogle: the upgrade is free.", wiki=wiki))

    mission, locker, wiki = who.finished("immortal-sentries"), who.size("locker"), url("Mog Locker")
    if locker == 80:
        rows.append(row("Mog Locker", True, "80 slots", wiki=wiki))
    elif mission is False and not locker:
        rows.append(who.quest_row("Mog Locker", False, "immortal-sentries", need="Then talk to Fubruhn in Aht Urhgan Whitegate.", wiki=wiki))
    elif mission is None and not locker or locker is None:
        rows.append(row("Mog Locker", None, wiki=wiki))
    else:
        need = f"Give Fubruhn {LOCKER[locker]} for 10 more slots." if locker in LOCKER else \
            "Lease it from Fubruhn with an Imperial Bronze Piece. Its size shows only while the lease runs."
        rows.append(row("Mog Locker", False, f"{locker} of 80 slots" if locker else "", need, wiki=wiki))
    return section("storage", "Storage", rows, "Mog Satchel and Mog Wardrobes 3 to 8 are left out: they need two-factor login or payment.")


def jobs(who):
    rows = []
    for number, job in sorted(who.res("jobs").items()):
        quest = JOB_QUESTS.get(job.get("ens"))
        if not quest:
            continue
        level = who.levels.get(plain(job["ens"]))
        have = None if level is None else True if level else False
        rows.append(who.quest_row(job["en"], have, quest, need="Unlocking a job needs level 30 on another one.",
                                  wiki=url(job["en"])))
    support = [who.finished(quest) for quest in SUPPORT_QUESTS]
    have = True if who.about.get("sub_job") or any(support) else None if None in support or not who.about else False
    rows.insert(0, who.quest_row("Support job", have, SUPPORT_QUESTS[0], need="Elder Memories does the same.", wiki=url("Support Job")))

    top = max(who.levels.values(), default=0)
    done = [who.finished(quest) for _, quest in LIMITS]
    cap = max([50] + [level for (level, _), d in zip(LIMITS, done) if d])
    # A job past a cap proves the break, also when the log is missing.
    cap = max([cap] + [level for level, _ in LIMITS if top > level - 5 and top > 50])
    after = next(((level, quest) for level, quest in LIMITS if level > cap), None)
    if after and None in done:
        rows.append(row("Level cap", None, wiki=url("Level Cap")))
    else:
        level, quest = after or LIMITS[-1]
        rows.append(who.quest_row("Level cap", not after, quest, f"Level {cap}", f"Raises the cap to {level}.", first=False))
    for key, name, item, how in BREAKERS:
        rows.append(row(name, None if who.keys is None else key in who.keys, "", f"Key item: {item}. {how}", wiki=url(name)))
    return section("jobs", "Jobs", rows)


def weapon_skills(who):
    skills = {plain(name): value for name, value in (who.about.get("skills") or {}).items()}
    rows = []
    for name, quest, skill, needed in WEAPON_SKILLS:
        have = skills.get(plain(skill))
        note = f"{skill} {needed}" + ("" if have is None else f", yours {have}")
        rows.append(who.quest_row(name, who.finished(quest), quest, note, "Also needs level 71.", wiki=url(name)))
    return section("weaponskills", "Weapon skills", rows,
                   "Only those from quests, one quest at a time. Merit, relic, mythic and other weapon skills are not listed.")


def gear_table(path=GEAR):
    """{"jobs": {short name: {"page", "sets": [[name, variant, note, [item]]]}},
    "from": {item: [[what it is, notes, kind, key, zone]]}}."""
    try:
        return json.loads(path.read_text(encoding="utf8"))
    except (OSError, ValueError):
        return {}


def gear_sets(who, table=None):
    """BG Wiki's sets for the main job once it is level 99, with which pieces are in any bag. None else."""
    main = who.about.get("main_job")
    job = who.res("jobs").get(main) if main else None
    if not job or who.levels.get(plain(job.get("ens", "")), 0) < TOP_LEVEL:
        return None
    table = gear_table() if table is None else table
    found = table.get("jobs", {}).get(job.get("ens"))
    if not found:
        return None
    ids = {}        # every id of a name: each stage of a weapon has its own
    for number, entry in who.res("items").items():
        for key in ("en", "enl"):
            ids.setdefault(plain(entry.get(key, "")), set()).add(number)
    have = set(stored(who.progress, who.held))
    zones = {plain(name): zone for zone, name in sorted(getattr(who.guide, "names", {}).items(), reverse=True)}
    rows, came = [], {}
    for name, variant, note, items in found["sets"]:
        owned = []
        for item in items:
            # What is in brackets, a weapon's stage or a cape's augment, is not part of the item's name.
            base = re.sub(r" \(.*\)$", "", item)
            came[item] = {"wiki": url(base), "from": [[said, why, kind, key, zones.get(plain(zone))]
                                                      for said, why, kind, key, zone in table.get("from", {}).get(base, [])]}
            owned.append([item, bool(have & ids.get(plain(base), set()))])
        rows.append(row(", ".join(filter(None, [name, variant])), False, f"{sum(o for _, o in owned)} of {len(owned)}",
                        note, owned, wiki=url(found["page"])) | {"gear": True})
    return {"from": came} | section("gear", f"Gear sets: {job['en']}", rows,
                   "The item level 119 sets BG Wiki's contributors calculated for the most damage, not for staying alive. "
                   "Ticked: you have an item of that name in some bag; its augments and stage are not checked. "
                   "Click a piece to see where it comes from. Change your main job to see another job's sets.", False)


def skill_table():
    try:
        return json.loads(SKILL_TABLE.read_text(encoding="utf8"))
    except (OSError, ValueError):
        return {"ranks": {}, "caps": {}}


def skill_caps(who, table=None):
    """Combat and magic skills of the job and support job that are below their cap. None when unknown."""
    table = table or skill_table()
    about = who.about
    main, sub = about.get("main_job"), about.get("sub_job")
    if not main or not about.get("skills"):
        return None
    jobs = {number: job.get("ens") for number, job in who.res("jobs").items()}
    now = {int(number): level for number, level in (who.progress.get("jobs") or {}).items()}     # levels in effect
    have = {plain(name): value for name, value in about["skills"].items()}
    merits = {plain(name): value for name, value in (about.get("merits") or {}).items()}
    master = (about.get("status") or {}).get("master", (about.get("masters") or {}).get(str(main), 0))
    rows = []
    for _, skill in sorted(who.res("skills").items()):
        ranks = table["ranks"].get(skill["en"])
        if not ranks:
            continue
        caps = []
        for job in (main, sub):
            rank = ranks.get(jobs.get(job))
            level = min(now.get(job) or (who.levels.get(plain(jobs.get(job) or "")) if job == main else 0) or 0, TOP_LEVEL)
            if rank and level:
                caps.append(table["caps"][rank][level - 1] + (master if job == main else 0))
        if not caps:
            continue
        key = plain(skill["en"])
        cap = max(caps) + 2 * (merits.get(key) or merits.get(key.removesuffix("magic")) or 0)
        value = have.get(key, 0)
        rows.append(row(skill["en"], value >= cap, f"{value} of {cap}", "", wiki=search(skill["en"] + " Skill")))
    names = " and ".join(who.res.name("jobs", job) for job in (main, sub) if job)
    return section("skills", "Skills", rows, f"Caps for {names} at the current level, with merits and master levels.")


def spell_jobs(who, levels):
    """[(job, level)] of the character's jobs that can learn a spell now. A number over 99 is job points spent."""
    jobs = who.res("jobs")
    spent = {plain(job): value.get("jp_spent", 0) for job, value in (who.about.get("job_points") or {}).items()}
    out = []
    for job, level in sorted(levels.items()):
        short = jobs.get(job, {}).get("ens", "")
        mine = who.levels.get(plain(short), 0)
        if mine >= level if level <= TOP_LEVEL else mine >= TOP_LEVEL and spent.get(plain(short), 0) >= level:
            out.append(f"{short} {level}" if level <= TOP_LEVEL else f"{short} {level} JP")
    return out


def spells(who):
    """One section per kind of magic. None when the add-on doesn't send the known spells (before 0.13)."""
    if "spells" not in who.about or not who.levels:
        return None
    known = set(who.about["spells"])
    out = []
    for kind, title in SPELL_KINDS:
        rows = []
        for number, spell in who.res("spells").items():
            if spell.get("type") != kind or spell.get("unlearnable"):
                continue
            can = spell_jobs(who, spell.get("levels") or {})
            if can or number in known:
                order = min(spell.get("levels", {}).values(), default=0), spell["en"]
                rows.append((order, row(spell["en"], number in known, ", ".join(can), wiki=url(spell["en"]))))
        if rows:
            out.append(section(f"spells-{kind}", title, [r for _, r in sorted(rows, key=lambda pair: pair[0])]))
    return out


def trusts(who):
    if "trusts" not in who.about:
        return None
    known = set(who.about["trusts"])
    rows = []
    for number, spell in who.res("spells").items():
        if spell.get("type") != "Trust" or spell.get("unlearnable") or number not in known and spell["en"].endswith("(UC)"):
            continue
        name = spell["en"]
        rows.append(row(name, number in known, wiki=search("Cipher: " + name)))
    return section("trusts", "Trusts", sorted(rows, key=lambda r: r["name"]),
                   "Missing Unity leaders are left out: you can have only the one of your Unity.")


def key_item_rows(who, category):
    for number, entry in sorted(who.res("key_items").items()):
        if entry.get("category") == category:
            yield None if who.keys is None else number in who.keys, entry["en"].lstrip("♪")


def mounts(who):
    rows = []
    for done, name in key_item_rows(who, "Mounts"):
        name = name[0].upper() + name[1:]
        quest = MOUNT_QUESTS.get(name)
        rows.append(who.quest_row(name, done, quest) if quest else row(name, done, wiki=search(name)))
    return section("mounts", "Mounts", rows)


def maps(who):
    rows = []
    for done, name in key_item_rows(who, "Magical Maps"):
        if name.lower() in TEMPORARY_MAPS:
            continue
        name = name[0].upper() + name[1:]
        rows.append(row(name, done, wiki=url(name)))
        if not done and who.guide.sold(name):
            rows[-1]["route"] = True        # its name leads to where it is got
    return section("maps", "Maps", rows, "Click a map for the way to the quickest one to get it from.")


def crafts(who):
    have = {plain(name): value for name, value in (who.about.get("skills") or {}).items()}
    if not have:
        return None
    rows = [row(s["en"], None, f"level {have[plain(s['en'])]}", wiki=search(s["en"])) for _, s in sorted(who.res("skills").items())
            if s.get("category") == "Synthesis" and plain(s["en"]) in have]
    return section("crafts", "Craft levels", rows, counted=False)


def stored(progress, held):
    """{item id: [(bag, how many)]} over all bags, the inventory first."""
    out = {}
    for number, count in (progress.get("items") or {}).items():
        out[int(number)] = [("inventory", count)]
    for key, name in BAGS:
        counts = {}
        for number, count in (held.get("bags") or {}).get(key, {}).get("items", ()):
            counts[number] = counts.get(number, 0) + count
        for number, count in counts.items():
            out.setdefault(number, []).append((name, count))
    return out


def uses(path=USES):
    """{item name, plain: [[what asks for it, its quest id or True for an upgrade]]}."""
    try:
        return json.loads(path.read_text(encoding="utf8"))["items"]
    except (OSError, ValueError, KeyError):
        return {}


def wanting(who, entry, asked_for):
    """(unfinished quests and missions, upgrades) that ask for an item, and the first of those quests the guide has."""
    found = asked_for.get(plain(entry.get("en", ""))) or asked_for.get(plain(entry.get("enl", ""))) or []
    asked, upgraded, quest = [], [], None
    for use in found:
        name, what = use[0], use[1] if len(use) > 1 else None
        known = who.guide.by_id.get(what) if isinstance(what, str) else None
        if what is True:
            upgraded.append(name)
        elif not (known and who.guide.completed(known, who.progress)):
            asked.append(name)
            quest = quest or (what if known else None)
    return asked, upgraded, quest


def named(wanted):
    """The first four, sorted."""
    wanted = sorted(wanted)
    more = f" and {len(wanted) - 4} more" if len(wanted) > 4 else ""
    return f"{', '.join(wanted[:4])}{more}"


def keeping(who, places, asked_for=None):
    """What you have that an unfinished quest or mission, or an upgrade, asks for, so you don't sell it or throw it
    away. Two sections; an item both ask for is in both. places leaves out the inventory or the storage (every other
    bag) when False."""
    asked_for = uses() if asked_for is None else asked_for
    quests, others = [], []
    for number, held in sorted(stored(who.progress, who.held).items()):
        held = [(bag, count) for bag, count in held if places.get("inventory" if bag == "inventory" else "storage", True)]
        entry = who.res("items").get(number) if held else None
        if not entry:
            continue
        asked, upgraded, quest = wanting(who, entry, asked_for)
        for rows, wanted, opened in ((quests, asked, quest), (others, upgraded, None)):
            if not wanted:
                continue
            need = f"For {named(wanted)}. In {', '.join(bag for bag, _ in held)}."
            rows.append(row(entry["en"], False, f"x{sum(count for _, count in held)}", need, quest=opened,
                            wiki=url(entry.get("enl") or entry["en"])))
    return [section("keep", "Don't sell: quests and missions", sorted(quests, key=lambda r: r["name"]),
                    "What you have that an unfinished quest or mission asks for. A finished one no longer counts, also one you can repeat.", False),
            section("keep-upgrades", "Don't sell: upgrades", sorted(others, key=lambda r: r["name"]),
                    "What you have that an upgrade asks for, whether you still want that upgrade or not. Crafting is not looked at.", False)]


# The bags anything can be put in, besides the inventory. Wardrobes take gear only, and temporary items stay put.
STORAGE = ("satchel", "sack", "case", "safe", "safe2", "storage", "locker")


def gather(bags, kept):
    """Which storage bag to put every item not to sell in, as a line for the page, or None. bags: as profile.inventory
    gives them; kept: the item ids. The one with the least else in it that has room for them all."""
    slots = [(bag["key"], item["id"] in kept) for bag in bags for item in bag["items"]]
    loose = sum(keep for key, keep in slots if key == "inventory" or key in STORAGE)
    stores = sorted((b for b in bags if b["key"] in STORAGE), key=lambda b: STORAGE.index(b["key"]))
    if not loose or not stores:
        return None
    inside = {b["key"]: sum(i["id"] in kept for i in b["items"]) for b in stores}
    free = lambda b: b["size"] - len(b["items"])
    fits = [b for b in stores if free(b) >= loose - inside[b["key"]]]
    if not fits:
        most = max(stores, key=free)
        room = f"The {most['name']} has the most room: {free(most)} free." if free(most) > 0 else "They are all full."
        return f"No storage bag has room for everything you shouldn't sell (red border). {room}"
    best = min(fits, key=lambda b: (len(b["items"]) - inside[b["key"]], loose - inside[b["key"]]))
    moves, others = loose - inside[best["key"]], len(best["items"]) - inside[best["key"]]
    wardrobe = any(keep and key.startswith("wardrobe") for key, keep in slots)
    stay = " Gear in your wardrobes can stay there." if wardrobe else ""
    if not moves:
        return f"Everything you shouldn't sell (red border) is in the {best['name']}.{stay}"
    holds = f"{others} other item{'s' if others > 1 else ''}" if others else "nothing else"
    return (f"Keep what you shouldn't sell (red border) in one bag: move {moves} item{'s' if moves > 1 else ''} "
            f"to the {best['name']}, which has {holds} in it.{stay}")


def mark_kept(page, guide, res, progress, held, asked_for=None):
    """The inventory page with "keep" (what asks for it) on every item not to sell, and where to gather them."""
    asked_for = uses() if asked_for is None else asked_for
    who = Character(guide, res, progress, {}, held)
    kept = {}
    for bag in page["bags"]:
        for item in bag["items"]:
            entry = who.res("items").get(item["id"])
            asked, upgraded, _ = wanting(who, entry, asked_for) if entry else ([], [], None)
            if asked or upgraded:
                item["keep"] = kept[item["id"]] = f"Don't sell: for {named(asked + upgraded)}."
    for item in page.get("split", ()):
        if item["id"] in kept:
            item["keep"] = kept[item["id"]]
    return page | {"advice": gather(page["bags"], kept)}


def unused(path=JUNK):
    """{item number as text: what a shop pays, 0 for none} for the items nothing is known to use."""
    try:
        return json.loads(path.read_text(encoding="utf8"))["items"]
    except (OSError, ValueError, KeyError):
        return {}


def junk(page, res, about, known_prices=None, listed=None):
    """The items of the inventory page that only take up space: those nothing is known to use, and scrolls and
    ciphers of what you have learned. Never one to keep or one that sells for a lot, so mark those first.
    about: the add-on's profile.json; without it no scroll is judged."""
    listed = unused() if listed is None else listed
    learned = set(about.get("spells") or ()) | set(about.get("trusts") or ())
    spells = {plain(s.get("en", "")): number for number, s in res("spells").items()}
    found = {}
    for bag in page["bags"]:
        if bag["key"] == "temporary":
            continue
        for item in bag["items"]:
            if "keep" in item or "sell" in item:
                continue
            entry = res("items").get(item["id"], {})
            name = entry.get("en", "")
            spell = None
            if entry.get("flags", 0) & SCROLL:
                spell = spells.get(plain(name))
            elif name.startswith("Cipher: "):
                spell = spells.get(plain(name[8:]))
            if spell in learned:
                why = "You know this already. " + ("Drop it: no shop buys it." if entry.get("flags", 0) & NO_SALE else "Sell it to a shop.")
            elif str(item["id"]) in listed:
                price = listed[str(item["id"])]
                why = f"No known use. Sell to a shop for {price:,} gil each." if price else "No known use. Drop it: no shop buys it."
            else:
                continue
            market = (known_prices or {}).get(str(item["id"]))
            value = market and prices.worth(market, 0)
            if value:
                why += f" Auction House: {value[1]}."
            item["junk"] = why
            where = found.setdefault(item["id"], (item, why, {}))[2]
            where[bag["name"]] = where.get(bag["name"], 0) + item["count"]
    for item in page.get("split", ()):
        if item["id"] in found:
            item["junk"] = found[item["id"]][1]
    return sorted((item | {"count": sum(where.values()), "why": why,
                           "where": ", ".join(f"{count} in {bag}" for bag, count in where.items())}
                   for item, why, where in found.values()), key=lambda row: row["name"])


def upgrades(guide, res, progress, about, held, places=None):
    """What the page shows. about: the add-on's profile.json, held: its items.json. places: {"inventory", "storage"},
    False to leave one out of the "Don't sell" lists."""
    places = {"inventory": True, "storage": True} | (places or {})
    if not progress and not about:
        return {"known": False, "sections": [], "missing": [], "places": places}
    who = Character(guide, res, progress, about, held)
    skills, magic = skill_caps(who), spells(who)
    sections = [*keeping(who, places), storage(who), jobs(who), gear_sets(who), weapon_skills(who), skills, *(magic or []), trusts(who), mounts(who), maps(who), crafts(who)]
    missing = [] if about else ["your character's details"]
    if about and magic is None:
        missing.append("your spells (add-on 0.13)")
    return {"known": True, "sections": [s for s in sections if s and s["rows"]], "missing": missing, "places": places}

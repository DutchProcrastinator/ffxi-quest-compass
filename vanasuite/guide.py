"""Turn what the game reports into what the window shows. No GUI code here."""
import heapq
import itertools
import json
import math
import re
import time
from collections import Counter
from pathlib import Path

from . import patches
from .collect import Collector
from . import models
from .gamemaps import cell_center, cell_name, to_map
from .gathering import RANGE
from .hexes import unhex
from .search import Search
from .travel import CLAIM, KINDS, MOUNTS, UNSURE, WARP, Travel, superwarp
from .wiki import TERMS, links, longer, texts, url

LIFT = 3       # yalms: some zone lines stand a little below the ground
RUN, MOUNT = 5, 8                   # yalms per second on foot without gear, and on a mount (BG Wiki: Movement Speed)
ALONG, STRAIGHT = 1.1, 1.4          # a path is a bit longer than the measured line, and much longer than a straight one
MENU_PATH = ("home", "guide")      # teleporters worded as the path through their menu: Survival Guide > Norvallen > Batallia Downs

# What a step can wait for: name, seconds, and how to say the length. Both start counting at midnight in Japan, 1 January 2002.
DAYS = {"game": ("game day", 3456, "A game day lasts about 58 minutes."),
        "earth": ("real day", 86400, "It starts at midnight in Japan.")}
DAY_ZERO = 1009810800


# Seconds the game's clock is ahead of what the computer's clock gives, see set_game_clock.
game_ahead = 0


def set_game_clock(minute, at):
    """Takes over the game's clock: it showed this minute of its day at this time (seconds since 1970).
    Differences of a few game minutes are the report's own rounding and delay."""
    global game_ahead
    if not 0 <= minute < 1440:
        return
    second = DAYS["game"][1] / 1440     # real seconds in a game minute
    ahead = ((minute + .5) * second - (at - DAY_ZERO)) % DAYS["game"][1]
    if ahead > DAYS["game"][1] / 2:
        ahead -= DAYS["game"][1]
    if abs(ahead) <= 2 * second:
        game_ahead = 0
    elif abs(ahead - game_ahead) > 2 * second:
        game_ahead = ahead


def game_time(day, now):
    """now on the clock that the day runs on: the game's for a game day, the computer's for a real one."""
    return now + game_ahead if day == "game" else now


def day_part(day, now):
    """Seconds since the start of the current game or real day."""
    return (game_time(day, now) - DAY_ZERO) % DAYS[day][1]


def next_day(day, since):
    """When the first game day or real day after since starts, in seconds since 1970."""
    return since + DAYS[day][1] - day_part(day, since)


def until(day, now):
    """How long until the next game day or real day, in words."""
    minutes = math.ceil((DAYS[day][1] - day_part(day, now)) / 60)
    return f"{minutes // 60} h {minutes % 60} min" if minutes >= 60 else f"{minutes} min"


def day_passed(day, since, now):
    """Whether a new game day or real day has started after since."""
    return (game_time(day, now) - DAY_ZERO) // DAYS[day][1] > (game_time(day, since) - DAY_ZERO) // DAYS[day][1]


def game_hours(start, end, now):
    """Whether the game's clock is between the hours start and end, and the seconds until that changes."""
    length = DAYS["game"][1]
    since = (day_part("game", now) - start * length / 24) % length       # since start:00 last came
    open_for = (end - start) % 24 * length / 24
    return (True, open_for - since) if since < open_for else (False, length - since)


def hour(number):
    return f"{number % 24}:00"


def vana_time(now):
    """Vana'diel's clock time."""
    minute = int(day_part("game", now) * 24 * 60 / DAYS["game"][1])
    return f"{minute // 60:02d}:{minute % 60:02d}"


JOBS = "WAR MNK WHM BLM RDM THF PLD DRK BST BRD RNG SAM NIN DRG SMN BLU COR PUP DNC SCH GEO RUN".split()
TOP_LEVEL = 99          # no EXP to a next level from here


def stats(progress):
    """What the bar at the bottom says about the character. What the add-on hasn't sent is left out."""
    jobs = list(progress.get("jobs", {}).items())       # the add-on writes the main job first
    out = {"job": "/".join(f"{JOBS[int(job) - 1]}{level}" for job, level in jobs if 0 < int(job) <= len(JOBS)),
           "gil": f"{progress['gil']:,} gil" if "gil" in progress else "",
           "bag": "Bag {}/{}".format(*progress["bag"]) if "bag" in progress else "", "exp": ""}
    if "exp" in progress and jobs and jobs[0][1] < TOP_LEVEL:
        have, need = progress["exp"]
        if need > have:
            out["exp"] = f"{need - have:,} EXP to {jobs[0][1] + 1}"
    return out


# Vana'diel's eight days, each with its element.
WEEK = [("Firesday", "fire"), ("Earthsday", "earth"), ("Watersday", "water"), ("Windsday", "wind"),
        ("Iceday", "ice"), ("Lightningday", "lightning"), ("Lightsday", "light"), ("Darksday", "dark")]
VANA_YEARS = 886            # the year at DAY_ZERO; a year has 12 months of 30 days
TALLY = 3 * 86400           # the conquest tally starts Monday 00:00 in Japan; DAY_ZERO is a Tuesday, so six days after it


def moon(day):
    """(name, percent) of the moon on a Vana'diel day, counted from year 0. A cycle takes 84 days."""
    at = (day + 26) % 84        # 0 is full, 42 is new
    percent = round(100 * abs(at - 42) / 42)
    if at < 42:
        names = ((95, "Full Moon"), (62, "Waning Gibbous"), (43, "Last Quarter"), (11, "Waning Crescent"), (0, "New Moon"))
    else:
        names = ((90, "Full Moon"), (57, "Waxing Gibbous"), (40, "First Quarter"), (7, "Waxing Crescent"), (0, "New Moon"))
    return next(name for least, name in names if percent >= least), percent


# The game's bags in its own order, as the add-on writes them; the recycle bin is left out.
BAGS = (("safe", "Mog Safe"), ("storage", "Storage"), ("temporary", "Temporary"), ("locker", "Mog Locker"), ("satchel", "Mog Satchel"),
        ("sack", "Mog Sack"), ("case", "Mog Case"), ("wardrobe", "Wardrobe"), ("safe2", "Mog Safe 2"),
        *((f"wardrobe{n}", f"Wardrobe {n}") for n in range(2, 9)))


def brought(entry, progress, bags):
    """Where an item a step asks for is. bags: the add-on's list of every bag, None or empty when not known.
    "ready": enough of it is in your inventory, where trades take it from; a single tool that can break is not enough yet.
    With "others" ({id: name}) any of them does: something you equip, so a wardrobe is as good as your inventory,
    and "have" is the name of the one you have."""
    wanted = {entry["item"]: entry["name"], **{int(i): name for i, name in entry.get("others", {}).items()}}
    held = []       # (count, item, bag's key, bag's name)
    for item in wanted:
        if count := progress.get("items", {}).get(str(item), 0):
            held.append((count, item, "inventory", "your inventory"))
    for key, name in BAGS:
        for item in wanted:
            if count := sum(n for found, n in (bags or {}).get(key, {}).get("items", ()) if found == item):
                held.append((count, item, key, name))
    inventory = sum(count for count, _, key, _ in held if key == "inventory")
    if "others" in entry:
        ready = any(key == "inventory" or key.startswith("wardrobe") for _, _, key, _ in held)
        rows = [f"{wanted[item]} in {name}" for _, item, _, name in held]
    else:
        ready = inventory >= entry.get("count", 2 if entry.get("several") else 1)
        rows = [f"{count} in {name}" for count, _, _, name in held]
    out = {"count": inventory, "ready": ready, "missing": not held,
           "where": ", ".join(rows) or ("not in any of your bags" if bags else "not in your inventory")}
    if "others" in entry and held:
        out["have"] = wanted[held[0][1]]
    return out


def reading(minutes, stub=False, own=False):
    """The line about a step's cutscene. A stub's one step has the whole quest. own: at your own reading speed."""
    length = "Under a minute" if minutes < 0.75 else f"About {max(1, int(minutes + 0.5))} min"
    where = "in one of the cutscenes of this quest" if stub else "of cutscene"
    return f"{length} {where}{(',' if stub else '') + ' at your speed' if own else ''}."


def scenes(step):
    """The events in a step's "cutscene": one, or several that play one after the other."""
    value = step.get("cutscene", [])
    return [value] if isinstance(value, str) else value


def span(seconds):
    """A countdown: "3 d 4 h", "2 h 5 min" or "12 min"."""
    minutes = math.ceil(seconds / 60)
    if minutes >= 1440:
        return f"{minutes // 1440} d {minutes % 1440 // 60} h"
    return f"{minutes // 60} h {minutes % 60} min" if minutes >= 60 else f"{minutes} min"


def when(at):
    """The player's own day and time."""
    return time.strftime("%a %H:%M", time.localtime(at))


def timers(now):
    """What the window behind the clock shows: Vana'diel's day and moon, what is coming, and the real resets."""
    length = DAYS["game"][1]
    day = int((game_time("game", now) - DAY_ZERO) // length) + VANA_YEARS * 360
    left = length - day_part("game", now)

    def ahead(number):
        """The day that starts number days from now."""
        name, element = WEEK[(day + number) % 8]
        start = now + left + (number - 1) * length
        phase, percent = moon(day + number)
        return {"name": name, "element": element, "moon": f"{phase} {percent}%", "in": span(start - now), "at": when(start)}

    def next_moon(at):
        number = (at - day - 26) % 84 or 84
        return ahead(number) | {"name": "Full Moon" if at == 0 else "New Moon"}

    name, element = WEEK[day % 8]
    phase, percent = moon(day)
    resets = [("Midnight in Japan", DAYS["earth"][1] - day_part("earth", now)),
              ("Conquest tally", 7 * 86400 - (now - DAY_ZERO - TALLY - 3 * 86400) % (7 * 86400))]
    return {"day": name, "element": element, "date": f"{day // 360}-{day % 360 // 30 + 1:02d}-{day % 30 + 1:02d}",
            "moon": phase, "percent": percent, "days": [ahead(n) for n in range(1, 9)],
            "moons": [next_moon(0), next_moon(42)],
            "resets": [{"name": n, "in": span(s), "at": when(now + s)} for n, s in resets]}


def half_up(value):
    """To a whole number, halves up, as the add-on does; round() goes to the even one."""
    return math.floor(value + 0.5)


def duration(seconds):
    minutes = max(1, half_up(seconds / 60))
    return f"{minutes // 60} h {minutes % 60} min" if minutes >= 60 else f"{minutes} min"


def has_bit(quests, log, bit):
    """True or False, or None while the game has not sent this quest log."""
    flags = unhex(quests.get(str(log)))
    return bool(flags[bit // 8] >> bit % 8 & 1) if bit // 8 < len(flags) else None


# Where the current mission of a series stands: log, first byte, and what the game adds to the number and multiplies it by.
# 0 in log 65535 means not started, so below every mission.
SERIES = {"toau": (128, 20, 0, 1),          # Treasures of Aht Urhgan
          "wotg": (128, 24, 0, 1),          # Wings of the Goddess
          65535: (65535, 28, 108, 1),       # Rhapsodies of Vana'diel
          "soa": (65535, 24, 110, 2),       # Seekers of Adoulin
          "zilart": (65535, 8, 0, 1),       # Rise of the Zilart
          "cop": (65535, 12, 0, 1),         # Chains of Promathia
          "acp": (65535, 20, 0, 1),         # the three add-ons share a number, four bits each (NIBBLES)
          "amk": (65535, 20, 0, 1),
          "asa": (65535, 20, 0, 1),
          "tvr": None,                      # The Voracious Resurgence: how the game reports it is not known
          "sandoria": (65535, 4, 0, 1),     # the nations' missions share a number: the one of your nation
          "bastok": (65535, 4, 0, 1),
          "windurst": (65535, 4, 0, 1)}
NATIONS = {"sandoria": 0, "bastok": 1, "windurst": 2}     # as the game numbers them, at byte 0 of log 65535
NATION_NAMES = {"sandoria": "San d'Oria", "bastok": "Bastok", "windurst": "Windurst"}
# Wings of the Goddess has a line of quests per nation, and a mission that waits for one takes any nation's. In the same order, so
# a quest stands in for the one at its place in another line. The quest files are written with Bastok's (DEFAULT_CAMPAIGN).
CAMPAIGNS = {
    "sandoria": ("steamed-rams", "gifts-of-the-griffon", "claws-of-the-griffon", "boy-and-the-beast", "wrath-of-the-griffon",
                 "perils-of-the-griffon", "in-a-haze-of-glory", "the-price-of-valor", "bonds-that-never-die", "songbirds-in-a-snowstorm",
                 "blood-of-heroes", "chasing-shadows", "face-of-the-future", "her-memories-carnelian-footfalls"),
    "bastok": ("the-fighting-fourth", "better-part-of-valor", "fires-of-discontent", "light-in-the-darkness", "burden-of-suspicion",
               "storm-on-the-horizon", "fire-in-the-hole", "quelling-the-storm", "honor-under-fire", "beneath-the-mask",
               "what-price-loyalty", "the-truth-lies-hid", "bonds-of-mythril", "her-memories-azure-footfalls"),
    "windurst": ("snake-on-the-plains", "the-tigress-stirs", "the-tigress-strikes", "knot-quite-there", "a-manifest-problem",
                 "when-one-man-is-not-enough", "a-feast-for-gnats", "the-long-march-north", "the-forbidden-path", "sins-of-the-mothers",
                 "howl-from-the-heavens", "manifest-destiny", "at-journeys-end", "her-memories-verdure-footfalls")}
DEFAULT_CAMPAIGN = "bastok"
CAMPAIGN_QUEST = {quest: (name, i) for name, line in CAMPAIGNS.items() for i, quest in enumerate(line)}
NIBBLES = {"acp": 0, "amk": 4, "asa": 8}    # where their four bits start
# Series whose last mission is where the game stays once the story is over, never flagged as finished: being there is enough.
EPILOGUES = {"toau"}

# The expansions in the sidebar, in order of release: id, name, short name, and the series and quest logs that belong to it.
EXPANSIONS = [("original", "Final Fantasy XI", "FFXI", ("sandoria", "bastok", "windurst", 80, 88, 96, 104, 112, 120)),
              ("zilart", "Rise of the Zilart", "RoZ", ("zilart",)),
              ("cop", "Chains of Promathia", "CoP", ("cop",)),
              ("toau", "Treasures of Aht Urhgan", "ToAU", ("toau", 128)),
              ("wotg", "Wings of the Goddess", "WotG", ("wotg", 136)),
              ("acp", "A Crystalline Prophecy", "ACP", ("acp",)),
              ("amk", "A Moogle Kupo d'Etat", "AMK", ("amk",)),
              ("asa", "A Shantotto Ascension", "ASA", ("asa",)),
              ("abyssea", "Abyssea", "Aby", (224,)),
              ("soa", "Seekers of Adoulin", "SoA", ("soa", 240)),
              ("rov", "Rhapsodies of Vana'diel", "RoV", (65535,)),
              ("tvr", "The Voracious Resurgence", "TVR", ("tvr",))]


def series_of(quest):
    """The series of a mission, the log of a quest. Log 128 holds Aht Urhgan's quests and two series of missions."""
    log = quest["current"]["log"]
    if "mission" not in quest:
        return log
    return quest["current"].get("series", "wotg" if log == 128 else log)


def nation(quests):
    """The player's nation (NATIONS), None while unknown."""
    flags = unhex(quests.get("65535"))
    return int.from_bytes(flags[:4], "little") if len(flags) >= 4 else None


def current_mission(quests, series):
    """Number of the current mission of this series, or None while unknown. -1: a nation's series with none under way."""
    if SERIES[series] is None:
        return None
    log, at, more, times = SERIES[series]
    flags = unhex(quests.get(str(log)))
    if len(flags) < at + 4:
        return None
    value = int.from_bytes(flags[at:at + 4], "little")
    if series in NIBBLES:
        value = value >> NIBBLES[series] & 15
    if series in NATIONS and (value == 65535 or NATIONS[series] != nation(quests)):
        return -1
    return (value - more) // times


def crossing(a, b, c, d):
    """Do two line pieces cross?"""
    def side(o, p, q):
        return (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])
    return side(a, b, c) * side(a, b, d) < 0 and side(c, d, a) * side(c, d, b) < 0


def pointed(step):
    """[zone, spot name] of everywhere a step points."""
    marked = [*(step.get("places") or [[step.get("zone"), step.get("spot")]]), *([int(z), s] for z, s in step.get("from", {}).items())]
    return [[z, s] for z, s in marked if z and s]


MARKER = "marker"           # the spot name of the player's own marker
CELL, FLOOR = 32, 1.5      # yalms: the grid crossings are looked up in; lines further apart in height do not meet


def joined(segments):
    """The pieces of line cut where they cross on the same floor, so a route can turn there."""
    cuts, cells = [{} for _ in segments], {}
    for i, (a, b) in enumerate(segments):
        xs, ys = (range(int(min(a[k], b[k]) // CELL), int(max(a[k], b[k]) // CELL) + 1) for k in (0, 1))
        for cell in ((x, y) for x in xs for y in ys):
            for j in cells.setdefault(cell, []):
                c, d = segments[j]
                if not crossing(a, b, c, d):
                    continue
                side = (d[0] - c[0]) * (a[1] - c[1]) - (d[1] - c[1]) * (a[0] - c[0])
                t = side / ((b[0] - a[0]) * (d[1] - c[1]) - (b[1] - a[1]) * (d[0] - c[0]))
                at = tuple(p + (q - p) * t for p, q in zip(a, b))
                along = max((0, 1), key=lambda k: abs(d[k] - c[k]))
                u = (at[along] - c[along]) / (d[along] - c[along])
                if len(at) < 3 or abs(at[2] - (c[2] + (d[2] - c[2]) * u)) <= FLOOR:
                    cuts[i][at], cuts[j][at] = t, u
            cells[cell].append(i)
    for (a, b), found in zip(segments, cuts):
        line = [a, *sorted(found, key=found.get), b]
        yield from zip(line, line[1:])


class Roads:
    """Walkable lines of one zone, as [x, north, height] in the game. drops: lines that go one way.
    walls: lines that can't be crossed. They split the zone into areas."""
    def __init__(self, roads=(), drops=(), walls=()):
        self.edges, self.segments = {}, []
        self.walls = [pair for wall in walls for pair in zip(wall, wall[1:])]
        pieces = [(tuple(a), tuple(b)) for road in roads for a, b in zip(road, road[1:])]
        for a, b in joined(pieces):
            self.segments.append((a, b))
            self.edges.setdefault(a, {})[b] = self.edges.setdefault(b, {})[a] = math.dist(a, b)
        for a, b in drops:
            self.edges.setdefault(tuple(a), {})[tuple(b)] = math.dist(a, b)
        self.reached = {}       # point -> every point you can walk to from it
        self.starts = {}        # any position -> the point of the lines it belongs to
        self.entries = {}       # any position -> nearest(position)
        self.far = (None, {})   # the last start, and how far each point of the lines is from it

    def walled(self, a, b):
        return any(crossing(a, b, *wall) for wall in self.walls)

    def reaches(self, start, goal):
        """Can you walk from start to goal inside this zone? Only a zone with walls can say no."""
        if not self.walls or None in start or None in goal:
            return True
        if len(self.starts) > 5000:
            self.starts.clear()
        for point in (start, goal):
            if point not in self.starts:
                self.starts[point] = self.nearest(point)[2]
        a, b = self.starts[start], self.starts[goal]
        if a not in self.reached:
            seen, queue = {a}, [a]
            while queue:
                new = [p for p in self.edges.get(queue.pop(), ()) if p not in seen]
                seen.update(new)
                queue += new
            self.reached[a] = seen
        return b in self.reached[a]

    def length(self, start, goal):
        """Yalms from start to goal over the lines, math.inf when they don't connect, None without lines."""
        if not self.segments:
            return None
        if len(self.entries) > 5000:
            self.entries.clear()
        for point in (start, goal):
            if point not in self.entries:
                self.entries[point] = self.nearest(point)
        (off, enter, a, b), (rest, leave, c, d) = self.entries[start], self.entries[goal]
        straight = math.dist(start, goal)
        if straight <= off + rest and not self.walled(start, goal):
            return straight
        if self.far[0] != start:
            far, queue = {}, [(math.dist(enter, a), a), (math.dist(enter, b), b)]
            heapq.heapify(queue)
            while queue:
                cost, point = heapq.heappop(queue)
                if point not in far:
                    far[point] = cost
                    for other, length in self.edges.get(point, {}).items():
                        if other not in far:
                            heapq.heappush(queue, (cost + length, other))
            self.far = start, far
        far = self.far[1]
        ways = [far.get(end, math.inf) + math.dist(end, leave) for end in (c, d)]
        if (a, b) == (c, d):
            ways.append(math.dist(enter, leave))
        return off + min(ways) + rest

    def nearest(self, point):
        """(distance, position on the line, its two ends). Height counts when the point has one: it tells floors apart.
        Not through a wall, unless there is no other line."""
        best = self._nearest(point, True) if self.walls else (math.inf, None, None, None)
        return best if best[1] else self._nearest(point, False)

    def _nearest(self, point, walls):
        size, best = len(point), (math.inf, None, None, None)
        for a, b in self.segments:
            length = sum((q - p) ** 2 for p, q in zip(a[:size], b))
            t = sum((v - p) * (q - p) for v, p, q in zip(point, a, b)) / length if length else 0
            near = tuple(p + (q - p) * min(1, max(0, t)) for p, q in zip(a, b))
            far = math.dist(point, near[:size])
            if far < best[0] and not (walls and self.walled(point, near)):
                best = far, near, a, b
        return best

    def route(self, start, goal):
        """Shortest way over the lines, entered and left at the nearest points. Straight when there is none."""
        straight = [start, goal]
        if not self.segments:
            return straight
        (far, enter, a, b), (rest, leave, c, d) = self.nearest(start), self.nearest(goal)
        if math.dist(start[:len(goal)], goal[:len(start)]) <= far + rest and not self.walled(start, goal):
            return straight
        extra = {enter: {a: math.dist(enter, a), b: math.dist(enter, b)}}
        for end in (c, d):
            extra.setdefault(end, {})[leave] = math.dist(end, leave)
        if (a, b) == (c, d):
            extra[enter][leave] = math.dist(enter, leave)
        queue, done = [(0, enter, None)], {}
        while queue:
            cost, point, previous = heapq.heappop(queue)
            if point in done:
                continue
            done[point] = previous
            if point == leave:
                path = [leave]
                while done[path[-1]] is not None:
                    path.append(done[path[-1]])
                return [start, *path[::-1], goal]
            for other, length in [*self.edges.get(point, {}).items(), *extra.get(point, {}).items()]:
                if other not in done:
                    heapq.heappush(queue, (cost + length, other, point))
        return straight


def eta(way, mounted, guess):
    """How long walking a route takes, as "ETA 1:30". way: its points in the game."""
    yalms = sum(math.dist(a[:len(b)], b[:len(a)]) for a, b in zip(way, way[1:]))
    seconds = yalms / (MOUNT if mounted else RUN) * (STRAIGHT if guess else ALONG)
    minutes, rest = divmod(max(5, 5 * half_up(seconds / 5)), 60)
    return f"ETA {minutes}:{rest:02d}"


def last_seen(position, last):
    """The position to show once the game has stopped reporting: after logging out it names no zone.
    last: where the character was, as [zone, x, north], or None."""
    zone = position.get("zone")
    if last and (not zone or zone == last[0] and "x" not in position):
        return dict(zip(("zone", "x", "y"), last))
    return position


def square(at):
    """The corner of the map square a position is in, to draw it: on the game's maps the grid lines are
    centred half a pixel past the multiples of 32 plus 16."""
    return tuple(16.5 + int((v - 16) // 32) * 32 for v in at)


AUCTION = "ah:"


class Guide:
    def __init__(self, folder, zones, names):
        self.zones, self.names = zones, names
        self.superwarp = False      # show the Superwarp add-on's commands: the player has it
        self.fastcs = False         # the same for FastCS, on steps where it gets in the way
        places = json.loads((Path(folder) / "places.json").read_text(encoding="utf8"))
        self.places, self.hints = places["zones"], places["hints"]
        self.ways = Travel(folder, names, places["avoid"], places["entrances"] + patches.doors())
        self.ways.opened = lambda progress: frozenset(e["name"] for e in self.ways.entrances if "quest" in e and self.entered(e, progress))
        sold = json.loads((Path(__file__).parent / "shops.json").read_text(encoding="utf8"))
        shops = sold["items"]
        maps = json.loads((Path(__file__).parent / "maps.json").read_text(encoding="utf8"))["maps"]
        for row in (row for found in [*shops.values(), *maps.values(), sold["counters"]] for row in found if "spot" in row):
            spots = self.places.setdefault(str(row["zone"]), {"spots": {}})["spots"]
            spots[row["spot"]] = {key: row[key] for key in ("label", "world", "map") if key in row}
        for zone, place in self.places.items():
            for name, spot in list(place["spots"].items()):
                if len(zones.get(int(zone), [])) > spot.get("map", 0):
                    spot["at"] = to_map(zones[int(zone)][spot.get("map", 0)], *spot["world"][:2])
                else:
                    del place["spots"][name]
        roads = patches.roads(json.loads((Path(folder) / "roads.json").read_text(encoding="utf8"))["zones"])
        self.roads = {int(zone): Roads(**lines) for zone, lines in roads.items()}
        self.ways.reaches = self.reaches
        self.floor = lambda zone, x, north, height: None        # which map a position is on; the app sets it
        self.collector = Collector(self.ways)
        self.dialog = lambda zone, event: None      # words and pauses of a cutscene; the app sets it
        self.speed = None       # words a minute you read, once enough cutscenes are timed
        self.known = {}         # place in a zone with more maps -> its map
        self.marker = None      # the character's, as marker_spot made it
        self.ways.length = lambda zone, start, goal: self.roads[zone].length(start, goal) if zone in self.roads else None
        files = sorted(Path(folder).glob("*.json"))
        self.quests = [json.loads(f.read_text(encoding="utf8")) | {"id": f.stem} for f in files if f.name not in ("places.json", "roads.json", "search.json", "spawns.json", "travel.json", "walks.json")]
        self.by_id = {q["id"]: q for q in self.quests}
        patches.check(self.by_id)
        for quest in self.quests:
            patches.apply(quest)
        self.campaign = DEFAULT_CAMPAIGN
        self.home = None        # nation whose missions to follow, when the player chose another than the game's
        self.plain = {q["id"]: (q["order"], q.get("requires", [])) for q in self.quests}     # as written, for join
        # What a place in a nation's line waits for besides the quest before it, and the missions that wait for the place.
        base = [q for q in CAMPAIGNS[DEFAULT_CAMPAIGN] if q in self.by_id]
        self.also = [[r for r in self.plain[q][1] if r not in base] for q in base]
        self.gates = [(i, self.by_id[quest]) for quest, (_, needs) in self.plain.items() if "mission" in self.by_id[quest]
                      for i, need in enumerate(base) if need in needs]
        for name, line in CAMPAIGNS.items():
            for i, quest in enumerate(line):
                if quest in self.by_id and not quest.endswith("footfalls"):
                    self.by_id[quest]["label"] = f"{NATION_NAMES[name]} quest {i + 1}"
        # Asked for every quest many times each time the window is filled, so looked up once.
        self.expansion_of = {}
        self.arrange()
        # A mission's numbers run up to the next one's: those of Rhapsodies have gaps.
        for name in SERIES:
            series = [q for q in self.quests if "mission" in q and series_of(q) == name]
            for quest, later in itertools.zip_longest(series, series[1:]):
                quest["next"] = later["mission"] if later else quest["mission"] + (name not in EPILOGUES)
                # An add-on's last mission stays current after the story, so its end is never seen.
                quest["open"] = SERIES[name] is None or later is None and name in NIBBLES
        # Each nation's last mission: any of them finishes the first story.
        self.endings = [series[-1] for name in NATIONS if (series := [q for q in self.quests if "mission" in q and series_of(q) == name])]
        # Missions with a page of their own name are left out: "Sin" or "Banished" would link ordinary words.
        self.links = links([*names.values(), *(q["name"] for q in self.quests if "page" not in q)])
        self.quest_links = self.named_quests()
        self.longer = longer()
        # {item: [(zone, spot name, price and limits)]}. A shop only open to you at times stays out when another always sells it.
        self.sellers = {}
        for item, found in shops.items():
            found = [r for r in found if "only while" not in r["note"]] or found
            if known := [(r["zone"], r["spot"], r["note"]) for r in found if self.spot(r["zone"], r["spot"])]:
                self.sellers[item] = known
        # The Auction House: where an item no NPC sells leads, and the other choice for one an NPC does sell.
        self.counters = [(r["zone"], r["spot"], "Auction House") for r in sold["counters"] if self.spot(r["zone"], r["spot"])]
        listed = set(sold["auction"]) - set(places["sources"]) if self.counters else set()
        self.either = listed & set(self.sellers)
        self.sellers |= {item: self.counters for item in listed - self.either}
        self.bought = None      # (what it was chosen for, the seller): finding the quickest takes a while
        self.routes = self.destinations(places["sources"] | {item: [r[:2] for r in found] for item, found in self.sellers.items()})
        # {map's name in small letters: [(zone, spot name or "", price or how)]}, for the Upgrades page.
        self.map_sources = {name: [(r["zone"], r.get("spot", ""), r["note"]) for r in found] for name, found in maps.items()}
        self.spawns = self.spawn_maps(json.loads((Path(folder) / "spawns.json").read_text(encoding="utf8")))
        self.search = Search(folder, self)
        self.licence, self.wiki = texts(Path(folder).parent / "bg-wiki")

    def arrange(self):
        """Puts the story in order for the nation chosen for Wings of the Goddess: its line takes the places of Bastok's."""
        base, chosen = CAMPAIGNS[DEFAULT_CAMPAIGN], CAMPAIGNS[self.campaign]
        swap = dict(zip(base, chosen))
        for ident, (order, needs) in self.plain.items():
            quest = self.by_id[ident]
            quest["order"] = order
            if "mission" in quest:
                quest["requires"] = [swap.get(n, n) for n in needs]
        for name, line in CAMPAIGNS.items():
            for i, ident in enumerate(line):
                if ident in self.by_id and i < len(self.also):
                    self.by_id[ident]["requires"] = [*line[i - 1:i], *self.also[i]]
        for ours, theirs in zip(base, chosen):
            if ours in self.plain and theirs in self.plain:
                self.by_id[theirs]["order"], self.by_id[ours]["order"] = self.plain[ours][0], self.plain[theirs][0]
        self.quests.sort(key=lambda q: q["order"])
        self.needed_by = {}     # quest id -> the quests that require it
        for quest in self.quests:
            for need in quest.get("requires", []):
                self.needed_by.setdefault(need, []).append(quest)

    def join(self, campaign):
        if campaign in CAMPAIGNS and campaign != self.campaign:
            self.campaign = campaign
            self.arrange()

    def campaign_of(self, progress):
        """The nation whose line the player is furthest in, DEFAULT_CAMPAIGN when the game shows none."""
        def done(name):
            return sum(self.completed(self.by_id[q], progress) for q in CAMPAIGNS[name] if q in self.by_id)
        return max([DEFAULT_CAMPAIGN, *CAMPAIGNS], key=done)

    def stood_in(self, place, progress):
        """Whether any nation's quest at this place in its line is completed."""
        return any(line[place] in self.by_id and self.completed(self.by_id[line[place]], progress) for line in CAMPAIGNS.values())

    def campaign_passed(self, quest, progress, known):
        """passed() for a quest of a nation's line. After a change of nation the earlier quests of the new line are still to do,
        as long as a mission to come waits for a later one: the game gives them one after the other."""
        name, place = CAMPAIGN_QUEST[quest["id"]]
        later = CAMPAIGNS[name][place + 1:place + 2]
        if self.completed(quest, progress) or any(q["id"] in later and (self.active(q, progress.get("quests", {})) or self.passed(q, progress, known))
                                                   for q in self.needed_by.get(quest["id"], ())):
            return True
        only = not any(self.completed(self.by_id[q], progress) for other, line in CAMPAIGNS.items() if other != name
                       for q in line[1:] if q in self.by_id)
        # A player who only ever had this nation: a mission that is past proves it.
        if only and any("mission" in q and self.passed(q, progress, known) for q in self.needed_by.get(quest["id"], ())):
            return True
        # Only the chosen line can be passed over because no mission waits for it any more.
        ahead = [(i, mission) for i, mission in self.gates if i >= place]
        return name == self.campaign and bool(ahead) and all(self.stood_in(i, progress) or self.passed(mission, progress, known) for i, mission in ahead)

    def name(self, zone):
        return self.names.get(zone, f"Zone {zone}")

    def named_quests(self):
        """{name: the quests and missions with that name, for the links that open them in the app}.
        "strict": the name also means something else, or is one ordinary word, so a text must call it a quest or mission."""
        out, other = {}, {*TERMS, *self.names.values()}
        for quest in self.quests:
            name = quest["name"]
            entry = out.setdefault(name, {"url": url(quest.get("page", name)), "strict": name in other or " " not in name, "to": []})
            short = next(e[2] for e in EXPANSIONS if e[0] == self.expansion(quest))
            label = quest["label"]
            entry["to"].append([quest["id"], label if label.startswith(("Adoulin", short)) else f"{short} {label[0].lower()}{label[1:]}"])
        return out

    def progressed(self, progress):
        """{quest id: "done" or "now"}, for those the game shows as completed or under way."""
        logs = progress.get("quests", {})
        out = {q["id"]: "done" if self.completed(q, progress) else "now" if self.active(q, logs) else "" for q in self.quests}
        return {quest: state for quest, state in out.items() if state}

    def destinations(self, sources):
        """{link name: [(zone, spot name or None)]}: where the player can ask a route to."""
        out = {self.name(zone): [(zone, None)] for zone in self.ways.by_zone if zone in self.names}
        for zone, place in self.places.items():
            for name, spot in place["spots"].items():
                who = spot["label"].split(",")[0]
                if who in self.links:
                    out.setdefault(who, []).append((int(zone), name))
        for item, spots in sources.items():
            out[item] = [(zone, name) for zone, name in spots if self.spot(zone, name)]
        return {name: found for name, found in out.items() if found}

    def spawn_maps(self, monsters):
        """{link name: [a map for each zone it appears in]}. Not for zones with more maps: we don't know which one."""
        out = {}
        for name, found in monsters.items():
            for place in found:
                zone = place["zone"]
                maps = self.zones.get(zone, [])
                if len(maps) != 1:
                    continue
                dots = [to_map(maps[0], *at[:2]) for at in place["at"]]
                squares = [cell for cell, _ in Counter(cell_name(*dot) for dot in dots).most_common(3) if cell]
                # The known spot in this zone, or else the zone itself.
                spot = next((i for i, to in enumerate(self.routes.get(name, [])) if to[0] == zone), None)
                route = [name, spot] if spot is not None else [self.name(zone), 0] if self.name(zone) in self.routes else None
                out.setdefault(name, []).append({
                    "zone": zone, "zoneName": self.name(zone), "level": place["level"], "dots": dots, "squares": squares,
                    "picture": models.of(name, zone),
                    "route": route, "to": self.destination_label(*self.routes[route[0]][route[1]]) if route else ""})
        return out

    def destination_label(self, zone, name):
        return f"{self.spot(zone, name)['label']}, {self.name(zone)}" if name else self.name(zone)

    # Viewing a map

    def link_maps(self, name, step=(), here=None, floor=None, words=""):
        """The maps behind a link, for looking only: one for each place it can mean, and each map of a zone named as a whole.
        step: [zone, spot name] of the step the link stands in, whose squares are marked. words: that step's words, for a square
        written after the zone's name where the step has no spot. here, floor: the player's zone and map, shown first."""
        out = []
        for i, (zone, spot) in enumerate(self.routes.get(name, [])):
            maps = self.zones.get(zone, [])
            if not maps:
                continue
            found = [self.spot(z, s) for z, s in ([(zone, spot)] if spot else step) if z == zone]
            found = [p for p in found if p]
            # A zone named as a whole: every map of it. A spot: only its own.
            for number in [found[0].get("map", 0)] if spot and found else range(len(maps)):
                marked = [p for p in found if p.get("map", 0) == number]
                squares = [square(p["at"]) for p in marked if cell_name(*p["at"])]
                written = []
                if not spot and not found and len(maps) == 1:     # with more maps we can't tell which one is meant
                    written = sorted(set(re.findall(rf"{re.escape(self.name(zone))}(?:, | \()([A-O]-(?:1[0-5]|[1-9]))\b", words)))
                    squares = [square(cell_center(cell)) for cell in written]
                title = self.destination_label(zone, spot) + (f", map {number + 1} of {len(maps)}" if len(maps) > 1 else "")
                text = ". ".join([p["label"] for p in marked if p["label"] not in title] + written)     # a spot's label names its square
                out.append({"zone": zone, "zoneName": self.name(zone), "map": number, "title": title,
                            "dots": [p["at"] for p in marked], "boxes": squares,
                            "text": f"{title}. {text}." if text else f"{title}.", "to": self.destination_label(zone, spot), "number": i})
        # Start with a marked map, or else the one you are on.
        out.sort(key=lambda m: (not m["boxes"], (m["zone"], m["map"]) != (here, floor), m["zone"] != here))
        return out

    # Progress

    def active(self, quest, logs):
        """True or False, or None while the game has not sent this log."""
        if "mission" in quest:
            number = current_mission(logs, series_of(quest))
            return None if number is None else quest["mission"] <= number < quest["next"]
        return has_bit(logs, **quest["current"])

    def completed(self, quest, progress):
        logs = progress.get("quests", {})
        if CAMPAIGN_QUEST.get(quest["id"], ("", 1))[1] == 0:     # joining one nation counts for all three
            return any(has_bit(logs, **self.by_id[line[0]]["completed"]) is True for line in CAMPAIGNS.values() if line[0] in self.by_id)
        number = current_mission(logs, series_of(quest)) if "mission" in quest else None
        # Rhapsodies has no list of finished missions, only the current one.
        return "completed" in quest and has_bit(logs, **quest["completed"]) is True or number is not None and number >= quest["next"]

    def entered(self, entrance, progress):
        """Whether the story has opened a door: once its mission is finished ("after"), or else from when it is under way."""
        quest = self.by_id[entrance["quest"]]
        return self.completed(quest, progress) or not entrance["after"] and self.active(quest, progress.get("quests", {})) is True

    def locked(self, zone, progress):
        """What the story still has to open before there is a way into this zone, "" when nothing."""
        for e in self.ways.entrances:
            if e["to"] == zone and "quest" in e and not self.entered(e, progress):
                quest = self.by_id[e["quest"]]
                return f"The {e['name']} opens {'after' if e['after'] else 'in'} {quest['label']}, {quest['name']}."
        return ""

    def other_nation(self, quest, logs):
        """Is this a mission of a nation that is not the one followed?"""
        of = NATIONS.get(series_of(quest)) if "mission" in quest else None
        return of is not None and NATIONS.get(self.home, nation(logs)) not in (None, of)

    def other_campaign(self, quest):
        """Is this a Wings of the Goddess quest of a nation's line that is not the one followed?"""
        return quest["id"] in CAMPAIGN_QUEST and CAMPAIGN_QUEST[quest["id"]][0] != self.campaign

    def theirs(self, quest, logs):
        """Another nation's mission or campaign quest: not part of this player's story."""
        return self.other_nation(quest, logs) or self.other_campaign(quest)

    def home_of(self, progress):
        """The nation whose missions are followed, "" while unknown."""
        return self.home or next((name for name, n in NATIONS.items() if n == nation(progress.get("quests", {}))), "")

    def settled(self, progress):
        """The original story is over. Not for a player who chose to follow another nation's missions: those are still to do."""
        game = nation(progress.get("quests", {}))
        return NATIONS.get(self.home, game) == game and self.finished(progress)

    def finished(self, progress):
        """Whether a nation's last mission is completed, also of a nation the player has left."""
        return any(self.completed(q, progress) for q in self.endings)

    def passed(self, quest, progress, known=None):
        """Completed, or not needed any more: another nation's quest did the job, a later one is under way, the
        player took the quest that rules this one out,
        or the nations' story is finished and this is a mission it was finished without.
        known: answers so far for this progress, by quest id. Without it the long chain of quests is walked over and over."""
        known = {} if known is None else known
        if quest["id"] not in known and quest["id"] in CAMPAIGN_QUEST:
            known[quest["id"]] = self.campaign_passed(quest, progress, known)
        if quest["id"] not in known:
            logs = progress.get("quests", {})
            # A mission becomes the current one before the quests it waits for are done, so only a quest proves those.
            def proves(q):
                return "mission" not in q and self.active(q, logs) or self.passed(q, progress, known)
            known[quest["id"]] = (self.completed(quest, progress) or "mission" in quest and series_of(quest) in NATIONS and self.settled(progress)
                                  or any(proves(q) for q in self.needed_by.get(quest["id"], ()))
                                  # Only one of the two can be done: taking the other one rules this one out.
                                  or any(self.completed(q, progress) or self.active(q, logs)
                                         for q in (self.by_id[i] for i in quest.get("instead", ()) if i in self.by_id)))
        return known[quest["id"]]

    def expansion(self, quest):
        found = self.expansion_of.get(quest["id"])
        if not found:
            found = self.expansion_of[quest["id"]] = next(i for i, _, _, logs in EXPANSIONS if series_of(quest) in logs)
        return found

    def current(self, progress, expansion=None):
        """The first quest or mission that is still to do, in the whole story or one expansion; the last one when all are done.
        Those whose end the game never shows ("open") are passed over, as they would hold up everything after them.
        Such a mission is still shown where one expansion is picked."""
        known = {}
        logs = progress.get("quests", {})
        story = [q for q in self.quests if expansion in (None, self.expansion(q)) and not self.theirs(q, logs)] or self.quests
        # The order of the whole story starts with Wings of the Goddess, for a player who is in it. One who has not
        # finished its first mission, such as a new character, gets the expansions in the order they came out.
        first = self.by_id.get("cavernous-maws")
        if expansion is None and first and not self.completed(first, progress):
            rank = [e[0] for e in EXPANSIONS]
            story = sorted(story, key=lambda q: rank.index(self.expansion(q)))
        return next((q for q in story if not ((expansion is None or "mission" not in q) and q.get("open")) and not self.passed(q, progress, known)), story[-1])

    def expansions(self, quest, progress):
        """For the sidebar: how far the player is in each expansion, and which one this quest is from."""
        out = []
        for name, title, short, _ in EXPANSIONS:
            story = [q for q in self.quests if self.expansion(q) == name and not self.theirs(q, progress.get("quests", {}))]
            if story:
                done = {q["id"] for q in story if self.completed(q, progress)}
                required = self.required(story)
                over = name == "original" and self.settled(progress)     # not every mission is needed for it
                stood = {q for q in required if q in CAMPAIGN_QUEST and self.stood_in(CAMPAIGN_QUEST[q][1], progress)}
                met = len(required) if over else len(done & required | stood)
                out.append({"id": name, "name": title, "short": short, "on": self.expansion(quest) == name,
                            "done": len(done), "total": len(story), "required": len(required), "met": met,
                            "finished": over or 0 < met == len(required)})
        return out

    def required(self, story):
        """Ids of what finishes these quests and missions' story: the missions, the quest marked "finale"
        where a story is told in quests, and every quest they wait for. Missions whose end the game never shows are left
        out: they could never count. Empty where there is neither."""
        ids = {q["id"] for q in story}
        todo, out = [q for q in story if "mission" in q or q.get("finale")], set()
        while todo:
            quest = todo.pop()
            if quest["id"] not in out:
                out.add(quest["id"])
                todo += [self.by_id[r] for r in quest.get("requires", []) if r in ids]
        return {i for i in out if not self.by_id[i].get("open")}

    def following(self, quest, progress):
        """The next Rhapsodies mission to do, after one the player chose. None for the rest: there the story decides."""
        if series_of(quest) != 65535:
            return None
        series = [q for q in self.quests if series_of(q) == 65535 and q["order"] > quest["order"]]
        return next((q for q in series if not self.completed(q, progress)), None)

    def _met(self, quest, test, progress, events):
        logs, held = progress.get("quests", {}), progress.get("key_items", [])
        checks = {
            "active": lambda v: self.active(quest, logs) is True,
            "completed": lambda v: self.completed(quest, progress),
            "key_item": lambda v: v in held,
            "not_key_item": lambda v: bool(held) and v not in held,
            "item": lambda v: progress.get("items", {}).get(str(v), 0) >= test.get("count", 1),
            "count": lambda v: "item" in test,
            "not_item": lambda v: "items" in progress and str(v) not in progress["items"],
            "event": lambda v: v in events,
            "in_zone": lambda v: progress.get("zone") == v,      # only while you are there
        }
        return all(checks[key](value) for key, value in test.items())

    def step(self, quest, progress, events, manual=0, undone=()):
        """Index of the current step; the number of steps when the quest is complete.
        manual: steps the player ticked by hand. undone: steps whose tick by the game the player took back."""
        if self._met(quest, {"completed": True}, progress, events):
            return len(quest["steps"]), set(range(len(quest["steps"])))
        done = {i for i in range(len(quest["steps"])) if i not in undone and self._ticked(quest, i, progress, events)}
        # A finished step proves the ones before it, except having an item, which can be ready early,
        # and a step that can be done in any order.
        proof = [i for i in done if not quest["steps"][i].get("any_order") and not any("item" in t for t in quest["steps"][i]["done"])]
        done |= set(range(max(max(proof, default=-1) + 1, manual)))
        return next((i for i in range(len(quest["steps"])) if i not in done), len(quest["steps"])), done

    def _ticked(self, quest, i, progress, events):
        return any(self._met(quest, t, progress, events) for t in quest["steps"][i]["done"])

    def undo(self, quest, progress, events, manual=0, undone=()):
        """Take back the last tick, by hand or by the game: the new (manual, undone)."""
        last = self.step(quest, progress, events, manual, undone)[0] - 1
        if last < 0 or self.completed(quest, progress):
            return manual, list(undone)
        # The steps before it may only be proven by this one, so they stay ticked by hand.
        return last, sorted({*undone, last} if self._ticked(quest, last, progress, events) else undone)

    def rewind(self, quest, progress, events, target, manual=0, undone=()):
        """Go on from another step, back or ahead: the new (manual, undone)."""
        if not 0 <= target < len(quest["steps"]) or self.completed(quest, progress):
            return manual, list(undone)
        back = target <= self.step(quest, progress, events, manual, undone)[0]
        # What the game ticked from here on has to be taken back too, or it would prove the earlier steps again.
        ticked = {i for i in range(target, len(quest["steps"])) if back and self._ticked(quest, i, progress, events)}
        return target, sorted({i for i in undone if i >= target} | ticked)

    # Optional steps once a quest is finished, ticked by hand only

    def extras_ticked(self, quest, memory):
        return min(memory.get("extras", {}).get(quest["id"], 0), len(quest.get("extras", ())))

    def tick_extra(self, quest, memory, count):
        """count: how many of its optional steps are ticked now."""
        total = len(quest.get("extras", ()))
        ticked = memory.setdefault("extras", {})[quest["id"]] = max(0, min(count, total))
        if ticked < total:
            memory["after"] = quest["id"]       # also a tick taken back
        elif memory.get("after") == quest["id"]:
            memory.pop("after")

    def hold(self, running, progress, events, memory):
        """A quest finished while you were on it stays until its optional steps are ticked. running: the id of the one
        you were on. Returns the quest to stay on for them, else None: also while another expansion or nation is followed."""
        quest = self.by_id.get(running)
        if quest and quest.get("extras") and memory.get("after") != running and self.extras_ticked(quest, memory) < len(quest["extras"]) \
                and self.step(quest, progress, events, memory["manual"].get(running, 0), memory["undone"].get(running, ()))[0] == len(quest["steps"]):
            memory["after"] = running
            if memory.get("quest") == running:
                memory["quest"] = None
        held = self.by_id.get(memory.get("after"))
        if held and (memory.get("expansion") not in (None, self.expansion(held)) or self.theirs(held, progress.get("quests", {}))):
            return None
        return held

    # Travel

    def map_of(self, zone, at, height):
        """Which map of its zone a teleporter or exit is on; None when there is none, or the ground doesn't say."""
        maps = self.zones.get(zone, [])
        if len(maps) < 2:
            return 0 if maps else None
        key = zone, *at, height
        if key not in self.known:
            number = self.floor(*key)
            self.known[key] = self.floor(zone, *at, height - LIFT) if number is None else number
        return self.known[key]

    def cell(self, zone, at, height):
        """Map square of a teleporter or exit, with the map in zones that have more. "" when not known."""
        number = self.map_of(zone, at, height)
        square = "" if number is None else cell_name(*to_map(self.zones[zone][number], *at))
        return f"{square} (map {number + 1})" if square and len(self.zones[zone]) > 1 else square

    def place(self, zone, at, height, label):
        """A teleporter or exit as a spot to walk to, None when its map is not known."""
        if not self.cell(zone, at, height):
            return None
        number = self.map_of(zone, at, height)
        # The height tells floors apart, so it only counts where there are more.
        world = [*at, height] if len(self.zones[zone]) > 1 else list(at)
        return {"at": to_map(self.zones[zone][number], *at), "world": world, "map": number, "label": label}

    def reaches(self, zone, start, goal):
        """Can you walk between two points (x, north) of a zone, without leaving it? True when we don't know better."""
        roads = self.roads.get(zone)
        return roads is None or roads.reaches(tuple(start), tuple(goal))

    def spot_at(self, zone, node, label):
        """A place on the map to walk to."""
        return self.place(zone, self.ways.nodes[node][1:], self.ways.heights[node], label)

    def claim_name(self, p):
        name = f"Telepoint ({p['label']})" if p["kind"] == "spell" else f"{KINDS[p['kind']][1]} {p.get('label', '')}".strip()
        cell = self.cell(p["zone"], p["at"], p["z"])
        return f"{name}, {cell}" if cell else name

    def claim_spot(self, zone, name):
        """A teleporter to claim as a spot to walk to."""
        p = self.ways.points.get(name)
        if not p or p["zone"] != zone or p["kind"] not in CLAIM:
            return None
        return self.place(zone, p["at"], p["z"], self.claim_name(p))

    def to_claim(self, destination, progress, marks):
        """False when the route goes to a teleporter that is not missing any more. Other destinations stay."""
        zone, name = destination
        return name not in self.ways.points or any(p["id"] == name for p in self.ways.claimable(zone, progress, marks))

    def claims(self, zone, progress, marks, destination=None, shown=0):
        """Teleporters to claim in this zone, for the warning and the map. shown: the map to mark them on; those on another map have no mark."""
        out = []
        for p in self.ways.claimable(zone, progress, marks):
            spot = self.claim_spot(zone, p["id"])
            # The add-on sees a new gate crystal at once; the rest may wait for a zone change, so the player can say it.
            out.append({"id": p["own"], "name": self.claim_name(p), "how": CLAIM[p["kind"]], "at": spot["at"] if spot and spot["map"] == shown else None, "mark": p["kind"] != "spell",
                        "to": [zone, p["id"]] if spot else None, "going": bool(destination) and tuple(destination) == (zone, p["id"])})
        return out

    # Collecting missing teleporters

    def tour_page(self, choice, stops, plan, progress, marks):
        """The page of the fastest missing teleports route. stops: all that are missing, of every kind. plan: rows and lost, or None while planning."""
        names = {"spell": "Telepoints"}
        more = {"maw": " Only from the past.", "waypoint": " You need the geomagnetron first." if self.collector.needs_geomagnetron(progress) else ""}
        def row(p, seconds=None):
            return {"id": p["id"], "name": self.ways.title(p), "kind": "Telepoint" if p["kind"] == "spell" else KINDS[p["kind"]][1],
                    "time": "" if seconds is None else duration(seconds)}
        rows, lost = plan or ([], [])
        return {
            "on": choice["on"], "busy": plan is None, "total": duration(sum(s for _, s in rows)),
            "kinds": [{"kind": k, "name": names.get(k, KINDS[k][0]), "how": CLAIM[k] + more.get(k, ""), "on": k in choice["kinds"],
                       "missing": sum(p["kind"] == k for p in stops), "unknown": self.collector.unknown((k,), progress, marks)} for k in CLAIM],
            "rows": [row(*r) for r in rows], "lost": [row(p) | {"why": self.locked(p["zone"], progress)} for p in lost],
            "skipped": [row(p) for p in stops if p["kind"] in choice["kinds"] and p["id"] in choice["skip"]]}

    def tour_stop(self, plan):
        """What the main page says about the route: the next stop, and what is left."""
        rows, lost = plan or ([], [])
        if not rows:
            text = "Planning the route…" if plan is None else f"No known way to the last {len(lost)}." if lost else "Nothing left to claim, as far as the game has told."
            return {"text": text, "next": "", "to": None}
        p = rows[0][0]
        return {"text": f"{len(rows)} left, about {duration(sum(s for _, s in rows))}", "next": f"Next: {self.claim_name(p)} in {self.name(p['zone'])}. {CLAIM[p['kind']]}",
                "id": p["id"], "own": p["own"], "mark": p["kind"] != "spell", "to": (p["zone"], p["id"] if self.claim_spot(p["zone"], p["id"]) else None)}

    def travel(self, zone, goal, position, spot, progress, marks, ways=None):
        start = (zone, position.get("x"), position.get("y"))
        out, warp = [], (self.ways.warp(progress) or ("Warp",))[0]
        for way in ways or self.ways.options(start, (goal, *(spot["world"][:2] if spot else (None, None))), progress, marks):
            lines, target, names, came = [], None, [], None
            for number, (node, kind, point, to) in enumerate(way["legs"]):
                here, there = zone if node == "start" else self.ways.nodes[node][0], self.ways.nodes[to][0]
                place = "" if node == "start" else self.cell(here, self.ways.nodes[node][1:], self.ways.heights[node])
                spot_text, arrive = f" at {place}" if place else "", self.cell(there, self.ways.nodes[to][1:], self.ways.heights[to])
                arrive = f", {arrive}" if arrive else ""
                if kind == "line":
                    sign = point["name"] if point else "Exit"
                    hint = next((h["text"] for h in self.hints if (h["from"], h["to"]) == (here, there) and h.get("after", came) == came), "")
                    text = f"{sign if point else 'exit'}{spot_text} to {self.name(there)}. {hint}".strip()
                elif kind == "ship":
                    sign = f"{point['name']} to {self.name(there)}"
                    text = f"{point['name'].lower()}{spot_text} to {self.name(there)}, about {half_up((point['wait'] + point['ride']) / 60)} min with waiting."
                elif kind == "maw":
                    sign = "Cavernous Maw"
                    text = f"Cavernous Maw{spot_text} to {self.name(there)}."
                elif kind in ("spell", WARP):
                    sign = point["label"] if kind == "spell" else warp
                    text = f"{sign} to {self.name(there)}{arrive}."
                else:
                    sign = self.ways.signs.get(node, KINDS[kind][1])
                    label = f" {point['label']}" if point.get("label") else ""
                    region = self.ways.region(kind, there)
                    if kind in MENU_PATH:
                        # What to pick in the menu, in order: region, then place.
                        choose = path = (f" > {region}" if region else "") + f" > {self.name(there)}{label}"
                    else:
                        choose = f", choose {self.name(there)}{label}" + (f", under {region}" if region else "")
                    text = f"{sign}{spot_text}{choose}. You arrive{' at' + arrive[1:] if arrive else ''}."
                    text = text.replace("You arrive.", "").strip()
                if number == 0 and node != "start":
                    to_zone = "" if kind in ("line", "ship", "maw") else f" to {self.name(there)}"
                    target = self.spot_at(zone, node, f"{sign}{to_zone}, {place}")
                if kind != "line":
                    # A stop on the way is named, or it reads as if the teleporter goes straight to the goal.
                    stop = path if kind in MENU_PATH else f" to {self.name(there)}" if kind != "ship" and there != goal else ""
                    names.append((sign if kind in ("spell", WARP, "ship") else KINDS[kind][1]) + stop)
                came = here
                command = self.superwarp and superwarp(kind, point, there, self.name(there))
                lines.append([self.name(here), text[0].upper() + text[1:], *([command] if command else [])])
            minutes = max(1, half_up(way["seconds"] / 60))
            unsure = way["unsure"]
            out.append({
                "id": way["id"], "name": ", then ".join(names) or way.get("name", "On foot"), "note": f"About {minutes} min",
                "cost": self.ways.cost(way["legs"], progress), "legs": lines, "target": target,
                "ask": unsure and {"id": unsure["own"], "name": f"{KINDS[unsure['kind']][1]}: {self.ways.title(unsure)}".removeprefix(": "),
                                   "check": self.ways.check(unsure)}})
        return out

    def warp_wait(self, start, goal, progress, marks, options):
        """(for the home point hint, for under the ways): what to say while the ring or cudgel is on cooldown."""
        wait = self.ways.cooldown(progress)
        if not wait or WARP in marks.get("unused", ()):
            return "", ""
        name, item, seconds = wait
        again = f"{name}: ready again in {duration(math.ceil(seconds / 60) * 60)}"
        if marks.get(WARP) not in self.ways.arrive:
            return f"{again}, but the app doesn't know your home point.", ""
        with_it = progress | {"warps": {item: 0}}
        ready = self.ways.options(start, goal, with_it, marks)
        if not ready or all(kind != WARP for _, kind, _, _ in ready[0]["legs"]):
            return "", ""           # warping wouldn't be the way to go: nothing to wait for
        then = f"{duration(ready[0]['seconds'])}, {self.ways.cost(ready[0]['legs'], with_it)}"
        now = options and f"{options[0]['note'].removeprefix('About ')}, {options[0]['cost']}"
        if then == now:
            return "", ""           # as long and as dear either way
        return "", f"{again}. With it the trip takes about {then}" + (f"; the way above about {now}." if now else ".")

    def marker_spot(self, zone, number, px, py, height=None):
        """The player's own marker, placed at px, py of one of the zone's maps. height: of the ground there, which tells
        floors apart; None when not known."""
        _, scale, dx, dy, _ = self.zones[zone][number]
        world = [(px + dx) / scale, -(py + dy) / scale]
        if len(self.zones[zone]) > 1:
            world.append(0 if height is None else height)
        cell = cell_name(px, py)
        return {"zone": zone, "map": number, "at": [px, py], "world": world, "label": f"your marker, {cell}" if cell else "your marker"}

    def spot(self, zone, name):
        if name == MARKER:
            return self.marker if self.marker and self.marker["zone"] == zone else None
        return self.places.get(str(zone), {}).get("spots", {}).get(name) or self.claim_spot(zone, name) or (self.search.spot(zone, name) if name and ":" in name else None)

    def goal(self, step, zone, position, progress, marks):
        """(zone, spot name) of a step. With more places to choose from: this zone, or else the quickest to reach."""
        places = step.get("places") or [[step.get("zone"), step.get("spot")]]
        if len(places) == 1 or not zone:
            return places[0]
        start = (zone, position.get("x"), position.get("y"))

        def seconds(place):
            spot = self.spot(*place)
            ways = self.ways.options(start, (place[0], *(spot["world"][:2] if spot else (None, None))), progress, marks)
            return ways[0]["seconds"] + (UNSURE if ways[0]["unsure"] else 0) if ways else math.inf
        def near(place):
            spot = self.spot(*place)
            return place[0] == zone and (not spot or self.reaches(zone, start[1:], spot["world"][:2]))
        return next((p for p in places if near(p)), None) or min(places, key=seconds)

    def sold(self, item):
        """Where an item or a map is got: [(zone, spot name, note)], empty when not known.
        AUCTION before an item's name: the Auction House, though an NPC sells it too."""
        if item.startswith(AUCTION):
            return self.counters if item.removeprefix(AUCTION) in self.either else []
        return self.sellers.get(item) or self.map_sources.get(item.lower(), [])

    def seller(self, item, zone, position, progress, marks):
        """(zone, spot name, note) of where an item or a map is got that is quickest to reach from here."""
        key = item, zone, sorted(marks.items()), progress.get("character"), progress.get("teleports")
        if not self.bought or self.bought[0] != key:
            found = self.sold(item)
            best = self.goal({"places": [r[:2] for r in found]}, zone, position, progress, marks)
            self.bought = key, next(r for r in found if list(r[:2]) == list(best))
        return self.bought[1]

    def cutscene_minutes(self, step):
        """How long a step's cutscene takes: its dialog at your speed, else 200 words a minute, and its pauses. 0 when
        not known. Any of them may be the one that plays, so the longest.
        A list in "cutscene" is scenes that play one after the other: those count together."""
        runs = [[test["event"]] for test in step.get("done", []) if "event" in test]
        runs += [scenes(step)] if "cutscene" in step else []
        speed = self.speed or 200

        def minutes(event):
            words, pause = self.dialog(*map(int, event.split(":"))) or (0, 0)
            return words / speed + pause / 60
        return max((sum(map(minutes, run)) for run in runs), default=0)

    def bring_row(self, entry, progress, bags):
        found = brought(entry, progress, bags)
        name = found.pop("have", entry["name"])
        return {"name": name, "either": bool(entry.get("either")), "url": self.links.get(name) or url(name),
                "several": entry.get("several") or "", "any": entry.get("any", "")} | found

    def signs(self, quest, current, done, zone, progress, bags, times, now):
        """The signs beside each step: another zone than the step before (the step you are on: than the one you are in),
        a battle, something to bring, a wait, and how long the cutscene takes."""
        out, before = [], None
        for i, step in enumerate(quest["steps"]):
            came = zone if i == current and zone else before
            if "zone" in step or "places" in step:
                before = step.get("zone")
            found = {"travel": bool(came and step.get("zone") and step["zone"] != came), "fight": bool(step.get("fight"))}
            if minutes := self.cutscene_minutes(step):
                found["time"] = "<1 min" if minutes < 0.75 else f"{max(1, int(minutes + 0.5))} min"
            if i not in done:       # what is behind you needs nothing more
                asked = [b for b in quest.get("bring", []) if b["until"] == i]
                if asked:
                    ready = [brought(b, progress, bags)["ready"] for b in asked]
                    found["bag"] = "ready" if (any if any(b.get("either") for b in asked) else all)(ready) else "bag"
                if "wait" in step and not self.dawned(quest, i, times, now):
                    wait = step["wait"]
                    found["wait"] = f"{wait['from']}:00" if "from" in wait else "game day" if wait["day"] == "game" else "real day"
            out.append({key: value for key, value in found.items() if value})
        return out

    def quote(self, quest, number):
        """BG Wiki's words for a step, with what its licence asks to show. None when there are none."""
        page = self.wiki.get(quest["id"])
        text = page["steps"][number] if page and number < len(page["steps"]) else ""
        return {"text": text, "page": page["page"], "url": url(page["page"]), "changed": page["changed"], "licence": self.licence} if text else None

    # Waiting for a new day

    def wait_key(self, quest, number):
        """What starts the wait of a step: a quest, or the step before it."""
        return quest["steps"][number]["wait"].get("after") or f"{quest['id']}:{number - 1}"

    def time_waits(self, times, progress, events, manual, undone, now, written=None):
        """Keeps in times when the start of each wait was first seen done. Returns whether it changed.
        Seen later than it happened only makes the app say later that a new day has started, never too soon.
        written: when the game last wrote the progress, which proves a finished quest earlier than now."""
        if not progress.get("quests"):
            return False        # nothing from the game yet
        before = dict(times)
        for quest in self.quests:
            for number, step in enumerate(quest["steps"]):
                if "wait" not in step or "from" in step["wait"]:        # hours have no start to keep
                    continue
                key = self.wait_key(quest, number)
                if "after" in step["wait"]:
                    if key not in times and self.completed(self.by_id[key], progress):
                        times[key] = min(now, written or now)
                elif self.step(quest, progress, events, manual.get(quest["id"], 0), undone.get(quest["id"], ()))[0] >= number:
                    times.setdefault(key, now)      # ticked in the app too, so the file's time says nothing
                else:
                    times.pop(key, None)        # the tick was taken back
        return times != before

    def timer(self, kept, quest, number, position, now):
        """The run against the clock you are in, to keep: {"step": "quest:number", "minutes", "start": seconds since 1970},
        None when you are in none. It starts when you are first seen inside and ends when you are out again."""
        zone = position.get("zone")
        if not zone or position.get("logged_in") is False:
            return kept         # between zones

        def inside(key):
            name, _, index = key.partition(":")
            steps = self.by_id[name]["steps"] if name in self.by_id else []
            limit = steps[int(index)].get("timer") if int(index) < len(steps) else None
            if limit and zone == limit["zone"] and (not limit.get("battlefield") or position.get("battlefield")):
                return limit

        if kept and inside(kept["step"]):
            return kept
        key = f"{quest['id']}:{number}"
        if limit := inside(key):
            return {"step": key, "minutes": limit["minutes"], "start": int(now)}

    def dawned(self, quest, number, times, now):
        """Whether the new day a step waited for has started; for hours, whether it is within them now."""
        wait = quest["steps"][number]["wait"]
        if "from" in wait:
            return game_hours(wait["from"], wait["to"], now)[0]
        since = times.get(self.wait_key(quest, number))
        return since is not None and day_passed(wait["day"], since, now)

    def waits_for(self, quest, times, now):
        """The kind of day the quest still waits for, "" when none."""
        return next((s["wait"]["day"] for i, s in enumerate(quest["steps"]) if "day" in s.get("wait", ()) and not self.dawned(quest, i, times, now)), "")

    def due(self, quest, number, times, now, told=None):
        """(when, title, text) of the notification for a step still waiting for a new day or for its hours, else None.
        told: the step whose hours were told before: those are told once, a game night comes back every hour."""
        wait = quest["steps"][number].get("wait") if number < len(quest["steps"]) else None
        if wait and "from" in wait:
            open_now, left = game_hours(wait["from"], wait["to"], now)
            if open_now or told == f"{quest['id']}:{number}":
                return None
            at = hour(wait["from"])
            return math.ceil(now + left - 0.01), f"It is {at} in the game", f"You can continue {quest['name']}."
        since = wait and times.get(self.wait_key(quest, number))
        if since is None or self.dawned(quest, number, times, now):
            return None
        text = f"You can continue {quest['name']}." + (" Change zones first." if wait.get("zone") else "")
        return next_day(wait["day"], since), "A new day has dawned", text

    def wait(self, quest, number, times, now):
        """The warning for a step that needs a new day, or that it has started. None when the step needs none."""
        wait = quest["steps"][number].get("wait") if number < len(quest["steps"]) else None
        if not wait:
            return None
        if "from" in wait:
            open_now, left = game_hours(wait["from"], wait["to"], now)
            change = hour(wait["to" if open_now else "from"])
            text = f"It is {vana_time(now)} in the game. {change} comes in {math.ceil(left / 60)} min."
            if open_now:
                return {"dawned": True, "head": f"You can do this now, until {change}.", "text": text}
            return {"head": f"Wait until {change}", "text": text}
        name, _, length = DAYS[wait["day"]]
        if self.dawned(quest, number, times, now):
            return {"dawned": True, "head": "A new day has dawned, you can continue your hard work.",
                    "text": "Change zones first, if you haven't since the wait began." if wait.get("zone") else ""}
        since = f"finishing {self.by_id[wait['after']]['name']}" if "after" in wait else "the step before this one"
        return {"head": f"Needs a new {name}" + (" and a zone change" if wait.get("zone") else ""),
                "text": f"Counted from {since}. The next {name} starts in {until(wait['day'], now)}. {length}"}

    def ahead(self, quest, current, progress):
        """Waits still to come: in later steps of this quest, and in the next quest to do, if it counts from finishing this one."""
        def need(wait):
            if "from" in wait:
                return f"the hours {hour(wait['from'])} to {hour(wait['to'])}"
            return f"a new {DAYS[wait['day']][0]}" + (" and a zone change" if wait.get("zone") else "")
        out = [f"step {i + 1} needs {need(s['wait'])}" for i, s in enumerate(quest["steps"]) if i > current and "wait" in s]
        known = {}
        after = next((q for q in self.quests if q["order"] > quest["order"] and not self.other_campaign(q)
                      and not self.passed(q, progress, known)), None)
        out += [f"after this quest, {after['name']} needs {need(s['wait'])}" for s in (after["steps"] if after else ())
                if s.get("wait", {}).get("after") == quest["id"]]
        return f"Wait ahead: {'; '.join(out)}." if out else ""

    def talk(self, step, position, progress=None, bags=None):
        """(who the step says to talk to, the one of them you are talking to now). route: [link name, number] of the way there."""
        zone, out, talking = step.get("zone"), [], None
        for entry in step.get("talk", ()):
            spot = self.spot(zone, entry["spot"])
            if not spot:        # no map of the zone
                continue
            label = spot["label"]
            name = label.split(",")[0]
            number = next((i for i, to in enumerate(self.routes.get(name, [])) if tuple(to) == (zone, entry["spot"])), None)
            # Any one of these is what they take.
            needs = [{"name": need["name"], "url": self.links.get(need["name"]) or url(need["name"]), "count": need.get("count", 1)}
                     | {k: v for k, v in brought(need, progress or {}, bags).items() if k != "count"} for need in entry.get("needs", ())]
            one = {"name": name, "label": label, "gives": entry["gives"], "say": entry.get("say", []), "needs": needs,
                   "route": None if number is None else [name, number]}
            out.append(one)
            if one["say"] and position.get("talking") == name and position.get("zone") == zone:
                talking = one
        return out, talking

    def tally(self, step, progress):
        """The line about a count the game only tells in chat, which the add-on keeps."""
        tally = step.get("tally")
        if not tally:
            return None
        count = progress.get(tally["key"])
        if count is None:
            return f"{tally['name']}: not seen yet. The game tells the total in chat after the next one."
        return f"{tally['name']}: {count} of {tally['need']} needed." if count < tally["need"] else f"{tally['name']}: {count}, enough to hand in."

    def tallied(self, step, progress):
        """Whether that count is enough to hand in."""
        tally = step.get("tally")
        return bool(tally) and progress.get(tally["key"], 0) >= tally["need"]

    # Everything the window needs

    def view(self, position, progress, events=(), manual=0, option=None, number=None, marks=None, quest=None, destination=None, wording=None, undone=(), floor=None, now=None, times=None, peek=None, dangers=True, ticked=0, bags=None, icons=False, gathered=None, timer=None):
        """now: seconds since 1970, for the time until a new day; the clock when left out.
        floor: the map the player is on, None when not known. number: the map the player chose to look at.
        wording: "wiki" shows BG Wiki's words for the step where there are any; so does a step without text of its own.
        quest: id of the quest to show. None follows the story.
        destination: (zone, spot name, teleporter id or None) the player asked a route to, instead of the current step's.
        times: when the start of each wait was seen, see time_waits.
        peek: index of a step the player wants to read, instead of the current one. Progress stays as it is.
        ticked: how many of the quest's optional steps are ticked.
        destination can also be the name of an item: the route then leads to the seller that is quickest to reach.
        bags: the add-on's list of what is in every bag. icons: put signs beside each step.
        gathered: the gathering points seen in this zone, see gathering.listing.
        dangers: mark the Notorious Monsters and the monsters above your level on the map."""
        now, times = time.time() if now is None else now, times or {}
        picked, quest = quest, self.by_id.get(quest) or self.current(progress)
        zone = position.get("zone", 0)
        bought = item = None
        if isinstance(destination, str):
            there_zone, there_spot, note = self.seller(destination, zone, position, progress, marks or {})
            item = destination.removeprefix(AUCTION)
            there = self.destination_label(there_zone, there_spot)
            bought = f"{item} from the Auction House, {there}" if note == "Auction House" else f"{item} from {there}, {note}"
            destination = there_zone, there_spot
        maps = self.zones.get(zone, [])
        steps = quest["steps"]
        current, done = self.step(quest, progress, events, manual, undone)
        extras = quest.get("extras", [])
        ticked = min(ticked, len(extras))
        if destination or peek is None or peek == current or not 0 <= peek < len(steps):
            peek = None
        shown = current if peek is None else peek      # the step in view
        step = steps[shown] if shown < len(steps) else {}
        talk, talking = self.talk(step, position, progress, bags)      # before the step is swapped for a route of your own
        if not talking and current < len(steps):
            talking = self.talk(steps[current], position)[1]
        # Finished, and something optional left to do: its place is where the route goes.
        extra = extras[ticked] if current == len(steps) and peek is None and not destination and ticked < len(extras) else None
        if extra:
            step = extra
        if destination:
            label = bought or self.destination_label(*destination)
            there = self.spot(*destination) if destination[1] else None
            arrived = zone == destination[0] and not there
            step = {"zone": destination[0], "spot": destination[1], "text": "",
                    "head": f"You are in {label}" if arrived else f"Go to {there['label']}" if there and not bought else f"Go to {label}"}
        goal, spot = self.goal(step, zone, position, progress, marks or {})
        # Here already, or in a zone where the step has its own target.
        here = spot if zone == goal else step.get("from", {}).get(str(zone))
        target = self.spot(zone, here) if here else None
        # Some zones fall apart in areas: then the way leads through another zone.
        apart = target is not None and not self.reaches(zone, (position.get("x"), position.get("y")), target["world"][:2])
        if apart:
            here = target = None
        chosen = number if number is not None and number < len(maps) else floor if floor is not None else target.get("map", 0) if target else 0
        entry = maps[chosen] if maps else None
        me = None
        if entry and "x" in position:
            px, py = to_map(entry, position["x"], position["y"])
            me = {"at": (px, py), "turn": math.degrees(position.get("facing", 0)) + 90, "cell": cell_name(px, py)}
        cell = me["cell"] if me else ""
        if me and floor is not None and chosen != floor:       # looking at another floor
            me, cell = None, cell_name(*to_map(maps[floor], position["x"], position["y"]))

        level = next(iter(progress.get("jobs", {}).values()), None)     # the add-on writes the main job first
        counting = steps[current] if current < len(steps) else step     # the count is of the step you are on
        out = {
            "spots": pointed(step), "note": step.get("note", ""),       # for maps opened from a link
            "talk": talk, "talking": talking, "tally": self.tally(counting, progress),
            "tallied": self.tallied(counting, progress),
            "dangers": self.search.dangers(zone, level, chosen) if dangers and entry else [],
            "nation": {"original": self.home_of(progress), "wotg": self.campaign}.get(self.expansion(quest)),     # None: it plays no part
            "id": quest["id"], "picked": picked in self.by_id, "label": quest["label"], "wiki": url(quest.get("page", quest["name"])),
            "list": [{"id": q["id"], "name": f"{q['label']}: {q['name']}", "done": self.completed(q, progress),
                      "wait": self.waits_for(q, times, now),
                      "active": self.active(q, progress.get("quests", {})) is True} for q in self.quests
                     # One opened from a link stays in the list, also another nation's.
                     if self.expansion(q) == self.expansion(quest) and (q is quest or not self.other_campaign(q))],
            "expansions": self.expansions(quest, progress), "progressed": self.progressed(progress),
            "clock": vana_time(now), "timers": timers(now), "stats": stats(progress),
            "wait": None if destination else self.wait(quest, shown, times, now), "peek": peek,
            "timer": {"ends": timer["start"] + 60 * timer["minutes"], "minutes": timer["minutes"]} if timer else None, "ahead": self.ahead(quest, current, progress),
            "needs": [self.by_id[r]["name"] for r in quest.get("requires", []) if not self.passed(self.by_id[r], progress)]
            if current == 0 and ("mission" in quest or not self.active(quest, progress.get("quests", {}))) else [],
            "quest": quest["name"], "about": quest["about"], "zone": zone, "zoneName": self.name(zone) if zone else "",
            "maps": len(maps), "map": chosen, "me": me, "cell": cell, "target": None, "route": [], "eta": "", "guess": False, "box": None, "travel": None,
            "current": current, "undo": current > 0 and not self.completed(quest, progress), "destination": label if destination else "",
            # For an item's route: its page, and the other way of getting it when there are two.
            "bought": item and {"wiki": self.links.get(item) or url(item),
                                "other": item in self.either and ({"seller": item, "label": "Shop instead"} if note == "Auction House"
                                                                  else {"seller": AUCTION + item, "label": "Auction House instead"})},
            "steps": [{"title": s["title"], "note": s["note"], "spots": pointed(s),
                       "wait": "" if "wait" not in s or self.dawned(quest, i, times, now) else s["wait"].get("day", "hours"),
                       "state": "done" if i in done else "now" if i == current else "", "read": i == peek} for i, s in enumerate(steps)],
            "bring": [self.bring_row(b, progress, bags) for b in quest.get("bring", []) if current <= b["until"]],
            # Shown from the start, ticked only once the quest is finished.
            "extras": [{"title": e["title"], "text": e["text"], "spots": pointed(e),
                        "state": "done" if i < ticked else "now" if i == ticked and current == len(steps) else ""} for i, e in enumerate(extras)],
            "optional": extra["text"] if extra else "",
            "claims": self.claims(zone, progress, marks or {}, destination, chosen),
            "logKnown": self.active(quest, progress.get("quests", {})) is not None, "quote": None, "noQuote": False,
            "gathers": bool(step.get("scan")),
        }
        # A step that gathers marks the points seen around you, and how far you see them.
        found = (gathered or {}).get(step.get("scan", {}).get(str(zone)))
        out["scan"], out["range"] = [], 0
        if entry and step.get("scan", {}).get(str(zone)):
            out["scan"] = [{"at": to_map(entry, x, y), "live": live} for x, y, level, live in found or () if level in (None, chosen)]
            if me:
                out["range"] = abs(to_map(entry, RANGE, 0)[0] - to_map(entry, 0, 0)[0])
        if icons:
            out["steps"] = [s | {"signs": signs} for s, signs in zip(out["steps"], self.signs(quest, current, done, zone, progress, bags, times, now))]
        # Reading ahead: how long is left only counts once that step is reached.
        if peek is not None and out["wait"] and not out["wait"].get("dawned"):
            out["wait"]["text"] = ""
        # A stub without a place has nothing of its own to say: only BG Wiki's words are shown.
        if quest.get("stub"):
            out["steps"] = [s | {"note": ""} if s["note"] == "BG Wiki says what to do." else s for s in out["steps"]]
            if "zone" not in steps[0] and not destination:
                out["bare"] = not extras        # no list of one empty step
                if current < len(steps):
                    return out | {"head": "", "text": "", "quote": self.quote(quest, current)}
        finished = shown == len(steps) and not destination
        if finished:
            out |= {"head": "Quest complete", "bring": [], "quote": self.quote(quest, 0) if quest.get("stub") else None}       # a stub's is still there to read
            if not extra:
                return out | {"text": quest["finished"]}

        words = {"head": "Quest complete", "text": quest["finished"]} if finished else \
            step["after"] if "after" in step and step["after"]["event"] in events else step
        own = words["text"]
        # A step nobody has written yet ("stub") has only the wiki's words.
        if (wording == "wiki" or not own) and not destination and not finished:
            out["quote"] = self.quote(quest, shown)
            out["noQuote"] = not out["quote"]
            own = "" if out["quote"] else own
        out |= {"head": words["head"], "text": own}
        # The step says FastCS gets in its way, and the player has it: show how to unload it.
        # Both wordings count: BG Wiki's words may leave out what the step's own say.
        said = f"{words['text']} {out['quote']['text'] if out['quote'] else ''}"
        out["fastcs"] = self.fastcs and bool(re.search(r"fast ?cs", said, re.I))
        if minutes := self.cutscene_minutes(step):
            out["length"] = reading(minutes, quest.get("stub"), bool(self.speed))
        # A step can name only its zone: once there, there is nowhere to point.
        # A battle or timed run in a zone of its own: there you are where the step wants you.
        limit = step.get("timer", {})
        inside = limit.get("zone") == zone and not limit.get("battlefield")
        if not goal or not zone or destination and arrived or goal == zone and not spot or not destination and (step.get("battle") == zone or inside):
            return out
        via, stay = False, False        # a teleport to a place in this zone; one from where you stand
        if not here:
            aim = self.spot(goal, spot)
            options = self.travel(zone, goal, position, aim, progress, marks or {})
            option = next((i for i, o in enumerate(options) if o["id"] == option), 0)
            out["head"] = f"Go to {self.name(goal)}"
            round_trip = apart and goal == zone
            if bought:
                out["head"] = f"Go to {bought}"
            if finished:        # the words stay, the optional step below them says what the route is for
                out["head"] = f"Go to {self.name(goal)}"
            elif round_trip:
                out["head"] = words["head"]
                out["text"] = f"You can't walk there from this part of {self.name(zone)}: go round, as below. {own}".strip()
            elif destination:
                out["text"] = f"Then to {there['label']}." if there and not bought else ""
            else:
                out["text"] = f"{words['head']} there. {own}".strip() if options else own
            out["travel"] = {"to": self.spot(goal, spot)["label"] if round_trip else self.name(goal), "chosen": option,
                             "options": [{k: v for k, v in o.items() if k != "target"} for o in options],
                             "off": bool((marks or {}).get("unused")), "locked": "" if options else self.locked(goal, progress)}
            # A warp that is ready but leads to an unknown place can't be in the list.
            warp = (self.ways.warp(progress) if "warps" in progress and (marks or {}).get(WARP) not in self.ways.arrive
                    and WARP not in (marks or {}).get("unused", ()) else None)
            unknown = f"{warp[0]}: ready, but the app doesn't know your home point." if warp else ""
            cooling, wait = self.warp_wait((zone, position.get("x"), position.get("y")), (goal, *(aim["world"][:2] if aim else (None, None))),
                                           progress, marks or {}, out["travel"]["options"])
            out["travel"] |= {"warp": unknown or cooling, "wait": wait}
            target = options[option]["target"] if options else None
        elif goal == zone and (aim := self.spot(zone, here)) and (short := self.ways.shortcuts(
                (zone, position.get("x"), position.get("y")), (zone, *aim["world"][:2]), progress, marks or {})):
            # Already in the zone, but a teleport there beats going all the way yourself.
            options = self.travel(zone, zone, position, aim, progress, marks or {}, short)
            option = next((i for i, o in enumerate(options) if o["id"] == option), 0)
            out["travel"] = {"to": aim["label"], "chosen": option, "off": False, "warp": "", "wait": "",
                             "options": [{k: v for k, v in o.items() if k != "target"} for o in options]}
            if options[option]["target"]:
                target, via = options[option]["target"], True
            else:
                stay = bool(short[option]["legs"])
        if target and me and floor is not None and target.get("map", 0) != floor:
            # On another floor: the first part of the way, up to where it leaves this map.
            what = "It" if here and not via else target["label"].split(",")[0]
            out["text"] = f"{what} is on map {target.get('map', 0) + 1} of {len(maps)}; you are on map {floor + 1}. {out['text']}".strip()
            if zone in self.roads and "z" in position:
                way = self.roads[zone].route(tuple(position[k] for k in "xyz"), tuple(target["world"]))
                part = list(itertools.takewhile(lambda p: len(p) < 3 or self.floor(zone, *p) in (None, floor), way[1:-1]))
                out["route"] = [to_map(entry, *p[:2]) for p in way[:1] + part] if part else []
        if target and chosen == target.get("map", 0):
            goal_at = tuple(target["at"])
            out["target"] = {"at": goal_at, "label": target["label"]}
            out["box"] = square(goal_at)
            if me and not stay:
                here = tuple(position[k] for k in "xyz" if k in position)
                way = self.roads.get(zone, Roads()).route(here, tuple(target["world"]))
                out["route"] = [to_map(entry, *point[:2]) for point in way]
                out["guess"] = zone not in self.roads       # a straight line, because the ground here isn't known
        if out["route"]:        # to the end of the way, also where that is on another floor
            way = self.roads.get(zone, Roads()).route(tuple(position[k] for k in "xyz" if k in position), tuple(target["world"]))
            out["eta"] = eta(way, zone in MOUNTS, zone not in self.roads)
        return out

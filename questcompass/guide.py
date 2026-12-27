"""Turn what the game reports into what the window shows. No GUI code here."""
import heapq
import json
import math
from collections import deque
from pathlib import Path

from .gamemaps import cell_center, cell_name, to_map

PIXEL = 512 / 1400      # places.json uses maps of 1400x1400


def has_bit(quests, log, bit):
    """True or False, or None while the game has not sent this quest log."""
    flags = quests.get(str(log))
    return None if flags is None else bool(int(flags[bit // 8 * 2:bit // 8 * 2 + 2], 16) >> bit % 8 & 1)


def route(roads, start, goal):
    """Shortest way over the traced roads, entered at the point nearest to start."""
    edges, best = {}, None

    def link(a, b):
        edges.setdefault(a, {})[b] = edges.setdefault(b, {})[a] = math.dist(a, b)

    for road in roads:
        for a, b in zip(road, road[1:]):
            link(a, b)
            length = math.dist(a, b) ** 2
            t = ((start[0] - a[0]) * (b[0] - a[0]) + (start[1] - a[1]) * (b[1] - a[1])) / length if length else 0
            t = min(1, max(0, t))
            near = (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))
            if best is None or math.dist(start, near) < best[0]:
                best = math.dist(start, near), near, a, b
    if not best or goal not in edges or math.dist(start, goal) <= best[0]:
        return [start, goal]
    _, near, a, b = best
    if near not in (a, b):
        link(near, a)
        link(near, b)
    queue, done = [(0, near, None)], {}
    while queue:
        cost, point, previous = heapq.heappop(queue)
        if point in done:
            continue
        done[point] = previous
        if point == goal:
            path = [goal]
            while done[path[-1]] is not None:
                path.append(done[path[-1]])
            return [start] + path[::-1]
        for other, length in edges[point].items():
            if other not in done:
                heapq.heappush(queue, (cost + length, other, point))
    return [start, goal]


class Guide:
    def __init__(self, folder, zones, names):
        self.zones, self.names = zones, names
        places = json.loads((Path(folder) / "places.json").read_text(encoding="utf8"))
        self.places, self.exits, self.warps = places["zones"], places["exits"], places["warps"]
        for place in self.places.values():
            place["roads"] = [[(x * PIXEL, y * PIXEL) for x, y in road] for road in place["roads"]]
            for spot in place["spots"].values():
                spot["at"] = tuple(v * PIXEL for v in spot["at"])
        files = sorted(Path(folder).glob("*.json"))
        self.quests = [json.loads(f.read_text(encoding="utf8")) for f in files if f.name != "places.json"]

    def name(self, zone):
        return self.names.get(zone, f"Zone {zone}")

    # Progress

    def _met(self, quest, test, progress, events):
        logs, held = progress.get("quests", {}), progress.get("key_items", [])
        checks = {
            "active": lambda v: has_bit(logs, **quest["current"]) is True,
            "completed": lambda v: has_bit(logs, **quest["completed"]) is True,
            "key_item": lambda v: v in held,
            "not_key_item": lambda v: v not in held,
            "item": lambda v: progress.get("items", {}).get(str(v), 0) > 0,
            "event": lambda v: v in events,
        }
        return all(checks[key](value) for key, value in test.items())

    def step(self, quest, progress, events, manual=0):
        """Index of the current step; the number of steps when the quest is complete.
        manual: steps the player ticked by hand."""
        if self._met(quest, {"completed": True}, progress, events):
            return len(quest["steps"]), set(range(len(quest["steps"])))
        done = {i for i, s in enumerate(quest["steps"]) if any(self._met(quest, t, progress, events) for t in s["done"])}
        # A finished step proves the ones before it, except having an item, which can be ready early.
        proof = [i for i in done if not any("item" in t for t in quest["steps"][i]["done"])]
        done |= set(range(max(max(proof, default=-1) + 1, manual)))
        return next((i for i in range(len(quest["steps"])) if i not in done), len(quest["steps"])), done

    # Travel

    def walk(self, start, goal):
        """Zone exits to take on foot, or None if this way is not in places.json."""
        queue, seen = deque([(start, [])]), {start}
        while queue:
            zone, legs = queue.popleft()
            if zone == goal:
                return legs
            for leg in self.exits:
                if leg["from"] == zone and leg["to"] not in seen:
                    seen.add(leg["to"])
                    queue.append((leg["to"], legs + [leg]))
        return None

    def travel(self, zone, goal):
        options = []
        for warp in self.warps.get(str(goal), []):
            here = warp.get("spot") and self.places.get(str(zone), {}).get("spots", {}).get(warp["spot"])
            options.append({"name": warp["name"], "note": warp["note"], "cost": warp["cost"], "target": here or None})
        legs = self.walk(zone, goal)
        if legs:
            first = legs[0]
            if "spot" in first:
                target = self.places[str(zone)]["spots"][first["spot"]]
            else:
                target = {"at": cell_center(first["cell"]), "label": f"Exit, {first['cell']}"}
            lines = []
            for leg in legs:
                spot = leg.get("cell") or self.places[str(leg["from"])]["spots"][leg["spot"]]["label"].split(", ")[-1]
                way = f"{leg['way']}, exit" if "way" in leg and "." not in leg["way"] else "exit"
                extra = f". {leg['way'].split('. ', 1)[1]}." if "." in leg.get("way", "") else ""
                lines.append([self.name(leg["from"]), f"{way} at {spot} to {self.name(leg['to'])}{extra}"])
            count = f"{len(legs)} zone line{'s' if len(legs) > 1 else ''}."
            option = {"name": "Walk or ride", "note": count, "cost": "Free", "target": target, "legs": lines}
            options.insert(0 if len(legs) == 1 else len(options), option)
        return options

    # Everything the window needs

    def view(self, position, progress, events=(), manual=0, option=0, number=None):
        quest = self.quests[0]
        zone = position.get("zone", 0)
        maps = self.zones.get(zone, [])
        chosen = number if number is not None and number < len(maps) else 0
        entry = maps[chosen] if maps else None
        me = None
        if entry and "x" in position:
            px, py = to_map(entry, position["x"], position["y"])
            me = {"at": (px, py), "turn": math.degrees(position.get("facing", 0)) + 90, "cell": cell_name(px, py)}

        steps = quest["steps"]
        current, done = self.step(quest, progress, events, manual)
        out = {
            "quest": quest["name"], "about": quest["about"], "zone": zone, "zoneName": self.name(zone) if zone else "",
            "maps": len(maps), "map": chosen, "me": me, "target": None, "route": [], "box": None, "travel": None,
            "current": current, "manual": manual,
            "steps": [{"title": s["title"], "note": s["note"],
                       "state": "done" if i in done else "now" if i == current else ""} for i, s in enumerate(steps)],
            "bring": [{"name": b["name"], "count": progress.get("items", {}).get(str(b["item"]), 0)} for b in quest["bring"] if current <= b["until"]],
            "logKnown": has_bit(progress.get("quests", {}), **quest["current"]) is not None,
        }
        if current == len(steps):
            return out | {"head": "Quest complete", "text": quest["finished"], "bring": []}

        step = steps[current]
        words = step["after"] if "after" in step and step["after"]["event"] in events else step
        out |= {"head": words["head"], "text": words["text"]}
        goal, target = step.get("zone"), None
        if not goal or not zone:
            return out
        spots = self.places.get(str(zone), {}).get("spots", {})
        if zone == goal or str(zone) in step.get("from", {}):
            target = spots.get(step.get("from", {}).get(str(zone), step["spot"]))
        else:
            options = self.travel(zone, goal)
            option = min(option, max(0, len(options) - 1))
            out["head"] = f"Go to {self.name(goal)}"
            out["text"] = f"{words['head']} there. " + words["text"] if options else words["text"]
            out["travel"] = {"to": self.name(goal), "chosen": option,
                             "options": [{k: v for k, v in o.items() if k != "target"} for o in options]}
            target = options[option]["target"] if options else None
        if target and chosen == 0:
            goal_at = tuple(target["at"])
            column, row = int((goal_at[0] - 16) // 32), int((goal_at[1] - 16) // 32)
            out["target"] = {"at": goal_at, "label": target["label"]}
            out["box"] = (16 + column * 32, 16 + row * 32)
            if me:
                out["route"] = route(self.places.get(str(zone), {}).get("roads", []), me["at"], goal_at)
        return out

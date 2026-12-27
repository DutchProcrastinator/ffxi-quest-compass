#!/usr/bin/env python3
"""Make quests/roads.json, walkable lines for the map, and quests/walks.json, how far apart places are on foot, from the
navigation meshes LandSandBoat uses.

  git clone --depth 1 --filter=blob:none --no-checkout https://github.com/LandSandBoat/xiNavmeshes.git FOLDER
  cd FOLDER; git checkout HEAD -- 'North_Gustaberg_[[]S].nav' ...     (or everything, 610 MB)
  python3 -I tools/build_roads.py FOLDER [zone number ...]

It covers every zone in NAMES, or only the zones given; the others keep what they have. The meshes
(GPL-2.0) stay out of this repository. They are Recast/Detour tile sets: convex polygons with links to their neighbours.
In them the axes are x, height (up) and minus north; the game counts height downwards.

How: a short path to every target in the zone, from points all over the walkable ground. A path
is drawn to lines that are there already, so that a small network remains. Links that drop off a ledge are left out.
The distances are those of the shortest paths themselves, not of the lines, from every place you can arrive at.
"""
import heapq
import json
import math
import struct
import sys
import time
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NONE, DISABLED, LEDGE = 0xFFFFFFFF, 0x10, 1.05      # no link; polygon switched off; higher than this is a drop
STRETCH = 1.2           # a route may be this much longer than the shortest one
DETOUR = 1.08           # how wide the search for lines to join is
# (grid between start points, longest straight line to the network, how far a line may be simplified) in yalms
FIELD, TOWN = (60, 60, 6), (12, 14, 1)
SNAP = 12               # a target on a loose bit of ground belongs to the main ground when that is this near
SEAM = 1.7              # parts of a mesh this near each other touch in the game
TOWN_SIZE = 700         # a zone smaller than this counts as a town
# What the meshes lack: (from, to, one way?), as x, north, height down.
JOINS = {
    82: [((155, 20), (201, 20), True), ((185, -305), (231, -305), True), ((257, -527), (318, -527), True)],      # bridges over the river, one way
    83: [((99.8, -485.8, -46.8), (102.2, -485.6, -41.8), True)],            # the drop before the exit to Rolanberry Fields [S]
    175: [((180, -100, -30), (180, -100, -0.6), True)],                     # the middle hole in the southern room, G-9
    237: [((-60.5, 12, 0), (-51.5, 12, -10), False), ((-60.5, -12, 0), (-51.5, -12, -10), False)]}      # the two lifts
# Walls and closed gates the meshes lack: lines of (x, north) that can't be crossed on foot. They reach past the walkable ground.
# A zone listed here gets its walls in roads.json too, and the guide then goes round by another zone where it must.
WALLS = {
    82: [       # three parts, from player-made maps: north-east, west, and east of the river with East Ronfaure
        [(29, 640), (21, 550), (11, 435), (52, 358), (106, 297), (152, 256)],                           # the lake and I-6
        [(206, 154), (234, 123), (326, 31), (357, 0)], [(313, 215), (349, 179), (426, 102), (472, 56)],     # J-7, K-7
        [(75, 77), (119, 84), (165, 82), (175, 26), (175, -77), (144, -154), (144, -218), (206, -307), (239, -410), (280, -471), (295, -532), (308, -589)],   # the river
        [(27, 205), (27, 115)],                                                                         # the locked gate at H-7
        [(247, -90), (211, -143)], [(-188, 294), (-188, 192)], [(-27, -133), (16, -179), (96, -261), (126, -287)], [(-611, -384), (-611, -499)]]}
NAMES = {               # file names of the zones; the add-on's zone names with _ for spaces and without '
    80: "Southern_San_dOria_[S]", 81: "East_Ronfaure_[S]", 82: "Jugner_Forest_[S]", 83: "Vunkerl_Inlet_[S]", 84: "Batallia_Downs_[S]",
    85: "La_Vaule_[S]", 87: "Bastok_Markets_[S]", 88: "North_Gustaberg_[S]", 89: "Grauberg_[S]", 90: "Pashhow_Marshlands_[S]",
    91: "Rolanberry_Fields_[S]", 98: "Sauromugue_Champaign_[S]", 104: "Jugner_Forest", 105: "Batallia_Downs", 110: "Rolanberry_Fields",
    120: "Sauromugue_Champaign", 137: "Xarcabard_[S]", 175: "The_Eldieme_Necropolis_[S]", 230: "Southern_San_dOria", 237: "Metalworks", 244: "Upper_Jeuno"}


def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def lerp(a, b, t):
    return tuple(p + (q - p) * t for p, q in zip(a, b))


def meet(a, b, c, d):
    """Do two line pieces cross?"""
    return cross(a, b, c) * cross(a, b, d) < 0 and cross(c, d, a) * cross(c, d, b) < 0


class Mesh:
    """Polygons as lists of (x, north, height down), and per polygon the portals to its neighbours."""
    def __init__(self, data):
        magic, version, tiles = struct.unpack_from("<3i", data)
        if (magic, version) != (0x4D534554, 1):
            raise ValueError("not a mesh set of version 1")
        self.shut = lambda ref, other: False        # is there a wall between two polygons?
        self.polygons, self.portals, links, steps = {}, defaultdict(list), [], []
        at = 40
        for _ in range(tiles):
            base, size = struct.unpack_from("<Ii", data, at)
            head = struct.unpack_from("<15i", data, at + 8)
            if head[0] != 0x444E4156 or head[1] != 7:
                raise ValueError("unknown tile format")
            polys, vertices, link_count, details, detail_vertices, detail_triangles, tree, offs = head[6:14]
            place = at + 108
            at += 8 + size
            points = [(x, -z, -y) for x, y, z in struct.iter_unpack("<3f", data[place:place + 12 * vertices])]
            place += 12 * vertices
            table = list(struct.iter_unpack("<I6H6HHBB", data[place:place + 32 * polys]))
            place += 32 * polys
            linked = list(struct.iter_unpack("<IIBBBB", data[place:place + 12 * link_count]))
            place += 12 * (link_count + details + detail_vertices) + 4 * detail_triangles + 16 * tree
            low = {c[7] for c in struct.iter_unpack("<7fHBBI", data[place:place + 36 * offs]) if abs(c[1] - c[4]) <= LEDGE}
            for number, poly in enumerate(table):
                ref, corners = base | number, [points[i] for i in poly[1:1 + poly[14]]]
                if poly[13] & DISABLED:
                    continue
                found, link = [], poly[0]
                while link != NONE:
                    found.append(linked[link])
                    link = linked[link][1]
                if poly[15] >> 6:
                    if number in low:       # joins two surfaces that meet, but don't share an edge
                        steps.append([(corners[f[2]], f[0]) for f in found if f[2] < 2])
                    continue
                self.polygons[ref] = corners
                for other, _, edge, side, start, end in found:
                    if edge < len(corners):
                        a, b = corners[edge], corners[(edge + 1) % len(corners)]
                        links.append((ref, other, a, b) if side == 0xFF else (ref, other, lerp(a, b, start / 255), lerp(a, b, end / 255)))
        if not links:
            raise ValueError("the mesh was saved without links")
        for ref, other, a, b in links:
            if other in self.polygons:
                self.portals[ref].append((other, a, b))
        self.steps = [ends for ends in steps if len(ends) == 2 and all(ref in self.polygons for _, ref in ends)]
        self.cells = defaultdict(list)
        for ref, corners in self.polygons.items():
            xs, ys = [c[0] for c in corners], [c[1] for c in corners]
            for i in range(int(min(xs) // 16), int(max(xs) // 16) + 1):
                for j in range(int(min(ys) // 16), int(max(ys) // 16) + 1):
                    self.cells[i, j].append(ref)

    def cut(self, walls):
        """Close the ways through walls. A polygon belongs to the side its middle is on."""
        if not walls:
            return
        lines = [pair for wall in walls for pair in zip(wall, wall[1:])]
        middle = {ref: tuple(sum(c[k] for c in corners) / len(corners) for k in (0, 1)) for ref, corners in self.polygons.items()}

        def shut(ref, other):
            return any(meet(middle[ref], middle[other], *line) for line in lines)
        self.shut = shut
        for ref in self.portals:
            self.portals[ref] = [p for p in self.portals[ref] if not shut(ref, p[0])]
        self.steps = [ends for ends in self.steps if not shut(ends[0][1], ends[1][1])]

    def nearest(self, point, allowed=None):
        """(distance, polygon, position) of the walkable spot nearest to a point of 2 or 3 numbers."""
        best = (math.inf, None, None)
        i, j = int(point[0] // 16), int(point[1] // 16)
        for reach in range(0, 5):
            for ref in {r for a in range(i - reach, i + reach + 1) for b in range(j - reach, j + reach + 1) for r in self.cells.get((a, b), ())}:
                if allowed is not None and ref not in allowed:
                    continue
                spot = self.closest(ref, point)
                far = math.dist(spot[:2], point[:2]) + (abs(spot[2] - point[2]) if len(point) > 2 else 0)
                if far < best[0]:
                    best = far, ref, spot
            if best[0] <= 16 * reach:
                break
        return best

    def closest(self, ref, point):
        corners = self.polygons[ref]
        signs = [cross(a, b, point) for a, b in zip(corners, corners[1:] + corners[:1])]
        if all(s >= 0 for s in signs) or all(s <= 0 for s in signs):
            a = corners[0]
            for b, c in zip(corners[1:], corners[2:]):
                area = cross(a, b, c)
                if area:
                    u, v = cross(a, point, c) / area, cross(a, b, point) / area
                    if u >= -1e-6 and v >= -1e-6 and u + v <= 1 + 1e-6:
                        return point[0], point[1], a[2] + u * (b[2] - a[2]) + v * (c[2] - a[2])
        return min((on_line(a, b, point) for a, b in zip(corners, corners[1:] + corners[:1])), key=lambda p: math.dist(p[:2], point[:2]))

    def clear(self, refs, start, goal, height=3):
        """Can you walk in a straight line? refs: the polygons start can be on."""
        for ref in refs:
            here, last = ref, None
            for _ in range(400):
                spot = self.inside(here, goal)
                if spot is not None:
                    if abs(spot - goal[2]) < height:
                        return True
                    break
                step = None
                for other, a, b in self.portals[here]:
                    if other == last:
                        continue
                    along = cross(start, goal, a), cross(start, goal, b)
                    if along[0] * along[1] > 1e-9 or along[0] == along[1]:
                        continue
                    hit = lerp(a, b, along[0] / (along[0] - along[1]))
                    far = (hit[0] - start[0]) * (goal[0] - start[0]) + (hit[1] - start[1]) * (goal[1] - start[1])
                    if far >= -1e-6 and (step is None or far > step[0]):
                        step = far, other
                if step is None:
                    break
                last, here = here, step[1]
        return False

    def inside(self, ref, point):
        """Height of the polygon at this point, or None when the point is outside."""
        corners = self.polygons[ref]
        signs = [cross(a, b, point) for a, b in zip(corners, corners[1:] + corners[:1])]
        return self.closest(ref, point)[2] if all(s >= -1e-3 for s in signs) or all(s <= 1e-3 for s in signs) else None


def on_line(a, b, point):
    length = (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2
    t = ((point[0] - a[0]) * (b[0] - a[0]) + (point[1] - a[1]) * (b[1] - a[1])) / length if length else 0
    return lerp(a, b, min(1, max(0, t)))


class Paths:
    """Points on the portals between polygons. Two on the same polygon can always be walked in a straight line."""
    def __init__(self, mesh, goals, gap, joins):
        self.mesh, self.points, self.on, self.near = mesh, [], [], defaultdict(list)
        for ref, portals in mesh.portals.items():
            for other, a, b in portals:
                if ref < other:
                    count = max(1, math.ceil(math.dist(a, b) / gap))
                    for i in range(count):
                        self.add(lerp(a, b, (i + .5) / count), ref, other)
        self.next, self.onward = defaultdict(list), defaultdict(list)
        for ends in mesh.steps:
            self.join(*(self.add(*end) for end in ends))
        self.drops = set()
        for (ref, spot), (other, below), one_way in joins:
            a, b = self.add(spot, ref), self.add(below, other)
            self.join(a, b, one_way)
            if one_way:
                self.drops.add((a, b))
        self.goals = [self.add(spot, ref) for ref, spot in goals]
        for points in self.near.values():
            for i, a in enumerate(points):
                for b in points[i + 1:]:
                    self.join(a, b)

    def add(self, point, *refs):
        self.points.append(point)
        self.on.append(refs)
        for ref in refs:
            self.near[ref].append(len(self.points) - 1)
        return len(self.points) - 1

    def join(self, a, b, one_way=False):
        """onward holds where you can go from a point, next from where you can get to it."""
        length = math.dist(self.points[a], self.points[b])
        self.next[b].append((a, length))
        self.onward[a].append((b, length))
        if not one_way:
            self.next[a].append((b, length))
            self.onward[b].append((a, length))

    def distances(self, goal):
        """Length of the shortest way to the goal, for every point that can reach it."""
        far, queue = {}, [(0, goal)]
        while queue:
            cost, point = heapq.heappop(queue)
            if point not in far:
                far[point] = cost
                for other, length in self.next[point]:
                    if other not in far:
                        heapq.heappush(queue, (cost + length, other))
        return far

    def way(self, start, shortest, far):
        """The way from start to the lines there are. shortest: distance to the goal; far: the same, over those lines only.
        Lines that are there already count as shorter, so the way joins them soon, but never makes the whole much longer."""
        before, queue = {}, [(0, 0, start, -1, False)]
        while queue:
            _, cost, point, last, joined = heapq.heappop(queue)
            if joined:
                out = [point]
                while before[out[-1]] != -1:
                    out.append(before[out[-1]])
                return out[::-1]
            if point in before:
                continue
            before[point] = last
            if point in far:
                heapq.heappush(queue, (cost + far[point] / STRETCH, cost, point, last, True))
            for other, length in self.onward[point]:
                if other in shortest and other not in before:
                    heapq.heappush(queue, (cost + length + shortest[other] / DETOUR, cost + length, other, point, False))


class Network:
    """The paths that are kept. next works as in Paths."""
    def __init__(self, paths, shortest, cell):
        self.paths, self.shortest, self.cell = paths, shortest, cell
        self.next, self.cells = defaultdict(dict), defaultdict(list)
        self.far = [{goal: 0} for goal in paths.goals]
        self.placed = set()
        for goal in paths.goals:
            self.place(goal)

    def place(self, point):
        if point not in self.placed:
            self.placed.add(point)
            at = self.paths.points[point]
            self.cells[at[0] // self.cell, at[1] // self.cell].append(point)

    def add(self, point, goal):
        way = self.paths.way(point, self.shortest[goal], self.far[goal])
        self.place(point)
        for a, b in zip(way, way[1:]):
            self.place(b)
            length = dict(self.paths.next[b])[a]
            self.next[b][a] = length
            if (a, b) not in self.paths.drops:
                self.next[a][b] = length
        for far in self.far:
            queue = [(far[a] + length, b) for a in way if a in far for b, length in self.next[a].items()]
            heapq.heapify(queue)
            while queue:
                cost, here = heapq.heappop(queue)
                if cost < far.get(here, math.inf):
                    far[here] = cost
                    for other, length in self.next[here].items():
                        heapq.heappush(queue, (cost + length, other))

    def cover(self, point, reach):
        """Add what is missing to get from this point to every goal by the nearest line."""
        at, mesh = self.paths.points[point], self.paths.mesh
        i, j = at[0] // self.cell, at[1] // self.cell
        around = [p for a in (-1, 0, 1) for b in (-1, 0, 1) for p in self.cells.get((i + a, j + b), ())]
        near = min(around, key=lambda p: math.dist(self.paths.points[p], at), default=None)
        joined = near is not None and math.dist(self.paths.points[near], at) <= reach and mesh.clear(self.paths.on[point], at, self.paths.points[near])
        for goal, far in enumerate(self.shortest):
            if point in far and not (joined and self.far[goal].get(near, math.inf) <= STRETCH * far[point] + reach):
                self.add(point, goal)

    def lines(self, tolerance):
        """The network as lines between its forks, with as few points as walking allows."""
        points = self.paths.points
        drops = {(a, b) for a, b in self.paths.drops if a in self.next[b]}
        for a, b in drops:
            del self.next[b][a]
        ends = {p for p, others in self.next.items() if len(others) != 2} | set(self.paths.goals) | {p for drop in drops for p in drop}
        out, seen = [], set()
        for end in sorted(ends):
            for step in self.next[end]:
                if (end, step) in seen:
                    continue
                line = [end, step]
                while line[-1] not in ends:
                    line.append(next(p for p in self.next[line[-1]] if p != line[-2]))
                seen |= {(line[0], line[1]), (line[-1], line[-2])}
                out.append([points[p] for p in self.simplify(line, tolerance)])
        return out, [[points[a], points[b]] for a, b in sorted(drops)]

    def simplify(self, line, tolerance):
        """As few points as possible, while the line stays near and on walkable ground."""
        points = self.paths.points
        a, b = points[line[0]], points[line[-1]]
        if len(line) < 3:
            return line
        off, worst = max((math.dist(on_line(a, b, points[p]), points[p]), i) for i, p in enumerate(line[1:-1], 1))
        if off <= tolerance and self.paths.mesh.clear(self.paths.on[line[0]], a, b):
            return [line[0], line[-1]]
        return self.simplify(line[:worst + 1], tolerance)[:-1] + self.simplify(line[worst:], tolerance)


def targets(zone, places, travel):
    """{name: position} of everything the guide can send you to in this zone."""
    out = {name: spot["world"] for name, spot in places["zones"].get(str(zone), {}).get("spots", {}).items()}
    out |= {f"to {line[3]}, {line[1]}": line[1:3] for line in travel["lines"] if line[0] == zone and [zone, line[3]] not in places["avoid"]}
    out |= {point["id"]: point["at"] for point in travel["points"] if point["zone"] == zone and point["kind"] in ("home", "guide", "waypoint", "maw", "runic")}
    out |= {point["id"]: point["at"] for point in travel["points"] if point.get("other") == zone}
    out |= {desk["name"]: desk["at"] for desk in travel["desks"] if desk["zone"] == zone}
    out |= {ship["id"]: ship[at] for ship in travel["ships"] for end, at in (("from", "at"), ("to", "to_at")) if ship[end] == zone}
    return out


def arrivals(zone, travel):
    """Every position (x, north) where a trip can put you in this zone, or that it can start walking from."""
    out = [line[4:6] for line in travel["lines"] if line[3] == zone]
    out += [point["at"] for point in travel["points"] if zone in (point["zone"], point.get("other"))]
    out += [ship[at] for ship in travel["ships"] for end, at in (("from", "at"), ("to", "to_at")) if ship[end] == zone]
    out += [desk["at"] for desk in travel["desks"] if desk["zone"] == zone]
    return sorted({tuple(at) for at in out})


def measure(paths, shortest, find, starts, wanted, same):
    """Walking distances in yalms from every start to every target; null where the mesh has no way.
    find: position -> (distance, polygon, spot). same: name -> number of the goal that stands for it."""
    names, rows, used = [n for n in wanted if n in same], [], []
    for start in starts:
        far, ref, spot = find(start)
        if far > 15:
            continue
        near = [(math.dist(spot, paths.points[p]), p) for p in paths.near[ref]]
        row = []
        for name in names:
            way = min((d + shortest[same[name]][p] for d, p in near if p in shortest[same[name]]), default=None)
            row.append(None if way is None else round(way))
        used.append(start)
        rows.append(row)
    return {"from": used, "to": [wanted[n][:2] for n in names], "yalms": rows}


def build(job):
    zone, file, wanted, starts = job
    began = time.time()
    mesh, notes = Mesh(file.read_bytes()), []
    mesh.cut(WALLS.get(zone, []))
    xs, ys = ([c[k] for corners in mesh.polygons.values() for c in corners] for k in (0, 1))
    grid, reach, tolerance = TOWN if max(max(xs) - min(xs), max(ys) - min(ys)) < TOWN_SIZE else FIELD

    # Which ground belongs together. Targets without a height go on the part most others are on.
    part = {}
    joins = defaultdict(list)
    for (_, a), (_, b) in mesh.steps:
        joins[a].append(b)
        joins[b].append(a)
    for ref in mesh.polygons:
        if ref not in part:
            part[ref], queue = ref, [ref]
            while queue:
                here = queue.pop()
                for other in [p[0] for p in mesh.portals[here]] + joins[here]:
                    if other not in part:
                        part[other] = ref
                        queue.append(other)
    joined = [(mesh.nearest(a)[1:], mesh.nearest(b)[1:], one_way) for a, b, one_way in JOINS.get(zone, [])]
    sizes = defaultdict(int)
    for ref in part:
        sizes[part[ref]] += 1
    sure = {name: mesh.nearest(at) for name, at in wanted.items() if len(at) > 2}
    main = max({part[ref] for _, ref, _ in sure.values() if ref}, key=sizes.get, default=max(sizes, key=sizes.get))
    ground, goals, same = {ref for ref in part if part[ref] == main}, {}, {}

    def find(at):
        found = mesh.nearest(at, ground)
        return found if found[0] <= SNAP else mesh.nearest(at)
    for name, at in wanted.items():
        far, ref, spot = find(at)
        if far > 15:
            notes.append(f"{name}: {far:.0f} yalms from walkable ground, left out")
            continue
        if far > 4:
            notes.append(f"{name}: {far:.0f} yalms from walkable ground")
        same[name] = next((i for i, (_, other) in enumerate(goals.values()) if math.dist(spot, other) <= 5), len(goals))
        if same[name] == len(goals):
            goals[name] = ref, spot

    for loose in {part[ref] for ref, _ in goals.values()} - {main}:
        for ends in seams(mesh, part, loose, main):
            joined.append((*ends, False))
            notes.append(f"joined two parts of the mesh at {[round(v) for v in ends[0][1]]}")

    paths = Paths(mesh, list(goals.values()), 4 if grid > 20 else 2, joined)
    shortest = [paths.distances(goal) for goal in paths.goals]
    for name, far in zip(goals, shortest):
        lost = sum(goal not in far for goal in paths.goals)
        if lost:
            notes.append(f"{name}: no way from {lost} of the {len(goals) - 1} others")
    walks = measure(paths, shortest, find, starts, wanted, same)
    network = Network(paths, shortest, reach)
    starts, seen = [], set()
    for point, at in enumerate(paths.points):
        key = at[0] // grid, at[1] // grid, at[2] // 10
        if key not in seen:
            seen.add(key)
            starts.append(point)
    distance = {p: max((far.get(p, 0) for far in shortest), default=0) for p in starts}
    for a in range(len(goals)):
        for b in range(len(goals)):
            if paths.goals[a] in shortest[b] and a != b:
                network.add(paths.goals[a], b)
    for point in sorted(starts, key=distance.get, reverse=True):
        network.cover(point, reach)
    digits = 0 if grid > 20 else 1
    lines, drops = ([[[round(v, digits or None) for v in p] for p in line] for line in some] for some in network.lines(tolerance))
    lines = [line for line in lines if any(p != line[0] for p in line)]
    notes.insert(0, f"{file.stem}: {len(goals)} targets, {len(lines)} lines, {sum(map(len, lines))} points, {time.time() - began:.0f} s")
    return zone, {"roads": lines} | ({"drops": drops} if drops else {}) | ({"walls": WALLS[zone]} if zone in WALLS else {}), walks, notes


def seams(mesh, part, one, other):
    """Places where two parts of a mesh touch, 25 yalms or more from each other: [(end on one, end on other), ...]."""
    corners, found, out = defaultdict(list), [], []
    for ref in part:
        if part[ref] == other:
            for c in mesh.polygons[ref]:
                corners[c[0] // 4, c[1] // 4].append((ref, c))
    for ref in part:
        if part[ref] == one:
            for c in mesh.polygons[ref]:
                near = (end for i in (-1, 0, 1) for j in (-1, 0, 1) for end in corners.get((c[0] // 4 + i, c[1] // 4 + j), ()))
                found += [(math.dist(c, end[1]), (ref, c), end) for end in near if math.dist(c, end[1]) <= SEAM and not mesh.shut(ref, end[0])]
    for _, a, b in sorted(found):
        if all(math.dist(a[1], other[1]) >= 25 for other, _ in out):
            out.append((a, b))
    return out


def main(folder, *only):
    places, travel = (json.loads((ROOT / "quests" / name).read_text(encoding="utf8")) for name in ("places.json", "travel.json"))
    files = [ROOT / "quests" / name for name in ("roads.json", "walks.json")]
    kept = [json.loads(file.read_text(encoding="utf8"))["zones"] if file.exists() else {} for file in files]
    jobs = [(int(z), Path(folder) / f"{NAMES[int(z)]}.nav", targets(int(z), places, travel), arrivals(int(z), travel)) for z in only or NAMES]
    with Pool() as pool:
        for zone, roads, walks, notes in pool.imap_unordered(build, jobs):
            kept[0][str(zone)], kept[1][str(zone)] = roads, walks
            print("\n  ".join(notes), flush=True)
    source = "Made by tools/build_roads.py from the navigation meshes of LandSandBoat, a server emulator (LandSandBoat/xiNavmeshes, GPL-2.0). "
    about = ("Per zone: lines of [x, north, height down]; drops go one way only, walls can't be crossed. Not checked in the game.",
             "Per zone: yalms on foot from each position (x, north) to each other one; null where the mesh has no way. Not checked in the game.")
    for file, zones, words in zip(files, kept, about):
        rows = ",\n".join(f'  "{z}": ' + json.dumps(zones[z], separators=(",", ":")) for z in sorted(zones, key=int))
        file.write_text("{\n" + f' "about": {json.dumps(source + words)},\n "zones": {{\n{rows}\n }}\n' + "}\n", encoding="utf8")
        print(f"{file.name}: {file.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main(*sys.argv[1:])

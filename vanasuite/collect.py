"""The fastest order to claim the teleporters this character misses. No GUI code."""
import heapq

from .travel import CAST, GEOMAGNETRON, LINE, MENU, WARP

DEFAULT = ("home", "guide")
HUBS = ("home", "guide", "waypoint", "runic")       # once claimed, you can travel to these from any other of their kind
NEVER = 10 ** 7     # seconds: stands for "no known way", and still adds up
NEAR = 8            # how many of the closest stops to try each stop beside
PASSES = 6          # rounds of improving the order; it mostly stops earlier because nothing gets better


class Collector:
    """Orders stops by travel time. Every claimed teleporter is also a way back for the stops after it."""
    def __init__(self, ways):
        self.ways, self.on_foot = ways, {}
        self.hubs = {kind: -1 - i for i, kind in enumerate(ways.desks)}     # a menu as a node, beside the real ones
        self.kinds = {number: kind for kind, number in self.hubs.items()}

    def missing(self, kinds, progress, marks):
        """The teleporters of these kinds that the player can claim and surely doesn't have."""
        return [p for p in self.ways.claimable(None, progress, marks) if p["kind"] in kinds]

    def unknown(self, kinds, progress, marks):
        """How many teleporters of these kinds the game has not told about."""
        owned, held = self.ways.owned(progress, marks), progress.get("key_items")
        return sum(1 for p in self.ways.points.values() if p["kind"] in kinds and
                   (held is None and marks.get(p["own"]) is not True if p["kind"] == "spell" else owned[p["own"]][0] is None))

    def needs_geomagnetron(self, progress):
        held = progress.get("key_items")
        return held is not None and GEOMAGNETRON not in held

    def plan(self, start, stops, progress, marks):
        """([(teleporter, seconds from the stop before)], [teleporters without a known way]). start: (zone, x, north), x None when unknown; or None when even the zone is."""
        order, lost = self.prepare(start, stops, progress, marks).best()
        return [(stops[i], seconds) for i, seconds in order], [stops[i] for i in lost]

    def prepare(self, start, stops, progress, marks):
        """The travel times between the stops, as an Order that can be solved on another thread. Without a start it begins at any home point or survival guide."""
        ways, owned = self.ways, self.ways.owned(progress, marks)
        ways.open = ways.opened(progress)
        anywhere, start = start is None, start or (None, None, None)
        unused = set(marks.get("unused", ()))      # ways of travel the player switched off
        have, links = (lambda p: owned[p["own"]][0] is True and p["kind"] not in unused), {}
        nodes = [ways.nodes.index((p["zone"], *p["at"])) for p in stops]
        last = [{node: seconds for node in ways.by_zone[p["zone"]] if (seconds := ways.seconds(p["zone"], ways.nodes[node][1:], tuple(p["at"]))) is not None} for p in stops]
        # Also by way of an exit or teleporter close by: the measured ground may start there, and not where you arrive.
        entries = [[(min([way.get(node, NEVER)] + [walk + way[other] for walk, other in self._foot(node) if other in way]), node)
                    for node in ways.by_zone[p["zone"]]] for p, way in zip(stops, last)]
        near = {node: seconds for node in ways.by_zone.get(start[0], ()) if (seconds := ways.seconds(start[0], start[1:], ways.nodes[node][1:])) is not None}
        first = [(walk + more, to) for node, walk in near.items() for to, more in self._leave(node, have)]
        if anywhere:
            first += [(0, self.hubs[kind]) for kind in DEFAULT if kind in self.hubs]
        # Spells and Warp only count for the way to the first stop: later they may be used up or on cooldown.
        first += [(CAST, ways.arrive[p["id"]]) for p in ways.by_kind["spell"] if have(p)]
        if WARP not in unused and marks.get(WARP) in ways.arrive and ways.warp(progress):
            first.append((CAST, ways.arrive[marks[WARP]]))
        rows = [self._reach([(0, node)], have, links) for node in nodes] + [self._reach(first, have, links)]
        times = [[min((NEVER, *(row[node] + seconds for seconds, node in entry if node in row))) for entry in entries] for row in rows]
        for i, p in enumerate(stops):
            if p["zone"] == start[0]:
                direct = ways.seconds(start[0], start[1:], tuple(p["at"]))
                beside = [walk + last[i][node] for node, walk in near.items() if node in last[i] and (node in ways.edges or node in ways.desk_of)]
                times[-1][i] = min([times[-1][i], NEVER if direct is None else direct, *beside])
        kinds = [k for k in HUBS if any(p["kind"] == k for p in stops)]
        gates = [[row.get(self.hubs[k], NEVER) + MENU for k in kinds] for row in rows]
        return Order(times, gates, [kinds.index(p["kind"]) if p["kind"] in kinds else None for p in stops], len(kinds))

    def _foot(self, node):
        """[(seconds, node)]: the zone lines and teleporters you can walk to from here. Doesn't depend on the player."""
        if node not in self.on_foot:
            ways, (zone, *at) = self.ways, self.ways.nodes[node]
            self.on_foot[node] = [(seconds, other) for other in ways.by_zone[zone] if (other in ways.edges or other in ways.desk_of)
                                  and (seconds := 0 if other == node else ways.seconds(zone, tuple(at), ways.nodes[other][1:])) is not None]
        return self.on_foot[node]

    def _leave(self, node, have):
        """[(where to, seconds)] straight from a zone line or teleporter."""
        out = [(self.hubs[kind], 0) for kind in self.ways.desk_of.get(node, ())]
        for to, kind, p in self.ways.edges.get(node, ()):
            if kind == "line":
                if self.ways.passable(p):
                    out.append((to, LINE))
            elif have(p):
                out.append((to, p["wait"] + p["ride"] if kind == "ship" else MENU))
        return out

    def _links(self, node, have):
        """{where to: seconds} from a place you arrive at, or from a menu."""
        if node < 0:
            return {self.ways.arrive[p["id"]]: MENU for p in self.ways.by_kind.get(self.kinds[node], ()) if have(p)}
        out = {}
        for walk, other in self._foot(node):
            for to, seconds in self._leave(other, have):
                if walk + seconds < out.get(to, NEVER):
                    out[to] = walk + seconds
        return out

    def _reach(self, queue, have, links):
        """{node: seconds} to every place, from [(seconds, node)]."""
        done, queue = {}, sorted(queue)
        while queue:
            cost, node = heapq.heappop(queue)
            if node in done:
                continue
            done[node] = cost
            if node not in links:
                links[node] = list(self._links(node, have).items())
            for to, seconds in links[node]:
                if to not in done:
                    heapq.heappush(queue, (cost + seconds, to))
        return done


class Order:
    """times[a][b]: seconds from stop a to stop b with what the player has now; the last row is the start.
    gates[a][k]: seconds from a to a place claimed on this trip, through the nearest menu of kind k. kind: that kind of each stop, or None."""
    def __init__(self, times, gates, kind, kinds):
        self.times, self.gates, self.kind, self.count = times, gates, kind, len(kind)
        # For each stop and kind: the other stops it is quickest to reach from.
        self.back = [[sorted((times[a][b], a) for a in range(self.count) if kind[a] == k and a != b and times[a][b] < NEVER)
                      for k in range(kinds)] for b in range(self.count)]

    def leg(self, last, to, claimed):
        """Seconds to the next stop, directly or by way of a teleporter claimed before."""
        best = self.times[last][to]
        for gate, back in zip(self.gates[last], self.back[to]):
            for seconds, stop in back:
                if gate + seconds >= best:
                    break
                if claimed[stop]:
                    best = gate + seconds
                    break
        return best

    def legs(self, order):
        claimed, last, out = bytearray(self.count), self.count, []
        for stop in order:
            out.append(self.leg(last, stop, claimed))
            claimed[stop], last = 1, stop
        return out

    def nearest_first(self):
        """Always the quickest next stop: (order, stops that can't be reached)."""
        claimed, last, order, left = bytearray(self.count), self.count, [], set(range(self.count))
        while left:
            seconds, stop = min((self.leg(last, stop, claimed), stop) for stop in left)
            if seconds >= NEVER:
                break
            order.append(stop)
            left.discard(stop)
            claimed[stop], last = 1, stop
        return order, sorted(left)

    def improve(self, order):
        """Move or turn round pieces of the order as long as that saves time."""
        legs = self.legs(order)
        inside = set(order)
        near = {b: [a for _, a in sorted((min(self.times[a][b], self.times[b][a]), a) for a in inside if a != b)[:NEAR]] for b in order}
        for _ in range(PASSES):
            better = False
            for stop in list(order):
                for other in near[stop]:
                    for new in self.moves(order, order.index(stop), order.index(other)):
                        found = self.compare(order, legs, new)
                        if found:
                            order, legs, better = new, found, True
                            break
            if not better:
                break
        return order, legs

    @staticmethod
    def moves(order, i, j):
        """Orders that bring stop i beside stop j."""
        for size in (1, 2, 3):
            piece = order[i:i + size]
            if order[j] in piece:
                break
            rest = order[:i] + order[i + size:]
            at = rest.index(order[j])
            yield rest[:at + 1] + piece + rest[at + 1:]
            yield rest[:at] + piece + rest[at:]
            if size > 1:
                yield rest[:at + 1] + piece[::-1] + rest[at + 1:]
        low, high = min(i, j), max(i, j)
        yield order[:low + 1] + order[low + 1:high + 1][::-1] + order[high + 1:]
        yield order[:low] + order[low:high][::-1] + order[high:]

    def compare(self, order, legs, new):
        """The legs of the new order when it is quicker, else None. Stops counting as soon as it can't be."""
        first = next((i for i, (a, b) in enumerate(zip(order, new)) if a != b), None)
        if first is None:
            return None
        claimed = bytearray(self.count)
        for stop in new[:first]:
            claimed[stop] = 1
        last, room, out = new[first - 1] if first else self.count, sum(legs[first:]) - 1e-6, legs[:first]       # the margin: equal totals can differ in the last digit
        for stop in new[first:]:
            seconds = self.leg(last, stop, claimed)
            room -= seconds
            if room <= 0:
                return None
            out.append(seconds)
            claimed[stop], last = 1, stop
        return out

    def best(self):
        """([(stop, seconds)], stops that can't be reached)"""
        order, lost = self.nearest_first()
        order, legs = self.improve(order)
        return list(zip(order, legs)), lost

"""Which map of a zone belongs to a position, from the ground in the game's own zone files. Read-only.

The ground is stored as pieces: a mesh, where it stands, and the number of the map the game shows there.
"""
import struct

ZONE_FILES = ((256, 100), (1000, 83635))      # zones below this number are at file index zone + base
GROUND = 0x1C                                       # the kind of block that holds it
KEY = bytes.fromhex("E2E506A9ED26F44215F4817F")     # start of the 256 bytes in FFXiMain.dll that unscramble it
CELL = 4                                            # yalms; the ground is listed per square of this size
FLAGS = 164                                         # place of the flags, after three matrices
STEP = 1.5                                          # the feet may be this far below the ground, on slopes and stairs
REACH = 2.5                                         # ground further than this below your own feet isn't what you stand on


def zone_file(zone):
    return next(zone + base for end, base in ZONE_FILES if zone < end)


def unscramble(data, keys):
    data = bytearray(data)
    if data[3] < 0x1B:
        return bytes(data)
    end = struct.unpack_from("<I", data)[0] & 0xFFFFFF
    key, count, at = keys[data[7] ^ 0xFF], 0, 8
    flip = bytes(255 - i for i in range(256))
    while at < end:
        size = ((key >> 4) & 7) + 16
        if key & 1 and at + size < end:
            data[at:at + size] = data[at:at + size].translate(flip)
        count += 1
        key += count
        at += size
    return bytes(data)


def blocks(data):
    """Yield (kind, contents) of a game file."""
    at = 0
    while at + 16 <= len(data):
        word, = struct.unpack_from("<I", data, at + 4)
        size = (word >> 7 & 0x7FFFF) * 16
        if not size:
            return
        yield word & 0x7F, data[at + 16:at + size]
        at += size


class Floors:
    """The ground of one zone."""
    def __init__(self, data, keys):
        self.data = next((unscramble(part, keys) for kind, part in blocks(data) if kind == GROUND), None)
        if self.data is None:
            raise ValueError("no ground in this zone file")
        head, = struct.unpack_from("<I", self.data, 8)
        self.grid, = struct.unpack_from("<I", self.data, head + 16)
        self.width, self.height = (self.data[12 + i] * self.data[14 + i] // CELL for i in (0, 1))      # blocks x their size
        self.cells = {}

    def pieces(self, column, row):
        """(place, mesh) of each piece of ground that touches a square."""
        if not (0 <= column < self.width and 0 <= row < self.height):
            return []
        at, = struct.unpack_from("<I", self.data, self.grid + 4 * (row * self.width + column))
        if not at:
            return []
        count = struct.unpack_from("<I", self.data, at)[0] & 0x3FFF
        numbers = struct.unpack_from(f"<{2 * count}I", self.data, at + 4)
        return list(zip(numbers[::2], numbers[1::2]))

    def number(self, place):
        flags, = struct.unpack_from("<I", self.data, place + FLAGS)
        return flags >> 3 & 7 | (flags >> 26 & 3) << 3

    def triangles(self, column, row):
        """[(map number, three corners as x, north, height down)] in a square."""
        if (column, row) not in self.cells:
            found = []
            for place, mesh in self.pieces(column, row):
                m = struct.unpack_from("<16f", self.data, place)
                points, _, corners, count = struct.unpack_from("<4I", self.data, mesh)
                number = self.number(place)
                for i in range(count & 0xFFFF):
                    triangle = []
                    for corner in struct.unpack_from("<3H", self.data, corners + 8 * i):
                        x, y, z = struct.unpack_from("<3f", self.data, points + 12 * (corner & 0x3FFF))
                        triangle.append((x * m[0] + y * m[4] + z * m[8] + m[12], x * m[2] + y * m[6] + z * m[10] + m[14],
                                         x * m[1] + y * m[5] + z * m[9] + m[13]))
                    found.append((number, triangle))
            if len(self.cells) > 500:
                self.cells.clear()
            self.cells[column, row] = found
        return self.cells[column, row]

    def at(self, x, north, height, reach=None):
        """Number of the map at a position (height counts down), or None where there is no ground below.
        reach: how far below the position the ground may be; any distance when None."""
        column, row = int(x // CELL) + self.width // 2, int(north // CELL) + self.height // 2
        best = None
        for number, (a, b, c) in self.triangles(column, row):
            area = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(area) < 1e-6:        # a wall
                continue
            u = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (north - c[1])) / area
            v = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (north - c[1])) / area
            if min(u, v, 1 - u - v) < -1e-4:
                continue
            below = u * a[2] + v * b[2] + (1 - u - v) * c[2] - height
            if below >= -STEP and (reach is None or below <= reach) and (best is None or below < best[0]):
                best = below, number
        return best[1] if best else None

    def height_at(self, x, north, number):
        """How high the ground of a map is at a place (counting down), or None where that map has none there.
        Where there is more than one, the highest."""
        column, row = int(x // CELL) + self.width // 2, int(north // CELL) + self.height // 2
        found = []
        for other, (a, b, c) in self.triangles(column, row):
            area = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if other != number or abs(area) < 1e-6:
                continue
            u = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (north - c[1])) / area
            v = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (north - c[1])) / area
            if min(u, v, 1 - u - v) >= -1e-4:
                found.append(u * a[2] + v * b[2] + (1 - u - v) * c[2])
        return min(found, default=None)

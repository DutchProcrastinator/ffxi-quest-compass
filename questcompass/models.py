"""A still picture of a monster, drawn from the game's own model files and kept in memory only. Nothing is written.

A port of companion/questcompanion/lib/model.lua. The formats are as in github.com/teschnei/lotus-ffxi (ffxi/dat/os2,
sk2, mo2 and dxt3). No GUI code."""
import io
import json
import math
import struct
from pathlib import Path

SIZE, EDGE = 256, 8
YAW, PITCH = math.radians(-60), math.radians(12)      # turned a little from facing you
# Which model each monster has, made from the server emulator by companion/tools/build_models.py.
MODELS = json.loads(Path(__file__).with_name("models.json").read_text(encoding="utf8"))


def of(name, zone):
    """The model of a monster in a zone, None when it has none of its own (one built from equipment parts)."""
    found = MODELS.get(name)
    return found and found[1].get(str(zone), found[0])


def file_number(number):
    """The number of the file that holds a model. From 1500 up the models stand elsewhere."""
    if number < 1500:
        return 1300 + number
    return 51795 + number - 1500 if number < 3000 else 99907 + number - 3000


def u16(data, at):
    return struct.unpack_from("<H", data, at)[0]


def u32(data, at):
    return struct.unpack_from("<I", data, at)[0]


def f32(data, at):
    value = struct.unpack_from("<f", data, at)[0]
    return value if math.isfinite(value) else 0


def chunks(data):
    """The blocks of a game file: (name, kind, contents)."""
    out, at = [], 0
    while at + 16 <= len(data):
        word = u32(data, at + 4)
        size = (word // 128 % 524288) * 16
        if not size:
            break
        out.append((data[at:at + 4], word % 128, data[at + 16:at + size]))
        at += size
    return out


def colour(value):
    return value // 2048 * 255 // 31, value // 32 % 64 * 255 // 63, value % 32 * 255 // 31


def texture(data):
    """(width, height, a function that gives one pixel), or None. Only the pixels that are used are read."""
    flag, width, height = data[0], u32(data, 21), u32(data, 25)
    if flag == 0xB1:        # 256 colours, bottom row first
        palette, start = 61, 61 + 1024

        def indexed(x, y):
            entry = palette + data[start + (height - 1 - y) * width + x] * 4
            b, g, r, a = data[entry:entry + 4]
            return r, g, b, a
        return width, height, indexed
    if flag != 0xA1:
        return None
    step = 16 if data[57:61] in (b"3TXD", b"5TXD") else 8
    cache = {}

    def blocks(x, y):
        block = y // 4 * ((width + 3) // 4) + x // 4
        found = cache.get(block)
        if found is None:
            at = 69 + block * step
            colours = at + step - 8
            first, second = colour(u16(data, colours)), colour(u16(data, colours + 2))
            palette = (first, second, tuple((2 * a + b) // 3 for a, b in zip(first, second)),
                       tuple((a + 2 * b) // 3 for a, b in zip(first, second)))
            found, bits = cache.setdefault(block, []), u32(data, colours + 4)
            for i in range(16):
                alpha = 255
                if step == 16:
                    byte = data[at + i // 2]
                    alpha = (byte % 16 if i % 2 == 0 else byte // 16) * 17
                found.append((*palette[bits >> 2 * i & 3], alpha))
        return found[y % 4 * 4 + x % 4]
    return width, height, blocks


def multiply(a, b):
    """Quaternions are x, y, z, w."""
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)


def rotate(q, x, y, z):
    qx, qy, qz, qw = q
    tx, ty, tz = 2 * (qy * z - qz * y), 2 * (qz * x - qx * z), 2 * (qx * y - qy * x)
    return x + qw * tx + qy * tz - qz * ty, y + qw * ty + qz * tx - qx * tz, z + qw * tz + qx * ty - qy * tx


def idle(data, pose):
    """The first frame of an idle animation: bone -> turn, move and scale. Added to pose."""
    for element in range(u16(data, 2)):
        at = 10 + element * 84

        def value(offset, base):
            index = u32(data, at + offset)
            return f32(data, 10 + 4 * (index + 1)) if 0 < index < 0x80000000 else f32(data, at + base)
        if all(u32(data, at + 4 + 4 * i) < 0x80000000 for i in range(4)):
            pose[u32(data, at)] = ([value(4 + 4 * i, 20 + 4 * i) for i in range(4)]
                                   + [value(36 + 4 * i, 48 + 4 * i) for i in range(3)]
                                   + [value(60 + 4 * i, 72 + 4 * i) for i in range(3)])


def skeleton(data, pose):
    """Where each bone stands: (turn, x, y, z, scale x, y, z), counted from 0."""
    bones = []
    for i in range(u16(data, 2)):
        at = 4 + i * 30
        parent = data[at]       # the other byte holds something else
        turn = tuple(f32(data, at + 2 + 4 * k) for k in range(4))
        x, y, z = (f32(data, at + 18 + 4 * k) for k in range(3))
        sx, sy, sz = 1, 1, 1
        moved = pose.get(i)
        if moved:
            turn = multiply(moved[:4], turn)
            x, y, z = x + moved[4], y + moved[5], z + moved[6]
            sx, sy, sz = moved[7:10]
        if i and parent < len(bones):
            up, px, py, pz, ux, uy, uz = bones[parent]
            x, y, z = (a + b for a, b in zip((px, py, pz), rotate(up, x, y, z)))
            turn = multiply(up, turn)
            sx, sy, sz = sx * ux, sy * uy, sz * uz
        bones.append((turn, x, y, z, sx, sy, sz))
    return bones


def mesh(data, bones, out):
    """Adds one mesh's triangles to out: [texture name, x1, y1, z1, u1, v1, x2, ...]."""
    flags, mirrored = u16(data, 2), u16(data, 4) > 0
    at, last = u32(data, 6) * 2, u32(data, 6) * 2 + u16(data, 10) * 2
    table_at, table_count = u32(data, 12) * 2, u16(data, 16)
    counts, weights, vertex = u32(data, 18) * 2, u32(data, 24) * 2, u32(data, 30) * 2
    parts, name = [], b""

    def corners(where):     # the first three of a list or strip
        return [(u16(data, where + 2 * k), f32(data, where + 6 + 8 * k), f32(data, where + 10 + 8 * k)) for k in range(3)]

    while at < last:
        command = u16(data, at)
        at += 2
        if command == 0x8010:
            at += 44
        elif command == 0x8000:
            name = data[at:at + 16]
            at += 16
        elif command == 0x0054:
            count = u16(data, at)
            at += 2
            for _ in range(count):
                parts.append((name, *corners(at)))
                at += 30
        elif command == 0x5453:
            count = u16(data, at)
            at += 2
            first = corners(at)
            at += 30
            parts.append((name, *first))
            before, previous = first[1], first[2]
            for _ in range(2, count + 1):
                found = (u16(data, at), f32(data, at + 2), f32(data, at + 6))
                at += 10
                parts.append((name, before, previous, found))
                before, previous = previous, found
        elif command == 0x4353:
            at += 8 + 2 * u16(data, at)
        elif command == 0x0043:
            at += 10 * u16(data, at)
        elif command != 0xFFFF:
            break

    indirect, normals = flags % 256 >= 128, flags % 128 == 0
    one, two = u16(data, counts), u16(data, counts + 2)

    def bone(where):
        value = u16(data, where)
        a, b, axis = value % 128, value // 128 % 128, value // 16384
        if indirect and a < table_count and b < table_count:
            a, b = u16(data, table_at + 2 * a), u16(data, table_at + 2 * b)
        return a, b, axis

    vertices = []
    for _ in range(one):
        vertices.append(((*(f32(data, vertex + 4 * i) for i in range(3)), 1, bone(weights)),))
        vertex += 24 if normals else 12
        weights += 4
    for _ in range(two):
        f = [f32(data, vertex + 4 * i) for i in range(8)]
        vertices.append(((f[0], f[2], f[4], f[6], bone(weights)), (f[1], f[3], f[5], f[7], bone(weights + 2))))
        vertex += 56 if normals else 32
        weights += 4

    for side in range(2 if mirrored else 1):
        places = []
        for both in vertices:
            x = y = z = 0
            for px, py, pz, weight, of_bones in both:
                if side:
                    axis = of_bones[2]
                    px, py, pz = -px if axis == 1 else px, -py if axis == 2 else py, -pz if axis == 3 else pz
                if of_bones[side] < len(bones):
                    turn, bx, by, bz, sx, sy, sz = bones[of_bones[side]]
                    rx, ry, rz = rotate(turn, px * sx, py * sy, pz * sz)
                    x, y, z = x + rx + bx * weight, y + ry + by * weight, z + rz + bz * weight
            places.append((x, y, z))
        for name, *three in parts:
            if all(index < len(places) for index, _, _ in three):
                found = [name]
                for index, u, v in three:
                    found += [*places[index], u, v]
                out.append(found)


def draw(triangles, textures):
    """The triangles seen from the camera, drawn into pixels: index -> (r, g, b)."""
    cy, sy, cp, sp = math.cos(YAW), math.sin(YAW), math.cos(PITCH), math.sin(PITCH)
    for t in triangles:
        for at in (1, 6, 11):
            x, y, z = t[at:at + 3]
            x, z = x * cy - z * sy, x * sy + z * cy
            y = -y                                  # the game's y points down
            y, z = y * cp - z * sp, y * sp + z * cp
            t[at:at + 3] = x, y, z
    xs, ys = [t[at] for t in triangles for at in (1, 6, 11)], [t[at] for t in triangles for at in (2, 7, 12)]
    scale = (SIZE - 2 * EDGE) / max(max(xs) - min(xs), max(ys) - min(ys), 1e-6)
    middle_x, middle_y = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    depth, pixels = {}, {}
    for t in triangles:
        tex = textures.get(t[0])
        x0, y0, z0 = (t[1] - middle_x) * scale + SIZE / 2, SIZE / 2 - (t[2] - middle_y) * scale, t[3]
        x1, y1, z1 = (t[6] - middle_x) * scale + SIZE / 2, SIZE / 2 - (t[7] - middle_y) * scale, t[8]
        x2, y2, z2 = (t[11] - middle_x) * scale + SIZE / 2, SIZE / 2 - (t[12] - middle_y) * scale, t[13]
        area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if not area:
            continue
        ax, ay, az = t[6] - t[1], t[7] - t[2], t[8] - t[3]
        bx, by, bz = t[11] - t[1], t[12] - t[2], t[13] - t[3]
        nx, ny, nz = ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx
        long = math.sqrt(nx * nx + ny * ny + nz * nz)
        light = 0.65 + 0.5 * abs(nz) / (long or 1)
        for y in range(max(math.floor(min(y0, y1, y2)), 0), min(math.floor(max(y0, y1, y2)) + 1, SIZE - 1) + 1):
            for x in range(max(math.floor(min(x0, x1, x2)), 0), min(math.floor(max(x0, x1, x2)) + 1, SIZE - 1) + 1):
                dx, dy = x + 0.5 - x0, y + 0.5 - y0
                l1 = (dx * (y2 - y0) - (x2 - x0) * dy) / area
                l2 = ((x1 - x0) * dy - dx * (y1 - y0)) / area
                l0 = 1 - l1 - l2
                if l0 < -1e-6 or l1 < -1e-6 or l2 < -1e-6:
                    continue
                z, i = l0 * z0 + l1 * z1 + l2 * z2, y * SIZE + x
                if i in depth and z >= depth[i]:
                    continue
                r, g, b, a = 160, 160, 160, 255
                if tex:
                    width, height, pixel = tex
                    u, v = l0 * t[4] + l1 * t[9] + l2 * t[14], l0 * t[5] + l1 * t[10] + l2 * t[15]
                    r, g, b, a = pixel(int(u % 1 * width) % width, int(v % 1 * height) % height)
                if a >= 16:
                    depth[i] = z
                    pixels[i] = min(int(r * light), 255), min(int(g * light), 255), min(int(b * light), 255)
    return pixels


def picture(data):
    """The picture of a model file's contents as a PNG, None when there is nothing to draw."""
    from PIL import Image
    try:
        found = chunks(data)
        textures, pose, bones, triangles = {}, {}, None, []
        for name, kind, contents in found:
            if kind == 0x20:
                made = texture(contents)
                if made:
                    textures[contents[1:17]] = made
            elif kind == 0x2B and name[:3] == b"idl":
                idle(contents, pose)
        for _, kind, contents in found:
            if kind == 0x29:
                bones = skeleton(contents, pose)
                break
        if not bones:
            return None
        for _, kind, contents in found:
            if kind == 0x2A:
                mesh(contents, bones, triangles)
        pixels = draw(triangles, textures) if triangles else None
    except (struct.error, IndexError, ValueError, OverflowError):
        return None
    if not pixels:
        return None
    image = Image.new("RGBA", (SIZE, SIZE))
    image.putdata([(*pixels[i], 255) if i in pixels else (0, 0, 0, 0) for i in range(SIZE * SIZE)])
    out = io.BytesIO()
    image.save(out, "PNG")
    return out.getvalue()

"""How much dialog a cutscene has, from the game's own event scripts. Nothing is written to the game folder.

Each zone has a file of scripts (one block per actor, each with numbered events) and a file of English dialog.
A script is followed along every branch and into the other actors' parts it starts, so the answer is all that the
scene can say. docs/notes.md says more."""
import re
import struct
import sys

# File numbers of the zone's scripts and English dialog: below zone 256, and from there on.
EVENTS, TEXTS = (5820, 84735), (6420, 85335)
TICKS = 60      # a second, in the pauses of a script (instruction 0x1C) and, as far as we know, in animations
# The instructions that wait for a camera move or animation from a file to end, and the file number they count from.
ANIMATIONS = {0x55: 30704, 0xA0: 5012, 0xA2: 51183, 0xBC: 56685, 0xC6: 67355, 0xCE: 70435, 0xD1: 70691, 0xD6: 102449}
SCHEDULER = 7       # the kind of chunk in such a file that says what happens when, and for how long
# Bytes of each instruction, from atom0s/XiEvents. A dict: the length depends on the byte after the instruction.
LENGTHS = dict(enumerate((
    1, 3, 8, 5, 3, 3, 3, 5, 5, 5, 5, 3, 3, 5, 5, 5,            # 0x00
    5, 5, 3, 5, 5, 5, 7, 7, 7, 5, 3, 1, 3, 3, 5, None,         # 0x10
    2, 1, 2, 1, 7, 1, 1, 7, 7, 7, 6, 7, 13, 13, 1, 6,          # 0x20
    1, None, 3, 2, 3, 3, 7, 9, 3, 3, 7, 11, 7, 7, 7, 7,        # 0x30
    9, 9, 1, 2, 5, 17, None, None, 3, 7, 9, 7, 1, 1, 6, 3,     # 0x40
    13, 13, 15, 13, 13, 15, 5, 3, 1, None, None, 15, None, 5, 5, None,      # 0x50
    None, 2, 17, 3, 11, 11, 15, 5, 1, 4, 7, 9, 9, 7, 7, 1,     # 0x60
    1, None, None, 11, 2, None, 5, 5, 1, None, None, 5, 6, 3, None, 1,      # 0x70
    5, 6, 7, 3, 1, 1, 6, 2, 2, 3, 1, 25, None, 5, 1, 1,        # 0x80
    1, 3, 6, 3, 6, 3, 1, 5, 1, 5, 1, 1, 3, None, 2, 17,        # 0x90
    15, 15, 15, 15, 2, 2, None, None, 6, 3, 17, None, None, 12, None, 8,    # 0xa0
    12, 4, None, None, None, 4, None, None, 27, 8, 13, 17, 15, 15, 3, None, # 0xb0
    3, 5, None, 7, 12, 17, 15, 15, 7, 1, None, None, None, 17, 15, 15,      # 0xc0
    17, 15, 15, 6, None, 17, 15, 15, None, 2)))                 # 0xd0


def _by(default, **subs):
    """{the byte after the instruction: length}; written as _01=8."""
    return {**{int(k[1:], 16): v for k, v in subs.items()}, None: default}


LENGTHS.update({
    0x1F: _by(8, _01=2), 0x31: _by(10, _01=2), 0x46: _by(2, _02=4), 0x47: _by(10, _01=2), 0x5A: _by(8, _01=2),
    0x59: _by(None, _00=4, _01=8, _02=4, _03=8, _04=8, _05=7, _06=6, _07=4, _08=8),
    0x5C: _by(6, _00=4, _01=4, _02=4, _03=4, _04=4, _05=4, _06=4, _07=4),
    0x5F: _by(2, _02=6, _03=16, _04=16, _05=18, _06=18, _07=14),
    0x60: _by(2, _00=4, _01=4, _02=6),
    0x71: _by(None, _00=2, _01=2, _02=2, _03=4, _10=4, _11=4, _12=6, _13=4, _20=16, _21=2, _30=4, _31=4, _32=6,
              _40=4, _41=8, _50=4, _51=2, _52=4, _53=2, _54=10, _55=4),
    0x72: _by(6, _00=10, _01=4), 0x75: _by(6, _00=4, _01=2, _02=8), 0x79: _by(10, _01=12),
    0x7A: _by(None, _00=6, _01=7, _02=6, _03=2, _04=8, _05=6),
    0x7E: _by(6, _03=16, _06=18, _07=8),
    0x8C: _by(None, _00=8, _01=2, _02=12, _03=10, _04=10, _05=14),
    0x9D: _by(None, _00=8, _01=8, _02=6, _03=8, _04=8, _05=9, _06=9, _07=9, _08=9, _09=9, _0a=10, _0b=10, _0c=6,
              _0d=8, _0e=10),
    0xA6: _by(2, _02=4), 0xA7: _by(2, _01=4),
    0xAB: _by(2, _11=4, _14=4, _15=4, _16=4, _17=4, _18=4, _1b=6, _1c=6),
    0xAC: _by(None, _00=4, _01=4, _02=6, _03=6, _04=8),
    0xAE: _by(None, _00=6, _01=8, _02=8, _03=8, _04=8, _05=10, _06=6, _07=10, _08=10),
    0xB2: _by(2, _01=4),
    0xB3: _by(2, _00=4, _01=14, _03=4, _04=4, _05=18, _06=4, _07=4, _09=4),
    0xB4: _by(None, _00=20, _01=6, _02=6, _03=2, _04=6, _05=3, _06=3, _07=4, _08=2, _09=4, _0a=4, _0b=2, _0c=4,
              _0d=2, _0e=2, _0f=6, _10=6, _11=6, _12=6, _13=20, _14=12, _15=2),
    0xB6: _by(4, _0b=20, _0d=14, _0e=16, _10=2, _12=2, _13=2, _14=6, _15=6),
    0xB7: _by(8, _00=10), 0xBF: _by(10, _00=8, _20=8, _40=8, _60=8), 0xC2: _by(2, _01=4, _02=6),
    0xCC: _by(None, _00=10, _01=10, _02=14, _03=10, _10=6, _11=4, _20=4),
    0xD4: _by(8, _03=6, _04=12, _05=12),
    0xD8: _by(6, _01=8, _02=8, _03=8, _04=12),
})
# Where the dialog number sits in the instructions that show text. 0x24 asks a question.
SAYS = {0x1D: 1, 0x24: 1, 0x2B: 5, 0x48: 1, 0x49: 5, 0xB0: 10}
PLAYER = (0x7FFFFFC0, 0x7FFFFFF0, 0x7FFFFFF9)       # the player's own part, in the block numbered 0x7FFFFFF0
SELF = 0x7FFFFFF8


def number(data, at, size=2):
    if at + size > len(data):
        raise IndexError("cut off")
    return int.from_bytes(data[at:at + size], "little")


def read_events(data):
    """{actor: (event numbers, where each starts, constants, code)} of one zone's script file."""
    count = number(data, 0, 4)
    sizes = struct.unpack_from(f"<{count}I", data, 4)
    at, blocks = 4 + 4 * count, {}
    for size in sizes:
        actor, tags = struct.unpack_from("<II", data, at)
        starts = struct.unpack_from(f"<{tags}H", data, at + 8)
        ids = struct.unpack_from(f"<{tags}H", data, at + 8 + 2 * tags)
        table = at + 8 + 4 * tags
        amount = number(data, table, 4)
        constants = struct.unpack_from(f"<{amount}I", data, table + 4)
        length = number(data, table + 4 + 4 * amount, 4)
        code = table + 8 + 4 * amount
        blocks[actor] = ids, starts, constants, data[code:code + length]
        at += size
    return blocks


def read_texts(data):
    """The zone's dialog, by number."""
    body = bytes(byte ^ 0x80 for byte in data[4:])
    count = number(body, 0, 4) // 4
    offsets = [*struct.unpack_from(f"<{count}I", body), len(body)]
    return [body[offsets[i]:offsets[i + 1]] for i in range(count)]


def count_words(text):
    def code(found):        # a control code and what belongs to it
        kind = found[0][1]
        return b" " + found[0][{0x38: 4}.get(kind, 3 if kind in b"\x34\x35\x36\x80\x84\x86\x8c\x92" else 2):]

    text = re.sub(rb"\x7f..{0,2}", code, text, flags=re.S)
    text = re.sub(rb"\[([^/\]]*)/[^\]]*\]", rb"\1", text)        # [he/she]: one of them is shown
    text = text.replace(b"\x08", b" name ")                        # the player's name
    return len(re.findall(rb"[A-Za-z0-9]+(?:'[A-Za-z]+)*", text))


def animation_file(op, value):
    """Number of the file with the animation an instruction waits for."""
    if op == 0x55 and value >= 300:
        value += 39643 if value >= 600 else 25937
    return ANIMATIONS[op] + value


def read_lengths(data):
    """{name: ticks} of the animations in one file."""
    found, at = {}, 0
    while at + 16 <= len(data):
        info = number(data, at + 4, 4)
        size = (info >> 7 & 0x7FFFF) * 16
        if size < 16:
            break
        if info & 0x7F == SCHEDULER and size >= 48 and at + 48 <= len(data):
            found.setdefault(data[at:at + 4], number(data, at + 44, 4))
        at += size
    return found


def said(blocks, event, length_of=lambda file, name: 0):
    """Numbers of the dialog the event can show, and the seconds it stands still on the way: for its pauses, and
    for the animations it waits for, whose ticks length_of(file number, name) gives."""
    todo = [(actor, starts[i]) for actor, (ids, starts, _, _) in blocks.items() for i, n in enumerate(ids) if n == event]
    seen, found, variables, asked = set(), set(), {}, set()
    waits = {}      # actor -> ticks of its pauses, each instruction once
    animations = []     # (actor, file number, name) of each instruction that waits for one
    while todo:
        actor, at = todo.pop()
        if (actor, at) in seen:
            continue
        seen.add((actor, at))
        _, _, constants, code = blocks[actor]

        def value(offset):
            """A constant, or None for one of the script's variables."""
            word = number(code, offset)
            return constants[word & 0x7FFF] if word & 0x8000 and word & 0x7FFF < len(constants) else None

        try:
            op = number(code, at, 1)
            length = LENGTHS.get(op)
            if op == 0x1C:
                waits[actor] = waits.get(actor, 0) + (value(at + 1) or 0)
            elif op in ANIMATIONS and value(at + 1) is not None and at + 15 <= len(code):
                animations.append((actor, animation_file(op, value(at + 1)), code[at + 11:at + 15]))
            if isinstance(length, dict):
                length = length.get(number(code, at + 1, 1), length[None])
            if op in SAYS and (op != 0xB0 or not number(code, at + 1, 1)):
                text = value(at + SAYS[op])
                if text is None:
                    asked.add(number(code, at + SAYS[op]))
                else:
                    found.add(text)
            elif op == 0x03 and value(at + 3) is not None:      # a variable is set: it may be printed later
                variables.setdefault(number(code, at + 1), set()).add(value(at + 3))
            elif op in (0x27, 0x28, 0x29):                      # another actor's part is started
                other, part = number(code, at + 2, 4), number(code, at + 6, 1)
                other = actor if other == SELF else 0x7FFFFFF0 if other in PLAYER else other
                if other in blocks and part < len(blocks[other][1]):
                    todo.append((other, blocks[other][1][part]))
            if op == 0x01:
                todo.append((actor, number(code, at + 1)))
                continue
            if op == 0x02:
                todo.append((actor, number(code, at + 6)))
            elif op == 0x1A:
                todo.append((actor, number(code, at + 1)))
            elif op == 0x3E:
                todo.append((actor, number(code, at + 5)))
            elif op == 0x44:
                todo.append((actor, number(code, at + 3)))
            if op not in (0x00, 0x1B) and length:
                todo.append((actor, at + length))
        except IndexError:
            pass        # ran off the end of the script
    for actor, file, name in animations:
        waits[actor] = waits.get(actor, 0) + length_of(file, name)
    # The actors wait side by side, so the one that waits longest, mostly the scene's director.
    return found.union(*(variables.get(name, ()) for name in asked)), max(waits.values(), default=0) / TICKS


class Cutscenes:
    def __init__(self, game, files):
        """files: {file number: path below the game's folder}."""
        self.game, self.files = game, files
        self.zone = None, None      # zone, its (scripts, dialog)
        self.known = {}             # (zone, event) -> (words, pause)
        self.lengths = {}           # file number -> {name: ticks} of its animations

    def length(self, file, name):
        """Ticks of an animation, 0 when the game's files don't say."""
        if file not in self.lengths:
            try:
                self.lengths[file] = read_lengths((self.game / self.files[file]).read_bytes())
            except (KeyError, IndexError, OSError):
                self.lengths[file] = {}
        return self.lengths[file].get(name, 0)

    def words(self, zone, event):
        """Words of dialog the event can show and the seconds of its pauses and animations, or None when the game's files don't say."""
        if (zone, event) not in self.known:
            try:
                if self.zone[0] != zone:
                    low = zone < 256
                    scripts, texts = ((self.game / self.files[(a if low else b) + zone]).read_bytes() for a, b in (EVENTS, TEXTS))
                    self.zone = zone, (read_events(scripts), read_texts(texts))
                blocks, texts = self.zone[1]
                found, pause = said(blocks, event, self.length)
                total = sum(count_words(texts[i]) for i in found if i < len(texts))
                self.known[zone, event] = (total, pause) if total else None
            except (KeyError, IndexError, OSError, ValueError, struct.error) as error:
                print(f"Dialog of zone {zone}: {error!r}", file=sys.stderr)
                self.known[zone, event] = None
        return self.known[zone, event]

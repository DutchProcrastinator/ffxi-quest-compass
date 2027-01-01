import struct
import tempfile
import unittest
from pathlib import Path

from questcompass import cutscenes
from questcompass.guide import reading


def block(actor, events, constants, code):
    """events: {number: where it starts}."""
    data = struct.pack("<II", actor, len(events)) + struct.pack(f"<{len(events)}H", *events.values())
    data += struct.pack(f"<{len(events)}H", *events) + struct.pack(f"<I{len(constants)}I", len(constants), *constants)
    return data + struct.pack("<I", len(code)) + code + bytes(-len(code) % 4)


def scripts(*blocks):
    return struct.pack(f"<{len(blocks) + 1}I", len(blocks), *map(len, blocks)) + b"".join(blocks)


def dialog(*texts):
    offsets, at = [], 4 * len(texts)
    for text in texts:
        offsets.append(at)
        at += len(text)
    body = struct.pack(f"<{len(texts)}I", *offsets) + b"".join(texts)
    return struct.pack("<I", 0x10000000 + len(body)) + bytes(byte ^ 0x80 for byte in body)


def ref(i):
    return struct.pack("<H", 0x8000 | i)


def var(i):
    return struct.pack("<H", i)


class Script(unittest.TestCase):
    def said(self, *blocks, event=1):
        return cutscenes.said(cutscenes.read_events(scripts(*blocks)), event)[0]

    def test_both_branches_and_a_call(self):
        code = (b"\x02" + var(0) + ref(3) + b"\0" + struct.pack("<H", 12)       # 0: if, else to 12
                + b"\x1d" + ref(0) + b"\x00"                                    # 8
                + b"\x1a" + struct.pack("<H", 16) + b"\x00"                     # 12: call, then end
                + b"\x48" + ref(1) + b"\x1b")                                   # 16
        self.assertEqual(self.said(block(5, {1: 0}, [10, 11, 12, 0], code)), {10, 11})

    def test_another_actors_part_and_a_variable(self):
        first = b"\x29\x08" + struct.pack("<I", 7) + b"\x01" + b"\x03" + var(2) + ref(0) + b"\x1d" + var(2) + b"\x00"
        other = b"\x00\x2b" + struct.pack("<I", 7) + ref(0) + b"\x00"       # part 1 of actor 7 starts at 1
        self.assertEqual(self.said(block(5, {1: 0}, [20], first), block(7, {8: 0, 9: 1}, [21], other)), {20, 21})

    def test_pauses_of_the_actor_that_waits_longest(self):
        director = b"\x1c" + ref(0) + b"\x1c" + ref(0) + b"\x29\x08" + struct.pack("<I", 7) + b"\x00\x00"
        other = b"\x1c" + ref(0) + b"\x00"
        found = cutscenes.said(cutscenes.read_events(scripts(block(5, {1: 0}, [90], director), block(7, {9: 0}, [60], other))), 1)
        self.assertEqual(found, (set(), 3.0))

    def test_animations_waited_for(self):
        wait = b"\x55" + ref(0) + struct.pack("<2I", 5, 5) + b"cam1"
        asked = []
        found = cutscenes.said(cutscenes.read_events(scripts(block(5, {1: 0}, [310], wait + b"\x00"))), 1,
                               lambda file, name: asked.append((file, name)) or 120)
        self.assertEqual((found[1], asked), (2.0, [(30704 + 310 + 25937, b"cam1")]))

    def test_lengths_of_animations(self):
        def chunk(name, kind, ticks):
            return name + struct.pack("<I", 3 << 7 | kind) + bytes(36) + struct.pack("<I", ticks)
        data = chunk(b"cam1", 6, 5) + chunk(b"cam1", 7, 90) + chunk(b"cam2", 7, 30) + b"cut"
        self.assertEqual(cutscenes.read_lengths(data), {b"cam1": 90, b"cam2": 30})

    def test_other_events_are_left_out(self):
        code = b"\x1d" + ref(0) + b"\x00\x1d" + ref(1) + b"\x00"
        self.assertEqual(self.said(block(5, {1: 0, 2: 4}, [10, 11], code), event=2), {11})

    def test_cut_off_or_unknown_code_ends_quietly(self):
        for code in (b"\x1d", b"\xf0\x1d" + ref(0), b"\x01\xff\xff"):
            self.assertEqual(self.said(block(5, {1: 0}, [10], code)), set())


class Words(unittest.TestCase):
    def test_codes_are_not_words(self):
        text = b"Well, \x08! You're here.\x07\x7f\x85[he's/she's] back\x7f1\x00\x07"
        self.assertEqual(cutscenes.count_words(text), 6)

    def test_from_the_files(self):
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "s").write_bytes(scripts(block(5, {1: 0}, [1], b"\x1d" + ref(0) + b"\x23\x00")))
            Path(folder, "t").write_bytes(dialog(b"Not this.", b"Three words here."))
            found = cutscenes.Cutscenes(Path(folder), {5820 + 3: "s", 6420 + 3: "t"})
            self.assertEqual(found.words(3, 1), (3, 0))
            self.assertIsNone(found.words(3, 2))
            self.assertIsNone(found.words(4, 1))

    def test_reading_time(self):
        self.assertEqual(reading(0.2), "Under a minute of cutscene.")
        self.assertEqual(reading(3.2), "About 3 min of cutscene.")
        self.assertEqual(reading(3.2, True), "About 3 min in one of the cutscenes of this quest.")
        self.assertEqual(reading(3.2, False, True), "About 3 min of cutscene at your speed.")
        self.assertEqual(reading(3.2, True, True), "About 3 min in one of the cutscenes of this quest, at your speed.")


if __name__ == "__main__":
    unittest.main()

"""Read the game's own map table and map images. Nothing is written to the game folder."""
import io
import json
import os
import re
import shutil
import struct
import sys
import threading
import zlib
import xml.etree.ElementTree as ET
from pathlib import Path

from .cutscenes import Cutscenes
from .floors import KEY, Floors, zone_file

GAME = "Program Files (x86)/PlayOnline/SquareEnix/FINAL FANTASY XI"
# Below Windower's folder. In a Wine prefix that is drive_c/WINDOWER, and the game is drive_c/GAME.
WINDOWER = "Windower4"
XIPIVOT = "addons/XIPivot/data"
ADDON_DATA = "addons/vanasuitelink/data"
SUPERWARP = "addons/superwarp/superwarp.lua"    # another add-on, not ours
IMAGE = re.compile(rb"m_(.{3})_(\d\d)\x28\0\0\0", re.S)
# Two neighbouring entries, Bastok Markets [S] and North Gustaberg [S], mark the table.
ANCHOR = re.compile(rb"\x57\0\0\x01\x01\x04.{8}\x58\0\0\x01\x01\x01", re.S)
ENTRY = 14
FILE_BASES = (53295, 5312)
QUALITY = 90            # of saved maps; those up to SMALL pixels wide, the game's own, are kept exact
SMALL = 1024


def find_map_table(dll):
    """Return {zone: [(map number, scale, offset x, offset y, file index), ...]}."""
    anchor = ANCHOR.search(dll)
    if not anchor:
        raise ValueError("map table not found in FFXiMain.dll")

    def valid(at):
        zone, = struct.unpack_from("<H", dll, at)
        return 0 < zone < 400 and 0 < dll[at + 5] <= 16

    start = end = anchor.start()
    while valid(start - ENTRY):
        start -= ENTRY
    while valid(end):
        end += ENTRY
    zones = {}
    for at in range(start, end, ENTRY):
        zone, = struct.unpack_from("<H", dll, at)
        index, dx, dy = struct.unpack_from("<Hhh", dll, at + 8)
        zones.setdefault(zone, []).append((dll[at + 2], dll[at + 5] * 0.2, dx, dy, index))
    return zones


def to_map(entry, x, y):
    """World position (y is north) to a position on a map of 512x512."""
    _, scale, dx, dy, _ = entry
    return x * scale - dx, -y * scale - dy


def cell_name(px, py):
    column, row = int((px - 16) // 32), int((py - 16) // 32)
    return f"{chr(65 + column)}-{row + 1}" if 0 <= column < 15 and 0 <= row < 15 else ""


def cell_center(name):
    column, row = name.split("-")
    return 32 + (ord(column) - 65) * 32, 32 + (int(row) - 1) * 32


def decode(data):
    from PIL import Image
    match = IMAGE.search(data)
    at = match.end() - 4
    width, height = struct.unpack_from("<ii", data, at + 4)
    at += 40
    if data[at:at + 4] == b"3TXD":
        size, = struct.unpack_from("<I", data, at + 4)
        head = struct.pack("<4s7I44x", b"DDS ", 124, 0x81007, height, width, size, 0, 0)
        head += struct.pack("<2I4s5I", 32, 4, b"DXT3", 0, 0, 0, 0, 0) + struct.pack("<5I", 0x1000, 0, 0, 0, 0)
        return Image.open(io.BytesIO(head + data[at + 12:at + 12 + size])).convert("RGB")
    at += 4
    image = Image.frombytes("P", (width, height), data[at + 1024:at + 1024 + width * height])
    image.putpalette(b"".join(bytes((data[i + 2], data[i + 1], data[i])) for i in range(at, at + 1024, 4)))
    return image.convert("RGB").transpose(Image.Transpose.FLIP_TOP_BOTTOM)


def grid_shift(image):
    """[across, down]: how far from where squares are drawn this picture's grid lines are, of the 512 of a
    map. 0 where they are centred at 16.5 + 32n, as on the game's own maps and most others; -0.5 where they
    are at 16 + 32n, such as on Remapster's map pack, and -1 on a few maps of other packs. Read from the
    picture, so any pack is right."""
    grey = image.convert("L")
    width, height = grey.size
    if width < 512:     # no map is
        return [0, 0]
    pixels, times = grey.load(), width / 512

    def light(at, vertical):
        """How light the picture is across a line at this place of 512, away from the edges."""
        exact = at * times - 0.5
        first, part, total = int(exact), exact - int(exact), 0
        for other in range(int(40 * times), int(470 * times), max(1, int(3 * times))):
            a, b = (pixels[x, other] if vertical else pixels[other, x] for x in (first, first + 1))
            total += a + (b - a) * part
        return total

    def shift(vertical):
        darkness = {move: sum(light(16.5 + move + 32 * n, vertical) for n in range(1, 14)) for move in (0, -0.5, -1)}
        return min(darkness, key=darkness.get)       # the usual place, when nothing tells them apart

    return [shift(True), shift(False)]


def find_ignoring_case(root, relative):
    path = Path(root)
    for part in relative.split("/"):
        if not (path / part).exists():
            try:
                part = next(n for n in os.listdir(path) if n.lower() == part.lower())
            except (StopIteration, OSError):
                return None
        path /= part
    return path


def write(target, data):
    """Never leaves half a file behind."""
    target.parent.mkdir(parents=True, exist_ok=True)
    part = target.with_name(target.name + ".part")
    part.write_bytes(data)
    os.replace(part, target)


class SavedMaps:
    """Maps kept compressed on this computer, with what is needed to show them without the game's folder."""
    def __init__(self, folder):
        self.folder, self.lock = Path(folder), threading.Lock()
        self.table = self.folder / "zones.json"

    def find(self, zone, number):
        return next(self.folder.glob(f"{zone}-{number}-*.webp"), None)

    def add(self, zone, number, source):
        """The saved map, made again when the game shows another file for it."""
        stamp = zlib.crc32(f"{source}{source.stat().st_mtime_ns}".encode())
        target = self.folder / f"{zone}-{number}-{stamp:08x}.webp"
        with self.lock:
            if not target.exists():
                image, data = decode(source.read_bytes()), io.BytesIO()
                image.save(data, "WEBP", lossless=image.width <= SMALL, quality=QUALITY)
                write(target, data.getvalue())
                for old in self.folder.glob(f"{zone}-{number}-*.webp"):
                    if old != target:
                        old.unlink()
        return target

    def keep_table(self, zones, names):
        data = json.dumps({"zones": zones, "names": names}).encode()
        if not self.table.exists() or self.table.read_bytes() != data:
            write(self.table, data)

    def keep_reports(self, folder):
        """The add-on's last files, so the last known place can be shown too. They keep their time."""
        for name in ("position.json", "progress.json", "profile.json", "items.json"):
            if (folder / name).exists():
                self.folder.mkdir(parents=True, exist_ok=True)
                part = self.folder / f"{name}.part"
                shutil.copy2(folder / name, part)
                try:
                    json.loads(part.read_text(encoding="utf8"))
                except ValueError:      # caught while the add-on was writing it: the older copy is better
                    part.unlink()
                    continue
                os.replace(part, self.folder / name)


class OfflineMaps:
    """Stands in for GameMaps while the game's folder is not there."""
    def __init__(self, saved):
        self.saved = saved
        table = json.loads(saved.table.read_text(encoding="utf8"))
        self.zones = {int(zone): [tuple(entry) for entry in entries] for zone, entries in table["zones"].items()}
        self.names = {int(zone): name for zone, name in table["names"].items()}

    def floor(self, *_):
        return None         # the ground is in the game's files

    def height(self, *_):
        return None

    def dialog(self, *_):
        return None         # so are the cutscenes

    def image(self, zone, number):
        return self.saved.find(zone, number)

    def save_zone(self, zone):
        pass


class GameMaps:
    def __init__(self, game, windower, cache, saved=None):
        """saved: the SavedMaps to keep maps in, or None to only use the cache."""
        self.saved, self.shown = saved, {}      # shown: (zone, map number) to the saved file, once checked against the game's
        self.windower = Path(windower)
        self.game = Path(game)
        self.cache = Path(cache)
        dll = (self.game / "FFXiMain.dll").read_bytes()
        self.zones = find_map_table(dll)
        at = dll.find(KEY)
        self.keys = dll[at:at + 256] if at >= 0 else None
        self.floors = None, None        # zone, its ground
        self.files = self._file_table()
        self.names = self._zone_names()
        self.dialog = Cutscenes(self.game, self.files).words

    def floor(self, zone, x, north, height, reach=None):
        """Which of the zone's maps belongs to this position, or None when the game's files don't say.
        reach: how far below the position the ground may be; any distance when None."""
        numbers = [entry[0] for entry in self.zones.get(zone, [])]
        if len(numbers) < 2 or not self.keys:
            return None
        ground = self.ground(zone)
        number = ground and ground.at(x, north, height, reach)
        return numbers.index(number) if number in numbers else None

    def height(self, zone, x, north, index):
        """How high the ground is at a place on one of the zone's maps, None when the game's files don't say."""
        ground = self.ground(zone) if self.keys else None
        return ground and ground.height_at(x, north, self.zones[zone][index][0])

    def ground(self, zone):
        if self.floors[0] != zone:
            try:
                ground = Floors((self.game / self.files[zone_file(zone)]).read_bytes(), self.keys)
            except (KeyError, IndexError, OSError, ValueError, struct.error) as error:
                print(f"Floors of zone {zone}: {error!r}", file=sys.stderr)
                ground = None
            self.floors = zone, ground
        return self.floors[1]

    def _file_table(self):
        table = {}
        for number in range(1, 10):
            suffix = str(number) if number > 1 else ""
            folder = self.game / f"ROM{number}" if number > 1 else self.game
            try:
                used = (folder / f"VTABLE{suffix}.DAT").read_bytes()
                where = (folder / f"FTABLE{suffix}.DAT").read_bytes()
            except OSError:
                continue
            for index, value in enumerate(used):
                if value == number:
                    place, = struct.unpack_from("<H", where, index * 2)
                    table[index] = f"ROM{suffix}/{place >> 7}/{place & 127}.DAT"
        return table

    def _zone_names(self):
        text = (self.windower / "res/zones.lua").read_text(encoding="utf8")
        found = re.findall(r'\{id=(\d+),en="((?:[^"\\]|\\.)*)"', text)
        return {int(number): name.replace("\\", "") for number, name in found}

    def overlays(self):
        """XIPivot's overlay folders, the winning one first."""
        base = self.windower / XIPIVOT
        try:
            names = ET.fromstring((base / "settings.xml").read_text(encoding="utf-8-sig", errors="replace").split("?>", 1)[-1]).findtext(".//overlays") or ""
        except (OSError, ET.ParseError):
            return []
        folders = (find_ignoring_case(base / "DATs", name.strip()) for name in names.split(",") if name.strip())
        return [folder for folder in folders if folder]

    def dat(self, number):
        """The contents of a game file by its number, from an overlay if one has it, or None."""
        relative = self.files.get(number)
        if not relative:
            return None
        for path in [*(find_ignoring_case(o, relative) for o in self.overlays()), self.game / relative]:
            if path and path.is_file():
                try:
                    return path.read_bytes()
                except OSError:
                    return None
        return None

    def file_for(self, zone, entry):
        """The image the game shows for this map, or None."""
        for base in FILE_BASES:
            relative = self.files.get(base + entry[4])
            original = relative and self.game / relative
            if not original or not original.exists():
                continue
            with original.open("rb") as file:
                match = IMAGE.search(file.read(600))
            if match and match[1].isdigit() and int(match[1]) == zone:
                for overlay in self.overlays():
                    path = find_ignoring_case(overlay, relative)
                    if path:
                        return path
                return original
        return None

    def image(self, zone, number):
        """Picture of a map, made once per version of the file: a saved one, or a PNG in the cache."""
        entry = self.zones[zone][number]
        if self.saved:
            path = self.shown.get((zone, number))
            if path and path.exists():
                return path
        source = self.file_for(zone, entry)
        if not source:
            return self.saved and self.saved.find(zone, number)
        if self.saved:
            try:
                path = self.shown[zone, number] = self.saved.add(zone, number, source)
                for old in self.cache.glob(f"{zone}-{number}-*.png"):
                    old.unlink()
                return path
            except (OSError, KeyError) as error:        # no room, or Pillow without WebP
                print(f"Can't save the map of zone {zone}: {error!r}", file=sys.stderr)
        target = self.cache / f"{zone}-{number}-{zlib.crc32(f"{source}{source.stat().st_mtime_ns}".encode()):08x}.png"
        if not target.exists():
            self.cache.mkdir(parents=True, exist_ok=True)
            for old in self.cache.glob(f"{zone}-{number}-*.png"):
                old.unlink()
            decode(source.read_bytes()).save(target, compress_level=1)
        return target

    def save_zone(self, zone):
        """Saves all maps of a zone in the background, also those of floors not looked at."""
        def work():
            for number in range(len(self.zones.get(zone, []))):
                try:
                    self.image(zone, number)
                except (OSError, ValueError, AttributeError, struct.error) as error:
                    print(f"Map {number + 1} of zone {zone}: {error!r}", file=sys.stderr)
        if self.saved:
            threading.Thread(target=work, daemon=True).start()

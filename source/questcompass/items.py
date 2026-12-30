"""Item icons from the game's own item files. Nothing is written to the game folder."""
import io
import struct
from pathlib import Path

# Which file holds which item ids, and where each file starts. Gil (65535) has a file of its own.
FILES = [(0x0000, 0x1000, "ROM/118/106.DAT"), (0x1000, 0x2000, "ROM/118/107.DAT"), (0x2000, 0x2200, "ROM/118/110.DAT"),
         (0x2200, 0x2800, "ROM/301/115.DAT"), (0x2800, 0x4000, "ROM/118/109.DAT"), (0x4000, 0x5A00, "ROM/118/108.DAT"),
         (0x5A00, 0x7000, "ROM/286/73.DAT"), (0x7000, 0x7400, "ROM/217/21.DAT"), (0xFFFF, 0x10000, "ROM/174/48.DAT")]
RECORD, ICON = 0x1400, 0x280
ROTATE = bytes(((b >> 5) | (b << 3)) & 255 for b in range(256))     # every byte of a record is stored turned by five bits
SIDE = 32


def decode_icon(record):
    """The picture in one record as a PNG, None when the record holds none."""
    from PIL import Image
    record = record.translate(ROTATE)
    head = ICON + 4 + 17        # the size, a type byte and a name of 16
    if len(record) < head + 40 + 1024 + SIDE * SIDE:
        return None
    size, width, height, _, bits = struct.unpack_from("<IiiHH", record, head)
    if (size, width, height, bits) != (40, SIDE, SIDE, 8):
        return None
    colours = record[head + 40:head + 40 + 1024]
    # Blue, green, red and alpha; the game counts 128 as solid.
    table = [(colours[i + 2], colours[i + 1], colours[i], min(255, colours[i + 3] * 2)) for i in range(0, 1024, 4)]
    pixels = record[head + 40 + 1024:head + 40 + 1024 + SIDE * SIDE]
    image = Image.new("RGBA", (SIDE, SIDE))
    image.putdata([table[p] for p in pixels])
    out = io.BytesIO()
    image.transpose(Image.Transpose.FLIP_TOP_BOTTOM).save(out, "PNG")
    return out.getvalue()


def icon(game, number):
    """The icon of an item as a PNG, or None. game: the folder of FINAL FANTASY XI."""
    for first, end, name in FILES:
        if first <= number < end:
            try:
                with (Path(game) / name).open("rb") as file:
                    file.seek((number - first) * RECORD)
                    record = file.read(RECORD)
            except OSError:
                return None
            if len(record) < 4 or struct.unpack("<I", record[:4].translate(ROTATE))[0] != number:
                return None
            return decode_icon(record)
    return None

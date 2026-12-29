"""The expansions' title banners, from the game's own menu files. Nothing is written to the game folder."""
import io
import struct
from pathlib import Path

# Expansion id (guide.EXPANSIONS): the file, the picture in it, and which strip of the picture (None: all of it).
# The Voracious Resurgence has none that was found. Abyssea has three; this is Vision of Abyssea.
BANNERS = {"original": ("ROM/333/10.DAT", "gf_logoeffxi", None),
           "zilart": ("ROM/118/112.DAT", "menu    ex1us", 0),
           "cop": ("ROM/118/112.DAT", "menu    ex1us", 1),
           "toau": ("ROM/118/112.DAT", "menu    ex1us", 2),
           "wotg": ("ROM/118/112.DAT", "menu    ex1us", 3),
           "acp": ("ROM/118/112.DAT", "menu    ex1us", 4),
           "amk": ("ROM/118/112.DAT", "menu    ex2us", 0),
           "asa": ("ROM/118/112.DAT", "menu    ex2us", 1),
           "abyssea": ("ROM/118/112.DAT", "menu    ex2us", 2),
           "soa": ("ROM/118/112.DAT", "menu    ex5us", 0),
           "rov": ("ROM/333/10.DAT", "gf_logoegf_logo", None)}
STRIP = 48          # the height of one banner in a picture that holds several


def decode_texture(data, name):
    """The picture of that name in a menu file as an RGBA image, None when it isn't there."""
    from PIL import Image
    at = data.find(name.encode().ljust(16) + struct.pack("<I", 40))    # the name, then a bitmap header
    if at < 0:
        return None
    at += 16
    width, height = struct.unpack_from("<ii", data, at + 4)
    at += 40
    if data[at:at + 4] != b"3TXD" or not (0 < width <= 2048 and 0 < height <= 2048):
        return None
    size, = struct.unpack_from("<I", data, at + 4)
    head = struct.pack("<4s7I44x", b"DDS ", 124, 0x81007, height, width, size, 0, 0)
    head += struct.pack("<2I4s5I", 32, 4, b"DXT3", 0, 0, 0, 0, 0) + struct.pack("<5I", 0x1000, 0, 0, 0, 0)
    image = Image.open(io.BytesIO(head + data[at + 12:at + 12 + size])).convert("RGBA")
    image.putalpha(image.getchannel("A").point(lambda a: min(255, a * 2)))     # the game counts half as solid
    return image


def banner(game, expansion):
    """The banner of an expansion as a PNG, cut to what shows, or None. game: the folder of FINAL FANTASY XI."""
    if expansion not in BANNERS:
        return None
    file, name, strip = BANNERS[expansion]
    try:
        image = decode_texture((Path(game) / file).read_bytes(), name)
    except OSError:
        return None
    if image is None:
        return None
    if strip is not None:
        image = image.crop((0, strip * STRIP, image.width, (strip + 1) * STRIP))
    box = image.getchannel("A").point(lambda a: 255 if a > 24 else 0).getbbox()
    if not box:
        return None
    out = io.BytesIO()
    image.crop(box).save(out, "PNG")
    return out.getvalue()

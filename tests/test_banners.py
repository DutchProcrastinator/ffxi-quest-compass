import io
import struct
import tempfile
import unittest
from pathlib import Path

from questcompass import banners
from questcompass.guide import EXPANSIONS


def texture(name, width, height, blocks):
    """A picture as a menu file holds it: flag, name, bitmap header, then DXT3 blocks."""
    head = struct.pack("<IiiHH", 40, width, height, 1, 8) + bytes(24)
    return b"\xa1" + name.encode().ljust(16) + head + b"3TXD" + struct.pack("<II", len(blocks), 16) + blocks


def block(alpha):
    """4x4 white pixels with one alpha, 0 to 15."""
    return bytes((alpha * 17,)) * 8 + struct.pack("<HHI", 0xFFFF, 0xFFFF, 0)


class BannerTest(unittest.TestCase):
    def test_strip(self):
        # Two strips of 48 rows, 16 wide. Only the second shows, in its left half and at half alpha: solid to the game.
        empty, shown = block(0) * 4, block(8) * 2 + block(0) * 2
        blocks = empty * 12 + shown * 12
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "ROM/118/112.DAT"
            target.parent.mkdir(parents=True)
            target.write_bytes(b"other things" + texture("menu    ex1us", 16, 96, blocks))
            self.assertIsNone(banners.banner(folder, "zilart"))       # the empty strip
            png = banners.banner(folder, "cop")
            self.assertIsNone(banners.banner(folder, "soa"))          # no such picture in the file
            self.assertIsNone(banners.banner(folder, "rov"))          # no such file
            self.assertIsNone(banners.banner(folder, "tvr"))          # no banner known
        from PIL import Image
        image = Image.open(io.BytesIO(png))
        self.assertEqual(image.size, (8, 48))
        self.assertEqual(image.getpixel((0, 0))[3], 255)

    def test_ids(self):
        self.assertLessEqual(set(banners.BANNERS), {e[0] for e in EXPANSIONS})


if __name__ == "__main__":
    unittest.main()

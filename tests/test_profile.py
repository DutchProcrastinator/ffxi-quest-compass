import struct
import tempfile
import unittest
from pathlib import Path

from questcompass import demo, items, profile

LISTS = {
    "jobs": '[0] = {id=0,en="None",ens="NON"},\n    [1] = {id=1,en="Warrior",ens="WAR"},\n    [13] = {id=13,en="Ninja",ens="NIN"},',
    "skills": '[1] = {id=1,en="Hand-to-Hand",category="Combat"},\n    [48] = {id=48,en="Fishing",category="Synthesis"},',
    "items": '[4096] = {id=4096,en="Fire Crystal",category="Usable",stack=12},',
    "item_descriptions": '[4096] = {id=4096,en="A crystal.\\nIt is \\"warm\\".",ja="x"},',
    "spells": '[896] = {id=896,en="Shantotto",type="Trust",levels={[1]=1}},',
    "zones": '[234] = {id=234,en="Bastok Mines"},',
    "titles": '[3] = {id=3,en="Dread Dragon Slayer"},',
}


class ProfileTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        lists = Path(folder.name) / "Windower4/res"
        lists.mkdir(parents=True)
        for name, rows in LISTS.items():
            (lists / f"{name}.lua").write_text(f"return {{\n    {rows}\n}}\n", encoding="utf8")
        self.res = profile.Resources(Path(folder.name) / "Windower4")

    def test_profile(self):
        about = demo.about("profile") | {"skills": {"hand_to_hand": 5, "fishing": 42}}
        page = profile.profile(self.res, about)
        self.assertEqual([(j["name"], j["level"], j["master"], j["now"]) for j in page["jobs"]],
                         [("Warrior", 99, 24, "main"), ("Ninja", 37, 0, "support")])
        self.assertEqual(page["skills"], [{"name": "Combat skills", "rows": [["Hand-to-Hand", 5]]},
                                          {"name": "Craft skills", "rows": [["Fishing", 42]]}])
        facts = dict(page["facts"])
        self.assertEqual(facts["Play time"], "84 days, 11 hours")
        self.assertEqual(facts["Nation"], "Bastok, rank 7")
        self.assertEqual(facts["Home point"], "Bastok Mines")
        self.assertEqual(page["title"], "Dread Dragon Slayer")
        self.assertEqual(page["trusts"], ["Shantotto"])
        self.assertEqual(page["missing"], [])

    def test_nothing_sent(self):
        self.assertEqual(profile.profile(self.res, {}), {"known": False})
        page = profile.profile(self.res, {"name": "Adventurer", "trusts": {}, "merits": {}})
        self.assertEqual(page["facts"], [])
        self.assertIsNone(page["ascension"])
        self.assertIn("play time", page["missing"])

    def test_a_time_stamp_is_no_play_time(self):
        self.assertNotIn("Play time", dict(profile.profile(self.res, {"played": 1_800_000_000})["facts"]))

    def test_trust_ascension(self):
        def bits(*records):
            data = bytearray(128)
            for record in records:
                data[(record - 1024) // 8] |= 1 << (record - 1024) % 8
            return data.hex()
        self.assertEqual(profile.ascension(bits()), [(1, 1), (2, 0), (3, 0), (4, 0)])
        self.assertEqual(profile.ascension(bits(1093, 1102, 1103, 1109, 1094, 1095)), [(1, 3), (2, 2), (3, 1), (4, 1)])

    def test_bags_and_equipment(self):
        held = {"bags": {"satchel": {"size": 80, "items": [[4096, 12], [5, 1]]}, "inventory": {"size": 30, "items": {}}},
                "equipment": {"head": 4096}}
        bags = profile.inventory(self.res, held)["bags"]
        self.assertEqual([(b["name"], b["used"], b["size"]) for b in bags], [("Inventory", 0, 30), ("Mog Satchel", 2, 80)])
        self.assertEqual(bags[1]["items"][0], {"id": 4096, "name": "Fire Crystal", "count": 12, "text": 'A crystal.\nIt is "warm".'})
        self.assertEqual(bags[1]["items"][1]["name"], "Item 5")
        worn = profile.equipment(self.res, held)
        self.assertEqual(len(worn["slots"]), 16)
        self.assertEqual([s["slot"] for s in worn["slots"] if s["item"]], ["Head"])
        self.assertFalse(profile.equipment(self.res, {})["known"])


class IconTest(unittest.TestCase):
    def test_icon(self):
        turn = bytes(((b << 5) | (b >> 3)) & 255 for b in range(256))     # as the game stores it
        record = bytearray(items.RECORD)
        struct.pack_into("<I", record, 0, 4096)
        at = items.ICON + 4 + 17
        struct.pack_into("<IiiHH", record, at, 40, 32, 32, 1, 8)
        record[at + 40 + 4:at + 40 + 8] = bytes((10, 20, 30, 128))        # colour 1: blue, green, red, alpha
        record[at + 40 + 1024] = 1                                        # the first pixel is the bottom left one
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "ROM/118/107.DAT"
            target.parent.mkdir(parents=True)
            target.write_bytes(bytes(record).translate(turn))
            png = items.icon(folder, 4096)
            self.assertIsNone(items.icon(folder, 4097))
            self.assertIsNone(items.icon(folder, 100))
        import io
        from PIL import Image
        image = Image.open(io.BytesIO(png))
        self.assertEqual(image.getpixel((0, 31)), (30, 20, 10, 255))
        self.assertEqual(image.getpixel((0, 0))[3], 0)

"""The currencies page: numbers out of the game's two packets."""
import unittest

from questcompass.currencies import TABLE, listing


def packet(menu, **amounts):
    data = bytearray(max(at + size for at, size, *_ in TABLE["menus"][menu]))
    for at, size, name, _ in TABLE["menus"][menu]:
        data[at:at + size] = amounts.get(name, 0).to_bytes(size, "little")
    return data.hex()


def amounts(page):
    return {name: amount for group in page["groups"] for name, amount in group["rows"]}


class Currencies(unittest.TestCase):
    def test_read(self):
        page = listing({"gil": 5, "currencies": {"1": [1700000000, packet("1", **{"Beastman Seals": 300, "Sparks of Eminence": 99999})],
                                                "2": [1700000000, packet("2", **{"Bayld": 123456})]}})
        found = amounts(page)
        self.assertEqual((found["Beastman Seals"], found["Sparks of Eminence"], found["Bayld"], found["Cruor"]), (300, 99999, 123456, 0))
        self.assertEqual(page["gil"], 5)
        self.assertTrue(all(m["at"] for m in page["seen"]))

    def test_never_seen(self):
        self.assertEqual(listing({}), {"gil": None, "groups": [], "seen": [{"menu": "Currencies", "at": None}, {"menu": "Currencies 2", "at": None}]})

    def test_short_packet(self):
        """What fits is read, the rest is left out."""
        short = packet("2", **{"Bayld": 7})[:16]
        self.assertEqual(amounts(listing({"currencies": {"2": [1700000000, short]}})), {"Bayld": 7})


if __name__ == "__main__":
    unittest.main()

"""Auction House prices: reading FFXIAH's category pages and marking what sells for a lot."""
import unittest

from questcompass import prices, upgrades


def row(number, gil, rate, stack=False):
    slash = "/?stack=1" if stack else ""
    return (f"<tr><td><a href='/item/{number}'><img></a></td><td><a class=ucwords "
            f"href='http://www.ffxiah.com/item/{number}/a-thing{slash}'>a thing</a></td>"
            f"<td><span class=number-format>{gil}</span></td><td><span class=stock>3</span></td>"
            f"<td class=sales-rate>{rate}</td></tr>")


class Prices(unittest.TestCase):
    def test_parse(self):
        page = "<table><tr><th>Item</th></tr>" + row(4096, 1000, "7.1") + row(4096, 10000, "78.8", True) + "</table>"
        self.assertEqual(prices.parse(page), {"4096": {"single": [1000, 7.1], "stack": [10000, 78.8]}})

    def test_fetch_reads_every_category(self):
        pages = {"/browse": "<a href='/browse/2/daggers'>x</a><a href='/browse/35/crystals'>y</a>",
                 "/browse/2/daggers": row(1, 5, "1"), "/browse/35/crystals": row(2, 6, "2", True)}
        found = prices.fetch("Asura", lambda path, server: pages[path], pause=0)
        self.assertEqual(found, {"1": {"single": [5, 1.0]}, "2": {"stack": [6, 2.0]}})
        with self.assertRaises(ValueError):
            prices.fetch("Asura", lambda path, server: "", pause=0)

    def test_mark_sells(self):
        def item(number, count=1):
            return {"id": number, "name": f"Item {number}", "count": count}
        bags = [{"key": "inventory", "name": "Inventory", "items": [item(1, 2), item(2), item(3), item(4)]},
                {"key": "sack", "name": "Mog Sack", "items": [item(1), item(5) | {"keep": "Don't sell."}]}]
        known = {"1": {"single": [900, 1.0], "stack": [12000, 2.0]}, "2": {"single": [50000, 0.2]},
                 "3": {"single": [90000, 0.0]}, "4": {"single": [9999, 5.0]}, "5": {"single": [70000, 1.0]}}
        page = prices.mark_sells({"bags": bags, "split": []}, known, 10000)
        marked = [bool(i.get("sell")) for bag in page["bags"] for i in bag["items"]]
        self.assertEqual(marked, [True, True, False, False, True, True])      # never sold and too cheap are not
        self.assertEqual([(i["id"], i["where"]) for i in page["sells"]],       # dearest first, without what to keep
                         [(2, "1 in Inventory"), (1, "2 in Inventory, 1 in Mog Sack")])
        self.assertEqual(page["sells"][0]["price"], "50,000 gil each (about 1 sold a week)")

    def test_daily(self):
        kinds = {"single": [90000, 0.5], "stack": [20000, 2.0]}
        self.assertEqual(prices.worth(kinds, 10000, True), (20000, "20,000 gil a stack (about 2 sold a day)"))
        self.assertIsNone(prices.worth(kinds, 50000, True))

    def test_junk(self):
        lists = {"items": {1: {"en": "Orc Mask"}, 2: {"en": "Cure II", "flags": upgrades.SCROLL},
                           3: {"en": "Cure III", "flags": upgrades.SCROLL}, 4: {"en": "Cipher: Zeid", "flags": upgrades.NO_SALE},
                           5: {"en": "Snow Gem"}, 6: {"en": "Bone Chip"}},
                 "spells": {2: {"en": "Cure II"}, 3: {"en": "Cure III"}, 900: {"en": "Zeid"}}}
        rows = [{"id": n, "name": lists["items"][n]["en"], "count": 1} for n in range(1, 7)]
        rows[4]["sell"] = "Auction House."      # sells for a lot: not junk
        page = {"bags": [{"key": "inventory", "name": "Inventory", "items": rows}]}
        found = upgrades.junk(page, lambda kind: lists[kind], {"spells": [2], "trusts": [900]}, None, {"1": 0, "5": 3987})
        self.assertEqual([(i["name"], i["why"]) for i in found],
                         [("Cipher: Zeid", "You know this already. Drop it: no shop buys it."),
                          ("Cure II", "You know this already. Sell it to a shop."),
                          ("Orc Mask", "No known use. Drop it: no shop buys it.")])

        self.assertEqual([i["id"] for i in rows if "junk" in i], [1, 2, 4])

    def test_junk_list_is_shipped(self):
        self.assertGreater(len(upgrades.unused()), 10)


if __name__ == "__main__":
    unittest.main()

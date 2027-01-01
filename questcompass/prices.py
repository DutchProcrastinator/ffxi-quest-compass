"""Auction House prices from FFXIAH, for the Inventories page. No GUI code.

FFXIAH has no file with every price. Its category pages list each item with its median price, stock and sales
per day on one server, so reading all of them (about 70 pages) gives that server's whole list. It is read only
after the player chose a server, kept for a week, and never committed: the prices are FFXIAH's."""
import re
import time
from urllib.request import Request, urlopen

SITE = "https://www.ffxiah.com"
# The server numbers FFXIAH keeps in its "sid" cookie.
SERVERS = {"Asura": 28, "Bahamut": 1, "Bismarck": 25, "Carbuncle": 6, "Cerberus": 23, "Fenrir": 7, "Lakshmi": 27,
           "Leviathan": 11, "Odin": 12, "Phoenix": 5, "Quetzalcoatl": 16, "Ragnarok": 20, "Shiva": 2, "Siren": 17,
           "Sylph": 8, "Valefor": 9}
LIMITS = (5_000, 10_000, 50_000, 100_000, 500_000, 1_000_000)      # gil, what counts as selling for a lot
LIMIT = 100_000      # medians run high: on Asura nine items in ten are listed at 10,000 or more
KEPT, RETRY = 7 * 86400, 15 * 60        # seconds: how long a list is used, and the wait after a failed read
PAUSE = 0.3                             # seconds between two pages, to go easy on the site


def parse(page):
    """{item number as text: {"single" or "stack": [median gil, sales a day]}} from a category page."""
    found = {}
    for row in page.split("<tr")[1:]:
        link = re.search(r"/item/(\d+)/[^'\"]*?(\?stack=1)?['\"]", row)
        price = re.search(r"class=['\"]?number-format['\"]?>([\d,]+)<", row)
        rate = re.search(r"class=['\"]?sales-rate['\"]?>([\d.]+)<", row)
        if link and price and rate:
            kind = "stack" if link[2] else "single"
            found.setdefault(link[1], {})[kind] = [int(price[1].replace(",", "")), float(rate[1])]
    return found


def read(path, server):
    request = Request(SITE + path, headers={"Cookie": f"sid={SERVERS[server]}"})
    with urlopen(request, timeout=30) as answer:
        return answer.read().decode("utf8", "replace")


def fetch(server, page=read, pause=PAUSE):
    """Every price on a server. Raises OSError when a page can't be read, ValueError when none holds prices."""
    categories = sorted(set(re.findall(r"/browse/\d+/[a-z0-9-]+", page("/browse", server))))
    found = {}
    for path in categories:
        time.sleep(pause)
        for number, kinds in parse(page(path, server)).items():
            found.setdefault(number, {}).update(kinds)
    if not found:
        raise ValueError("no prices on FFXIAH's pages")
    return found


def often(rate):
    if rate >= 1:
        return f"about {round(rate)} sold a day"
    return f"about {round(rate * 7)} sold a week" if rate * 7 >= 1 else "rarely sold"


def worth(kinds, limit, daily=False):
    """What an item sells for when that is at least limit, as one of it or as a stack: (gil, words), else None.
    daily: only count what is sold at least once a day."""
    sold = {kind: kinds[kind] for kind in ("single", "stack")
            if kind in kinds and (kinds[kind][1] >= 1 if daily else kinds[kind][1] > 0)}
    if not sold or max(price for price, _ in sold.values()) < limit:
        return None
    words = ", ".join(f"{price:,} gil {'a stack' if kind == 'stack' else 'each'} ({often(rate)})"
                      for kind, (price, rate) in sold.items())
    return max(price for price, _ in sold.values()), words


def mark_sells(page, prices, limit, daily=False):
    """The inventory page with "sell" (what it goes for) on every item that sells for a lot, and "sells": those
    of them you may sell, dearest first, with the bags that hold them."""
    held = {}
    for bag in page["bags"]:
        for item in bag["items"]:
            value = worth(prices.get(str(item["id"]), {}), limit, daily)
            if not value:
                continue
            item["sell"] = f"Auction House: {value[1]}."
            if "keep" not in item and bag["key"] != "temporary":
                where = held.setdefault(item["id"], (value, item, {}))[2]
                where[bag["name"]] = where.get(bag["name"], 0) + item["count"]
    sells = [item | {"count": sum(where.values()), "price": words,
                     "where": ", ".join(f"{count} in {name}" for name, count in where.items())}
             for (_, words), item, where in sorted(held.values(), key=lambda row: (-row[0][0], row[1]["name"]))]
    for item in page.get("split", ()):
        value = worth(prices.get(str(item["id"]), {}), limit, daily)
        if value:
            item["sell"] = f"Auction House: {value[1]}."
    return page | {"sells": sells}

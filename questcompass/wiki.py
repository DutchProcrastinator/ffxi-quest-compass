"""Links to BG Wiki pages for names in the guide's texts, and the wiki's own texts. No GUI code here."""
import json
from pathlib import Path
from urllib.parse import quote

BASE = "https://www.bg-wiki.com/ffxi/"
LICENCE = "https://creativecommons.org/licenses/by-nc-sa/"
# People, monsters and items in the quest files. Zones and quests are added by the guide.
TERMS = """Adelbrecht, Amaura, Blatherix, Cernunnos, Cernunnos Bulb, Decrepit Gnole, Elixir, Engelhart, Fusty Gnole, Galarhigg, Gebhardt,
Gentle Tiger, Gnole Claw, Gold Beastcoin, Holy Water, Iron Eater, Leadavox, Lobison, Lynx Meat, Nyumomo Doll, Pagdako,
Raustigne, Roderich, Solitary Ant, Turlough, Wandering Saplings, Wolfram, Cavernous Maw""".replace("\n", " ").split(", ")


PAGES = {"Wandering Saplings": "Wandering Sapling"}     # where the page has another name


def url(name):
    name = PAGES.get(name, name)
    return BASE + quote(name.replace("[S]", "(S)").replace(" ", "_"), safe="()_',!")


def links(names):
    """{name in our texts: page address}"""
    return {name: url(name) for name in [*TERMS, *names] if name}


def texts(folder):
    """(licence, {quest id: its file}) of the texts copied from BG Wiki. None without the licence's address: they can't be shown without it."""
    licence = json.loads((Path(folder) / "licence.json").read_text(encoding="utf8"))
    if not licence["url"].startswith(LICENCE):
        return licence, {}
    return licence, {f.stem: json.loads(f.read_text(encoding="utf8")) for f in Path(folder).glob("*.json") if f.name != "licence.json"}

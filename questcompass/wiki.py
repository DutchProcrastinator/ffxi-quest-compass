"""Links to BG Wiki pages for names in the guide's texts. No GUI code here."""
from urllib.parse import quote

BASE = "https://www.bg-wiki.com/ffxi/"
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

"""Links to BG Wiki pages for names in the guide's texts, and the wiki's own texts. No GUI code here."""
import json
from pathlib import Path
from urllib.parse import quote

BASE = "https://www.bg-wiki.com/ffxi/"
LICENCE = "https://creativecommons.org/licenses/by-nc-sa/"
# People, monsters and items in the quest files. Zones and quests are added by the guide.
TERMS = """Adelbrecht, Amaura, Blatherix, Cernunnos, Cernunnos Bulb, Decrepit Gnole, Elixir, Engelhart, Fusty Gnole, Galarhigg, Gebhardt,
Gentle Tiger, Gnole Claw, Gold Beastcoin, Holy Water, Iron Eater, Leadavox, Lobison, Lynx Meat, Nyumomo Doll, Pagdako,
Raustigne, Roderich, Solitary Ant, Turlough, Wandering Saplings, Wolfram, Cavernous Maw, Count Borel's letter, Radford,
Velda-Galda, Underpass hatch key, Jeunoan Flag, One-eyed Gwajboj, Biggorf, Dabih Jajalioh, Goblin Belt, Goblin Mess Tin, Goblin
Mushpot, Goblin Skirmisher, Paul, Pawkrix, Twinkle Powder, Upih Khachla, Wilhelmina, Arch Ahriman, Elixir Tank, Five Moons,
Flare grenade, Volker, Shadow bug, Cait Sith Aon, Cait Sith Ceithir, Cait Sith Coig, Cait Sith Naoi, Cait Sith Seachd, Cait Sith
Tri, Lilisette, Portia, Count Halphas, Dark Demon, Aurfet, Corseihaut, Farouel, Oxblood Orb, Rongelouts N Distaud, Vichauxdat,
Aroma bug, Firesand, Goblin Reaver, Ratstail Explosive, Umbra bug, Beeswax, Hoarfang, Red Axe, Red Textile Dye, Super Reraiser,
Fourth Staff, Halver, Areebah, Lilac, Magelight signal flare, Vile Elixir, Vile Elixir +1, Powder Boots, Count Bifrons, Distress
signal flare, Aquila, Haudrale, Curio Vendor Moogle, Displaced Block, Rakke, Rikke, Rokke, Sanctus Rosary, Excelsis Ring,
Gargouille Warden, Marquis Amon, Zeid, Abioleget, Bertenont, Thierride, Fey stone, Lightsworm, Monberaux, Nightmare Vase,
Overlord Bakgodek, Tzee Xicu the Manifest, Za'Dha Adamantking, Amalasanda, Ground Wasabi, Holy Basil, Jabbar, Rice Vinegar,
Veridical Conflux, Ancient Quadav, Gold Quadav, Lou Carcolh, Punch Bug, Vajra Quadav, Ronfaure dawndrop, Lilith, Lilith
Ascendant, Elemental Gyves, Primal glow, Wedding invitation, Moonshade Earring, Philosopher's Stone""".replace("\n", " ").split(", ")


PAGES = {"Wandering Saplings": "Wandering Sapling", "Philosopher's Stone": "Phil. Stone"}     # where the page has another name


def url(name):
    name = PAGES.get(name, name)
    return BASE + quote(name.replace("[S]", "(S)").replace(" ", "_"), safe="()_',!")


def links(names):
    """{name in our texts: page address}"""
    return {name: url(name) for name in [*TERMS, *names] if name}


def texts(folder):
    """(licence, {quest id: its file}) of the texts copied from BG Wiki."""
    licence = json.loads((Path(folder) / "licence.json").read_text(encoding="utf8"))
    return licence, {f.stem: json.loads(f.read_text(encoding="utf8")) for f in Path(folder).glob("*.json") if f.name != "licence.json"}

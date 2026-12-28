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
Flare grenade, Volker, Shadow bug, Cait Sith, Cait Sith Aon, Cait Sith Ceithir, Cait Sith Coig, Cait Sith Naoi, Cait Sith
Seachd, Cait Sith Tri, Lilisette, Portia, Count Halphas, Dark Demon, Aurfet, Corseihaut, Farouel, Oxblood Orb, Rongelouts N
Distaud, Vichauxdat, Aroma bug, Firesand, Goblin Reaver, Ratstail Explosive, Umbra bug, Beeswax, Hoarfang, Red Axe, Red Textile
Dye, Super Reraiser, Fourth Staff, Halver, Areebah, Lilac, Magelight signal flare, Vile Elixir, Vile Elixir +1, Powder Boots,
Count Bifrons, Distress signal flare, Aquila, Haudrale, Curio Vendor Moogle, Displaced Block, Rakke, Rikke, Rokke, Sanctus
Rosary, Excelsis Ring, Gargouille Warden, Marquis Amon, Zeid, Abioleget, Bertenont, Thierride, Fey stone, Lightsworm, Monberaux,
Nightmare Vase, Overlord Bakgodek, Tzee Xicu the Manifest, Za'Dha Adamantking, Amalasanda, Ground Wasabi, Holy Basil, Jabbar,
Rice Vinegar, Veridical Conflux, Ancient Quadav, Gold Quadav, Lou Carcolh, Punch Bug, Vajra Quadav, Ronfaure dawndrop, Lilith,
Lilith Ascendant, Elemental Gyves, Primal glow, Wedding invitation, Moonshade Earring, Philosopher's Stone, Tales' Beginning,
Naillina, Numi Adaligo, Abelard, Ekokoko, Huge Wasp, Pygmaioi, Bee Pollen, Mandragora Dewdrop, Copper Voucher, Gilgamesh's
introductory letter, Pacomart, Tonasav, Reisenjima Sanctorium orb, Rhapsody in White, Shattered Telepoint, Lion, Kupipi, Cipher:
Halver, Cipher: Semih, Undulating Confluence, Ophiotaurus, Rhapsody in Umber, Cipher: Lion II, Iroha, Shadow Lord, Mousse,
Marilleune, Siren, Rhapsody in Azure, Cipher: Zeid II, Gilgamesh, Cipher: Tenzen II, Mystic Retriever, Cipher: Prishe II,
Faursel, Boarding permit, Tenzen, Imperial Whitegate, Cipher: Nashmeira II, Abquhbah, Cipher: Abquhbah, Aphmau, Nadeey, Walahra
Temple, The Rider Cometh, Shararat Teahouse, Chamber of Passage, Nyzul Isle Staging Point, Copper A.M.A.N. Voucher, Imperial
Army I.D. tag, Nyzul Isle Investigation, Cipher: Lilisette II, Warp Ring, Instant Warp, Cetus, Beef Stewpot, Spicy Cracker, Zaru
Soba, Jakoh Wahcondalo, Grav'iton, Rhapsody in Emerald, Siren's plume, Crag of Holla, Crag of Dem, Crag of Mea, Shantotto, Most
curious curio, Cid, Dremi, Eschan Droplets, Balamor, Cipher: Balamor, Dimensional Portal, Cipher: Selh'teus, motionless plume,
Rhapsody in Mauve, Ploh Trishbahk, Rigobertine, Erminold, Eternal flame, Vial of untainted holy water, Piece of a stone wall,
Weather vane wings, Levil, Pioneers' Coalition, Sainene, Stout Weir, Broken fuse, Lerene, Ancestral Cloth, Starblessed scale,
Silvery plate, Moontouched scale, Sunkissed scale, World Tree sapling, Ergon Locus, Masad, Cipher: Iroha, Imprimatur, Arciela,
Pristine hair ribbon, Bight Uragnite, Twigtrip Lapinion, Dimensional compass, Rhapsody in Fuchsia, Dim. Ring (Dem), Waterway
facility crank, Berghent, Teodor, Flavors of Our Lives, Mummers' Coalition, Chalvava, Box of Adoulinian tomatoes, Bayld, Eft
Skin, Manticore Hair, Buffalo Horn, Buffalo Leather, Shiftrix, Map of Reisenjima, Mollifier, Cumulus Masque +1, Tuft of golden
fur, Silent Oil, Prism Powder, Kipligg, Couriers' Coalition, Tintinnabulum, Elmric, Esha'ntarl, Ashen stratum abyssite III, Note
detailing seditious plans, Drained orb, Obstreperous Panopt, Ascended Panopt, Founder king's orb, Breath of the avatars,
Yorcia's tear, Rosulatia's pome, Sickle, Aureate ball of fur, Brenton, Dinner invitation, Dimmian, Wegellion, Scouts' Coalition,
Sajj'aka's protective ward, Rhapsody in Ochre, Sempurne, Shinryu, Cait Sith's whisker, Waypoint, Watercrafting, Climbing,
Demolishing, Rhapsody in Puce, Pioneer's Badge, Map of Adoulin, Task Delegator, Darcia, Geomagnetron, Soul siphon,
Eppel-Treppel, Perfervid Naraka, Ascended Naraka, Yefafa, Vainrachault, Order Up, Reja Ygridhi, Celennia Memorial Library card,
Patient Snake, Umbril, Adoulinian charter permit, Lasthenes, Jammer Leech, Tribulens, Hippogryph, Adoulin's Refuge, Arciela's
Grace, Ygnas's Resolve, Card Jailer Teodor, Cloud of Darkness, Phoenix's blessing, Scintillating Rhapsody, Cipher: Iroha II,
Oscairn, Peacekeepers' Coalition, Yeggha Dolashi, Metus, Extradimensional scar, Song of hope, Cipher: Arciela II""".replace("\n", " ").split(", ")


# Where the page has another name.
PAGES = {"Cait Sith": "Cait Sith (Character)", "Wandering Saplings": "Wandering Sapling", "Philosopher's Stone": "Phil. Stone",
         "Mandragora Dewdrop": "Mandra. Dewdrop", "Siren": "Siren (Notorious Monster)", "Rhapsody in Azure": '"Rhapsody in Azure"',
         "Gilgamesh": "Gilgamesh (Character)", "Rhapsody in White": '"Rhapsody in White"', "Rhapsody in Umber": '"Rhapsody in Umber"',
         "Rhapsody in Emerald": '"Rhapsody in Emerald"', "Rhapsody in Mauve": '"Rhapsody in Mauve"',
         "Copper A.M.A.N. Voucher": "Copper A.M.A.N. voucher", "Rhapsody in Fuchsia": '"Rhapsody in Fuchsia"',
         "Rhapsody in Ochre": '"Rhapsody in Ochre"', "Watercrafting": '"Watercrafting"', "Climbing": '"Climbing"',
         "Demolishing": '"Demolishing"', "Rhapsody in Puce": '"Rhapsody in Puce"', "Card Jailer Teodor": '"Card Jailer Teodor"',
         "Scintillating Rhapsody": '"Scintillating Rhapsody"'}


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

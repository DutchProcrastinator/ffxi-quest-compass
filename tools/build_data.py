"""Makes questcompanion/db/ and questcompanion/bg-wiki/ from source/: python3 tools/build_data.py

The order of the story, the expansions and the teleporter list come from quest-compass's own code."""
import json
import re
import math
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "source"
sys.path.insert(0, str(SOURCE))

from questcompass import travel, wiki                                                 # noqa: E402
from questcompass.guide import (CAMPAIGNS, DEFAULT_CAMPAIGN, EXPANSIONS, NATIONS, Guide, Roads, crossing,   # noqa: E402
                                joined, series_of)

CHUNK = 50      # quests per file, so only a small part is loaded at a time

# What quest-compass's lines get wrong: walls they go through or climb, as lines of (x, north) that can't be crossed.
# Traced on the game's ground.
# Sauromugue Champaign, then and now: the Cavernous Maw is on raised ground, east of a barrier that runs across the
# zone at I-9 and I-10. It is only walked to from the Garlaige Citadel entrance at J-10.
CLIFF = [(-23, -215), (-23, -178), (17, -175), (60, -177), (99, -179), (101, -216), (135, -218), (140, -179), (174, -176),
         (190, -176), (215, -184), (228, -184), (230, -179), (254, -180), (255, -175), (305, -175), (309, -180), (342, -181),
         (342, -218), (377.5, -219), (377.5, -251), (378, -260), (380, -295), (383, -335)]
BARRIER = [(45, -98), (47, -106), (54, -128), (65, -163), (73, -184), (86, -221), (95, -236), (106, -256), (113, -275),
           (119, -294), (123, -313), (125, -342)]
MENDS = {zone: (CLIFF, BARRIER) for zone in (98, 120)}
# Garlaige Citadel [S]: its Banishing Gates stay shut, so the way to the Wooden Crates is down at A. A gate is
# (its height, the line across it): only lines on its floor are cut, the floors above and below cross the same spot.
GATES = {164: [(-2, (-121, -8), (-121, -32)), (-2, (-34, -159), (-6, -159)), (-2, (-34, 119), (-6, 119))]}
# Open ways that are missing from the lines: below Gate #3, in the cave at H-9, and beside Gate #1, where the
# lines of the I-8 hallway only met the others past the gate.
LINKS = {164: [[(-25.6, 103.1, -0.1), (-12.5, 101.5, -0.1)], [(47.9, -98.8, 6.0), (61.7, -88.5, 5.3)],
               [(-134.0, -17.4, -0.1), (-134.0, -22.6, -0.1)]]}
# Passed one way only, as the arrow on the game's map says: the H hallway lets you south, so north is by I-8.
# (height, the line across it), crossed from north to south.
ONE_WAY = {164: [(-3, (-188, 88), (-170, 88))]}

# Ways in that are no zone line on the server, so quest-compass has none: doors, and the Cavernous Maws into Abyssea.
# (name, zone, at, zone, at), each way; a place is (x, north, height down). Doors from LandSandBoat's zone scripts
# (scripts/zones, GPL-3.0) and the steps' places, maws from the steps' places and spawns.
DOORS = [("Entrance", 231, (0, 115, -2), 233, (0, -13, 0)),       # Chateau d'Oraguille
         ("Entrance", 239, (0, 141, -16), 242, (0, -22.4, 0)),    # Heavens Tower
         ("Entrance", 257, (-91, -81, -3), 284, (-96, -87, -2)),  # Celennia Memorial Library, next to Eppel-Treppel
         ("Glowing Hearth", 257, (-46, 53.5, 0), 283, (0, 0, 0))]   # Silver Knife
MAWS = [(108, (96.3, -580, -69.1), 15, (159.9, -840, -72.1)), (102, (-557.9, 637.8, 0), 132, (-480, 799.9, 0)),
        (117, (-28.6, -685.8, 46.1), 45, (-31, -681, 47)), (118, (-344.4, 52.6, -24.9), 215, (-133.2, -181.7, 20.2)),
        (103, (369, -119.9, -0.4), 216, (676.1, 319, -16.1)), (104, (246.3, 5.7, -0.7), 217, (-360, 700, -46.8)),
        (107, (340, -680, -0.5), 218, (444, 320, 0)), (112, (270, -70, -9), 253, (-246, -520, -41)),
        (106, (-78, 600, -0.5), 254, (-564, -760, 30))]


def doors():
    """DOORS and MAWS as entrances of lib/travel.lua: one for each way."""
    every = DOORS + [("Cavernous Maw", *maw) for maw in MAWS]
    return [{"name": name, "from": a, "at": p, "to": b, "arrive": q, "door": True}
            for name, z, at, y, arrive in every for a, p, b, q in ((z, at, y, arrive), (y, arrive, z, at))]


# Items a step asks for that quest-compass lists none of, by quest: (last step (from 0) they are needed at, whether one of
# them is enough, [(item id, name)]).
def one(step, *items): return (step, True, list(items))
def all_of(step, *items): return (step, False, list(items))


VELKK = ((3929, "Velkk Mask"), (3928, "Velkk Necklace"))
MATERIALS = ((1623, "Eft Skin"), (1163, "Manticore Hair"), (1615, "Buffalo Horn"), (1117, "Manticore Leather"), (1629, "Buffalo Leather"))
BRING = {
    "101-dazbogs": [all_of(2, (9936, "Fat Worm Meat"))],
    "a-good-pair-of-crocs": [one(2, *VELKK)],
    "a-stones-throw-away": [all_of(0, (605, "Pickaxe"))],
    "a-thirst-for-the-ages": [all_of(2, (5944, "Frontier Soda"))],
    "a-thirst-for-the-eons": [all_of(0, (5976, "Ulbuconut Milk"))],
    "an-offer-you-cant-refuse": [all_of(2, (2951, "Malachite"))],
    "anagnorisis": [one(0, (28376, "Adoulin's Refuge"), (28378, "Arciela's Grace"), (28377, "Ygnas's Resolve"))],
    "catering-capers": [all_of(1, (1021, "Hatchet")), all_of(2, (2608, "Plateau Chestnut"))],
    "classrooms-without-borders": [all_of(2, (2975, "Manigordo Tusk"))],
    "courier-catastrophe": [one(1, *MATERIALS)],
    "dancers-in-distress": [one(2, (5667, "Lynx Meat"), (748, "Gold Beastcoin"), (1706, "Nyumomo Doll"))],
    "darkness-named": [one(2, (1692, "Carmine Chip"), (1693, "Cyan Chip"), (1694, "Gray Chip"))],
    "enemy-of-the-empire-i": [all_of(2, (2477, "Soul Plate"))],
    "flown-the-coop": [all_of(1, (4545, "Gysahl Greens"))],
    "full-of-himself-alchemist": [all_of(2, (5682, "Purple Polypore"))],
    "gifts-of-the-griffon": [all_of(9, (2528, "Plume d'Or"))],
    "it-never-goes-out-of-style": [one(2, *VELKK)],
    "keep-on-giving": [one(0, (5547, "Beef Stewpot"), (5727, "Zaru Soba"), (4466, "Spicy Cracker"))],
    "keep-your-bloomers-on-erisa": [all_of(2, (3958, "Yahse Humus"))],
    "koru-morus-hypothesis": [all_of(4, (1843, "Spectral Crimson"), (1844, "Spect. Goldenrod"), (529, "Luminicloth"))],
    "kupipis-dilemma": [one(6, (6604, "White Rolanberry"), (6605, "Ripe White Rolanberry"))],
    "lender-beware-read-the-fine-print": [all_of(1, (1197, "Sahagin Key"))],
    "manifest-destiny": [all_of(4, (2567, "Dorter Key"))],
    "melvien-de-malecroix-mission": [one(0, *MATERIALS)],
    "no-love-lost": [all_of(2, (2755, "Ruszor Hide"))],
    "of-knights-and-orcs": [all_of(2, (1268, "Doll Gizmo"))],
    "playing-paparazzi": [all_of(2, (2480, "Gauger Plate"))],
    "raptor-rapture": [all_of(3, (1020, "Sickle"))],
    "rune-fencing-the-night-away": [all_of(2, (20749, "Trial Blade"))],
    "geomancerrific": [all_of(2, (21066, "Trial Wand"))],
    "saved-by-the-bell": [all_of(4, (8798, "H-P Bayld"))],
    "quiescence": [all_of(4, (8798, "H-P Bayld"))],
    "set-free": [one(1, (9082, "Bee Pollen"), (9083, "Mandragora Dewdrop"))],
    "sky-moon-incantrix": [all_of(4, (6613, "Hoptoad"), (2645, "Eastern Ginger"))],
    "smoke-over-the-coast": [all_of(2, (4395, "Galkan Sausage"))],
    "talk-about-wrinkly-skin": [all_of(2, (5964, "Felicifruit"))],
    "the-angling-armorer": [one(2, (19283, "Rusty Kunai"), (19308, "Rusty Spear"), (18962, "Rusty Zaghnal"), (16188, "Rusty Shield"))],
    "the-bloodline-of-zacariah": [all_of(2, (4042, "Acuex Ore"))],
    "the-crystal-line": [all_of(3, (613, "Faded Crystal"))],
    "the-echo-awakens": [all_of(3, (2740, "Seedspall Lux"), (2741, "Seedspall Luna"), (2742, "Seedspall Astrum"))],
    "the-forbidden-path": [all_of(3, (2525, "Bottled Pixie"))],
    "the-price-of-valor": [all_of(3, (1021, "Hatchet"))],
    "the-seagull-phratrie": [all_of(1, (2219, "Lamian Fang Key"))],
    "the-secret-ingredient": [all_of(2, (2976, "Badlands Salt"))],
    "the-secrets-of-worship": [all_of(2, (1659, "Coral Crest Key"), (1658, "Sealion Crest Key"))],
    "the-soul-of-the-matter": [all_of(3, (2480, "Gauger Plate"))],
    "the-titus-touch": [all_of(2, (635, "Windurstian Tea Leaves"))],
    "the-walking-wounded": [all_of(1, (5716, "Soothing Potion"))],
    "three-paths": [all_of(6, (1684, "Gold Key"))],
    "unidentified-research-object": [all_of(2, (2640, "Murex Spicule"))],
    "vegetable-vegetable-crisis": [all_of(1, (3919, "Midrium Ingot"), (3927, "Urunday Lumber"), (8708, "Raaz Leather"))],
    "do-not-go-into-the-light": [all_of(4, (3927, "Urunday Lumber"))],
    "exotic-delicacies": [all_of(2, (3916, "Saffron"), (5954, "Barnacle"), (5949, "Mussel"))],
    "weapons-not-worries": [all_of(1, (605, "Pickaxe"))],
    "welcome-to-my-decrepit-domicile": [all_of(0, (605, "Pickaxe")), all_of(1, (1021, "Hatchet")), all_of(2, (1020, "Sickle"))],
    "when-one-man-is-not-enough": [one(4, (4289, "Forest Carp"), (4464, "Pipira"), (4500, "Greedie"), (5266, "Blackened Siredon"))],
}


def after(title, text, zone=None, spot=None, places=None):
    return {"title": title, "text": text, "zone": zone, "spot": spot, "places": places}


def spawns(zone, name, *near):
    """Places to route to: for each (east, north), the monster's spawn point closest to it, as [zone, spot]."""
    found = json.loads((SOURCE / "quests" / "search.json").read_text(encoding="utf8"))["monsters"][name][str(zone)][2:]
    return [[zone, f"monster:{name}:{min(range(len(found)), key=lambda i: math.dist(found[i][:2], at)) + 1}"]
            for at in near]


def hunt(title, text, places):
    """An optional step with a route: to the first of the places you can walk to, else the quickest to get to."""
    return after(title, text, places[0][0], places[0][1], places)


SAPLINGS = spawns(82, "Wandering Sapling", (-403, -362), (-326, 52), (252, 291))     # F-10, F-8 and J-6: they don't connect

# Places to route to for steps quest-compass gives none, by quest and step (from 0).
HUNTS = {"daughter-of-a-knight": {1: SAPLINGS}}         # a Cernunnos Bulb


# What can still be done once a quest is finished, or before you leave the spot where it ended. Ticked by hand only,
# and the add-on stays on the quest until they are. quest-compass has no such steps; these are in our own words.
AFTER = {
    "a-hard-days-knight": [after("Trade Quelveuiat two keys",
        "Trade Quelveuiat a Sealion Crest Key and a Coral Crest Key for a Temple Knight key.")],
    "a-thirst-before-time": [after("Turn in the Weathered Haverton hat",
        "Speak to Wegellion at the Scouts' Coalition (F-9) with the hat for 10,000 experience points and 3 High-Purity Bayld.")],
    "all-the-way-to-the-bank": [after("Trade gruel to Westerly Breeze",
        "Westerly Breeze in Western Adoulin (I-5) pays 19,716 gil for Vegetable Gruel, or 39,432 gil for Medicinal Gruel.")],
    "can-cardians-cry": [after("Trade Apururu a Bruised Starfruit",
        "Apururu pays 1,000 gil for a Bruised Starfruit.")],
    "dancers-in-distress": [hunt("Get a Cernunnos Bulb",
        "Before you leave Jugner Forest [S], kill Wandering Saplings for a Cernunnos Bulb; some are at J-6 and F-10. "
        "The next mission needs one for each player doing it.", SAPLINGS)],
    "destinys-device": [after("See Zurko-Bazurko's cutscene",
        "Talk to Zurko-Bazurko by the proto-waypoint in Mhaura.")],
    "eternal-mercenary": [after("Get Trust: Nashmeira",
        "Go back to the Imperial Whitegate.")],
    "exploring-the-ruins": [after("Unlock the third Records of Eminence quests",
        "Speak to Jamal in Ru'Lude Gardens (H-5).")],
    "the-clockmaster": [after("See Collet's cutscene", "Speak to Collet again.")],
    "the-curious-case-of-melvien": [after("Collect 5 High-Purity Bayld",
        "Examine the ??? in Foret de Hennetiel (F-7), then the map on the ferry between Selbina and Mhaura.")],
    "the-gobbiebag-part-i": [after("Enlarge your Mog Sack",
        "If you have a Mog Sack, ask an Artisan Moogle for an upgrade: 5 more slots.")],
    "the-light-within": [after("Get Trust: Arciela",
        "Talk to Ploh Trishbahk again, then examine the Sandy Overlook in Ceizak Battlegrounds (J-10).")],
    "the-merciless-one": [after("Get Trust: Ingrid's cutscene",
        "Speak to Rigobertine twice in Eastern Adoulin (J-7).")],
    "one-to-be-feared": [after("Get Trust: Cherukiki",
        "Talk to Taillegeas in Ru'Lude Gardens (I-7), in the dining hall.")],
    "the-shadow-lord": [after("Check the Prince Royal's door",
        "Check Door: Prince Royal's Rm at the back of Chateau d'Oraguille for one more cutscene, and Trust: Trion "
        "if you have the Trust permit.", 233, "prince-royal-door")],
    "tuning-out": [after("Speak to Leepe-Hoppe", "Speak to Leepe-Hoppe for a Cache-nez.")],
    "vegetable-vegetable-frustration": [after("Check Amchuchu's Laboratory",
        "In Western Adoulin (J-10), for a cutscene and Midras's Helm +1.")],
    # Picked from the full BG Wiki pages; quest-compass keeps a shortened text.
    "wrath-of-the-griffon": [after('Sell the Military scrip to Wyatt', "Wyatt in Southern San d'Oria [S] (L-6) gives 20,147 gil for the Military scrip.")],
    "boy-and-the-beast": [after('Keep the Carbon Fishing Rod', 'A later quest has you fish: keep the rod if you have no other.')],
    "glimmer-of-life": [after('Get a Punch Bug', 'The next mission needs one. While you wait for the new game day, farm it from Quadav in Pashhow Marshlands [S] or Beadeaux [S].')],
    "at-journeys-end": [after('Get Trust: Romaa Mihgo', 'Speak to Romaa Mihgo in Windurst Waters [S] (G-11). You need the Bundle of half-inscribed scrolls.')],
    "bonds-of-mythril": [after('Get Trust: Klara', 'Speak to Gentle Tiger again. You need the Bundle of half-inscribed scrolls.')],
    "face-of-the-future": [after('Get Trust: Excenmille [S]', "Speak to Rholont in Southern San d'Oria [S]. You need the Bundle of half-inscribed scrolls.")],
    "embers-of-his-past": [after('Get Trust: Gadalar', 'Speak to Fari-Wari.')],
    "fist-of-the-people": [after('Get Trust: Zazarg', 'Go back to the teahouse and speak to Fari-Wari again.')],
    "xarcabard-land-of-truths": [after('Get Trust: Volker', "Speak to Lucius at the back of the Aide's Office in Metalworks (I-9).")],
    "the-shadow-awaits": [after('Get Trust: Ajido-Marujido', 'Speak to Apururu in Windurst Woods (H-9).')],
    "three-paths": [after('Get Trust: Shikaree Z', 'Speak to Perih Vashai in Windurst Woods (K-7).')],
    "dawn": [after('Get Trust: Ulmia and Trust: Prishe', 'Examine the Dilapidated Gate in Misareaux Coast (I-11) for Ulmia, and the Walnut Door on the top floor of Tavnazian Safehold (K-7) for Prishe.')],
    "the-path-untraveled": [after('Get Cipher: Halver and Cipher: Semih', "Speak to Halver in Chateau d'Oraguille (I-9) and Kupipi in Heavens Tower. Both need your Rank 2-3 mission finished.")],
    "president-salaheem": [after('Get Trust: Abquhbah', 'If you have finished Rhapsodies 2-7, Ever Forward, speak to Abquhbah.')],
    "ever-forward": [after('Get Trust: Abquhbah', 'Speak to Abquhbah in Aht Urhgan Whitegate.')],
    "written-in-the-stars": [after('Get the Portal charm', 'Trade a Rolanberry to Kupipi.')],
    "im-on-a-boat": [after('Get the title Toxin Tussler', 'At the cast-off, choose to dive right in: a short cutscene.')],
    "tateeyas-worries": [after('Keep the Thunder Hammer', "A later mission needs it: don't throw it away.")],
    "a-barrel-of-laughs": [after("Choose your earring", "Talk to Peladi Shalmohr at the Mummers' Coalition in Western Adoulin (G-10) with a free inventory slot.")],
    "a-bitter-past": [after("Talk to Equette again", "Equette has one more cutscene.")],
    "a-taste-for-meat": [after("Get a Grilled Hare", "Speak with Antreneau in Port San d'Oria.")],
    "a-thirst-for-the-eons": [after("Check the blank spot", "With the Memo from Rala Waterways, check the blank spot at (N-10) there and answer ERGISADE for 10,000 Bayld.")],
    "a-thirst-for-eternity": [after("Open the next quest", "Talk to Palomel, zone, talk to Roskin and pass the History stacks quiz in Celennia Memorial Library. Needed for A Thirst Before Time.")],
    "a-timely-visit": [after("Speak to Deraquien", "For some extra dialogue.")],
    "an-empty-vessel": [after("Ask Waoud to gaze away", "A cutscene the next quest needs.")],
    "ayame-and-kaede": [after("Speak to Kaede", "For some closing dialogue.")],
    "blast-from-the-past": [after("Talk to Yoran-Oran again", "For some concluding dialogue.")],
    "bringing-down-the-mountain": [after("Return to Diegai", "For extra dialogue.")],
    "cornelias-call-to-action": [after("Speak with Iron Eater again", "For some extra dialogue.")],
    "distant-loyalties": [after("Talk to Michea again", "In Bastok Markets (F-10), for some more lore.")],
    "family-ties": [after("Trade for the second Jester's Hat", "Trade the Taru Tot Toyset to Panta-Putta in Abyssea - Misareaux for a Jester's hat, then take that to Naruru in Abyssea - Attohwa.")],
    "father-and-son": [after("Trade the fishing rod back", "Trade the willow fishing rod to Ailbeche. Needed for Sharpening the Sword.")],
    "healing-herbs": [after("Check the Rhinostery door", "In present-day Windurst Waters, for an extra cutscene. It takes The Healing Herb from you.")],
    "in-a-stew": [after("Speak to Matata again", "For some lore about how the chocobo got sick.")],
    "in-the-mood-for-love": [after("Speak to Matoaka", "Inside the shop, for one more cutscene.")],
    "knight-stalker": [after("Return to Ceraulian", "For one more cutscene.")],
    "luck-of-the-draw": [after("Return to Ratihb", "A closing cutscene the next quest needs.")],
    "making-amens": [after("Speak to them once more", "Kuroido-Moido and Hakkuru-Rinkuru have some closing dialogue.")],
    "making-the-grade": [after("Show the Tattered test sheet", "Chomoro-Kyotoro and Kirarara on top of the Windurst Waters Aurastery have extra dialogue.")],
    "message-on-the-wind": [after("Get the title", "Speak to Romualdo in present-day Vana'diel, then to Childerich and choose Message on the Wind.")],
    "olduum": [after("Make the Olduum Ring", "Trade the Lightning Band to the Leypoint in Wajaom Woodlands (G-8).")],
    "one-good-deed": [after("Speak to Chipmy-Popmy again", "For some closing dialogue.")],
    "overnight-delivery": [after("Talk to Kenapa-Keppa again", "A couple of times, and to Ohbiru-Dohbiru; zone for more about Fluoro-flora.")],
    "path-of-the-beastmaster": [after("Visit the Merchant's House", "For a brief scene of their thanks.")],
    "personal-hygiene": [after("Talk to Coyah Neblahe", "At (G-7), about the treasure map. She takes it from you.")],
    "save-the-children": [after("Visit Arnau", "One more cutscene, after speaking with the Gate Guard.")],
    "save-my-sister": [after("Return the lantern", "Speak to Neraf-Najiruf.")],
    "son-and-father": [after("Show Exoroche the Spectacles", "Speak to Exoroche in Southern San d'Oria (K-7) with the Trainee's Spectacles equipped.")],
    "the-basics": [after("Speak to Valgeir and Rycharde", "Valgeir in Selbina, then Rycharde one last time.")],
    "the-heir-to-the-light": [after("Watch the epilogue", "Check the Papal Chamber door in Northern San d'Oria, then zone into Southern San d'Oria.")],
    "the-jester-whod-be-king": [after("Report to Shantotto and Tosuka", "Return to Shantotto about the glove, and to Tosuka-Porika about the Book of the Gods.")],
    "the-promise": [after("See Kohlo-Lakolo's last cutscene", "With the Dark Mana Orb (Windurst Rank 10, Fenrir defeated), zone and talk to Kohlo-Lakolo.")],
    "the-root-of-the-problem": [after("Check the Gate of Earth", "Speak to Kupipi for an earthen charm, then examine the Gate of Earth in Inner Horutoto Ruins (I-7).")],
    "the-young-and-the-threadless": [after("Speak to today's Ponono", "In Windurst Woods (G-12), for one more cutscene.")],
    "unforgiven": [after("Elysia, then Pradiulot", "Speak to Elysia once more and then to Pradiulot, for a cutscene that continues the story.")],
    "under-oath": [after("Talk to Ailbeche and others", "Ailbeche, Exoroche and Vemalpeau have more to say. Vemalpeau takes the Knight's confession.")],
    "vain": [after("Talk to Moreno-Toeno again", "For some extra dialogue.")],
    "wondering-minstrel": [after("Speak to the minstrels", "Jatan-Paratan, Yuli Yaam, Yung Yaam and Aramu-Paramu have closing dialogue.")],
    "when-one-man-is-not-enough": [after("See the longer cutscene", "Only if you skipped the fish: visit the Goblin Footprint to replay it.")],
    "searching-for-the-right-words": [after("Speak to Kurou-Morou once more", "Ilumida has extra dialogue too. Kurou-Morou has one more cutscene.")],
}

# Items a finished quest leaves you with that a later quest asks for again. They are not key items, so nothing stops
# you from using or selling them. Which quest needs what comes from BG Wiki's "used in quests" tables.
def keep(item, text):
    return after(f"Keep the {item}", text)


ELIXIR = "The Truth Lies Hid needs an Elixir, and Forging New Bonds can take one. Don't use it up. If you no longer have it, buy one."
KEEP = {
    "burden-of-suspicion": keep("Elixir", ELIXIR),
    "perils-of-the-griffon": keep("Elixir", ELIXIR),
    "prelude-to-a-storm": keep("Elixir", "If your reward was a plain Elixir: " + ELIXIR),
    "honor-under-fire": keep("Elixir Tank", "It gives an Elixir for The Truth Lies Hid, if you have none left by then."),
    "boy-and-the-beast": keep("fishing rod", "Songbirds in a Snowstorm needs a fishing rod. Any rod will do."),
    "light-in-the-darkness": keep("Adaman Ingot", "The Gobbiebag Part VII needs one, for more inventory."),
    "gifts-of-the-griffon": keep("Deathstone", "The Gobbiebag Part VII needs one, for more inventory."),
    "the-price-of-valor": keep("Peiste Skin", "The Gobbiebag Part IX needs Peiste Leather, which is made from it."),
    "proof-of-valor": keep("reward", "An Oxblood Orb is for The Gobbiebag Part IX; a Foulard or Angel Skin Orb for Part X."),
    "beast-from-the-east": keep("gems", "Some gems are asked for later: by the Gobbiebag quests (Goshenite, Peridot, Turquoise, "
        "Painite), A Jeweler's Lament (Jadeite, Sunstone) and Wrath of the Opo-opos (Garnet)."),
    "children-of-the-rune": keep("Sowilo Claymore", "Forging New Bonds takes it. Without it you need an Elixir."),
    "a-taste-of-honey": keep("Irmik Helvasi", "You can use one in The Rider Cometh and the quests after it."),
    "arts-and-crafts": keep("Sutlac", "If you got one: you can use it in The Rider Cometh and the quests after it."),
    "father-and-son": keep("Willow Fishing Rod", "Sharpening the Sword and Unbreak His Heart ask for one."),
    "full-of-himself-alchemist": keep("Soothing Potion", "The Walking Wounded asks for Soothing Potions."),
    "frozen-flame-redux": keep("Snoll Gelato", "Ducal Hospitality asks for one."),
    "the-big-one": keep("Rusty Bucket", "If you got one: Buckets of Gold asks for them."),
}
for name, step in KEEP.items():
    AFTER.setdefault(name, []).append(step)


# Quests that gather with a tool that can break, so one is not enough: what their Bring line says besides.
TOOLS = {605, 1020, 1021}        # Pickaxe, Sickle, Hatchet
BREAKS = "It can break on any try."
GATHER = dict.fromkeys(("a-barrel-of-laughs", "a-stones-throw-away", "altennia-burns-bright", "bonds-that-never-die",
                        "catering-capers", "claidies-concern", "picture-perfect", "raptor-rapture",
                        "the-long-march-north", "vanishing-act", "welcome-to-my-decrepit-domicile"), BREAKS)
GATHER["the-price-of-valor"] = BREAKS + " Bonds That Never Die, the next quest, needs Hatchets too."


def bring(quest):
    """What a step asks you to carry: quest-compass's list, then BRING's."""
    rows = [{"name": b["name"], "item": b["item"], "until": b["until"]} for b in quest.get("bring", [])]
    for step, either, items in BRING.get(quest["id"], []):
        assert step < len(quest["steps"]), "BRING: no such step in " + quest["id"]
        rows += [{"name": name, "item": item, "until": step, "either": either or None} for item, name in items]
    for row in rows:
        row["several"] = GATHER.get(quest["id"]) if row["item"] in TOOLS else None
    return rows


# Battles fought in a zone of their own, by quest and step (from 0): in it you are where the step wants you, so no
# way is shown back to where it is entered.
BATTLES = {"in-a-haze-of-glory": {1: 129},              # Ghoyu's Reverie
           "a-nation-on-the-brink": {1: 86},            # Everbloom Hollow
           "bonds-that-never-die": {6: 86},
           "distorter-of-time": {0: 93},                # Ruhotz Silvermines
           "yggdrasil-beckons": {1: 271, 3: 264},       # Cirdas Caverns [U], Yorcia Weald [U]
           "maiden-of-the-dusk": {2: 182},              # Walk of Echoes
           "when-wills-collide": {1: 182}}

# Steps that only work at some hours of the game's day, by quest and step (from 0): from and to what hour.
HOURS = {"in-a-haze-of-glory": {2: (18, 24)},          # Rholont
         "a-sea-dogs-summons": {0: (18, 5)},           # Hall of the Gods, also the next three
         "death-and-rebirth": {1: (18, 5)},
         "emissaries-of-god": {2: (18, 5)},
         "meanwhile-back-on-abyssea": {1: (18, 5)},
         "dont-ever-leaf-me": {2: (20, 4)},
         "first-contact": {0: (18, 5)},
         "tenuous-existence": {0: (18, 5)},
         "for-love-of-a-daughter": {1: (20, 4)},
         "gift-of-light": {1: (6, 18)},
         "maat-on-the-rampage": {3: (18, 6)},
         "meeting-of-the-minds": {0: (15, 22)},
         "the-forbidden-path": {3: (18, 6)},           # the trade
         "the-brewing-storm": {0: (20, 4)},            # monsters that are only there then, also the next two
         "koru-morus-hypothesis": {1: (20, 4)},
         "shantotto-in-chains": {4: (17, 7), 5: (17, 7), 6: (17, 7)}}


# A step with a battle to win, going by its title; games that are "won" are not battles.
FIGHT = re.compile(r"^(Defeat|Beat|Kill|Fight|Win|Destroy|Survive)\b|\b(battle|battlefield|fight|BCNM)\b", re.I)
NO_FIGHT = re.compile(r"\b(game|trivia|race)\b", re.I)


def fight(quest, step):
    title = quest["steps"][step]["title"]
    return step in BATTLES.get(quest["id"], {}) or bool(FIGHT.search(title)) and not NO_FIGHT.search(title) or None


def lua(value):
    if value is None:
        return "nil"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return repr(value)
    if isinstance(value, str):
        return '"' + value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\r", "") + '"'
    if isinstance(value, dict):
        return "{" + ",".join(f"[{lua(k)}]={lua(v)}" for k, v in value.items() if v is not None) + "}"
    return "{" + ",".join(map(lua, value)) + "}"


def write(path, value, header):
    path.write_text(f"-- {header}\n-- Made by tools/build_data.py; don't edit.\nreturn {lua(value)}\n", encoding="utf8")


def mine(text):
    """quest-compass's words about itself, said of the add-on."""
    return text.replace("The app ", "The add-on ").replace("the app ", "the add-on ")


def numbers(rows):
    """Rows of numbers as one string: thousands of tables would be more than one Lua chunk may hold."""
    return ";".join(",".join(f"{v:g}" if isinstance(v, int) else repr(round(v, 2)) for v in row) for row in rows)


def mend(lines, walls):
    """A zone's lines without those that cross one of the walls, which are added."""
    edges = [edge for wall in walls for edge in zip(wall, wall[1:])]

    def kept(a, b):
        return not any(crossing(a, b, *edge) for edge in edges)
    pieces = [(tuple(a), tuple(b)) for road in lines["roads"] for a, b in zip(road, road[1:])]
    return {"roads": [[a, b] for a, b in joined(pieces) if kept(a, b)],
            "drops": [[a, b] for a, b in lines.get("drops", []) if kept(a, b)],
            "walls": [*lines.get("walls", []), *walls]}


def shut(lines, gates, links, one_way):
    """A zone's lines without those that go through a shut gate, with the missing ones added. A line that is
    passed one way only becomes a drop."""
    def through(a, b, doors):
        return any(abs(a[2] - height) < 8 and crossing(a, b, left, right) for height, left, right in doors)
    pieces = list(joined([(tuple(a), tuple(b)) for road in lines["roads"] for a, b in zip(road, road[1:])]))
    drops = [[a, b] for a, b in lines.get("drops", []) if not through(a, b, gates)]
    down = [sorted([a, b], key=lambda point: -point[1]) for a, b in pieces if through(a, b, one_way)]
    return {**lines, "roads": [[a, b] for a, b in pieces if not through(a, b, gates + one_way)] + links,
            "drops": drops + down}


def write_roads(folder, roads):
    """Each zone's walkable lines, already cut where they cross, so that the game doesn't have to."""
    for zone, lines in roads.items():
        points, at = [], {}

        def number(point):
            point = tuple(point)
            if point not in at:
                points.append(point)
                at[point] = len(points)
            return at[point]
        segments = [(number(a), number(b)) for a, b in joined([(tuple(a), tuple(b)) for road in lines.get("roads", [])
                                                               for a, b in zip(road, road[1:])])]
        drops = [(number(a), number(b)) for a, b in lines.get("drops", [])]
        walls = [(*a[:2], *b[:2]) for wall in lines.get("walls", []) for a, b in zip(wall, wall[1:])]
        write(folder / f"{zone}.lua", {"points": numbers(points), "segments": numbers(segments), "drops": numbers(drops),
                                       "walls": numbers(walls)},
              "Walkable lines, from quest-compass; computed from LandSandBoat's navigation meshes (xiNavmeshes, GPL-2.0).")


def write_travel(db, ways):
    places = json.loads((SOURCE / "quests" / "places.json").read_text(encoding="utf8"))
    data = json.loads((SOURCE / "quests" / "travel.json").read_text(encoding="utf8"))
    roads = json.loads((SOURCE / "quests" / "roads.json").read_text(encoding="utf8"))["zones"]
    for zone, walls in MENDS.items():
        roads[str(zone)] = mend(roads[str(zone)], walls)
    for zone, gates in GATES.items():
        roads[str(zone)] = shut(roads[str(zone)], gates, LINKS.get(zone, []), ONE_WAY.get(zone, []))
    write(db / "travel.lua", {
        "points": data["points"], "desks": data["desks"], "ships": data["ships"], "lines": data["lines"],
        "regions": {int(z): n for z, n in data["regions"].items()}, "avoid": places["avoid"], "entrances": places["entrances"] + doors(),
        "hints": places["hints"], "walled": {int(z): True for z, lines in roads.items() if lines.get("walls")},
        "kinds": [{"kind": k, "name": n, "one": one, "about": mine(travel.ABOUT[k])} for k, (n, one) in travel.KINDS.items()],
        "claim": travel.CLAIM, "check": {k: [mine(a), mine(b)] for k, (a, b) in travel.CHECK.items()},
        "menus": {k: {"keys": sorted(keys), "start": start} for k, (keys, start) in travel.MENUS.items()},
        "warp_items": [{"name": n, "cost": c, "item": int(i)} for n, c, i in travel.WARP_ITEMS],
        "warp_spell": travel.WARP_SPELL, "warp_job": int(travel.WARP_JOB), "warp_level": travel.WARP_LEVEL,
        "warp_scroll": int(travel.WARP_SCROLL), "rhapsody": travel.RHAPSODY, "geomagnetron": travel.GEOMAGNETRON,
        "escha": {z: True for z in travel.ESCHA}, "adoulin": {z: True for z in travel.ADOULIN},
        "superwarp": {k: [s, n, number] if number is not None else [s, n] for k, (s, n, number) in travel.SUPERWARP.items()},
        "short": travel.SHORT,
    }, "Teleporters and zone lines, from quest-compass (GPL-3.0-or-later; positions from LandSandBoat).")

    walks = json.loads((SOURCE / "quests" / "walks.json").read_text(encoding="utf8"))["zones"]
    for zone in [*MENDS, *GATES]:
        walks.pop(str(zone), None)      # measured through the walls: the add-on measures along the mended lines
    write(db / "walks.lua", {int(z): {"from": numbers(w["from"]), "to": numbers(w["to"]),
                                      "yalms": numbers([[-1 if y is None else y for y in row] for row in w["yalms"]])}
                             for z, w in walks.items()},
          "Yalms on foot, from quest-compass; computed from LandSandBoat's navigation meshes (xiNavmeshes, GPL-2.0).")
    (db / "roads").mkdir()
    write_roads(db / "roads", roads)


def map_sources():
    """{map name: where it is bought or obtained}, from tools/build_maps.py."""
    return json.loads((SOURCE / "questcompass" / "maps.json").read_text(encoding="utf8"))["maps"]


def shops():
    """{item: the NPCs that sell it}, from tools/build_shops.py."""
    return json.loads((SOURCE / "questcompass" / "shops.json").read_text(encoding="utf8"))["items"]


def write_links(db, guide):
    """The names that become links (questcompass/wiki.py and guide.py). Zone names are the game's, added in the add-on."""
    places = json.loads((SOURCE / "quests" / "places.json").read_text(encoding="utf8"))
    spawns = json.loads((SOURCE / "quests" / "spawns.json").read_text(encoding="utf8"))
    write(db / "links.lua", {
        "names": sorted(guide.links), "pages": wiki.PAGES, "quests": guide.quest_links,
        "spawns": {name: [{"zone": p["zone"], "level": p["level"], "at": numbers([at[:2] for at in p["at"]])} for p in found]
                   for name, found in spawns.items()},
        # A shop that is only open to you at times stays out when another one always sells the item.
        "sources": places["sources"] | {item: [[s["zone"], s["spot"], s["note"]] for s in
                                               [s for s in found if "only while" not in s["note"]] or found]
                                        for item, found in shops().items()},
    }, "Names that are links, from quest-compass (GPL-3.0-or-later; positions from LandSandBoat).")


PAST = {*range(80, 86), *range(87, 93), *range(94, 100), 136, 137, 138, 155, 156, 164, 171, 175}     # the [S] zones


def write_search(db, guide):
    """What the search field finds, and where monsters and people are (questcompass/search.py). A file per zone,
    and one of names, which is all that is read while you search."""
    data = json.loads((SOURCE / "quests" / "search.json").read_text(encoding="utf8"))
    notorious, campaign = set(data["notorious"]), set(data["campaign"])
    zones, index = {}, {}
    for kind, names in (("m", data["monsters"]), ("p", data["people"])):
        rows = index[kind] = []
        for name, found in sorted(names.items()):
            assert not set("\t\n;") & set(name), name
            where = []
            for zone, places in sorted(found.items()):
                zone = int(zone)
                entry = zones.setdefault(zone, {"m": {}, "p": {}})[kind]
                if kind == "m":
                    low, high, *at = places
                    entry[name] = {"low": low, "high": high, "nm": name in notorious or None,
                                   "campaign": zone in PAST and name in campaign or None, "at": numbers(at)}
                    where.append(f"{zone}:{low}:{high}:{len(at)}")
                else:
                    entry[name] = numbers(places)
                    where.append(f"{zone}:0:0:{len(places)}")
            rows.append(f"{name}\t{','.join(where)}")
    header = "Monsters and people, from quest-compass (GPL-3.0-or-later; positions from LandSandBoat)."
    (db / "zones").mkdir()
    for zone, found in zones.items():
        write(db / "zones" / f"{zone}.lua", found, header)
    write(db / "found.lua", {"monsters": "\n".join(index["m"]), "people": "\n".join(index["p"]),
                             "pageless": {name: True for name in data["pageless"]}}, header)


def main():
    guide = Guide(SOURCE / "quests", {}, {})
    ways = guide.ways
    db, words = ROOT / "questcompanion" / "db", ROOT / "questcompanion" / "bg-wiki"
    # Made by tools/build_models.py and build_mounts.py, which need a LandSandBoat checkout, by build_locks.lua, which
    # needs the Chronicle add-on, and by build_uses.py, which needs the wiki dump.
    made_elsewhere = (db / "models.lua", db / "mounts.lua", db / "locks.lua", words / "uses.lua")
    kept = {path: path.read_bytes() for path in made_elsewhere if path.exists()}
    for folder in (db, words):
        shutil.rmtree(folder, ignore_errors=True)
        folder.mkdir(parents=True)
    for path, content in kept.items():
        path.write_bytes(content)

    campaign_of = {q: name for name, line in CAMPAIGNS.items() for q in line}
    order = {q["id"]: q["order"] for q in guide.quests}
    for name, line in CAMPAIGNS.items():        # another nation's line takes the places of Bastok's
        for ours, theirs in zip(CAMPAIGNS[DEFAULT_CAMPAIGN], line):
            if ours in order and theirs in order:
                order[theirs] = guide.by_id[ours]["order"]
    quests = sorted(guide.quests, key=lambda q: (order[q["id"]], q["id"]))
    assert set(BRING) <= {q["id"] for q in quests}, "BRING names a quest that is not there"
    assert set(HOURS) <= {q["id"] for q in quests}, "HOURS names a quest that is not there"
    assert set(AFTER) <= {q["id"] for q in quests}, "AFTER names a quest that is not there"

    assert set(HUNTS) <= {q["id"] for q in quests}, "HUNTS names a quest that is not there"

    index, steps, texts = [], [], []
    licence, pages = wiki.texts(SOURCE / "bg-wiki")
    for number, quest in enumerate(quests):
        series = series_of(quest)
        now, over = quest["current"], quest.get("completed", {})
        mission = "mission" in quest
        index.append({"id": quest["id"], "name": quest["name"], "label": quest["label"], "exp": guide.expansion(quest),
                      "nation": series if series in NATIONS else None, "campaign": campaign_of.get(quest["id"]),
                      "steps": len(quest["steps"]), "extras": len(AFTER.get(quest["id"], [])) or None,
                      "stub": quest.get("stub") or None,
                      # Where the game's quest logs say how far you are, see lib/story.lua.
                      "series": series if mission else None, "mission": quest.get("mission"), "next": quest.get("next"),
                      "open": quest.get("open") or None, "finale": quest.get("finale") or None, "log": None if mission else now["log"], "bit": now.get("bit"),
                      "done_log": over.get("log"), "done_bit": over.get("bit"),
                      "requires": guide.plain[quest["id"]][1] or None,        # as written: for Bastok's campaign
                      "url": wiki.url(quest.get("page", quest["name"])),
                      "waits": {**{i: {"from": f, "to": t} for i, (f, t) in HOURS.get(quest["id"], {}).items()},
                                **{i: {"day": s["wait"]["day"], "zone": s["wait"].get("zone") or None, "after": s["wait"].get("after")}
                                   for i, s in enumerate(quest["steps"]) if "wait" in s}} or None})
        steps.append({"about": quest["about"],
                      "finished": quest["finished"],
                      "bring": bring(quest),
                      "extras": AFTER.get(quest["id"]),
                      "steps": [{"title": s["title"], "note": s["note"], "head": s["head"], "text": s["text"],
                                 **dict(zip(("zone", "spot"), HUNTS.get(quest["id"], {}).get(i, [[s.get("zone"), s.get("spot")]])[0])),
                                 "battle": BATTLES.get(quest["id"], {}).get(i), "fight": fight(quest, i),
                                 "places": HUNTS.get(quest["id"], {}).get(i) or s.get("places"), "from": {int(z): n for z, n in s.get("from", {}).items()} or None,
                                 "done": s["done"], "cutscene": s.get("cutscene"), "any_order": s.get("any_order"), "after": s.get("after"), "scan": {int(z): n for z, n in s.get("scan", {}).items()} or None} for i, s in enumerate(quest["steps"])]})
        page = pages.get(quest["id"])
        texts.append(page and {"page": page["page"], "url": wiki.url(page["page"]), "changed": page["changed"] or None,
                               "steps": page["steps"]})

    write(db / "quests.lua", index, "Every quest and mission in story order, from quest-compass (GPL-3.0-or-later).")
    for first in range(0, len(quests), CHUNK):
        number = first // CHUNK + 1
        write(db / f"steps{number}.lua", steps[first:first + CHUNK], "Quest steps from quest-compass (GPL-3.0-or-later).")
        write(words / f"words{number}.lua", {i + 1: t for i, t in enumerate(texts[first:first + CHUNK]) if t},
              f"Text from BG Wiki (https://www.bg-wiki.com), {licence['name']}, {licence.get('url', '')}. Not GPL.")

    spots = {int(zone): {name: {"world": s["world"], "map": s.get("map", 0) + 1, "label": s["label"]}
                         for name, s in place["spots"].items()}
             for zone, place in json.loads((SOURCE / "quests" / "places.json").read_text(encoding="utf8"))["zones"].items()}
    for found in shops().values():
        for s in found:
            spots.setdefault(s["zone"], {})[s["spot"]] = {"world": s["world"], "map": s.get("map", 0) + 1, "label": s["label"]}
    for found in map_sources().values():
        for s in found:
            if "spot" in s:
                spots.setdefault(s["zone"], {})[s["spot"]] = {"world": s["world"], "map": s.get("map", 0) + 1, "label": s["label"]}
    write(db / "maps.lua", {name: [{1: s["zone"], 2: s.get("spot", ""), "note": s["note"]} for s in found] for name, found in map_sources().items()},
          "Where each map is bought or obtained: zone, spot, price or how (BG Wiki's facts; positions from LandSandBoat).")
    write(db / "places.lua", spots, "Places the steps point at, from quest-compass (GPL-3.0-or-later; positions from LandSandBoat).")

    write_travel(db, ways)
    write_links(db, guide)
    write_search(db, guide)
    write(db / "skills.lua", json.loads((SOURCE / "questcompass" / "skills.json").read_text(encoding="utf8")),
          "Skill ranks of the jobs and caps by level, from quest-compass (GPL-3.0-or-later).")
    write(db / "ports.lua", {
        "expansions": [{"id": i, "name": name, "short": short} for i, name, short, _ in EXPANSIONS],
    }, "The expansions, from quest-compass (GPL-3.0-or-later).")

    (words / "README.md").write_text(
        "# Text from BG Wiki\n\nThe `words*.lua` and `uses.lua` files hold text and names from [BG Wiki](https://www.bg-wiki.com), copied by "
        f"Quest Compass,\nunder [{licence['name']}]({licence.get('url', '')}). Credit is BG Wiki and its editors; each entry\n"
        "names its page and says what was changed. They are **not** under this project's GPL: noncommercial use only,\n"
        "and share alike. Delete this folder to have the add-on without them.\n", encoding="utf8")
    print(f"{len(quests)} quests, {sum(map(lambda t: bool(t), texts))} with BG Wiki text")


if __name__ == "__main__":
    main()

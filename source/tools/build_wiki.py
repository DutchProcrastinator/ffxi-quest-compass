#!/usr/bin/env python3
"""Make bg-wiki/<quest>.json: BG Wiki's words for each step, from the local copy of BG Wiki (see AGENTS.md).

    tools/build_wiki.py                       write the files from the local copy
    tools/build_wiki.py --lines [QUEST ...]   print the numbered lines of the pages, to fill in LOCAL
    tools/build_wiki.py --chronicle FOLDER    the quests in PICK, from the Windower add-on Chronicle (also with --lines)

A quest with one step gets its whole page, unless LOCAL picks lines. One with more steps needs its lines in LOCAL.

BG Wiki refuses automated reading. Chronicle (https://github.com/jintawk/ffxi-chronicle) carries its walkthroughs
with every visible word kept. Only the markup is taken out here. The words stay under BG Wiki's licence, see bg-wiki/README.md.
"""
import argparse
import html
import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from search_wiki import FOLDER, pages   # noqa: E402

# From Chronicle. quest: (number of lines on the page, [the lines for each step, as "3-5 8"])
PICK = {
    "cavernous-maws": (11, ["1-10"]),
    "the-fighting-fourth": (9, ["1-3", "4", "5", "6", "7"]),
    "better-part-of-valor": (13, ["1-2", "3", "4-6", "7-8 10-11", "9", "12"]),
    "fires-of-discontent": (15, ["1-2", "3-4", "5", "6", "7-8", "9", "10", "11 13-14"]),
    "back-to-the-beginning": (56, ["53-55"]),       # the rest is about the quests before it
    "cait-sith": (6, ["1-5"]),
    "light-in-the-darkness": (19, ["1-3", "4", "5-6", "5-6", "7-9", "10-12", "13-18"]),
    "burden-of-suspicion": (13, ["1-2", "3", "4-8", "9-12"]),
    "the-queen-of-the-dance": (6, ["1-3", "4", "5"]),
    "while-the-cat-is-away": (4, ["1-3"]),
    "a-timeswept-butterfly": (16, ["1-2 4-15"]),
    "purple-the-new-black": (16, ["1 7-12", "2-5 14-15"]),
    "storm-on-the-horizon": (10, ["", "1-2", "3", "4-5", "6-9"]),
    "fire-in-the-hole": (20, ["1", "2-3", "4-14", "15", "16", "17 19"]),
    "in-the-name-of-the-father": (7, ["1-6"]),
    "dancers-in-distress": (15, ["2", "3-4", "5-12 14"]),
    "daughter-of-a-knight": (22, ["2-4", "5", "6-7", "8-11", "12-14", "15-16", "17-18", "19-21"]),
}
# From the local copy, in the same way.
LOCAL = {
    "beginnings": (19, ["0-6", "7-13", "14", "15", "16", "17", "18"]),
    "raebrimms-rebirth": (23, ["0", "1-2", "3-9", "10-17", "18"]),
    "calm-before-the-storm": (27, ["0-6", "7-17", "18-23", "24-25", "26"]),
    "the-warriors-path": (9, ["0", "1-7", "8"]),
    "garden-of-antiquity": (13, ["0-2", "3-6", "7", "8", "9-12"]),
    "a-fate-decided": (31, ["0-16", "17-27", "28-30"]),
    "when-angels-fall": (52, ["0", "1-12", "13-31", "32-35", "36-47", "48-50", "51"]),
    "dawn": (71, ["0-2", "3", "4-21", "22-70"]),
    "for-whom-the-verse-is-sung": (5, ["0", "1-3", "4"]),
    "a-place-to-return": (7, ["0-1", "2-5", "6"]),
    "more-questions-than-answers": (23, ["0", "1-2", "3-22"]),
    "one-to-be-feared": (18, ["0", "1-2", "3-4", "5-17"]),
    "chains-and-bonds": (7, ["0", "1-2", "3-4", "5", "6", ""]),
    "flames-in-the-darkness": (9, ["0-2", "3", "4-5", "6-8"]),
    "fire-in-the-eyes-of-men": (12, ["0-6", "7", "8-11"]),
    "sheltering-doubt": (19, ["0", "1-2", "3-18"]),
    "the-savage": (30, ["0-8", "9-17", "18-21 23", "22 24-29"]),
    "the-secrets-of-worship": (46, ["0-2", "3-4", "5-28", "29-37", "38-45"]),
    "slanderous-utterings": (3, ["0", "1-2"]),
    "the-enduring-tumult-of-war": (20, ["0-9", "10", "11", "12-14", "15-19"]),
    "desires-of-emptiness": (33, ["0-8", "9-12", "13-16", "17-18", "19-21 24", "22 25-32", "23"]),
    "three-paths": (9, ["0-2", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "3-8"]),
    "ancient-vows": (21, ["0-1", "2", "3-10", "11-20"]),
    "the-call-of-the-wyrmking": (6, ["0", "1-4", "5"]),
    "a-vessel-without-a-captain": (9, ["0", "1-8"]),
    "the-road-forks": (72, ["0-6", "7-8", "9-10", "11-14", "15-16", "17-19", "20", "21-22", "23", "24-25", "26", "27-44", "45-53", "54", "55", "56", "57-58", "59-71"]),
    "tending-aged-wounds": (5, ["0", "1-4"]),
    "darkness-named": (44, ["0-3", "4", "5-16", "17-29", "30-31", "32-33 35", "34 36-43"]),
    "the-rites-of-life": (8, ["0 4-7", "1", "2-3"]),
    "below-the-arks": (11, ["0 3-4", "1-2 5-10"]),
    "the-mothercrystals": (43, ["0-23", "", "", "24-42"]),
    "an-invitation-west": (6, ["0", "1-5"]),
    "the-lost-city": (15, ["0-4", "5-14"]),
    "distant-beliefs": (36, ["0-12", "13-28", "29-35"]),
    "an-eternal-melody": (7, ["0-2", "3-4", "5-6"]),
    "the-gate-of-the-gods": (4, ["0-3"]),
    "ark-angels": (25, ["0-7", "8-24"]),
    "the-sealed-shrine": (3, ["0", "1-2"]),
    "the-celestial-nexus": (42, ["0-4", "5-41"]),
    "awakening": (4, ["0", "1-3"]),
    "the-new-frontier": (11, ["0-10"]),
    "welcome-tnorg": (1, ["0"]),
    "kazhams-chieftainness": (2, ["0-1"]),
    "the-temple-of-uggalepih": (45, ["0-3 15-17", "4-14 18-26", "27-38", "39-44"]),
    "headstone-pilgrimage": (88, ["0-17", "18-29", "30-33", "34-56", "57-68", "69-77", "78-87", "87"]),
    "through-the-quicksand-caves": (15, ["0-9", "10-14"]),
    "the-chamber-of-oracles": (1, ["0"]),
    "return-to-delkfutts-tower": (19, ["0-1", "2-13", "14-18"]),
    "romaeve": (6, ["0-5"]),
    "the-temple-of-desolation": (6, ["0-3", "4-5"]),
    "the-hall-of-the-gods": (3, ["0-2"]),
    "the-mithra-and-the-crystal": (15, ["0-2", "3-10", "11", "12-14"]),
    "a-hawk-in-repose": (5, ["0", "1-3", "4"]),
    "a-nation-on-the-brink": (20, ["0-1", "3-12 14-19"]),
    "a-token-of-troth": (2, ["0", "1"]),
    "affairs-of-state": (4, ["0-1", "0 2-3"]),
    "another-world": (5, ["0", "1-4"]),
    "beneath-the-mask": (14, ["0-1", "2-3", "4", "5-6", "7", "7", "7-8", "9", "10", "11-13"]),
    "betrayal-at-beaucedine": (5, ["0", "1-4"]),
    "bonds-of-mythril": (18, ["0", "1", "2-6", "7", "8-14", "15-17"]),
    "darkness-descends": (9, ["0-1", "2-8"]),
    "dungeons-and-dancers": (24, ["0-1", "2-23"]),
    "escha-ruaun": (2, ["0", "1"]),
    "fork-in-the-road": (20, ["0-3", "4-5", "6-7", "8-9", "10-11", "12-13", "14-19"]),
    "her-memories-azure-footfalls": (6, ["0", "1", "2", "3", "4", "5"]),
    "her-memories-homecoming-queen": (6, ["0-5", "", "", "", "", "", "", "", ""]),
    "her-memories-of-malign-maladies": (13, ["0", "1", "2", "8", "3-8", "9-11", "12"]),
    "her-memories-operation-cupid": (12, ["0-1", "2-4", "5-8", "9", "10-11"]),
    "honor-under-fire": (16, ["0", "1-3", "4", "5", "6", "7-12", "13-15"]),
    "into-the-beasts-maw": (7, ["0-2", "3", "4-6"]),
    "maiden-of-the-dusk": (26, ["0-1", "2", "2-25"]),
    "prelude-to-a-storm": (9, ["0", "1-8"]),
    "pretender-to-the-throne": (6, ["0-3", "4-5"]),
    "quelling-the-storm": (22, ["0-2", "3", "4-5", "4 6", "4 7", "8", "9-10", "11-13", "11 14", "11 15-16", "11", "17", "18-20", "21"]),
    "set-free": (14, ["0-5 7-9", "1 6-7 10-13"]),
    "somber-dreams": (21, ["0-5 8-18", "6-7 19-20"]),
    "storms-crescendo": (16, ["0", "1-12", "13"]),
    "the-battle-of-xarcabard": (2, ["0", "1"]),
    "the-cursed-temple": (14, ["0-5", "6-13"]),
    "the-truth-lies-hid": (17, ["0 2", "3", "1", "4-14", "15", "16"]),
    "time-slips-away": (4, ["1", "0 2-3"]),
    "traitor-in-the-midst": (20, ["0-5", "6-10", "6-8 11-12", "6-8 13-14", "15-18", "19"]),
    "what-price-loyalty": (15, ["0", "1-2", "3", "4", "5", "5-12", "13-14"]),
    "when-wills-collide": (14, ["0-1", "1-9"]),
    "a-curse-from-the-past": (8, ["0", "1-2", "3", "4", "5-7"]),
    "a-grave-mistake": (8, ["0-3", "2 4", "2 5-6", "7"]),
    "a-new-force-arises": (13, ["0-3 8", "4-5", "6 8", "7-10", "11"]),
    "behind-the-sluices": (39, ["0-2", "3", "4-5", "6-38"]),
    "darkness-beckons": (12, ["1-6", "0 7-11"]),
    "for-whom-do-we-toil": (10, ["0-1", "2-9"]),
    "in-the-presence-of-royalty": (14, ["0-7 12-13", "8-11"]),
    "the-celennia-memorial-library": (5, ["0-3", "4"]),
    "the-geomagnetron": (56, ["0-22 24-40", "23-25"]),
    "arciela-appears-again": (18, ["1-17", "0"]),
    "budding-prospects": (7, ["1-2", "3-4", "0 5-6"]),
    "courier-catastrophe": (9, ["0-6", "7"]),
    "life-on-the-frontier": (7, ["0-5", "6"]),
    "a-barrel-of-laughs": (29, ["0-1", "2", "3", "4-13", "14-15", "16-20", "21-22", "23-28"]),
    "a-certain-substitute-patrolman": (17, ["0", "1-3", "4-5", "6-7", "8-9", "10-11", "12-13", "14-15", "16"]),
    "a-good-pair-of-crocs": (6, ["0", "2-3", "1 4-5"]),
    "a-pioneers-best-imaginary-friend": (4, ["0 2", "1", "3"]),
    "a-shot-in-the-dark": (6, ["0", "1-3", "1 4-5"]),
    "a-thirst-before-time": (20, ["0-2", "3", "4", "5", "6-9", "10", "11", "12", "13", "14-19"]),
    "a-thirst-for-eternity": (77, ["0-1", "2", "3", "4", "5-8", "5 9-11", "5 12-13", "5 14-15", "16"]),
    "a-thirst-for-the-ages": (22, ["0", "2", "1", "3-8", "9-10", "11-13", "14-15", "16-19", "20-21"]),
    "a-thirst-for-the-eons": (46, ["0-3", "4-5", "6", "7", "8-9", "10", "11", "12", "13-14", "15-16 42-45", "17-21", "22-23", "24-25", "26", "27", "28", "29-39", "40-41"]),
    "all-the-way-to-the-bank": (30, ["0-1", "2-10", "11", "12-29"]),
    "always-more-quoth-the-ravenous": (2, ["0", "", "1"]),
    "balamors-ruse": (19, ["0-3", "4-18"]),
    "cafeteria": (5, ["0", "2", "1 3-4"]),
    "do-not-go-into-the-light": (8, ["0-1", "2", "3", "4", "5-6", "7"]),
    "dont-ever-leaf-me": (25, ["0-2", "3", "3-4", "5", "5-7", "8", "9-20", "2 4 7 11 21-24"]),
    "empty-nest": (6, ["0", "1-4", "5"]),
    "exotic-delicacies": (7, ["0", "1-5", "6"]),
    "eye-of-the-beholder": (8, ["0", "1-2", "3", "3-5", "6-7"]),
    "failure-is-not-an-option": (7, ["0", "1-2 5-6", "3"]),
    "fertile-ground": (6, ["0-1 5", "2", "3-4"]),
    "flavors-of-our-lives": (8, ["0", "1", "2", "3-4", "5-6", "7"]),
    "flowers-for-svenja": (9, ["0", "1", "2-4", "5"]),
    "granddaddy-dearest": (11, ["0", "1", "2-7", "8", "9-10"]),
    "grind-to-sawdust": (3, ["2", "0-1", "0"]),
    "hunger-strikes": (2, ["0", "1", "1"]),
    "hypocritical-oath": (8, ["0-1", "2-3", "4", "5", "6", "7"]),
    "in-the-land-of-the-blind": (11, ["0", "1", "2-3", "4-8", "9", "10"]),
    "it-sets-my-heart-aflutter": (12, ["0-1", "2-6", "2 7-11"]),
    "keep-your-bloomers-on-erisa": (7, ["0", "2", "1", "3-5", "6"]),
    "meg-alomaniac": (12, ["0", "1 2", "1 3", "1 4", "1 5", "1 6", "1 7", "1 8", "1 9", "1 10", "11"]),
    "mistress-of-ceremonies": (13, ["0-1", "2-4", "5-11", "12"]),
    "no-laughing-matter": (18, ["0", "1-2", "3-7", "8-11", "12-17"]),
    "no-mercy-for-the-wicked": (8, ["0-1", "2", "3-6", "7"]),
    "not-so-clean-bill": (10, ["0-1", "2", "3", "4-5", "6", "7", "8-9"]),
    "one-good-turn": (15, ["0-13", "14"]),
    "open-the-floodgates": (4, ["0", "1-2", "3"]),
    "order-up": (21, ["0", "1-2", "3-4", "4-6", "7", "8", "9-10", "11", "12-13", "14", "15", "16", "17", "18", "19", "20"]),
    "raptor-rapture": (19, ["0", "1", "2", "3-15", "16", "17", "18"]),
    "scaredy-cats": (11, ["0", "1-2", "3-8", "9", "10"]),
    "sick-and-tired": (9, ["0-1", "2", "3", "4-6", "7", "8"]),
    "the-curious-case-of-melvien": (21, ["0", "1-2", "3-5", "6-8", "9", "10-14", "15-16", "17-20"]),
    "the-good-the-bad-the-clement": (10, ["0", "1", "2-6", "7-8", "9"]),
    "the-light-within": (32, ["0-3", "4-7 17-31"]),
    "the-longest-way-round": (11, ["0", "1-2", "3", "4", "5-6", "7", "8", "9", "10"]),
    "the-old-man-and-the-harpoon": (3, ["0", "1", "2"]),
    "the-secret-to-success": (19, ["0", "1-2", "3-4", "5-16", "17", "18"]),
    "the-starving": (2, ["0", "1", "1"]),
    "the-weatherspoon-inquisition": (15, ["0", "1", "2-5", "2 6-7", "2 8-10", "11-13", "14"]),
    "the-weatherspoon-war": (16, ["0", "1-2", "3-7", "8-9", "10", "11", "12 13-15"]),
    "thorn-in-the-side": (4, ["0", "1-2", "3", "3"]),
    "to-catch-a-predator": (5, ["0", "1", "2-3", "4"]),
    "to-laugh-is-to-love": (8, ["0-1", "2-4", "5-6", "7"]),
    "transporting": (7, ["0-1", "2", "3-5", "6"]),
    "undying-light": (3, ["0", "1-2"]),
    "vegetable-vegetable-crisis": (7, ["0-1 6", "2", "3", "4", "5"]),
    "vegetable-vegetable-evolution": (8, ["0-1", "2-5", "6", "7"]),
    "vegetable-vegetable-frustration": (26, ["0-2", "3", "4-6", "7", "9", "8-9", "10-20", "21", "22", "23-25"]),
    "vegetable-vegetable-revolution": (12, ["0", "1-4", "5", "6-7", "8-11"]),
    "velkkovert-operations": (8, ["0", "1-3", "4-5", "6", "7"]),
    "wayward-waypoints": (8, ["0", "1", "2", "3-4", "5", "6", "7"]),
    "weseastern-waypoints-ho": (13, ["0-1", "2-11", "12"]),
    "western-waypoints-ho": (13, ["0-1", "2-11", "12"]),
    "yggdrasil-beckons": (31, ["0-1 4-9", "2-3 10-16 29-30", "17-20", "2-3 21-30"]),
    "a-geothermal-expedition": (43, ["0", "1-5 7-42", "6"]),
    "a-stones-throw-away": (26, ["0", "1-10 12-25", "11"]),
    "boiling-over": (6, ["0", "1-4", "5"]),
    "breaking-the-ice": (18, ["0-6", "7-10", "7", "11-16"]),
    "children-of-the-rune": (18, ["0", "1-2", "3-17"]),
    "dances-with-luopans": (17, ["0", "1-4", "5", "5", "6-13", "14-16"]),
    "destinys-device": (17, ["0", "1-2", "3", "4-5", "6", "7", "8", "9-14", "15-16"]),
    "did-you-feel-that": (10, ["0", "1-8", "9"]),
    "dirt-cheap": (4, ["0", "1-2", "3"]),
    "dont-clam-up-on-me-now": (8, ["0", "1-6", "7"]),
    "elementary-my-dear-sylvie": (19, ["1-2 17-18", "3-4 16", "0 5-14", "15"]),
    "endeavoring-to-awaken": (14, ["0-1", "2-9", "10-13"]),
    "epiphany": (66, ["0-2", "3-4", "5-8", "9-50", "51-53", "54-65"]),
    "flower-power": (10, ["0-1 6-7", "2-4", "5 6 8-9"]),
    "for-whom-the-bell-tolls": (17, ["0-1", "2-3", "4", "5-6", "7-12", "13-14", "15-16"]),
    "forging-new-bonds": (24, ["0-2", "3-4", "5-7", "8-12", "13-19", "20", "21", "22-23"]),
    "geomancerrific": (7, ["0-1", "2-5", "6"]),
    "hide-and-go-peak": (7, ["0", "1-3", "4", "5-6"]),
    "hop-to-it": (7, ["0", "1-3", "4-5", "6"]),
    "im-on-a-boat": (9, ["0", "1", "1-2", "3-6", "7", "8"]),
    "it-never-goes-out-of-style": (4, ["0", "1", "1-3"]),
    "legacies-lost-and-found": (41, ["0-1", "2-3", "4-28", "29-35", "36-37", "38-39", "38 40"]),
    "lerenes-lament": (3, ["0", "2", "1"]),
    "no-love-lost": (3, ["0", "2", "1"]),
    "no-rime-like-the-present": (5, ["0", "1-3", "4"]),
    "orobon-appetit": (25, ["0", "1-2 7-24", "3-6"]),
    "poisoning-the-well": (5, ["0", "1", "2", "3"]),
    "quiescence": (75, ["0-3", "4-6", "7-14", "15", "16-20", "21", "22-31", "32-34"]),
    "rune-fencing-the-night-away": (6, ["0", "1-4", "5"]),
    "saved-by-the-bell": (81, ["0-4", "5-7", "8", "9", "10-13", "14-15", "16-29", "30-31"]),
    "talk-about-wrinkly-skin": (5, ["0", "1", "1", "2-3", "4"]),
    "the-bloodline-of-zacariah": (8, ["0-1", "2-3", "2", "4-6", "7"]),
    "the-communion": (19, ["0-1", "2-6", "7-9", "10-16", "17", "18"]),
    "the-whole-place-is-abuzz": (6, ["0", "1-3", "4-5"]),
    "treasures-of-the-earth": (47, ["0-3", "4", "5-6", "7-10", "11-35", "37", "38", "39", "40-41"]),
    "twitherym-dust": (3, ["0", "1", "2"]),
    "unsullied-lands": (4, ["0", "1-2", "3"]),
    "water-water-everywhere": (12, ["0", "1-4", "1 5-7", "1 8-10", "11"]),
    "a-challenge-you-could-be-a-winner": (56, ["0-1", "2", "3-4", "5-17", "18", "19-37", "38-42", "43-47", "48-49", "50-52", "53-55"]),
    "an-errand-the-professors-price": (28, ["0-5", "6-20", "21", "22"]),
    "banishing-the-echo": (30, ["0-9", "10", "11", "12-13", "14-15", "16", "17", "18", "19", "20", "21-22", "23-24", "25", "26", "27-28", "29"]),
    "drenched-it-began-with-a-raindrop": (11, ["1", "2", "3", "0 4"]),
    "enemy-of-the-empire-i": (22, ["0-4", "5-16", "17-18", "19-21"]),
    "enemy-of-the-empire-ii": (26, ["0-13", "14"]),
    "fountain-of-trouble": (17, ["0-12", "13"]),
    "gatherer-of-light-i": (38, ["0-7", "8-12", "13-14", "15-18", "19-21", "22-24", "25"]),
    "gatherer-of-light-ii": (16, ["0-4", "5"]),
    "lender-beware-read-the-fine-print": (6, ["0-1", "2-4", "5"]),
    "ode-of-life-bestowing": (20, ["0", "1-13"]),
    "rescue-a-moogles-labor-of-love": (43, ["0-4 14", "5-13 15-31 42", "32", "33-40"]),
    "shantotto-in-chains": (28, ["0-1", "2-6 8-10", "2-6 11-12", "2-6 13-15", "2-6 16-19", "2-6 16 20-22", "2-6 16 23-25", "26-27"]),
    "shock-arrant-abuse-of-authority": (22, ["0-5 14-21", "6"]),
    "sisters-in-arms": (31, ["0-21", "22"]),
    "sugar-coated-directive": (26, ["0-6", "7-12"]),
    "that-which-curdles-blood": (26, ["0-13 15-16", "14"]),
    "the-echo-awakens": (15, ["0-2", "0 3-4", "0 5-6", "7-8"]),
    "those-who-lurk-in-shadows-iii": (21, ["0", "0-14"]),
    "welcome-to-my-decrepit-domicile": (16, ["0 5-9", "1", "2", "3-4"]),
    "a-beaked-blusterer": (5, ["0", "2", "1-2", "3-4"]),
    "a-delectable-demon": (5, ["0", "1-2", "3-4"]),
    "a-fluttery-fiend": (5, ["0", "1-2", "3-4"]),
    "a-goldstruck-gigas": (4, ["0", "1", "2-3"]),
    "a-journey-begins": (3, ["0 2", "1"]),
    "a-man-eating-mite": (5, ["0", "2", "1-2", "3-4"]),
    "a-mightier-martello-altepa": (10, ["0-3", "4-8", "9"]),
    "a-mightier-martello-attohwa": (10, ["0-3", "4-8", "9"]),
    "a-mightier-martello-grauberg": (10, ["0-3", "4-8", "9"]),
    "a-mightier-martello-konschtat": (10, ["0-3", "4-8", "9"]),
    "a-mightier-martello-la-theine": (10, ["0-3", "4-8", "9"]),
    "a-mightier-martello-misareaux": (10, ["0-3", "4-8", "9"]),
    "a-mightier-martello-tahrongi": (10, ["0-3", "4-8", "9"]),
    "a-mightier-martello-uleguerand": (10, ["0-3", "4-8", "9"]),
    "a-mightier-martello-vunkerl": (10, ["0-3", "4-8", "9"]),
    "a-sterling-specimen": (16, ["0-1", "2", "3-4", "5-15"]),
    "a-ward-to-end-all-wards": (9, ["0", "1-7", "8"]),
    "addled-mind-undying-dreams": (8, ["0-1", "2-6", "7"]),
    "an-acrididaen-anodyne": (14, ["0-1", "2-3", "4", "5", "6-13"]),
    "an-eye-for-revenge": (4, ["0", "2", "1-2", "3"]),
    "an-offer-you-cant-refuse": (11, ["0", "2", "1 3-10"]),
    "dawn-of-death": (28, ["0-1", "2-27"]),
    "hope-blooms-on-the-battlefield": (9, ["0", "1", "2-6", "7", "8"]),
    "lost-memories": (9, ["0-1", "2", "3-6"]),
    "of-malnourished-martellos": (8, ["0-2", "3-6", "7"]),
    "something-in-the-air": (4, ["0", "1-2", "3"]),
    "the-truth-beckons": (21, ["0-17 20", "18-19"]),
    "101-dazbogs": (10, ["0-3", "4-8", "9"]),
    "altennia-burns-bright": (4, ["", "", "", ""]),
    "best-served-cold": (14, ["0", "1", "2-3", "4", "5-10", "11"]),
    "claidies-concern": (11, ["0", "1", "2-8", "9", "10"]),
    "cornelias-call-to-action": (16, ["0-1", "2-4", "5-7", "8-10", "11", "12-13"]),
    "curilla-unleashed": (21, ["0-2", "3-8", "9", "10", "11", "12-18", "19-20"]),
    "dance-of-the-tengu": (26, ["0", "1", "2-8", "9-20", "21"]),
    "dancing-prince": (14, ["0", "1", "2-5", "6-10", "11-12", "13"]),
    "delkfutt-the-great": (21, ["0-1", "2-4", "5-6", "7-9", "10-16", "17", "18"]),
    "duke-allocess-decision": (18, ["0-2", "3-5", "6-14", "15"]),
    "ghatsads-quandary": (20, ["0-1", "2-6", "7-8", "9", "10-13", "14", "15-16", "17"]),
    "kipdrix-the-faithful": (20, ["0-3", "4-7", "8", "9-10", "11-19"]),
    "koru-morus-hypothesis": (30, ["0-1", "2-5", "6-7", "8-10", "11-12"]),
    "kupipis-dilemma": (19, ["0", "1-2", "1 3", "1 4-6", "7", "8-14", "15-16", "17-18"]),
    "maat-on-the-rampage": (27, ["0-1", "2-3", "4", "5-7", "8-21", "22-23", "24"]),
    "magh-bihu-on-the-prowl": (16, ["0-5", "0 6", "7-12", "13", "14", "15"]),
    "moglesse-oblige": (12, ["0", "1-2", "3-5", "6-9"]),
    "naja-the-ambitious": (28, ["0-1", "2-3", "4-23", "24", "25-27"]),
    "niis-last-stand": (15, ["0", "1", "2", "3", "4-5", "6-12"]),
    "not-just-a-pretty-face": (17, ["0", "1-2", "3-12", "13", "14"]),
    "odins-eye": (19, ["0-3", "4-6 10", "7 10", "8 10", "9-10", "11-13", "14-16"]),
    "of-knights-and-orcs": (27, ["0-6", "7-8", "9-14", "15-17", "18-21", "22", "23"]),
    "oshasha-violation": (15, ["0-1", "2-11", "12-13", "14"]),
    "phantasmic-heroes": (20, ["0", "1", "2", "3-16", "17"]),
    "raubahn-the-blue": (26, ["0", "1-10", "11-16", "17", "18-20"]),
    "run-excenmille-run": (25, ["0-7", "8", "9-16", "17", "18-22"]),
    "skokkr-undrborns-temptation": (21, ["0-1", "2-3", "4", "5-7", "8-10", "11-13", "14-16", "17", "18"]),
    "sky-moon-incantrix": (15, ["0-1", "2-3", "4-5", "6-10", "11", "12"]),
    "star-onion-fortune": (18, ["0", "1-3", "4-7", "8-16", "17"]),
    "tateeyas-worries": (22, ["0", "1-2", "3-6", "7-19", "20-21"]),
    "the-brygid-cup": (27, ["0-1", "2-20", "21-22 24-26", "23"]),
    "the-cardians-duty": (13, ["0", "1-2", "3-4", "5-10", "11", "12"]),
    "the-destiny-destroyers": (14, ["0", "1-4", "5-11", "12", "13"]),
    "the-doll-whisperer": (19, ["0-2", "3-4", "5-14", "15", "16-17", "18"]),
    "the-gloom-phantoms-approach": (9, ["0-2", "3", "4-6", "7-8"]),
    "the-prime-weapons": (20, ["", "", "", "", "0-8"]),
    "the-revelation": (24, ["0", "1-3", "4", "5-6", "7-8", "9-19", "20", "21"]),
    "the-sea-sage": (33, ["0-2", "3-5", "6-14", "15", "16-17", "18-20", "21-23", "24", "24-25", "26-28"]),
    "the-seagull-phratrie": (27, ["0-10", "11-16", "17-19", "20", "21-23", "24-26"]),
    "the-voracious-beast": (32, ["0", "1", "2-8", "9-24", "25-29"]),
    "to-movalpolos": (16, ["0", "1-4", "5-9", "10-15"]),
    "uran-mafran-of-the-maelstrom": (24, ["0", "1-2", "3-16", "17-18", "19"]),
    "your-decision": (5, ["0-2", "3-4"]),
    "zhuu-buxus-gambit": (13, ["0", "1", "2-8", "9-10", "11"]),
    "a-geological-survey": (8, ["0-1", "2", "3-6", "7"]),
    "fetichism": (14, ["0", "1-9 12-13", "10"]),
    "the-crystal-line": (18, ["0-1 14-15", "2", "4-9 16-17", "3 10", "11-12"]),
    "the-emissary": (62, ["0", "1-3", "4-9", "9", "10-14", "15-16", "17", "18-23", "24-27", "28-29", "30", "31-32"]),
    "the-zeruhn-report": (9, ["0-4", "5-6", "7-8"]),
    "wading-beasts": (6, ["0-1", "2-4", "5"]),
    "an-ulcerous-uragnite": (5, ["0", "2", "1-2", "3-4"]),
    "death-and-rebirth": (23, ["0-20", "21-22"]),
    "emissaries-of-god": (14, ["0-10", "11", "12-13"]),
    "heroes-of-abyssea": (2, ["0", "1"]),
    "meanwhile-back-on-abyssea": (2, ["0", "1", ""]),
    "megadrile-menace": (4, ["0", "1", "2-3"]),
    "scars-of-abyssea": (2, ["0", "1"]),
    "tenuous-existence": (23, ["0-20", "21-22"]),
    "the-beast-of-bastore": (5, ["0", "1-2", "3-4"]),
    "the-forbidden-frontier": (2, ["0", "1"]),
    "the-wyrm-god": (9, ["0", "1", "1-7", "8"]),
    "to-paste-a-peiste": (5, ["0", "1-2", "3-4"]),
    "aqua-pura": (7, ["0", "1 2 5", "1 3 5", "1 4 5", "6"]),
    "aqua-puraga": (21, ["0-1", "2-15", "16-18", "19-20"]),
    "bad-communication": (11, ["0-1", "2-3", "2-3", "2-3", "4-10"]),
    "bringing-down-the-mountain": (6, ["0", "1", "2", "3-5"]),
    "catering-capers": (6, ["0-1", "1-3", "4-5"]),
    "classrooms-without-borders": (5, ["0", "1", "2-4"]),
    "cleansing-the-canyon": (4, ["0", "1-2", "3"]),
    "cookbook-of-hope-restoring": (9, ["0", "1-6", "7-8"]),
    "crimson-carpet-i-attohwa": (13, ["0-2", "3-10", "11-12"]),
    "crimson-carpet-i-misareaux": (13, ["0-2", "3-10", "11-12"]),
    "crimson-carpet-i-vunkerl": (13, ["0-2", "3-10", "11-12"]),
    "crimson-carpet-ii-attohwa": (14, ["0-2", "3-11", "12-13"]),
    "crimson-carpet-ii-misareaux": (14, ["0-2", "3-11", "12-13"]),
    "crimson-carpet-ii-vunkerl": (14, ["0-2", "3-11", "12-13"]),
    "desert-rain-i-attohwa": (10, ["0-2", "3-6", "7-9"]),
    "desert-rain-i-misareaux": (10, ["0-2", "3-6", "7-9"]),
    "desert-rain-i-vunkerl": (10, ["0-2", "3-6", "7-9"]),
    "desert-rain-ii-attohwa": (24, ["0-2", "3-10", "11-20", "21-22", "23"]),
    "desert-rain-ii-misareaux": (18, ["0-2", "3-6", "7-15", "16", "17"]),
    "desert-rain-ii-vunkerl": (23, ["0-2", "3-6 18-22", "7-15", "16", "17"]),
    "destiny-odyssey": (5, ["0-1", "2-3", "4"]),
    "dominion-op-01-altepa": (4, ["0", "1", "2"]),
    "dominion-op-02-altepa": (4, ["0", "1", "2"]),
    "dominion-op-03-altepa": (4, ["0", "1", "2"]),
    "dominion-op-04-altepa": (4, ["0", "1", "2-3"]),
    "dominion-op-05-altepa": (4, ["0", "1", "2-3"]),
    "dominion-op-07-altepa": (4, ["0", "1", "2"]),
    "dropping-the-bomb": (9, ["0", "1-3", "4-8"]),
    "explosive-endeavors": (8, ["0-1", "2-3 5", "2 4-5", "2 4-5", "6-7"]),
    "family-ties": (13, ["0-3", "4-5", "6-12"]),
    "fear-of-the-dark-iii": (6, ["0", "2-3", "1 4-5"]),
    "flown-the-coop": (14, ["0-1", "2-10", "11-13"]),
    "for-love-of-a-daughter": (6, ["0", "1-2", "3-5"]),
    "for-want-of-a-pot": (10, ["0", "1-2", "3", "4-5", "6-7", "8", "9"]),
    "full-of-himself-alchemist": (9, ["0-1", "2-3", "4-8"]),
    "gift-of-light": (10, ["0", "1-6", "7-9"]),
    "hazy-prospects": (13, ["0-1", "2-7", "8-11", "12"]),
    "his-box-his-beloved": (8, ["0-1", "2", "3-6", "7"]),
    "his-bridge-his-beloved": (18, ["0-1", "2-6", "7-8"]),
    "i-dream-of-flowers": (5, ["0", "", "1", "2-3", "4"]),
    "looking-for-lookouts": (10, ["0-1", "2-3", "2 4", "2 5", "2 6", "2 7", "8-9"]),
    "missing-in-action": (5, ["0", "1", "2", "3", "4"]),
    "out-of-touch": (6, ["0-1", "2-4", "5"]),
    "playing-paparazzi": (8, ["0-1", "2-5", "6-7"]),
    "refuel-and-replenish-attohwa": (10, ["0-3", "4-8", "9"]),
    "refuel-and-replenish-konschtat": (10, ["0-3", "4-8", "9"]),
    "refuel-and-replenish-la-theine": (10, ["0-3", "4-8", "9"]),
    "refuel-and-replenish-misareaux": (10, ["0-3", "4-8", "9"]),
    "refuel-and-replenish-tahrongi": (10, ["0-3", "4-8", "9"]),
    "refuel-and-replenish-vunkerl": (10, ["0-3", "4-8", "9"]),
    "rose-on-the-heath": (9, ["0-4", "5", "6", "7", "8"]),
    "savory-salvation": (7, ["0-1", "2-3", "4", "5-6"]),
    "scattered-shells-scattered-mind": (18, ["0-1", "2-8", "2-8", "2-8", "9-17"]),
    "secret-agent-man": (6, ["0", "1-4", "5"]),
    "shady-business-redux": (6, ["0-1", "2-3", "4-5"]),
    "sisters-in-crime": (9, ["0", "1-3", "1-2 4", "1-2 5", "1-2 6", "7-8"]),
    "smoke-over-the-coast": (11, ["0", "1-8", "9-10"]),
    "soil-and-green": (11, ["0", "1-5", "6-10"]),
    "tangling-with-tongue-twisters": (7, ["0", "1-4", "5-6"]),
    "the-angling-armorer": (10, ["0", "6", "1-5 7-9"]),
    "the-boxwatchers-behest": (15, ["0-8", "9-11", "12-14"]),
    "the-soul-of-the-matter": (10, ["0", "1", "2-5", "6-9"]),
    "the-walking-wounded": (5, ["0", "1", "2-4"]),
    "threadbare-tribulations": (7, ["0-1", "2-3", "4-6"]),
    "unbreak-his-heart": (6, ["0-1", "2", "3-5"]),
    "unidentified-research-object": (8, ["0-3", "4", "5-7"]),
    "wanted-medical-supplies": (7, ["0", "1-4", "5-6"]),
    "ward-warden-i-attohwa": (12, ["0-3", "4-7", "8-11"]),
    "ward-warden-i-misareaux": (11, ["0-3", "4-6", "7-10"]),
    "ward-warden-i-vunkerl": (11, ["0-3", "4-6", "7-10"]),
    "ward-warden-ii-attohwa": (25, ["0-1", "2-9", "10-19", "20", "21-24"]),
    "ward-warden-ii-misareaux": (18, ["0-1", "2-5", "6-12", "13", "14-17"]),
    "ward-warden-ii-vunkerl": (18, ["0-1", "2-5", "6-12", "13", "14-17"]),
    "water-of-life": (14, ["0-5", "6-11", "6-11", "6-11", "6-11", "12-13"]),
    "wayward-wares": (7, ["0-1", "2-5", "6"]),
    "weapons-not-worries": (11, ["0-3", "4-6", "7-10"]),
    "when-good-cardians-go-bad": (11, ["0-1", "2-7", "8-10"]),
    "whither-the-whisker": (4, ["0", "1-2", "3"]),
    "a-feast-for-gnats": (25, ["0-1", "2-4", "5", "6-20", "21-24"]),
    "a-manifest-problem": (15, ["0", "1-3", "4-5", "6-12", "13-14"]),
    "at-journeys-end": (12, ["0", "1", "2-5", "6", "7", "8", "9-11"]),
    "blood-of-heroes": (11, ["0-1", "2", "3", "4", "4-8", "9-10"]),
    "bonds-that-never-die": (21, ["0-2", "3-6", "7-9", "10-13", "14", "15", "16-17", "18-20"]),
    "boy-and-the-beast": (14, ["0-1", "2", "3-9", "10-12", "13"]),
    "chasing-shadows": (19, ["0-1", "2-3", "4", "5", "6", "7", "8-10", "11", "12-16", "17-18"]),
    "claws-of-the-griffon": (13, ["0 1", "1", "2-3", "4", "4-5", "6 7-8"]),
    "face-of-the-future": (24, ["0-1", "2", "3-8", "9", "10-17", "18-23"]),
    "gifts-of-the-griffon": (20, ["0-1", "2-3", "4", "4-5", "4 6", "4 7", "4 8", "4 9", "4 10", "4 11", "12"]),
    "her-memories-carnelian-footfalls": (8, ["0", "1", "2", "3-4", "3 5", "3 6", "7"]),
    "her-memories-verdure-footfalls": (4, ["0", "1", "2", "2", "2", "3"]),
    "howl-from-the-heavens": (24, ["0-1", "2", "2", "2", "3", "4", "5", "6-20", "21", "22-23"]),
    "in-a-haze-of-glory": (18, ["0-1", "2-10 13-16", "11 17"]),
    "knot-quite-there": (17, ["0 4-5", "1-3", "6-9", "10-15", "16"]),
    "manifest-destiny": (21, ["0", "1-2", "3", "4-5", "6-11", "12-13", "14-20"]),
    "perils-of-the-griffon": (8, ["0-1", "2", "3", "4", "5-6", "7"]),
    "sins-of-the-mothers": (16, ["0", "0", "1", "2-3", "4", "5-13", "14-15"]),
    "snake-on-the-plains": (5, ["0-2", "3", "3", "3", "4"]),
    "songbirds-in-a-snowstorm": (15, ["0-2", "3", "4", "5", "6", "7", "8", "9", "10", "1", "11", "12", "13", "14"]),
    "steamed-rams": (12, ["0-2", "3-5", "3 6-7", "3 8-9", "10-11"]),
    "the-forbidden-path": (18, ["0-2", "3-4", "8", "5-7 9", "12", "10-11 13", "14-15", "16-17"]),
    "the-long-march-north": (31, ["0", "1-2", "3", "4-10", "11", "12", "13-15", "16-17", "18", "19", "20-28", "29-30"]),
    "the-price-of-valor": (23, ["0-2", "3 6", "3 7", "3-5", "8", "9-10", "11-12", "11 13", "14", "14-18", "19-22"]),
    "the-tigress-stirs": (6, ["0-3", "4", "5"]),
    "the-tigress-strikes": (11, ["0", "1-2", "3-4", "5-6", "7"]),
    "when-one-man-is-not-enough": (14, ["1", "2-3", "4-5", "0", "6-13"]),
    "wrath-of-the-griffon": (15, ["0", "1-3", "4-5 9-13", "6", "7-8 14"]),
    "boreal-blossoms": (8, ["0-2", "2-3", "2 4", "2 5", "6-7"]),
    "brygid-the-stylist-strikes-back": (7, ["0-1", "2-6"]),
    "dominion-op-01-uleguerand": (4, ["0", "1", "2-3"]),
    "dominion-op-02-uleguerand": (4, ["0", "1", "2-3"]),
    "dominion-op-03-uleguerand": (4, ["0", "1", "2"]),
    "dominion-op-04-uleguerand": (4, ["0", "1", "2"]),
    "dominion-op-05-uleguerand": (4, ["0", "1", "2"]),
    "dominion-op-06-altepa": (4, ["0", "1", "2-3"]),
    "dominion-op-06-uleguerand": (4, ["0", "1", "2"]),
    "dominion-op-07-uleguerand": (4, ["0", "1", "2-3"]),
    "dominion-op-08-altepa": (4, ["0", "1", "2-3"]),
    "dominion-op-08-uleguerand": (4, ["0", "1", "2"]),
    "dominion-op-09-altepa": (4, ["0", "1", "2-3"]),
    "dominion-op-09-uleguerand": (4, ["0", "1", "2"]),
    "dominion-op-10-altepa": (4, ["0", "1", "2-3"]),
    "dominion-op-10-uleguerand": (4, ["0", "1", "2-3"]),
    "dominion-op-11-altepa": (4, ["0", "1", "2"]),
    "dominion-op-11-uleguerand": (4, ["0", "1", "2-3"]),
    "dominion-op-12-altepa": (4, ["0", "1", "2-3"]),
    "dominion-op-12-uleguerand": (4, ["0", "1", "2-3"]),
    "dominion-op-13-altepa": (4, ["0", "1", "2"]),
    "dominion-op-13-uleguerand": (4, ["0", "1", "2"]),
    "dominion-op-14-altepa": (4, ["0", "1", "2"]),
    "help-not-wanted": (6, ["0-1", "2", "3", "4-5"]),
    "look-to-the-sky": (7, ["0-2", "3-5", "6"]),
    "motherly-love": (7, ["0", "1", "2", "3-4", "5", "6"]),
    "proof-of-the-lion": (6, ["0", "1", "2-3", "4-5"]),
    "refuel-and-replenish-altepa": (10, ["0-3", "4-8", "9"]),
    "slacking-subordinates": (63, ["0-1", "2-3", "2 4", "2 5", "6-62"]),
    "the-secret-ingredient": (6, ["0-1", "2-3", "4-5"]),
    "the-titus-touch": (7, ["0", "1", "2-3", "4-6"]),
    "the-unmarked-tomb": (9, ["0", "1-3", "4-6", "7", "8"]),
    "20-in-pirate-years": (11, ["0", "1", "2", "3-7", "8-9", "10"]),
    "a-discerning-eye-outlands": (8, ["0-1", "2", "3-7"]),
    "a-forbidden-reunion": (21, ["0-2", "3-4", "5-13 16-20", "14-15"]),
    "a-jewelers-lament": (11, ["0", "1-2", "3", "4-5", "6-7", "8", "9", "10"]),
    "a-little-knowledge": (16, ["0-3", "4-10", "11-12", "13"]),
    "a-new-menace": (13, ["0", "1-4", "5-6", "7-10", "11", "12"]),
    "a-stygian-pact": (22, ["0", "1", "2", "3-6", "7-10", "11", "12", "13-14", "15-19", "20", "21"]),
    "a-taste-of-honey": (6, ["0-3", "", "4-5"]),
    "a-thief-in-norg": (19, ["0", "1", "2", "3-4", "5-7", "8", "9-14", "15", "", "16", "17-18"]),
    "a-world-in-flux": (13, ["0-5", "6-7", "8-10", "11", "12"]),
    "against-all-odds": (20, ["0-4", "5-13", "14-19"]),
    "an-empty-vessel": (26, ["0-6", "7", "8-17", "18-19", "20-25"]),
    "an-imperial-heist": (65, ["31", "32", "33-37", "9-12 17-30", "9-10 13-14 17-30", "9-10 15-16 17-30", "49-50 55", "49 51 55", "49 52 55", "49 53-55", "56-57", "58"]),
    "an-undying-pledge": (6, ["0", "1", "2-3", "4", "5"]),
    "arts-and-crafts": (12, ["0", "1-2", "3", "4", "5", "6", "7", "8-9", "10", "11"]),
    "battle-on-a-new-front": (26, ["0-10", "11-12", "13-19", "20-21", "22-25"]),
    "beans-ahoy": (4, ["0", "", "1", "2-3"]),
    "beast-from-the-east": (6, ["0-1", "2", "3", "4", "4", "5"]),
    "benevolence-lost": (8, ["0-2", "5", "3-5", "6-7"]),
    "black-market": (7, ["0", "2-4 6", "1"]),
    "brace-for-the-unknown": (3, ["0-1", "2"]),
    "breaking-the-bonds-of-fate": (13, ["3-5", "0-2", "6", "7-10"]),
    "brothers-in-arms": (5, ["0", "1-3", "4"]),
    "brugaires-ambition": (7, ["0-1", "2", "2-4", "5-6"]),
    "bugi-soden": (11, ["0-1", "2", "3", "4-6 9-10", "", "7"]),
    "champion-of-the-dawn": (20, ["0-1", "2-4", "5", "6-7", "8-10", "11", "11-19"]),
    "chasing-dreams": (19, ["0", "1", "2", "3", "4-9", "10", "11", "12", "14", "13", "15", "16-17", "18"]),
    "chocobo-panic": (8, ["0", "2-3", "1-2 4-7"]),
    "cloak-and-dagger": (11, ["0-1", "2", "3-4", "5-8", "9", "10"]),
    "coming-full-circle": (8, ["0", "1", "2-4", "5"]),
    "cook-a-roon": (5, ["", "", "", "", "", "", "0-4"]),
    "crystal-guardian": (4, ["0-2", "3"]),
    "darkness-rising": (20, ["0-2", "3-8", "9-16", "17-19"]),
    "delivering-the-goods": (3, ["0", "1", "2"]),
    "divine-interference": (12, ["0", "1-2", "3", "4", "4", "5", "6-10", "11"]),
    "divine-might": (54, ["0-1 3-9", "10 12", "", "11", "13-30", "31"]),
    "dominion-op-01-grauberg": (4, ["0", "1", "2"]),
    "dominion-op-02-grauberg": (4, ["0", "1", "2"]),
    "dominion-op-03-grauberg": (4, ["0", "1", "2"]),
    "dominion-op-04-grauberg": (4, ["0", "1", "2"]),
    "dominion-op-05-grauberg": (4, ["0", "1", "2"]),
    "dominion-op-06-grauberg": (4, ["0", "1", "2-3"]),
    "dominion-op-07-grauberg": (4, ["0", "1", "2"]),
    "dominion-op-08-grauberg": (4, ["0", "1", "2"]),
    "dominion-op-09-grauberg": (4, ["0", "1", "2"]),
    "dominion-op-10-grauberg": (4, ["0", "1", "2-3"]),
    "dominion-op-11-grauberg": (4, ["0", "1", "2"]),
    "dominion-op-12-grauberg": (4, ["0", "1", "2"]),
    "dominion-op-13-grauberg": (4, ["0", "1", "2"]),
    "dominion-op-14-grauberg": (4, ["0", "1", "2"]),
    "dominion-op-14-uleguerand": (4, ["0", "1", "2 3"]),
    "dont-forget-the-antidote": (4, ["0", "1", "2-3"]),
    "downward-helix": (10, ["0-1", "2", "3", "4", "5-6", "7"]),
    "duties-tasks-and-deeds": (20, ["0-1", "7", "3-5", "8-9", "10-17", "18-19"]),
    "embers-of-his-past": (20, ["0", "1-7", "8-9", "11-13", "10", "14-15", "16-19"]),
    "enter-the-talekeeper": (13, ["0", "1-2", "3-6", "7-9", "10", "11-12"]),
    "equipped-for-all-occasions": (20, ["7-9", "0-6 10", "11-16", "17", "18", "19"]),
    "everyones-grudge": (11, ["0-1", "", "2-10"]),
    "evil-at-the-inlet": (5, ["0-1", "2-3", "4"]),
    "fear-of-the-dark-ii": (4, ["0-2", "", "3"]),
    "finding-faults": (29, ["0-1", "2-16", "17-23", "24-25", "26-28"]),
    "fist-of-the-people": (9, ["0", "1", "2-3", "4-8"]),
    "five-seconds-of-fame": (47, ["0-5", "7-15", "16-20", "21-27", "28-34", "35-41", "42-46"]),
    "forge-your-destiny": (18, ["0", "1", "2", "3-7", "8-12", "13", "14", "15"]),
    "forging-a-new-myth": (31, ["0-1", "3-4", "2", "5-28"]),
    "frozen-flame-redux": (12, ["0-1", "2-8", "9-11"]),
    "get-the-picture": (25, ["0-5", "10", "6-7", "6", "11", "6-7", "6", "11", "6-7", "6", "12", "6-7", "6", "13", "6-7", "6", "14", "6-7", "6", "15", "6-7", "6", "16", "6-7"]),
    "getting-lucky": (14, ["0-1", "2-5", "6-11", "12-13"]),
    "give-peace-a-chance": (7, ["0", "1", "2", "3-5", "6"]),
    "glimmer-of-hope": (2, ["0", "1"]),
    "got-it-all": (8, ["0", "1", "2", "3", "4", "5", "6", "7"]),
    "guardian-of-the-void": (68, ["0-46", "47-62", "63-64", "65-67"]),
    "hammering-hearts": (4, ["0-1", "2", "2", "2", "3"]),
    "healing-herbs": (9, ["0-1", "2", "3", "4", "5", "6", "7", "8"]),
    "her-fathers-legacy": (7, ["0-1", "2", "3-6"]),
    "her-memories-grave-resolve": (5, ["0", "1", "2-3", "4"]),
    "her-memories-old-bean": (4, ["0", "1-2", "3"]),
    "her-memories-the-faux-pas": (2, ["0", "1"]),
    "home-home-on-the-range": (7, ["0", "1", "2", "3", "4", "5", "6"]),
    "ill-take-the-big-box": (19, ["0-1", "2", "3", "4-9", "10", "10", "11-16", "17-18"]),
    "imperial-espionage": (7, ["0", "1-2", "1 3", "1 4", "1 5", "6"]),
    "imperial-espionage-ii": (15, ["0-2", "3", "4-13", "14"]),
    "indomitable-spirit": (10, ["0-1", "2-3", "2-3", "4", "5", "6"]),
    "its-not-your-vault": (7, ["0", "1-5", "6"]),
    "jeuno": (68, ["0", "1", "2", "4-7 9-14 17-57 66-67", "3 15 58-63", "8 16 64-65"]),
    "keeping-notes": (1, ["", "", "", "0"]),
    "led-astray": (8, ["0", "1", "2-4", "5", "5", "6", "7"]),
    "let-there-be-light": (8, ["0", "1", "2-3", "3-4", "5-7"]),
    "like-a-shining-subligar": (3, ["0", "", "1-2"]),
    "like-shining-leggings": (3, ["0", "", "1-2"]),
    "look-out-below": (25, ["0-1", "2-22", "23-24"]),
    "lost-in-translocation": (8, ["0", "1-3", "4", "5", "6", "7"]),
    "luck-of-the-draw": (23, ["0", "2", "3-13", "14-16", "17-20", "21"]),
    "magicite-bastok": (106, ["0-2", "3", "4-5 13-17", "6 19-20", "6 19-20", "24-25 60-69", "71-92", "21-23 36-58 94-100", "8 102-104", "9 105"]),
    "mama-mia": (13, ["0", "1-2", "3", "4", "5", "6", "7", "8", "9", "10"]),
    "master-missing-master-missed": (5, ["0-1", "2-3", "4"]),
    "message-on-the-wind": (15, ["0-1", "2-3", "4-5", "6", "7-8", "9-14"]),
    "moment-of-truth": (29, ["0-1", "2", "3", "4-6", "7-8", "9-15", "16-28"]),
    "navigating-the-unfriendly-seas": (17, ["1-3", "0 4", "5-10", "11", "12-14", "15", "16"]),
    "no-rest-for-the-weary": (5, ["0-1", "2-4"]),
    "no-strings-attached": (13, ["0", "1", "2-3", "4-8", "9", "10", "11-12"]),
    "not-meant-to-be": (7, ["0", "1", "2", "3-4", "5", "6"]),
    "ode-to-the-serpents": (4, ["0", "1", "1", "2", "3"]),
    "olduum": (11, ["0", "1", "2-6", "7-10"]),
    "omens": (13, ["0-1", "2-7", "8-9", "10", "11", "12"]),
    "on-my-way": (32, ["0", "1", "2-3", "4-23", "24", "25-28"]),
    "on-sabbatical": (7, ["0", "1-2", "3-5", "6"]),
    "open-sesame": (12, ["0", "9", "1-8", "10-11"]),
    "operation-teatime": (36, ["0-3", "4", "4", "5", "6-17", "21-25", "18-20 26-32", "33-35"]),
    "promotion-captain": (2, ["0", "1"]),
    "promotion-chief-sergeant": (20, ["2", "3", "4", "5-6", "7-8", "9-10", "11", "12", "13-15", "16-18"]),
    "promotion-corporal": (12, ["2", "3-8", "9"]),
    "promotion-first-lieutenant": (62, ["0-2", "3", "4-17", "18-28", "29-58", "59", "60"]),
    "promotion-lance-corporal": (10, ["", "2", "3", "3", "3", "3", "3", "4-6", "7-8"]),
    "promotion-private-first-class": (11, ["0-7", "9", "8"]),
    "promotion-second-lieutenant": (45, ["0-2", "3", "4-13", "14", "15-30", "", "31-43"]),
    "promotion-sergeant": (12, ["2", "3", "4", "5-7", "8", "9", "10"]),
    "promotion-sergeant-major": (22, ["", "2-6", "7-14", "15-19", "20"]),
    "promotion-superior-private": (10, ["", "2-8", "1 9"]),
    "provenance": (11, ["0-6", "7-9", "10"]),
    "puppetmaster-blues": (42, ["0-2", "3", "4-5", "6-37", "38", "39", "40", "41"]),
    "rat-race": (10, ["0", "1", "2-3", "4", "5-7", "8", "9"]),
    "redeeming-rocks": (6, ["0", "1", "2", "3", "4", "5"]),
    "refuel-and-replenish-grauberg": (10, ["0-3", "4-8", "9"]),
    "refuel-and-replenish-uleguerand": (10, ["0-3", "4-8", "9"]),
    "requiem-for-the-departed": (4, ["0", "1-2", "3"]),
    "return-of-the-talekeeper": (15, ["0", "1", "2-4", "5-12", "13-14"]),
    "rock-bottom": (6, ["0-2", "", "3", "4", "", "5"]),
    "royal-painter-escort": (22, ["0-1", "2-10", "11-21"]),
    "saga-of-the-skyserpent": (6, ["0", "1-2", "3", "4"]),
    "say-it-with-a-handbag": (10, ["0-1", "2-3", "4", "5-6", "", "7", "8", "9"]),
    "scouting-the-ashu-talif": (26, ["0-1", "2-25"]),
    "scouts-astray": (12, ["0", "1-3", "4-6", "7", "8", "9", "10-11"]),
    "secret-of-the-damp-scroll": (5, ["0-1", "2", "3-4"]),
    "seeing-blood-red": (29, ["0-3", "4-5", "6-7", "8-10", "11-13 16-25", "14"]),
    "seeing-spots": (3, ["0", "1", "2"]),
    "skyward-ho-voidwatcher": (8, ["0", "1-2", "3", "4", "5-6", "7"]),
    "slip-slidin-away": (16, ["0", "1-6", "7-11", "12-14"]),
    "son-and-father": (16, ["0-2", "3-4", "5", "6", "7-13", "14-15"]),
    "soothing-waters": (10, ["0", "1", "2", "3", "5-7", "4", "8"]),
    "stop-your-whining": (6, ["0-2", "3-4", "5"]),
    "striking-a-balance": (18, ["0", "1", "2", "3", "4", "5", "6-14", "15-16", "17"]),
    "succor-to-the-sidhe": (10, ["0", "1", "2", "3-9"]),
    "such-sweet-sorrow": (2, ["0", "", "1"]),
    "targeting-the-captain": (31, ["0-1", "2-7", "8-30"]),
    "the-art-of-war": (27, ["0 25-26", "1-21", "22", "23"]),
    "the-beast-within": (10, ["0-1 8 9", "2", "3", "4-7"]),
    "the-chains-that-bind-us": (24, ["0", "1-2", "3-15", "16", "17-22", "23"]),
    "the-dawn-also-rises": (20, ["0-3", "4", "5-10", "11", "12-19"]),
    "the-dawn-of-delectability": (19, ["0-1", "2", "3-4", "5", "6", "7", "8", "8-9", "10-11", "12"]),
    "the-die-is-cast": (12, ["0", "1", "2", "3-4", "5-7", "8", "9", "10"]),
    "the-egg-enthusiast": (15, ["0", "1-8", "9-14"]),
    "the-final-image": (17, ["0", "1", "2-12", "13-15", "16"]),
    "the-flipside-of-things": (6, ["0", "1-4", "5"]),
    "the-four-musketeers": (18, ["0", "1-3", "4-6", "6-10", "11-14"]),
    "the-fumbling-friar": (3, ["0", "1", "2"]),
    "the-immortal-lu-shang": (2, ["", "", "", "0-1"]),
    "the-kuftal-tour": (15, ["0", "1-8", "9"]),
    "the-lost-book": (14, ["0-2", "3-4", "5-6", "7-8", "9", "10", "11", "12", "13"]),
    "the-missing-piece": (8, ["0", "1-4", "5", "6", "7"]),
    "the-mysterious-head-patrol": (5, ["0-1", "2-3", "4"]),
    "the-perils-of-kororo": (5, ["0-1", "2-3", "4"]),
    "the-pirates-cove": (24, ["0", "1-2", "3-4", "5-7", "8-21", "22", "23"]),
    "the-potential-within": (8, ["0-1", "2", "3", "4-5", "6", "7"]),
    "the-prankster": (7, ["0", "1", "2", "3-5", "6"]),
    "the-prince-and-the-hopper": (14, ["0", "1", "2-3", "4", "5-10", "11-12", "13"]),
    "the-rider-cometh": (27, ["0", "1-2", "3-8", "9-13", "14-16", "17-18", "19-24", "25-26"]),
    "the-sacred-katana": (9, ["0-1", "2-3", "4-5", "6", "7-8"]),
    "the-sahagins-stash": (11, ["0", "1-9", "10"]),
    "the-search-for-goldmane": (15, ["0", "1", "2", "4", "3", "5", "6-7", "8-12", "13", "14"]),
    "the-swarm": (16, ["0-1", "2-5", "6-15"]),
    "the-wayward-automaton": (9, ["0-1", "2", "3-5", "6-7", "8"]),
    "the-weekly-adventurer": (5, ["0", "1-3", "4"]),
    "the-young-and-the-threadless": (7, ["0", "1-2", "2", "3", "2", "4-6"]),
    "three-men-and-a-closet": (7, ["0", "1", "2", "3-4", "5", "6"]),
    "to-the-forsaken-mines": (18, ["0-1", "2", "3", "4-16", "17"]),
    "totoroons-treasure-hunt": (44, ["0-5", "6-12", "13-43"]),
    "transformations": (24, ["0-3", "4-7", "8-13", "14-15", "16-18", "19-21", "22", "22-23"]),
    "trial-by-fire": (15, ["0-1 8-9", "2-5 10 13", "6 11-12 14"]),
    "trial-by-water": (17, ["1", "2", "3-6", "0 7 10-12 15", "8 13-14"]),
    "trial-by-wind": (14, ["0-1", "2-3", "4", "5"]),
    "trial-size-trial-by-fire": (13, ["0", "1", "2", "3"]),
    "trial-size-trial-by-water": (13, ["0", "1 11-12", "2", "3 5-10"]),
    "trial-size-trial-by-wind": (13, ["0", "1", "2", "3"]),
    "true-will": (18, ["0", "1-4", "5-9", "10", "11", "12", "13-15", "16", "17"]),
    "two-horn-the-savage": (8, ["0", "1", "2", "3", "4", "5", "6", "7"]),
    "unwavering-resolve": (35, ["0", "1-2", "3", "4-7", "8-9", "10-11", "12", "13", "14-15", "16-20 24-33", "21", "22 34"]),
    "vanishing-act": (5, ["0", "1", "2", "3", "4"]),
    "voices-from-beyond": (11, ["0-1", "2-3", "4", "5-6", "7-9", "10"]),
    "voidwatch-ops-border-crossing": (6, ["0", "1-2", "3-4", "", "5"]),
    "vw-op-054-elshimo-list": (7, ["0", "1-2", "1 3", "1 4-5", "6"]),
    "vw-op-101-detour-to-zepwell": (8, ["0", "1-2", "3-4", "5-6", "7"]),
    "vw-op-115-litelor-variant": (9, ["0-1", "2", "3", "5", "6", "7", "8"]),
    "vw-op-126-qufim-incursion": (9, ["0-1", "2", "3", "4-7", "8"]),
    "waking-the-colossus": (24, ["1", "2-3", "4", "5 7", "6", "8", "9", "10-11", "12-14", "11", "15", "16", "0 17-21", "22", "23"]),
    "wandering-souls": (1, ["0", "0", "0"]),
    "what-friends-are-for": (11, ["0-1", "2-3", "4", "", "5", "6-7", "8-10"]),
    "when-the-bow-breaks": (9, ["0-1", "2 4-5 7-8", "3 6"]),
    "xarcabard-land-of-truths": (31, ["0-1", "2-3", "4-7 11-30", "8-10"]),
    "yomi-okuri": (15, ["0", "1", "2", "3-6", "", "7", "8", "9", "10-12", "", "13", "14"]),
    "appointment-to-jeuno": (66, ["0", "1", "2", "3", "4 7-56 64-65", "5 57-61", "6 62-63"]),
    "bat-hunt": (14, ["0", "1-5", "6-7", "8"]),
    "breaking-barriers": (29, ["0-3", "4-6", "7-11", "12-16", "17-27", "28"]),
    "coming-of-age": (19, ["0", "1", "2-3", "4-15", "16", "17-18"]),
    "infiltrate-davoi": (21, ["0-2", "3", "4-7", "8", "9"]),
    "journey-abroad": (95, ["0", "1-11", "12-14", "15", "16-19", "20-33", "34", "35-37", "38-39", "40-53", "54", "55-56"]),
    "leautes-last-wishes": (13, ["0", "1", "2-4", "5-9", "10", "11", "12"]),
    "lightbringer": (25, ["0", "1", "2", "3-5 10-12", "6-9 13-15", "13-15", "13-15", "16-19", "20-21", "22-23"]),
    "magicite": (103, ["0-2", "3", "4-5 12-16", "18-19", "18-19", "23-24 59-67", "69-90", "20-22 35-57 92-97", "7 99-101", "8 102"]),
    "prestige-of-the-papsque": (15, ["0", "1", "2-10 12-14", "11"]),
    "ranperres-final-rest": (19, ["0", "1", "2-10", "11-12", "13", "14-15", "16", "17", "18"]),
    "save-the-children": (16, ["0", "1-2", "3-12", "13", "14-15"]),
    "secret-weapon": (21, ["0-1", "2", "3", "4-17 19-20", "18"]),
    "smash-the-orcish-scouts": (7, ["0-3", "4-5", "6"]),
    "the-crystal-spring": (41, ["0-2", "3-5 10-34", "6", "7", "8-9"]),
    "the-davoi-report": (11, ["0-3", "4-5", "6", "7", "8", "9-10"]),
    "the-rescue-drill": (20, ["0-1", "2-4 16-17", "5-8", "9-10 18-19", "11", "12", "13"]),
    "the-ruins-of-feiyin": (22, ["0-1", "2", "3-4", "5-11", "12-20", "21"]),
    "the-salt-of-the-earth": (21, ["0", "1", "2-4", "5-14 18-20", "15", "16", "17"]),
    "the-shadow-lord": (37, ["0", "1", "2-3", "4-6 15-29", "7-9 30-36", "10-14"]),
    "where-two-paths-converge": (34, ["0", "1", "2-22 25-29", "23-24"]),
    "a-bitter-past": (11, ["0", "1", "2", "3-7", "8", "9-10"]),
    "a-generous-general": (37, ["0-3", "4", "5", "6-7", "8-9 18-24", "27", "28-33", "34", "35", "36"]),
    "a-hard-days-knight": (10, ["0", "1-5", "6-9"]),
    "a-moral-manifest": (36, ["0-2", "3", "4", "4", "4", "5-6", "7 16-21", "23", "24-31", "32", "33", "34-35"]),
    "a-potters-preference": (11, ["0", "1-7", "8 10"]),
    "a-quaternary-trial-in-tandem": (11, ["0", "1", "2", "3-8", "9", "10"]),
    "a-question-of-taste": (10, ["0", "1", "2", "3-4", "5-6", "7"]),
    "a-trial-in-tandem": (6, ["0", "1", "2", "3", "4", "5"]),
    "a-trial-in-tandem-redux": (7, ["0", "1", "2", "3-4", "5", "6"]),
    "a-trial-in-tandem-revisited": (11, ["0", "1", "2", "3-4 9", "5", "6", "7"]),
    "all-in-the-cards": (11, ["0-6", "3 7-8 10", "4 7-8 10", "5 7-8 10", "6 7-8 10", "9"]),
    "an-affable-adamantking": (39, ["0-1", "2", "", "", "3", "4-5", "17", "18", "19", "20", "21", "22", "", "6 16", "25", "26-35", "36", "37", "38"]),
    "an-explorers-footsteps": (9, ["0", "1-3", "1 4", "1 4", "1 4", "1 4", "1 4", "1 4", "1 4", "1 4", "1 4", "1 4", "1 4", "1 4", "1 4", "1 4", "1 4", "1 4", "4-5"]),
    "an-understanding-overlord": (37, ["0-1", "2", "", "", "3", "4-5", "6 16-21", "24", "25-33", "34", "35", "36"]),
    "behind-the-smile": (9, ["0", "1", "2-6", "7", "8"]),
    "better-the-demon-you-know": (15, ["2-3", "1 4", "5", "6", "7-12", "13", "14"]),
    "beyond-infinity": (26, ["0 15-16", "17-18", "19", "1 21-23", "23", "23", "13-14 20", "2-11 24-25", "12"]),
    "beyond-the-stars": (12, ["0", "2-4", "1", "5-11"]),
    "bombs-away": (2, ["0", "1", "1"]),
    "cargo": (17, ["0", "1", "2-6", "", "", "7-16"]),
    "clash-of-the-comrades": (7, ["0-1", "2-6"]),
    "confessions-of-a-bellmaker": (7, ["0", "0-1", "2", "3", "4", "5", "6"]),
    "donate-to-recycling": (2, ["0", "1", "1"]),
    "dormant-powers-dislodged": (27, ["0", "1-14", "16-18", "15", "19-24"]),
    "elder-memories": (3, ["0 2", "1 2", "1", "1", "1", "1", "1 2"]),
    "elderly-pursuits": (9, ["0", "1", "2-5", "6", "7", "8"]),
    "even-more-gullibles-travels": (10, ["0 7", "1", "2-4", "2-4", "2-4", "5 8-9"]),
    "everyones-grudging": (19, ["5-6", "8-15", "0-3", "4 7 16-17", "18"]),
    "expanding-horizons": (5, ["0", "", "2-4", "1"]),
    "expertise": (10, ["0-1", "2", "3", "3", "3", "4-8", "9"]),
    "fishermans-heart": (12, ["0", "", "1-8"]),
    "fly-high": (8, ["0-1", "3-4", "2 5-7"]),
    "for-the-birds": (15, ["1 4-5", "2 6", "7-9", "10", "3 11", "12-13", "14"]),
    "full-speed-ahead": (27, ["0-3", "4-17", "18-19", "20-21"]),
    "give-a-moogle-a-break": (9, ["", "0", "1-4", "6", "7", "5", "8"]),
    "go-go-gobmuffin": (9, ["0-1", "2-7", "8"]),
    "greetings-to-the-guardian": (11, ["0", "1-2", "3-9", "10"]),
    "gullibles-travels": (2, ["0", "1"]),
    "his-name-is-valgeir": (5, ["0 4", "1-2", "3"]),
    "in-search-of-the-truth": (31, ["0-2", "3-4", "3 5", "3 6", "3 7", "8-12", "13-14", "13 15", "16-20", "21-22", "23", "24", "25", "26", "27", "28"]),
    "in-the-name-of-science": (12, ["0", "", "", "1", "2-3", "4-5"]),
    "inside-the-belly": (8, ["0-3", "6", "4-5 7"]),
    "its-raining-mannequins": (10, ["0", "1", "2", "3 7", "3-4", "3 6", "3 8", "3 5", "3-8", "9"]),
    "knocking-on-forbidden-doors": (13, ["0-1", "2-3", "4", "5", "6", "7-10", "11", "12"]),
    "martial-mastery": (3, ["0 2", "", "1"]),
    "missionary-man": (6, ["0", "1", "2", "3", "4", "5"]),
    "missionary-moblin": (3, ["0", "2", "1"]),
    "mithran-delicacies": (6, ["0-1", "2-3", "4", "5"]),
    "monstrosity": (12, ["0-1", "2-3", "4-8", "9"]),
    "moogles-in-the-wild": (6, ["", "0-2", "3", "", "", "4", "5"]),
    "new-worlds-await": (6, ["", "0", "3-5", "1"]),
    "only-the-best": (6, ["", "", "0 2-5"]),
    "orlandos-antiques": (3, ["0", "2", "1"]),
    "paradise-salvation-and-maps": (14, ["0", "1-2 10-12", "3-5", "6-7", "8"]),
    "personal-hygiene": (12, ["0-2", "3-7", "8"]),
    "petals-for-parelbriaux": (10, ["0", "1", "2-4", "5", "6-8", "9", "9"]),
    "picture-perfect": (14, ["0-1", "2-3 7-8", "3 8", "3 8", "9", "4-5 10-11", "4 10", "6 12", "6 13"]),
    "prelude-to-puissance": (13, ["0", "1-2", "3-6"]),
    "records-of-eminence": (8, ["0", "1-7"]),
    "recycling-rods": (6, ["0-1", "", "2-4", "5"]),
    "requiem-of-sin": (19, ["0 17-18", "2-14"]),
    "rycharde-the-chef": (4, ["0", "1", "2", "3", "3"]),
    "secrets-of-ovens-lost": (23, ["0", "1", "2-9 11-19", "10 21-22"]),
    "survival-of-the-wisest": (14, ["0-2", "3", "4", "5-11 13"]),
    "tango-with-a-tracker": (13, ["0", "1-12"]),
    "test-my-mettle": (7, ["0-2", "3-4", "5-6"]),
    "the-basics": (9, ["0-3", "4", "5-8"]),
    "the-big-one": (23, ["0", "1-13 15-22", "14"]),
    "the-call-of-the-sea": (11, ["0-1", "2", "3", "4-7", "8", "9", "10"]),
    "the-clue": (2, ["0-1", "1", "1"]),
    "the-firebloom-tree": (12, ["0", "1-4", "3-4", "3-5", "3-4", "6-8", "9-10", "11"]),
    "the-gift": (3, ["0", "2", "1"]),
    "the-gobbiebag-part-ix": (8, ["0", "3", "2 5", "4", "6", "1"]),
    "the-gobbiebag-part-x": (8, ["0", "2-3", "5", "4", "6", "1"]),
    "the-moogles-picnic": (6, ["", "0-2", "3", "4", "4", "4", "5"]),
    "the-old-lady": (3, ["0", "", "1", "", "1", "", "1 2"]),
    "the-opo-opo-and-i": (11, ["0", "8-9", "1 3-5", "10", "6-7", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", ""]),
    "the-real-gift": (3, ["0-1", "", "2"]),
    "the-rescue": (4, ["0", "1", "2", "3"]),
    "the-sand-charm": (8, ["0", "1", "2", "3-4", "6-7", "5"]),
    "trial-by-lightning": (15, ["1", "0 2-4 8-10 13", "5-6 11-12 14"]),
    "trial-size-trial-by-lightning": (13, ["0", "1 11-12", "2-3 5-10"]),
    "under-the-sea": (9, ["0", "1", "2-3", "4", "5", "6-7", "8"]),
    "unending-chase": (2, ["1", "0", "0"]),
    "unforgiven": (6, ["0", "1-2", "3", "4-5"]),
    "uninvited-guests": (16, ["0-1", "2-5 7-11", "13-15"]),
    "unlocking-a-myth-bard": (19, ["", "0", "1-4 13", "5-6 8-12"]),
    "unlocking-a-myth-beastmaster": (19, ["", "0", "1-4 13", "5-6 8-12"]),
    "unlocking-a-myth-black-mage": (19, ["0", "0", "1-2 4 13", "5-6 8-12"]),
    "unlocking-a-myth-blue-mage": (19, ["16", "0", "1-4 13", "5-6 8-12 14-15"]),
    "unlocking-a-myth-corsair": (19, ["", "0", "1-4 8-13", "5-6"]),
    "unlocking-a-myth-dancer": (19, ["", "0", "1-4 13", "5-6 8-12"]),
    "unlocking-a-myth-dark-knight": (19, ["", "0", "1-4 13", "5-6 8-12"]),
    "unlocking-a-myth-dragoon": (19, ["", "0", "1-4 13", "5-12"]),
    "unlocking-a-myth-monk": (19, ["", "0", "1-4 8-13", "5-6"]),
    "unlocking-a-myth-ninja": (19, ["13", "0", "1-4 8-12", "5-6"]),
    "unlocking-a-myth-paladin": (19, ["", "0", "1-4 13", "5-6 8-12"]),
    "unlocking-a-myth-puppetmaster": (19, ["", "0", "1-4 8-13", "5-6 14-15"]),
    "unlocking-a-myth-ranger": (19, ["", "0", "1-4 8-13", "5-6"]),
    "unlocking-a-myth-red-mage": (19, ["", "", "0", "1-4 13", "5-6 8-12"]),
    "unlocking-a-myth-samurai": (19, ["", "0", "1-4 13", "5-6 8-12"]),
    "unlocking-a-myth-scholar": (19, ["", "0", "1-4 8-13", "5-6"]),
    "unlocking-a-myth-summoner": (19, ["", "0", "1-4 13", "5-6 8-12"]),
    "unlocking-a-myth-thief": (19, ["", "0", "1-4 13", "5-6 8-12"]),
    "unlocking-a-myth-warrior": (19, ["", "0", "1-4 8-13", "5-6"]),
    "unlocking-a-myth-white-mage": (19, ["", "0", "1-4 13", "5-6 8-12"]),
    "vw-op-004-bibiki-bombardment": (4, ["0", "1-2", "3"]),
    "vw-op-026-tavnazian-terrors": (8, ["0-1", "2-3", "4", "5", "6", "7"]),
    "vw-op-115-valkurm-duster": (2, ["0", "1"]),
    "vw-op-118-buburimu-squall": (2, ["0", "0", "1"]),
    "waking-the-beast": (47, ["0-1", "2-14", "4-14", "4-14", "4-14", "4-14", "4-14", "15-29", "30-32 34-36"]),
    "way-of-the-cook": (4, ["0-1", "2", "2", "2-3"]),
    "x-marks-the-spot": (13, ["0-1", "2", "3", "4", "5", "9", "6-8 10", "11", "12"]),
    "yet-another-trial-in-tandem": (12, ["0", "1", "2", "3-5 9-11", "6", "7"]),
    "you-call-that-a-knife": (14, ["", "0", "0", "1", "2-3", "4-12", "13"]),
    "a-new-journey": (70, ["0", "1", "2", "3-5 9-62 68-69", "6 63-65", "66", "7-8 66-67"]),
    "a-testing-time": (22, ["0-1", "2-4", "5-12", "13-21"]),
    "full-moon-fountain": (19, ["0-1", "2", "3-16", "17-18"]),
    "lost-for-words": (35, ["0-1", "2-3", "4-6", "7-18", "19-20", "21-30", "31-32", "33-34"]),
    "magicite-windurst": (103, ["0-2", "3", "4-5 12-16", "18-19", "18-19", "23-24 59-68", "70-90", "20-22 35-57 92-97", "7 100-101", "8 102"]),
    "the-final-seal": (20, ["0-2", "3", "4-17", "18-19"]),
    "the-heart-of-the-matter": (31, ["0-4", "5-14", "15-16", "17-18", "19", "20-26", "27-30"]),
    "the-heir-to-the-light": (20, ["0", "1-3", "4", "5", "6-13", "14", "15", "16", "17-19"]),
    "the-horutoto-ruins-experiment": (15, ["0-4", "5", "6-12", "13", "14"]),
    "the-price-of-peace": (15, ["0-4", "5-6", "7-10", "11-12", "13", "14"]),
    "the-shadow-awaits": (31, ["0", "1-2", "3-6 11-30", "7", "8-10"]),
    "the-three-kingdoms": (50, ["0-1", "2-3", "29-30", "30", "31-33", "34-35", "36", "38", "39", "39-40", "41-47", "48", "49"]),
    "to-each-his-own-right": (12, ["0", "1-2", "3-4", "5-6", "7-10", "11"]),
    "written-in-the-stars": (13, ["0-2", "3 9-12", "4-6", "7-8"]),
    "a-foremans-best-friend": (4, ["0", "1-2", "3"]),
    "awakening-of-the-gods": (21, ["0", "1-2", "3-6", "7-9", "10-14", "15-19", "20"]),
    "beauty-and-the-galka": (9, ["0-2", "3", "3", "4-8"]),
    "breaking-stones": (7, ["0", "1-5", "6"]),
    "doll-of-the-dead": (14, ["0", "1", "2-3", "4", "5", "8-10", "6-7", "11", "12-13"]),
    "gaze-of-the-saboteur": (5, ["0-2", "3"]),
    "guest-of-hauteur": (14, ["0", "1-9", "10-12", "13"]),
    "guests-of-the-empire": (49, ["0-44 47", "45-47"]),
    "hearts-of-mythril": (10, ["0-1", "2-8", "9"]),
    "immortal-sentries": (15, ["4-12", "13-14"]),
    "knight-of-gold": (16, ["0-2", "3-4", "5", "6-15"]),
    "lost-kingdom": (6, ["0-1", "2", "3-4"]),
    "moon-reading": (44, ["0-3", "4", "5-8", "5 9-15", "18-21", "5 16-21", "22", "23-39", "40-42", "43"]),
    "nashmeiras-plea": (40, ["0", "1-38"]),
    "out-of-ones-shell": (5, ["0-1", "2-3", "2", "4"]),
    "path-of-darkness": (29, ["0", "1-27"]),
    "president-salaheem": (9, ["0-4", "4-8"]),
    "prevalence-of-pirates": (11, ["0-6", "7-9"]),
    "puppet-in-peril": (14, ["0-4", "5-12"]),
    "royal-puppeteer": (8, ["0-2", "3", "4"]),
    "saintly-invitation": (35, ["0", "1-2", "3-15", "16-25", "26-33", "34"]),
    "shady-business": (12, ["0-1", "2-7", "8-11"]),
    "shield-of-diplomacy": (16, ["0-3", "4", "5-14"]),
    "teahouse-tumult": (9, ["0-3", "4-7"]),
    "testing-the-waters": (11, ["0-1", "2-9"]),
    "the-black-coffin": (22, ["0-7", "8-20"]),
    "the-cold-light-of-day": (5, ["0", "1-3", "4"]),
    "the-elevenths-hour": (7, ["0-1", "2-4", "5", "6"]),
    "the-jester-whod-be-king": (30, ["0", "1", "2 3-4", "2 5-7", "2 8", "9", "10", "11-16", "17", "18-19", "20", "21-24", "25-29"]),
    "the-quadavs-curse": (3, ["0", "1", "2"]),
    "the-sirens-tear": (9, ["0-1", "2-6", "7-8"]),
    "the-sixth-ministry": (10, ["0", "1", "2-6", "7-8", "9"]),
    "vain": (18, ["0", "1", "2-3", "4-8", "9-11", "12-14", "15-17"]),
    "welcome-to-bastok": (6, ["2", "0-1", "3-4", "5"]),
    "westerly-winds": (6, ["0-2", "3-5"]),
}
ICONS = {"zone map", "ki", "itemicon", "icon", "verification", "sound", "magic", "ja", "hp", "detonation", "fragmentation", "lightsc",      # pictures, and notes to the wiki's writers
         "gdrop", "cdrop", "vdrop", "urdrop", "keyitem", "key item", "promathia", "vcdrop", "rare", "yellow!", "physical", "rdrop", "clear", "udrop", "aug", "ex", "disambiguation", "question", "reflist", "pagename", "int:show", "int:hide",
         "fire", "ice", "wind", "earth", "lightning", "thunder", "water", "light", "dark"}
SKIP = re.compile(r"plot details", re.I)     # sections that tell the story


def clean(text):
    """The visible words of a line: {n:Name|Page|1} is Name, {@k} is an icon."""
    text = re.sub(r"\{@[^{}]*\}\s*", "", text).replace("{br}", "\n")
    while (new := re.sub(r"\{(?:c=)?\w+:([^{}|]*)(?:\|[^{}]*)?\}", r"\1", text)) != text:
        text = new
    return re.sub(r"\*\*(.+?)\*\*", r"\1", re.sub(r"__(.+?)__", r"\1", text)).strip()


def lines(body):
    """[(depth, words)]. Depth 0 is a paragraph or heading, 1 and up a list."""
    out = []
    for line in body.splitlines():
        mark, words = re.match(r"([:*#]+(?= |\*? ))?(.*)", line).groups()
        if words := clean(re.sub(r"^(=\d |\\)", "", words)):
            out.append((sum(c in "*#" for c in mark or "") + (mark or "").count(":"), words))
    return out


def chosen(spec):
    for part in spec.split():
        first, _, last = part.partition("-")
        yield from range(int(first), int(last or first) + 1)


def passage(found, spec):
    """The chosen lines as text, the list's shape kept with bullets."""
    numbers = list(chosen(spec))
    top = min((found[n][0] for n in numbers if found[n][0]), default=0)
    return "\n".join("\u2003" * max(0, found[n][0] - top) + ("• " if found[n][0] else "") + found[n][1] for n in numbers)


def wiki_clean(text):
    """The visible words of a line of wiki source text."""
    text = re.sub(r"\[\[(?:File|Image|Category):[^\[\]]*\]\]", "", text, flags=re.I)
    text = re.sub(r"\[\[:?(?:[^\[\]|]*\|)?([^\[\]|]*)\]\]", r"\1", text)
    text = re.sub(r"\[https?:\S+ ([^\]]*)\]", r"\1", text)

    def template(match):
        name, *rest = match[1].split("|")
        name, named = name.strip().lower(), dict(r.split("=", 1) for r in rest if "=" in r)
        plain = [r for r in rest if "=" not in r]
        if name in ("item tooltip", "tooltip"):
            return named.get("alt") or named.get("text") or (plain[0] if plain else "")
        if name in ("color", "imgpop"):
            return plain[1 if name == "color" else 0]
        if name == "math" and plain == ["ge"]:
            return "≥"
        if name.startswith("#replace:"):     # another page's box with words swapped
            return ""
        if name == "h:text":        # text with more in a tooltip
            return plain[-1]
        if name == "!":
            return "|"
        if name == "information needed":
            return "(information needed)"
        if name in ("true sight", "true sound", "sight", "links", "slashing", "ranged", "piercing", "blunt", "magical", "scent"):
            return name.title()
        if name in ICONS or name.startswith(":"):       # {{:Page}} shows another page's box
            return ""
        raise SystemExit(f"Unknown template: {match[0]}")
    while (new := re.sub(r"\{\{([^{}]*)\}\}", template, text)) != text:
        text = new
    text = html.unescape(re.sub(r"</?\w+[^<>]*>", "", text)).replace("\xa0", " ")
    return re.sub(r" {2,}", " ", re.sub(r"'{2,}|[{}]", "", text)).strip()      # some pages have a brace too many


def drop_tables(body, unwrap):
    """(body without its tables, how many were left out). unwrap: keep the words of a table that only lays out a list."""
    dropped = 0

    def table(match):
        nonlocal dropped
        text = match[0]
        if not unwrap or "wikitable" in text or re.search(r"^!", text, re.M) or not re.search(r"^\|?\*", text, re.M):
            dropped += 1
            return ""
        text = re.sub(r"^:*(?:\{\||\|-|\|\}|\|\+).*$", "", text, flags=re.M)
        return re.sub(r'^\|\|?[ \t]*(?:[^|\[{\n]*=[^|\[\n]*\|)?', "", text, flags=re.M)
    while True:     # the innermost first
        body, count = re.subn(r"^:*\{\|(?:(?!^:*\{\|).)*?^:*\|\}", table, body, flags=re.S | re.M)
        if not count:
            return body, dropped


def first_heading(source):
    """Where the page's own text starts: at its first heading, or without one after the box at the top."""
    found = re.search(r"^==", source, re.M) or re.search(r"^=", source, re.M)
    if found:
        return found.start()
    depth = 0
    box = re.search(r"\{\{(?:Quest|Mission) Header", source)
    for brace in re.finditer(r"\{\{|\}\}", source[box.start():] if box else ""):
        depth += 1 if brace[0] == "{{" else -1
        if not depth:
            return box.start() + brace.end()
    return 0


def wiki_lines(given, unwrap=False, battles=False):
    """([(depth, words)], what was left out) of a page's source text, like lines(). The boxes at the top are not part of it."""
    source = re.sub(r"<!--.*?-->|<gallery.*?</gallery>", "", given, flags=re.S | re.I)
    # The words of a section that other pages show too, and the tables that only lay those out.
    source = re.sub(r"\{\{#ifeq:\{\{\{transcludesection\|(\w+)\}\}\}\|\1\|(.*?)\}\}(?=\s*</onlyinclude>)", r"\2", source, flags=re.S)
    if battles:     # else a table or list right after one of these tags is not seen
        source = re.sub(r"</?onlyinclude>", "", source)
    source = source.replace("{{!}}", "|")     # how a page writes "|" inside a template, mostly for tables
    body, tables = drop_tables(source[first_heading(source):], unwrap)
    out, skipped, left_out = [], 0, ["tables"] if tables or "{{:" in body else []
    if re.search(r"\[\[(?:File|Image):", body, re.I) or "<gallery" in given:
        left_out.append("pictures")
    body = re.sub(r"\[\[(?:File|Image):(?:[^\[\]]|\[\[[^\[\]]*\]\])*\]\]", "", body, flags=re.I)       # captions have links of their own
    # Battles and recipes described in templates over several lines: keep its words as lines.
    def fight(match):
        text = re.sub(r"^\|[^=\n]*(?:Battle Row|Synth Template)\s*=[ \t]*$|^\{\{[^|{}\n]*(?:Battle (?:Table|Row)|Synth(?: Table)?)[ \t]*$|^\}\}[ \t]*$", "", match[0], flags=re.M)
        text = re.sub(r"^\|[^=\n]+=[ \t]*$\n?", "", text, flags=re.M)      # empty fields
        text = re.sub(r"^\|([^=\n]+)=[ \t]*(?=\*)", "\\1:\n", text, flags=re.M)     # a list starts on its own line
        return re.sub(r"^\|([^=\n]+)=[ \t]*", r"\1: ", text, flags=re.M)
    if battles:
        body = re.sub(r"^\{\{[^|{}\n]*(?:Battle|Synth) Table\b.*?(?=^=|\Z)", fight, body, flags=re.S | re.M)
    # Maps drawn with templates over several lines: nothing in them is text.
    while (new := re.sub(r"\{\{Map(?: Overlay)?\s*\n\|[^{}]*\}\}", "", body)) != body:
        body, left_out = new, [*left_out, "maps"] if "maps" not in left_out else left_out
    for line in re.sub(r"<br\s*/?>", "\n", body).splitlines():
        if heading := re.match(r"(=+)\s*(.*?)\s*=+\s*$", line):
            level, words = len(heading[1]), wiki_clean(heading[2])
            if skipped and level > skipped:
                continue
            skipped = level if SKIP.search(words) else 0
            if skipped:
                left_out.append(words)
            elif words != "Walkthrough":
                out.append((0, words))
            continue
        mark, words = re.match(r"([:*#]*)(.*)", line).groups()
        if not skipped and (words := wiki_clean(words)) and not re.fullmatch(r"-{4,}", words):
            out.append((len(mark), words))
    return out, left_out


def write(name, page, changed, steps):
    out = {"page": page, "taken": date.today().isoformat(), "changed": changed, "steps": steps}
    (ROOT / "bg-wiki" / f"{name}.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf8")


def show(name, page, quest, found):
    print(f"\n## {name}: {page}\n   steps: {[s['title'] for s in quest['steps']]}")
    print("\n".join(f"{n:3} {'  ' * depth}{words}" for n, (depth, words) in enumerate(found)))


def check(name, found, count, specs, quest):
    if len(found) != count or len(specs) != len(quest["steps"]):
        raise SystemExit(f"{name}: the page has {len(found)} lines, not {count}, or the steps changed. Check its lines with --lines.")


def from_chronicle(folder, quests, only_lines):
    for name, quest in quests.items():
        if name not in PICK:
            continue
        place = f"missions/wotg/{quest['mission']}" if "mission" in quest else f"quests/wotg/{quest['current']['bit']}"
        source = (folder / "pages" / f"{place}.lua").read_text(encoding="utf8")
        page = re.search(r"^    page = '(.*)',$", source, re.M)[1].replace("\\'", "'")
        found = lines(re.search(r"body = \[(=*)\[\n(.*?)\]\1\]", source, re.S)[2])
        if only_lines:
            show(name, page, quest, found)
            continue
        count, specs = PICK[name]
        check(name, found, count, specs, quest)
        write(name, page, "split over the steps, shortened", [passage(found, s) for s in specs])


def from_copy(folder, quests, only_lines):
    titles = {}     # page -> the quests it is about: one page can hold more than one
    for name, q in quests.items():
        if name not in PICK:
            titles.setdefault(q.get("page", q["name"]).lower(), []).append(name)
    source = {name: p for p in pages(folder) for name in titles.get(p["title"].lower(), ())}
    for name in (name for names in titles.values() for name in names):
        if name not in source:
            print(f"{name}: no page with this name in the local copy", file=sys.stderr)
            continue
        quest, page = quests[name], source[name]["title"]
        found, left_out = wiki_lines(source[name]["wikitext"], quest.get("stub", False) or quest["current"].get("series") in ("zilart", "cop"), quest.get("stub", False))
        # Some lines in LOCAL were numbered while the quest was a stub, with a layout table's words kept.
        if name in LOCAL and len(found) != LOCAL[name][0]:
            unwrapped = wiki_lines(source[name]["wikitext"], True, False)
            if len(unwrapped[0]) == LOCAL[name][0]:
                found, left_out = unwrapped
        if only_lines:
            show(name, page, quest, found)
        elif name in LOCAL:
            count, specs = LOCAL[name]
            check(name, found, count, specs, quest)
            write(name, page, "split over the steps, shortened" if len(specs) > 1 else "shortened", [passage(found, s) for s in specs])
        elif len(quest["steps"]) == 1:
            write(name, page, f"left out: {', '.join(left_out)}" if left_out else "", [passage(found, f"0-{len(found) - 1}")])
        else:
            print(f"{name}: has {len(quest['steps'])} steps, pick its lines in LOCAL", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("quests", nargs="*", help="only these, by file name (all)")
    parser.add_argument("--lines", action="store_true")
    parser.add_argument("--chronicle", type=Path)
    parser.add_argument("--folder", type=Path, default=FOLDER, help="the local copy of BG Wiki")
    options = parser.parse_args()
    quests = {f.stem: json.loads(f.read_text(encoding="utf8")) for f in sorted((ROOT / "quests").glob("*.json"))}
    quests = {name: q for name, q in quests.items() if "steps" in q and (not options.quests or name in options.quests)}
    if options.chronicle:
        from_chronicle(options.chronicle, quests, options.lines)
    else:
        from_copy(options.folder, quests, options.lines)


if __name__ == "__main__":
    main()

# TASKS.md — Project State & Continuity Tracker

## Current Focus
Get everything done for 1.0, which also goes to Windower. The in-game checks are done in a chat of their own.

## Before 1.0
- The in-game checks below, a clean install on a Windower that never had it, and a try on retail.
- The owner: the open points in `docs/windower-submission.md` (BSD copy, data licences, size), and asking on Windower's Discord.
- Then: version 1.0, `python3 tools/build_release.py`, GitHub release, Windower pull request (ask first).

## Immediate Next Steps
- Version 0.94 in the game: open a few of the newly written quests (A Candlelight Vigil, Shattering Stars, one in The Eldieme Necropolis): steps, squares and routes are right.
- Version 0.96 in the game: the Crematory Hatch (Rubbish Day) and the Horlais Peak entrance in Yughott Grotto are marked on the right map.
- Spots no walking line reaches (`ISLANDS`): their mesh is cut off there (ledges, doors, warps); rebuilding changes nothing (checked 2026-12-31). The route ends in a straight guess. Fixing one needs the way in, seen in the game (`JOINS` in `source/tools/build_roads.py`).
- Version 0.93 in the game: Upgrades, both Don't sell lists and their two checkboxes: they match your bags, each item is in the right list, opens without a stutter, and Open quest works.
- Version 0.90 in the game: finish Bonds That Never Die or another quest with a kept item (Boy and the Beast list in `KEEP`, `tools/build_data.py`): the add-on stays on it and shows the Keep line under Optional.
- Version 0.86 in the game: check the three hides in Breaking the Ice, the switch to trade instructions after speaking to Leadavox, and a later step ticking when you get its item early. Check that a preview ends on reaching its step and that the main map opens whole after switching characters.
- Version 0.82 in the game: zoom the second map, log out and open that map on another character. It should show the whole map. Check that the main map redraws when the route disappears.
- Version 0.83 in the game: swords on battle steps, a bag that turns green, an hourglass on In a Haze of Glory.
- Version 0.81 in the game: switch Settings, Extra step icons, on: the steps of The Price of Valor show clocks and arrows that don't overlap the titles, in all three styles.
- Version 0.79 in the game: zoom the map with the wheel on you where there is nowhere to go, and walk: the map moves along.
- Version 0.78 in the game: log in East Ronfaure [S], go to town and come back: the faint squares are still there. A step in a mine with several maps shows your floor. Olduum: the point's name (`Excavation Site`) is from BG Wiki, check that it is marked.
- Version 0.77 in the game: The Price of Valor says Bring several: Hatchet; with one the count line is not green, with two it is.
- Version 0.76 in the game: the dotted circle follows you, and points appear about as they enter it.
- Version 0.75 in the game: on The Price of Valor's logging step, run around East Ronfaure [S]: green squares where logging points are, faint after you walk off, gone once you return to a used-up spot.
- Version 0.73 in the game: on The Price of Valor, click Hatchet on the Bring line: a route to the quickest seller with its price; Go back returns.
- Version 0.70 in the game: finish a quest or mission whose last step starts a cutscene: the step stays until the cutscene ends, then the next one shows.
- Version 0.72 in the game: A Nation on the Brink step 2 says about 5 min (four scenes added up).
- Version 0.62 in the game: switch Settings, Only show monsters on map where you can't ride, on: no danger marks in West Ronfaure, still there in a dungeon such as King Ranperre's Tomb.
- Version 0.59 in the game: Settings, Reset read speed: the line goes back to 0 of 5 and the button goes away.
- Version 0.58 in the game: the expansion's button, an expansion, then a quest in its list; Back to the story; the quest page without the Choose bar, in all three styles.
- Version 0.57 in the game: on Daughter of a Knight's "Get a Cernunnos Bulb" step without a bulb, the route leads to a Wandering Sapling.
- Version 0.50 in the game: pick The original story under the expansion's button, log out and in: the window shows Wings of the Goddess again (for a character past Cavernous Maws).

- Version 0.80 in the game: The Price of Valor step 6 only says to examine the Felled Trees; steps elsewhere have no warp advice.

## Later
- No way known yet (route check, 0.45): Middle Delkfutt's Tower, Stellar Fulcrum and Empyreal Paradox (on the way of some missions), and battle or instance zones such as Dynamis, Nyzul Isle, Walk of Echoes, Provenance.
- Long walk estimates that may be gaps in the walking lines, not real detours: in Reisenjima, Castle Oztroja [S], Castle Zvahl Keep [S], Woh Gates, Rala Waterways. (Abyssea has no walking lines at all: the map shows a straight line there.)
- Bug hunt: every Lua file of the add-on read once (2026-12-31); `tools/*.py` not read (their output rebuilds with no changes).

## From Quest Compass (relevant here, not yet done)
- Windower's add-on collection: prepared, see `docs/windower-submission.md`.

## Active Bugs / Blockers
- None known.

## Recently Completed
- [2026-12-31] Versions 0.98 to 0.99.1: saving is crash-safe; instance maps left off Upgrades; a zone's floors are no longer lost when two planning jobs read them. `LICENSE` and readme in the add-on folder, release build script, Windower files. Tests; not tried in the game.
- [2026-12-31] Version 0.89: removed the 25 older repeated place names; Runic Seal (Aht Urhgan instance map), the Waughroon Shrine exit and Grilau have their right floor or square again. Tests; not checked in the game.
- [2026-12-31] Version 0.88: review of 0.87: removed 16 repeated place names that overrode older spots (floor numbers were lost), restored the Jack of … wiki links, `merge.py` now builds on the project's current files. Tests; not checked in the game.
- [2026-12-31] Version 0.87: real steps for 67 more quests and missions (`agy`), Aht Urhgan missions among them; 351 stubs left. Tests and checker; not read through or checked in the game.
- Version 0.86: fixed five progress and map bugs with regression tests in `tests/test_addon.lua` and `source/tests/test_guide.py`.
- [2026-12-31] Version 0.82: regression tests for ending route framing, gathering spots at the same coordinates on different floors and clearing the second map's zoom on logout.
- [2026-12-30] Version 0.74: real steps for 129 more quests and missions (Claude 115, `agy` 14); 418 stubs left. Tests and checker; not read through or checked in the game.
- [2026-12-30] Version 0.69: real steps for 21 more main missions (`agy`); 547 stubs left. Tests; not read through or checked in the game.
- [2026-12-30] Version 0.64: real steps for 212 more quests and missions (Claude 164, `agy` 48). Tests and checker; not read through or checked in the game.
- [2026-12-30] Versions 0.49 and 0.51 to 0.56: the owner reports them checked in the game. Older "not tried" notes below are out of date.
- [2026-12-30] Version 0.51: the items a step asks for are looked for in every bag, and about 50 more quests have them listed (`BRING` in `tools/build_data.py`), Dancers in Distress among them. Run with a stand-in only.
- [2026-12-30] Version 0.49: a picture of the monster in the map window. All 1002 models drawn once with LuaJIT without its compiler: 928 pictures, 74 none, no errors, 0.08 s at most. Not tried in the game.
- [2026-12-30] Version 0.48: a `//qcm` command while there is no player (zoning) no longer swaps the loaded memory for an empty one. The saved file was never at risk. Covered by a test; not tried in the game.
- [2026-12-30] Versions 0.34 to 0.47: the owner tested all open in-game checks on the private test server and reports they work. Not tried on retail there.
- [2026-12-30] Version 0.45: the new ways (the four doors and the Abyssea maws tried) were tested by the owner on the private test server: they seem to work. Not tried on retail.
- [2026-12-30] Version 0.46: cutscenes are timed, and reading times use the median speed of your last 50 (off under Settings). Run with a stand-in only.
- [2026-12-30] Version 0.45: routes checked between all quest steps. Added the ways in that had none or a long detour: Chateau d'Oraguille (was by Bostaunieux Oubliette), Heavens Tower, Celennia Memorial Library, Silver Knife and the nine Abyssea zones. Planned with the add-on's own code; not tried in the game.
- [2026-12-30] Version 0.36: step 3 of In a Haze of Glory says to wait before 18:00, and a chat line comes at 18:00. Tested in the game by the owner: works.
- [2026-12-30] Version 0.35: the Search field takes typing without the game getting the keys. Tested in the game by the owner, including with the chat line open and Alt+Tab while typing: works.
- [2026-12-30] Version 0.20: the ♦ behind a quest you are on, and clicks on names late in a marked line. Tested in the game by the owner: works.
- [2026-12-30] Version 0.44: mission texts said Bastok's quest was needed, also on the San d'Oria or Windurst line. The BG Wiki wording is left as it is. Covered by a test; not tried in the game.
- [2026-12-30] Version 0.43: a step read ahead stayed open on the next quest, so the route could lead to that quest's step. Covered by a test; not tried in the game.
- [2026-12-30] Version 0.42: after switching characters the map window opened where the last one had it. Run with a stand-in only.
- [2026-12-30] Version 0.41: `//qcm next` got stuck on map 1 after one round; a click after typing threw search results back to the top. Both covered by tests; not tried in the game.
- [2026-12-30] Version 0.40: Log, Records: type a name in the field; done, active and locked records say so, and a locked one says what opens it. Tested in the game by the owner against the game's own menu: works.
- [2026-12-30] Version 0.39: a wait's countdown updates by itself. Run with a stand-in only.
- [2026-12-30] Version 0.38: a Superwarp button types a route's command in chat and sends it. Run with a stand-in only.
- [2026-12-30] Version 0.37: 17 more steps with set hours show the wait (Hall of the Gods, night monsters and others). Run with a stand-in only.
- [2026-12-30] Version 0.36: Rholont's step in In a Haze of Glory shows a wait until 18:00 game time. Run with a stand-in only.
- [2026-12-30] Version 0.35: a field on the Search page to type in. The game gets no keys while it has the keyboard. Run with a stand-in only.
- [2026-12-30] Version 0.34: your map no longer changes where only another floor's ground is under you, or when the game briefly gives no position. Checked on the real zone file and with a stand-in; not tried in the game.
- [2026-12-30] Owner tested in the game, and it works: the Garlaige Citadel [S] route, no way back in Ghoyu's Reverie, the warnings, new-day wait, search, danger marks, Upgrades page and teleporter menus. The old Windower pull request is closed.
- [2026-12-30] Version 0.33: in a step's battlefield zone (Ghoyu's Reverie and six other quests' battles) no way back is shown. Run with a stand-in only.
- [2026-12-30] Version 0.31: the way north in Garlaige Citadel [S] goes up the I-8 hallway, as the H hallway only lets you south. Planned with the add-on's own code; not tried in the game.
- [2026-12-30] Version 0.30: the way in Garlaige Citadel [S] no longer goes through the Banishing Gates. Planned with the add-on's own code and drawn on the maps; not tried in the game.
- [2026-12-30] Version 0.29: the Guides page removed. Run with a stand-in only.
- [2026-12-30] Version 0.28: Settings grouped under headings with On/Off switches, among them for the ring warning and a new one for a Warp Ring left equipped. Run with a stand-in only.
- [2026-12-30] Versions 0.24 to 0.27: the rest of Quest Compass — day waits and their notice, ring warning, "?" help, monster and NPC search, danger marks (same as the app on 4 zones with the real maps), Upgrades page, expansion banners (rendered from the real files). Item icons left out with the bag pages. Not tried in the game.
- [2026-12-30] Owner reported these in-game checks as done (versions 0.15 to 0.22: reading time, teleports route, Warp Ring, Crystal tabs, striped line, window at login, Choose, resizing, text, wheel, Go back, Garlaige route, Log page, Size setting). No results given beyond "done".
- [2026-12-30] Version 0.23: text no longer runs past the window (Arial's real widths). Run with a stand-in only.
- [2026-12-30] Version 0.22: a Size setting (80% to 150%) for the windows and their text, and no teleports route row under My teleporters. Run with a stand-in only.
- [2026-12-30] Version 0.21: a Log page with the quests and missions under way and the Records of Eminence (not claimed, active, suggestions). Run with a stand-in only.
- [2026-12-30] Version 0.20: a check mark behind finished quests and missions named in a text, a diamond behind those under way, as in Quest Compass. Run with a stand-in only.
- [2026-12-30] Version 0.19: the way to Sauromugue's Cavernous Maw ([S] and present) goes through Garlaige Citadel, as the barrier at I-9/I-10 can't be passed. Planned with the add-on's own code from both sides; not tried in the game.
- [2026-12-30] Version 0.18: a Go back button after a click on a name, and the way to the Cavernous Maw of Sauromugue Champaign ([S] and present) goes round by H-9. Checked on the game's ground and with a stand-in; not tried in the game.
- [2026-12-30] Version 0.17: names in texts are links, as in Quest Compass, and maps open in a second window. The same names are found as by the app on all 8244 step texts; drawn with the real maps; not tried in the game.
- [2026-12-30] Version 0.16: faster route planning, lighter scrolling, no rebuild of unchanged parts on a redraw. Run with a stand-in only.
- [2026-12-30] Version 0.15: how long a step's cutscene dialog takes to read, as in Quest Compass. Matches the app on all 1070 events; not seen in the game.
- [2026-12-30] Version 0.14: the fastest missing teleports route, a Warp button at each home point, and no Back button. The order matches the app on 30 random trips; the window was run with a stand-in only.
- [2026-12-30] Version 0.13: Crystal's tabs are at the bottom of the window. Run with a stand-in only.
- [2026-12-30] Version 0.12: three styles, Mythril (default), Crystal and Cartographer, picked under Settings. The three styles look right in the game (user's word).
- [2026-12-30] Version 0.11: the way on the map is a striped line, as in Quest Compass, instead of dots. Run with a stand-in only.
- [2026-12-30] Version 0.10: the window opens by itself, what the game sent before a reload is kept right away, the bottom bar is gone (`//qcm times` for the coming days), and Windower loads the add-on at start. Run with a stand-in only.
- [2026-12-30] Version 0.9: routes and teleporting, ported from `travel.py` and `floors.py`. Matches the app on random trips, on floors and on walking lines; drawn with the real maps. Not tried in the game.
- [2026-12-30] Version 0.8: an expansion whose story is over is green, also with side quests left. Run with a stand-in and on the saved game logs; not seen in the game.
- [2026-12-30] Version 0.7: fixed two errors after a reload with a remembered quest (quest list not read yet). Reproduced with a stand-in; works in the game.
- [2026-12-30] Version 0.6: a completed expansion is green on the Expansions page. Run with a stand-in only.
- [2026-12-30] Version 0.5: progress from the quest logs, key items, inventory and cutscenes; character, inventory, equipment and currency pages dropped. Run with a stand-in only; the logic was compared with `guide.py` on random progress.
- [2026-12-30] Version 0.4: resizing drags an empty frame (it lagged in the game); more space between rows and buttons. Run with a stand-in only.
- [2026-12-30] Version 0.3: Quest Compass's window carried over (sidebar, quest view, pages, bottom bar). Run with a stand-in only.
- [2026-12-30] The map sits in a window: drag to move, resize at the corner, minimize, maximize, close. Worked in the game.
- [2026-12-30] Initialized project scaffold and repository, from the map test in `quest-compass`. That test worked in the game; this renamed copy was run with a stand-in only.

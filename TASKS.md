# TASKS.md — Project State & Continuity Tracker

## Current Focus
Port as much of Quest Compass as possible into the add-on.

## Immediate Next Steps
-5. Version 0.22 in the game: Settings, Size (and `//qcm scale`): text and layout at 80% and 150%, clicks on buttons and names, both windows, the striped line of the way; My teleporters without the Route button.
-4. Version 0.21 in the game: change zones once, then Log: the quests under way against the game's quest log, the records active and their counts (also while fighting), a finished one with a full inventory under "not claimed", the new sidebar button.
-3. Version 0.20 in the game: still to see are the ♦ behind a quest you are on, and clicks on names late in a marked line (the √ works).
-2. Try version 0.19 in the game: from the west side of Sauromugue Champaign, then and now, the way to the Cavernous Maw goes through Garlaige Citadel and out at J-10; from that exit the line reaches the maw. Also Go back after a click on a name (0.18).
-1. Try version 0.17 in the game: names coloured in the texts, a click lands on the right name (also late in a line), the menu, the map window (move, resize, `<` `>`, Route, BG Wiki, your arrow), any stutter when the window is redrawn.
0. Try version 0.16 in the game: how long a route to Garlaige Citadel takes and whether it freezes; scrolling; whether the window flashes or the map turns white on a redraw; anything drawn over what it shouldn't be.
1. Try version 0.15 in the game: the reading time under a step's text (any stutter when a step is opened); the teleports route (stutter and how long it plans, the next stop, moving on after a claim), Warp Ring at a home point, getting back to the quest without Back; Crystal's tabs at the bottom; the striped line of the way (looks, stutter); the window opening by itself at login and on reload, kept teleporters without zoning; routes and dots, floors in zones with more maps, teleporters read after zoning, any stutter while it plans; green for completed expansions, progress after changing zones, Choose, resizing, spacing of the text, drawing order, text widths, the wheel, flicker while scrolling.
2. Time the waits for a new game or real day (`time_waits` in `questcompass/guide.py`).

## Later
- Records: say which are locked for you, and search all of them.
- Upgrades.
- Search for monsters and NPCs, dangerous monsters.
- Add more monster spawns on the map.
- Item icons, expansion banners, the rest of the character page, new-day notifications.

## From Quest Compass (relevant here, not yet done)
- Regenerate the add-on's data after new quest steps or stubs land in `quest-compass` (`tools/build_data.py`); the new Rhapsodies, Adoulin, Abyssea and Crystal War steps are not in the add-on yet.
- Check the teleporter menus in the game (step 2 there): which page each region is on, and whether the add-on's menu reading matches.
- Map: mark Notorious Monsters and monsters above your level; check the danger marks against the real spawns (step 32 there).
- Warp Ring and Cudgel cooldown shown with the way, with the wait it would take.
- Warn the player if the Warp Ring is still on after warping.
- Ring warning: an XP or CP ring's bonus is read from the game, and the warning stops while it lasts.
- Upgrades page: check storage, jobs, weapon skills, Trusts, mounts and maps against the game's menus (step 43 there).
- Windower's add-on collection (Final Task there): BSD 3-clause for the add-on file, a readme and an `addons.xml` entry, and ask before opening the pull request.

## Active Bugs / Blockers
- Standing at H-8 on map 1 of Garlaige Citadel [S] sometimes quickly switches to map 4 and back again.

## Recently Completed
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

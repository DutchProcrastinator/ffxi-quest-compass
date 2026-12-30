# TASKS.md — Project State & Continuity Tracker

## Current Focus
Port as much of Quest Compass as possible into the add-on.

## Immediate Next Steps
1. Try version 0.13 in the game: Crystal's tabs at the bottom; the striped line of the way (looks, stutter); the window opening by itself at login and on reload, kept teleporters without zoning; routes and dots, floors in zones with more maps, teleporters read after zoning, any stutter while it plans; green for completed expansions, progress after changing zones, Choose, resizing, spacing of the text, drawing order, text widths, the wheel, flicker while scrolling.
2. Time the waits for a new game or real day (`time_waits` in `questcompass/guide.py`).
3. Fastest missing teleports route (`questcompass/collect.py`); `lib/travel.lua` has the travel times it needs.

## Later
- Remove the back button: the sidebar already lets the user go back.
- Set scaling / font size.
- List records (and the activated one).
- List in-progress missions and quests.
- Remove the button for the fastest teleport route under "My teleports": the button to its left in the sidebar already does it.
- Upgrades.
- Links inside texts, spawn maps, search for monsters and NPCs, dangerous monsters.
- Item icons, expansion banners, the rest of the character page, new-day notifications.

## Active Bugs / Blockers
- None.

## Recently Completed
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

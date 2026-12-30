# TASKS.md — Project State & Continuity Tracker

## Current Focus
Port as much of Quest Compass as possible into the add-on.

## Immediate Next Steps
1. Try version 0.7 in the game: green for completed expansions, progress after changing zones, Choose, resizing, spacing of the text, drawing order, text widths, the wheel, flicker while scrolling.
2. Time the waits for a new game or real day (`time_waits` in `questcompass/guide.py`).
3. Pick the map of the floor you are on (`questcompass/floors.py`).
4. Fastest way there: teleporters read from the game, cooldowns, claim warnings (`questcompass/travel.py`).

## Later
- Remove the back button: the sidebar already lets the user go back.
- Set scaling / font size.
- Routes and markers on the map (dotted, as far as known: no line drawing).
- Upgrades and the missing teleports route.
- Links inside texts, spawn maps, search for zones, monsters and NPCs, dangerous monsters.
- Item icons, expansion banners, the rest of the character page, new-day notifications.

## Active Bugs / Blockers
- None.

## Recently Completed
- [2026-12-30] Version 0.8: an expansion whose story is over is green, also with side quests left. Run with a stand-in and on the saved game logs; not seen in the game.
- [2026-12-30] Version 0.7: fixed two errors after a reload with a remembered quest (quest list not read yet). Reproduced with a stand-in; works in the game.
- [2026-12-30] Version 0.6: a completed expansion is green on the Expansions page. Run with a stand-in only.
- [2026-12-30] Version 0.5: progress from the quest logs, key items, inventory and cutscenes; character, inventory, equipment and currency pages dropped. Run with a stand-in only; the logic was compared with `guide.py` on random progress.
- [2026-12-30] Version 0.4: resizing drags an empty frame (it lagged in the game); more space between rows and buttons. Run with a stand-in only.
- [2026-12-30] Version 0.3: Quest Compass's window carried over (sidebar, quest view, pages, bottom bar). Run with a stand-in only.
- [2026-12-30] The map sits in a window: drag to move, resize at the corner, minimize, maximize, close. Worked in the game.
- [2026-12-30] Initialized project scaffold and repository, from the map test in `quest-compass`. That test worked in the game; this renamed copy was run with a stand-in only.

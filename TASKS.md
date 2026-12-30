# TASKS.md — Project State & Continuity Tracker

## Current Focus
Port as much of Quest Compass as possible into the add-on.

## Immediate Next Steps
1. Pick the map of the floor you are on (`questcompass/floors.py`); `//qcm next` stays as override.
2. Turn the quest data into Lua tables with a script, loading only what is needed.
3. Follow progress and show the current step in a small panel, with its square marked on the map (`questcompass/guide.py`; `addon/questcompass/` there already reads the quest logs).
4. Fastest way there: teleporters you own, cooldowns (`questcompass/travel.py`).

## Later
- Routes and markers on the map (dotted, as far as known: no line drawing).
- Choosing quests, search, upgrades, settings: menus built by hand.
- Remember the window's size and position between loads.

## Active Bugs / Blockers
- None.

## Recently Completed
- [2026-12-30] The map sits in a window: drag to move, resize at the corner, minimize, maximize, close. Run with a stand-in only; not tried in the game.
- [2026-12-30] Initialized project scaffold and repository, from the map test in `quest-compass`. That test worked in the game; this renamed copy was run with a stand-in only.

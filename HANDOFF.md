# HANDOFF.md

## Completed
- Scaffolded project continuity docs and initialized the Git repository.
- Version 0.2: the map is in a window (move, resize, minimize, maximize, close); the copy in Windower's `addons` folder is this version.
- `questcompanion/` is the map test from `quest-compass` (`prototypes/qcmap/`), renamed.

## Current State
- Clean working tree on `main`, pushed to GitHub.
- The window was not tried in the game: check button clicks, dragging, that text draws over the title bar, and that clicks on the window don't reach the game.
- The test version worked in the game (2026-12-30, upscaled 2048-pixel maps). This renamed copy and the game's own 512-pixel maps were not tried there.
- Windower's `addons` folder is below the `drive_c` named in `~/.config/quest-compass/config.json`.

## Next Step
The goal is to port as much of `../quest-compass` as possible; the order is in `TASKS.md`. First: pick the map of the floor you are on, in `questcompanion/questcompanion.lua` and `tests/test_addon.lua`, after `../quest-compass/questcompass/floors.py`.

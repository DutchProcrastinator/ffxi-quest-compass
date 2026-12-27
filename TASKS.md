# TASKS.md — Project State & Continuity Tracker

## Current Focus
- A first test in the game, then more quests and travel routes.

## Immediate Next Steps
1. Test in-game (the owner): start the game (the add-on loads by itself), then check that the arrow follows you, points the right way, and that steps tick off. Check the event numbers: 87:116, 88:3 and 83:101 come from a server emulator.
2. Check teleporters in-game (the owner): after a zone change, My teleporters should show your home points and survival guides correctly. Then mark the Cavernous Maws and waypoints you have: the packet also holds masks for those, but their bit order is unknown. Comparing the marks with the `teleports` text in `progress.json` can settle it, so they can be read from the game too.
3. Add the first 5 quests and the first 5 missions of Wings of the Goddess, so the owner can test them live. Same sources. This needs a way to choose the active quest: `Guide.view` always shows the first one.
4. Choose the map by floor in zones with more than one map (the player chooses it now). Until then, teleporters and exits are not drawn on the map there.
5. Use the owner's upscaled maps as the in-game maps. Waiting: the owner is still making them and will say when they are done. They stay out of this repository (game images).

## Active Bugs / Blockers
- None known.

## Recently Completed
- [2026-12-27] Travel: fastest ways over the whole world, only with teleporters the player has, and a page to mark them.
- [2026-12-27] First version: add-on, window, one quest, demo, tests, installer.

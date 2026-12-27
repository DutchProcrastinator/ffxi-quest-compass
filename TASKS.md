# TASKS.md — Project State & Continuity Tracker

## Current Focus
- A first test in the game of the missions, quests and travel routes.

## Immediate Next Steps
1. Test in-game (the owner): start the game (the add-on loads by itself), then check that the arrow follows you, points the right way, and that steps tick off. Check the event numbers: 87:116, 88:3 and 83:101 come from a server emulator.
2. Check teleporters in-game (the owner): after a zone change, My teleporters should show your home points and survival guides correctly. Then mark the Cavernous Maws and waypoints you have: the packet also holds masks for those, but their bit order is unknown. Comparing the marks with the `teleports` text in `progress.json` can settle it, so they can be read from the game too.
3. Check the missions and quests in-game (the owner): does the app pick the right one after a zone change (mission number from log 0x80, finished missions from 0xD8), does it move on when one is finished, and do steps tick off? All event numbers come from the emulator. Set `checked` to true in a quest file, or remove it, once it was played.
4. Choose the map by floor in zones with more than one map (the player chooses it now). Until then, teleporters and exits are not drawn on the map there.
5. Use the owner's upscaled maps as the in-game maps. Waiting: the owner is still making them and will say when they are done. They stay out of this repository (game images).
6. Trace roads for the new spots. Only Bastok Markets [S] has them; elsewhere the line is straight, also through hills (North Gustaberg [S]). LandSandBoat links navigation meshes as a git submodule, `navmeshes`: these may give real walking routes for every zone. Not looked into.

## Active Bugs / Blockers
- None known.

## Recently Completed
- [2026-12-27] Wings of the Goddess missions 1 to 10 and seven Bastok quests, with a choice of what to show.
- [2026-12-27] Travel: fastest ways over the whole world, only with teleporters the player has, and a page to mark them.
- [2026-12-27] First version: add-on, window, one quest, demo, tests, installer.

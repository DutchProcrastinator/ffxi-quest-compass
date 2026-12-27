# TASKS.md — Project State & Continuity Tracker

## Current Focus
- A first test in the game of the missions, quests and travel routes.

## Immediate Next Steps
1. Test in-game (the owner): start the game (the add-on loads by itself), then check that the arrow follows you, points the right way, and that steps tick off. Check the event numbers: 87:116, 88:3 and 83:101 come from a server emulator.
2. Check teleporters in-game (the owner): after a zone change, My teleporters should show your home points and survival guides correctly. Then mark the Cavernous Maws and waypoints you have: the packet also holds masks for those, but their bit order is unknown. Comparing the marks with the `teleports` text in `progress.json` can settle it, so they can be read from the game too.
3. Check the missions and quests in-game (the owner): does the app pick the right one after a zone change (mission number from log 0x80, finished missions from 0xD8), does it move on when one is finished, and do steps tick off? All event numbers come from the emulator. Set `checked` to true in a quest file, or remove it, once it was played.
4. Choose the map by floor in zones with more than one map (the player chooses it now). Until then, teleporters and exits are not drawn on the map there, and the route only shows on the target's map. The heights in `roads.json` can help.
5. Use the owner's upscaled maps as the in-game maps. Waiting: the owner is still making them and will say when they are done. They stay out of this repository (game images).
6. Check the walking routes in-game (the owner): do they follow paths you can really walk, first in North Gustaberg [S], and in the Eldieme Necropolis [S] through the middle hole at G-9?

## Active Bugs / Blockers
- None known.

## Recently Completed
- [2026-12-27] *Better Part of Valor*: where to get the Gnole Claw without the Auction House. Drop rates are from FFXIDB's kill counts (2015), map squares from its recorded positions. Not checked in the game.
- [2026-12-27] Every step of all 17 quests and missions has a fuller explanation: what triggers it, what to bring, the battles, and what to do if nothing happens. Not checked in the game.
- [2026-12-27] Walking routes from navigation meshes for all 20 zones with a quest spot. The way into the Eldieme Necropolis [S] was wrong (J-11 is an island) and is now J-10.
- [2026-12-27] Links to BG Wiki in the texts. Only the address form was checked, not every page: if a link misses, put the right page name under `PAGES` in `questcompass/wiki.py`.
- [2026-12-27] Wings of the Goddess missions 1 to 10 and seven Bastok quests, with a choice of what to show.
- [2026-12-27] Travel: fastest ways over the whole world, only with teleporters the player has, and a page to mark them.
- [2026-12-27] First version: add-on, window, one quest, demo, tests, installer.

# TASKS.md — Project State & Continuity Tracker

## Current Focus
- A first test in the game, then more quests and travel routes.

## Immediate Next Steps
1. Test in-game (the owner): start the game (the add-on loads by itself), then check that the arrow follows you, points the right way, and that steps tick off. Check the event numbers: 87:116, 88:3 and 83:101 come from a server emulator.
2. Find all possible teleportation routes and add them to `quests/places.json`: Home Points, Survival Guides, Cavernous Maws, Campaign Arbiters, Waypoints, Unity warps, teleport spells and crystals, Warp and rings, airships and boats. For each: where it starts, where it arrives, cost and what it needs. Try BG Wiki for current information; the owner can give details that can't be read there.
3. Add the first 5 quests and the first 5 missions of Wings of the Goddess, so the owner can test them live. Same sources. This needs a way to choose the active quest: `Guide.view` always shows the first one.
4. Choose the map by floor in zones with more than one map (the player chooses it now).

## Active Bugs / Blockers
- None known.

## Recently Completed
- [2026-12-27] First version: add-on, window, one quest, demo, tests, installer.

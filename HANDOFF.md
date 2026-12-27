# HANDOFF.md

## Completed (2026-12-27)
- First version, built from a mock-up the owner approved: add-on, window, map reader, one quest (*Better Part of Valor*), demo and tests.
- Installed on the owner's machine: add-on in Windower, app menu entry. Not added to `init.txt`.

## Current State
- All tests pass. Demo, live mode (with files written by the real add-on code in a stand-in for Windower) and the setup page were checked in a headless GNOME Shell, from 330 to 1500 pixels wide.
- Not tested: anything in the real game, and docking on the owner's desktop.
- 627 of 661 map entries match an image file; the other 34 were not looked into.

## Next Step
- The owner tests in-game (`TASKS.md`, step 1).
- Then travel routes and the first Wings of the Goddess quests and missions (steps 2 and 3): `quests/`, `questcompass/guide.py`.
- To make a quest file: copy `quests/better-part-of-valor.json`. Quest log bits: `log` is the packet type in Windower's `quest_mission_log`, `bit` the quest's number.

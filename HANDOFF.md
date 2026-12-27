# HANDOFF.md

## Resume here
Written 2026-12-27.

**Goal:** a real app from the approved mock-up: a resizable window the owner docks beside the game, live-following their character. Then, so the owner can test live: all possible teleportation routes, and the first 5 quests and first 5 missions of Wings of the Goddess. The owner suggested crawling BG Wiki for current information and will give details for anything that can't be read there.

**Done:** first version, autoload, public repository, and travel: all common teleporters, the fastest way over them, and My teleporters to mark what the player has. Tested with simulated data only. The autoload line itself was not tried in a running game.

**In progress:** nothing. The new quests and missions were not started.

**Found out, useful for the next quests:**
- BG Wiki answers automated reading with 403. Use LandSandBoat, or ask the owner.
- Packet 0x063 type 6 holds what is unlocked: 16 bytes each for home points, survival guides and waypoints, then telepoints, maws, Eschan portals and one unknown, 4 bytes each.
- `places.json` lists the zone line Rolanberry Fields [S] to Vunkerl Inlet [S] under `avoid`: it ends below a drop. More such cases will turn up in play; add them there.
- LandSandBoat (`https://raw.githubusercontent.com/LandSandBoat/server/base/`) has the quest logic in `scripts/quests/crystalWar/*.lua` (event numbers, key items, items), the quest numbers in `scripts/globals/quests.lua`, and positions in `data/zones/<zone>/npcs.yaml` as `at: [x, height, north, rotation]`. It is an emulator: check numbers in-game.
- Position to map: `gamemaps.to_map(entry, x, north)` gives pixels on a 512 map; `places.json` uses 1400x1400 (multiply by 1400/512).
- Two map file bases are needed (53295 and 5312 in `gamemaps.py`).
- Mission progress is not in the quest bits: packet 0x056 type 0x0080 has "Current WOTG Mission" as a 4-byte number at byte 0x1C of the packet (byte 24 of the stored flags, which skip the 4-byte header). The add-on already passes on the whole packet as hex, but `guide.py` can only test bits.

**Looking at the window without disturbing the desktop:** run `gnome-shell --headless --wayland-display=NAME --no-x11 --virtual-monitor 2560x1440` inside `dbus-run-session`, with its own `XDG_RUNTIME_DIR`, `XDG_CONFIG_HOME`, `XDG_STATE_HOME` and `XDG_CACHE_HOME`, start the app in it, and save the page with WebKit's `get_snapshot`. Wait about 2 seconds for the map image to load. The scripts used were temporary (`/tmp/qc-shot2.py`, `/tmp/qc-head2.*/run.sh`) and may be gone.

**Next step:** find out which 5 quests and 5 missions come first, then add a way to choose the active quest or mission (`Guide.view` always shows the first) and a check on the mission number. Files: `questcompass/guide.py`, `quests/`, `questcompass/app.py`.

## Completed (2026-12-27)
- First version, built from a mock-up the owner approved: add-on, window, map reader, one quest (*Better Part of Valor*), demo and tests.
- Installed on the owner's machine: add-on in Windower, app menu entry. It loads at every game start, through `init.txt` (backup next to it: `init.txt.bak-questcompass`).
- The mock-up (`quest-compass-mockup.html`, `work/`) is local only, listed in `.git/info/exclude`: it holds game images.

## Current State
- All tests pass. Demo (with the teleporter page and its buttons), live mode (with files written by the real add-on code in a stand-in for Windower) and the setup page were checked in a headless GNOME Shell, from 330 to 1500 pixels wide.
- Not tested: anything in the real game, and docking on the owner's desktop.
- 627 of 661 map entries match an image file; the other 34 were not looked into.

## Making a quest file
Copy `quests/better-part-of-valor.json`. Quest log bits: `log` is the packet type in Windower's `quest_mission_log`, `bit` the quest's number.

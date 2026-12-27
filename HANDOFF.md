# HANDOFF.md

## Resume here
Written 2026-12-27.

**Goal:** a live quest guide the owner docks beside the game. Now: test it live with the first missions and quests of Wings of the Goddess.

**Done:** window, autoload, travel, and now missions 1 to 10 and Bastok's first seven quests (the owner asked for six; mission 8 needs the seventh). The app follows them in story order or shows the one chosen. Tested with simulated data only. The add-on did not change (0.2).

**In progress:** nothing. The owner is still making upscaled maps in another project and will say when they are done.

**Next step:** the owner tests in-game, see `TASKS.md`, steps 1 to 3.

**How travel decides:** time estimates plus penalties, constants at the top of `questcompass/travel.py`. The owner's wish: recommend quick teleports, and let the player mark each one as had or not had. Left out on purpose: Abyssea, Escha, Voidwatch, teleport earrings, exact Allied Notes prices.

**Found out, useful for the next quests:**
- BG Wiki answers automated reading with 403; don't try to get around it. Use LandSandBoat, or ask the owner.
- Packet 0x063 type 6 holds what is unlocked: 16 bytes each for home points, survival guides and waypoints, then telepoints, maws, Eschan portals and one unknown, 4 bytes each.
- `places.json` lists the zone line Rolanberry Fields [S] to Vunkerl Inlet [S] under `avoid`: it ends below a drop. More such cases will turn up in play; add them there.
- LandSandBoat (`https://raw.githubusercontent.com/LandSandBoat/server/base/`) has the quest logic in `scripts/quests/crystalWar/*.lua` (event numbers, key items, items), the quest numbers in `scripts/globals/quests.lua`, and positions in `data/zones/<zone>/npcs.yaml` as `at: [x, height, north, rotation]`. It is an emulator: check numbers in-game.
- Position to map: `gamemaps.to_map(entry, x, north)` gives pixels on a 512 map; `places.json` uses 1400x1400 (multiply by 1400/512).
- Two map file bases are needed (53295 and 5312 in `gamemaps.py`).
- Missions: log 128 (0x80) has the current Wings of the Goddess mission as a 4-byte number at byte 24 of the stored flags, counted from 0. Log 216 (0xD8) has the finished ones from bit 64. The add-on already passes both on.
- Mission 1 is current before anything was started, and a mission is current while it still waits for a quest.
- The Eldieme Necropolis [S]: by its map, only the entrance at J-11 in Batallia Downs [S] leads to the Sarcophagus (map 3).

**Looking at the window without disturbing the desktop:** run `gnome-shell --headless --wayland-display=NAME --no-x11 --virtual-monitor 2560x1440` inside `dbus-run-session`, with its own `XDG_RUNTIME_DIR`, `XDG_CONFIG_HOME`, `XDG_STATE_HOME` and `XDG_CACHE_HOME`, start the app in it, and save the page with WebKit's `get_snapshot`. Wait about 2 seconds for the map image to load. The scripts used were temporary (`/tmp/qc-shot2.py`, `/tmp/qc-head2.*/run.sh`) and may be gone.

## Completed (2026-12-27)
- First version, built from a mock-up the owner approved: add-on, window, map reader, one quest (*Better Part of Valor*), demo and tests.
- Installed on the owner's machine: add-on in Windower, app menu entry. It loads at every game start, through `init.txt` (backup next to it: `init.txt.bak-questcompass`).
- The mock-up (`quest-compass-mockup.html`, `work/`) is local only, listed in `.git/info/exclude`: it holds game images.

## Current State
- All tests pass. Demo (with the teleporter page and its buttons), and before the travel update also live mode (with files written by the real add-on code in a stand-in for Windower) and the setup page were checked in a headless GNOME Shell, from 330 to 1500 pixels wide.
- Not tested: anything in the real game, and docking on the owner's desktop.
- 627 of 661 map entries match an image file; the other 34 were not looked into.

## Making a quest file
Copy `quests/better-part-of-valor.json`, or `quests/cait-sith.json` for a mission. `order` is the place in the story, `requires` what comes first, `instead` other quests that make it unnecessary. A step can have `places` (any of these) or `from` (a target in another zone). In `places.json` a spot has `at` (map pixels) or `world` (game position, with `map` for a zone with more maps). Quest log bits: `log` is the packet type in Windower's `quest_mission_log`, `bit` the quest's number.

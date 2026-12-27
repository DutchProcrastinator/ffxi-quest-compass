# HANDOFF.md

## Resume here
Written 2026-12-27.

**Goal:** the owner wants another agent to write the quests, to save Claude's tokens, and prefers cheap settings: "High" used too much.

**Done** (commit 9057dec, pushed; tests pass): `docs/adding-quests.md` (instructions, with the `agy` command at the end) and `tools/check_quest.py` (checks numbers against LandSandBoat, with tests).

**Trial with `agy`,** on two quests we already had, hidden from it:
- Gemini Neon Low is the one to use: about 2 minutes and 60,000 to 75,000 tokens per quest, no mistakes found. Its harder quest (*Daughter of a Knight*) had help: the instructions then held an example with one step's answer. That example is general now, so this step was not tested fairly.
- Hydrogen Low put steps in the wrong order: a `not_item` test alone is true from the start. The checker catches that now.
- Neon High was stopped after 4 minutes without a file.
- `agy`'s own sandbox hides folders outside the project, the wiki copy too. Give them with `--add-dir`.
- Nothing from the trial was tested in the game.

**In progress:** nothing. This change to `HANDOFF.md` is not committed. Another session may be working in this folder: check `git status`, commit only your own files.

**Open question, asked and not answered:** replace our `quests/fire-in-the-hole.json` with Neon Low's version? Ours says to destroy the turrets; BG Wiki says to protect Adelheid, and to wait a game day for a new key after losing. Neon Low's file is kept in `work/neon-low/fire-in-the-hole.json` (local only, not in git). It has the same six steps, so `bg-wiki/` still fits.

**Next step:** get the owner's answer. If yes: copy the file, run `tools/check_quest.py SERVER fire-in-the-hole` and the tests, commit and push. After that new quests can follow with Neon Low; the next Bastok one is *Quelling the Storm*, the next mission *A Spoonful of Sugar*. Not asked for yet. The LandSandBoat checkout and five navigation meshes of the trial are in `/tmp/qc-lsb.1dGS/server` and `/tmp/qc-lsb.1dGS/nav`; gone after a restart, then clone them again as `docs/adding-quests.md` says.

## The app itself
**Goal:** a live quest guide the owner docks beside the game. Now: test it live with the first missions and quests of Wings of the Goddess.

**Done:** window, autoload, travel, and now missions 1 to 10 and Bastok's first seven quests (the owner asked for six; mission 8 needs the seventh). The app follows them in story order or shows the one chosen. Pushed in cc4e0ee. After that: links to BG Wiki, and walking routes from navigation meshes. Then: teleporters read from the game (add-on 0.3, installed). All 28 tests pass, and the window was looked at in demo mode at 330, 480 and 1500 pixels wide; live mode was not run again after this change. One later style fix (a wider Show list) was not looked at. The teleporter page was looked at with made-up data, and the waypoints and maws were read from the owner's real file. The owner restarts the app and types `//lua reload questcompass`.

**In progress:** nothing. `quests/roads.json` is computed from GPL-2.0 meshes; how that licence applies to it is not certain, and the owner chose to publish it. The owner is still making upscaled maps in another project and will say when they are done.

**Next step:** walking distances for the other 181 zones, `TASKS.md` step 14. Nothing of it is made yet:
- Run `python3 -I tools/build_roads.py ~/.local/share/xi-navmeshes [zone ...]`. It uses every core; try a few zones first for the time and the size.
- `NAMES` in that tool needs the 181 zones. The file is the zone's name with `_` for spaces and without `'`. Seven differ: 13 `Mine_Shaft_2716`, 16 `Promyvion-Holla`, 18 `Promyvion-Dem`, 20 `Promyvion-Mea`, 22 `Promyvion-Vahzl`, 29 `Riverne-Site_B01`, 30 `Riverne-Site_A01`.
- `targets` and `arrivals` there use x and north only. In zones with more floors, use the heights now in `travel.json` to pick the right floor, but keep the keys in `walks.json` as x and north: `Travel.seconds` looks them up that way.
- The tool prints targets it can't reach: lifts and drops need a line in `JOINS`, closed gates one in `WALLS`.
- Decide with the owner whether `roads.json` covers these zones too: it would grow to a few MB. `walks.json` alone is enough for the travel times.

**After that:** the owner tests in-game, see `TASKS.md`, steps 1 to 3, 6 and 7. Ask what they saw: the right quest after a zone change, steps ticking off, moving on when one is finished. Fix wrong event numbers in `quests/*.json`; progress logic is in `questcompass/guide.py`, following the story in `questcompass/app.py` (`follow`).

**Not certain in the quest data:**
- "Nation quests" was read as Bastok's; the owner has not confirmed it.
- Which of the two Grauberg [S] exits to Pashhow Marshlands [S] is best is unknown (J-3 was chosen, L-4 also exists).
- The step texts were rewritten in own words from the emulator's quest logic. Needed inventory space, exact trades, zone changes and game-day waits come from there and may differ in the real game.
- Battle advice, the answers for Gentle Tiger and the bulb's drop places come from search summaries of walkthroughs; the emulator has no battle for *Fire in the Hole*.
- WebSearch gives usable summaries of wiki pages that refuse direct reading.

**How travel decides:** time estimates plus penalties, constants at the top of `questcompass/travel.py`. `Travel.seconds` gives each walk: `quests/walks.json` between known places, else `Roads.length` in `questcompass/guide.py` along the lines, else a straight line. `tools/build_roads.py` makes both files in one run, about 11 seconds for the 21 zones. The owner's wish: recommend quick teleports, and let the player mark each one as had or not had. Left out on purpose: Abyssea, Escha, Voidwatch, teleport earrings, exact Allied Notes prices.

**Found out, useful for the next quests:**
- FFXIDB (`https://www.ffxidb.com/items/<item id>`) lists who drops an item, with kill counts; `/zones/<zone>/<monster>` has recorded positions as [x, north, height]. Data from 2015.
- Spawn points: LandSandBoat's `data/zones/<zone>/mobs.yaml` (`spawns`, with `at` or a `region` from `regions.yaml`). For another monster, add it to `WANTED` in `tools/build_spawns.py` and run it; its name must also be a link in `questcompass/wiki.py`. The map window (`openSpawns` in `ui/app.js`) was looked at in demo mode at 360, 480 and 1300 pixels wide.
- BG Wiki answers automated reading with 403; don't try to get around it. Search the local copy with `tools/search_wiki.py` (see `AGENTS.md`), release 2026.12.16.
- Packet 0x063 type 6 holds what is unlocked: 16 bytes each for home points, survival guides and waypoints, then telepoints, maws, Eschan portals and one unknown, 4 bytes each. The telepoints matched the owner's gate crystals exactly. The maw bits don't follow the emulator, see `MAWS` in `tools/build_travel.py`. Waypoint bits follow the emulator's `unlockTablePos`, not the menu order.
- Teleporter menus (`MENUS` in `questcompass/travel.py` and in the add-on): packet 0x034 has 32 bytes of numbers. Runic Portal from byte 4, Unity from byte 24, outposts from byte 28 (a bit means closed). A Campaign Arbiter sends its list in 0x05C after choice 50. Unity membership is the low 5 bits of byte 0x58 in packet 0x061.
- `places.json` lists the zone line Rolanberry Fields [S] to Vunkerl Inlet [S] under `avoid`: it ends below a drop. More such cases will turn up in play; add them there.
- LandSandBoat (`https://raw.githubusercontent.com/LandSandBoat/server/base/`) has the quest logic in `scripts/quests/crystalWar/*.lua` (event numbers, key items, items), the quest numbers in `scripts/globals/quests.lua`, and positions in `data/zones/<zone>/npcs.yaml` as `at: [x, height, north, rotation]`. It is an emulator: check numbers in-game.
- Position to map: `gamemaps.to_map(entry, x, north)` gives pixels on a 512 map; `places.json` uses 1400x1400 (multiply by 1400/512).
- Two map file bases are needed (53295 and 5312 in `gamemaps.py`).
- Missions: log 128 (0x80) has the current Wings of the Goddess mission as a 4-byte number at byte 24 of the stored flags, counted from 0. Log 216 (0xD8) has the finished ones from bit 64. The add-on already passes both on.
- Mission 1 is current before anything was started, and a mission is current while it still waits for a quest.
- The Eldieme Necropolis [S]: enter at J-10 in Batallia Downs [S] and drop into the middle hole of the southern room, G-9. The entrance at J-11 is on an island that is only reached from inside. Both from wikis, and the meshes agree.
- Closed gates are not in the meshes. For another zone like Jugner Forest [S], add lines to `WALLS` (and one-way bridges to `JOINS`) in `tools/build_roads.py` and run it for that zone only. The lines must reach past the walkable ground; a polygon belongs to the side its middle is on. `Guide.reaches` and `Travel._walk` then send the player round by another zone.
- Walking routes: `tools/build_roads.py` reads LandSandBoat's navigation meshes (`xiNavmeshes`, Recast/Detour, one `.nav` per zone, 0.3 to 10 MB). It takes about 10 seconds for 20 zones and prints targets it can't reach. A new zone needs its file name in `NAMES`; a lift, or a drop you must take, goes in `JOINS`. Checked by computer: routes from random points are mostly within 10% of the shortest walk. About one in seven starts with a straight bit over unwalkable ground.

**Looking at the window without disturbing the desktop:** run `gnome-shell --headless --wayland-display=NAME --no-x11 --virtual-monitor 2560x1440` inside `dbus-run-session`, with its own `XDG_RUNTIME_DIR`, `XDG_CONFIG_HOME`, `XDG_STATE_HOME` and `XDG_CACHE_HOME`, start the app in it, and save the page with WebKit's `get_snapshot`. Wait about 2 seconds for the map image to load. The scripts used were temporary (`/tmp/qc-shot2.py`, `/tmp/qc-head2.*/run.sh`) and may be gone.

## Completed (2026-12-27)
- Places by floor: `quests/travel.json` has heights (`z`, `to_z`, and the last two numbers of a zone line); `Guide.map_of` asks the ground for the map, once per place, and tries `LIFT` yalms higher when there is no ground. Checked against BG Wiki's page Survival Guide: the 35 guides with a known map in zones with more maps all have the wiki's square. Looked at in a headless window in Tavnazian Safehold at 330, 480 and 1500 pixels. `walks.json` and `roads.json` were not made again: no position changed.
- Map by floor: `questcompass/floors.py` reads the ground (block kind 0x1C) of a zone file, `GameMaps.floor` gives the map, `Window.update` keeps the last one when it is unknown. The number is in the flags at byte 164 of a piece's place: bits 3-5, and bits 26-27 above those; 0 mostly means no map. The numbers were compared with the map table for all 92 zones with more maps, and the ground was drawn over the three maps of Tavnazian Safehold: it fits. The window itself was not looked at after this change.
- First version, built from a mock-up the owner approved: add-on, window, map reader, one quest (*Better Part of Valor*), demo and tests.
- Installed on the owner's machine: add-on in Windower, app menu entry. It loads at every game start, through `init.txt` (backup next to it: `init.txt.bak-questcompass`).
- The mock-up (`quest-compass-mockup.html`, `work/`) is local only, listed in `.git/info/exclude`: it holds game images.
- Claim warning: `Travel.claimable` in `questcompass/travel.py` picks the teleporters, `Guide.claims` words them, `drawClaims` in `ui/app.js` shows them. Looked at in demo mode at 330, 480 and 1500 pixels. Its Route button sends `claim`; `Guide.claim_spot` makes the teleporter a spot and `Guide.to_claim` ends the route once it is claimed. Both buttons were clicked in demo mode at 480 pixels, Route also at 330 and 1500.
- Routes from links: `Guide.destinations` in `questcompass/guide.py` makes the list. A spot counts when its label starts with a name in `wiki.py`; an item needs a line under `sources` in `places.json`.

- Stops and regions in routes: worded in `Guide.travel` (survival guides and home points as a menu path, `MENU_PATH`), regions under `regions` in `quests/travel.json` (made by `tools/build_travel.py`, which now also needs `src/map/utils` of the server). Checked against the owner's real progress file and in a browser at 330 and 1126 pixels, not in the app's own window.
- Tooltip at "Do you have ...?": texts under `CHECK` in `questcompass/travel.py`, shown by `help` in `ui/app.js`. Looked at in demo mode at 330, 480 and 1500 pixels (the demo asks about Retrace at ticks 345 to 360); the other texts were not looked at in the window.
- Warp Ring: `read_warp` in the add-on reads the next use from the item's extdata (bytes 5 to 8, seconds since 2002-01-01 in Japan) into `warps`; `Travel.warp` picks what to warp with. Layout from Windower's `libs/extdata.lua`; the start of the count is 18000 seconds later than in that library, which other add-ons add themselves. Not checked against a real cooldown.
- Undo tick: `Guide.undo` in `questcompass/guide.py`; `undone` in the app's state lists, per quest, the steps whose tick by the game was taken back. Clicked in demo mode at 360 and 1500 pixels wide.

## Current State
- All tests pass. Demo (with the teleporter page and its buttons), and before the travel update also live mode (with files written by the real add-on code in a stand-in for Windower) and the setup page were checked in a headless GNOME Shell, from 330 to 1500 pixels wide.
- Not tested: anything in the real game, and docking on the owner's desktop.
- 627 of 661 map entries match an image file; the other 34 were not looked into.

## Making a quest file
Follow `docs/adding-quests.md`; it also says how to start another agent for it. In the trial Gemini's *Fire in the Hole* had better battle advice than ours: BG Wiki says to protect an NPC and to wait a game day for a new key, ours says to destroy turrets.

Copy `quests/better-part-of-valor.json`, or `quests/cait-sith.json` for a mission. `order` is the place in the story, `requires` what comes first, `instead` other quests that make it unnecessary. A step can have `places` (any of these) or `from` (a target in another zone). In `places.json` a spot has `at` (map pixels) or `world` (game position, with `map` for a zone with more maps). Quest log bits: `log` is the packet type in Windower's `quest_mission_log`, `bit` the quest's number.

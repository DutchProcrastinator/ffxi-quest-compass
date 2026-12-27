# HANDOFF.md

**Releases** (2026-12-27): every push is tested and packed by `.github/workflows/build.yml`; `main` replaces the `latest` release. After a push, check it with `gh run list --limit 1`.

## Now: the missions of Rhapsodies of Vana'diel
Written 2026-12-27. The owner asked: "now do the missions for Rhapsodies of Vanadiel with neon low too" (Gemini Neon Low through `agy`, as below). Only looked into so far: no RoV file written, no code changed.

**Watch out:** the checkout had uncommitted changes that this work did not make (a `wait` field for new game days, in `guide.py`, `ui/`, `check_quest.py`, tests and 11 quest files), probably from another session. Run `git status` first and leave them alone.

**Found out:**
- 94 missions: 1-1 to 1-18, 2-1 to 2-41, 3-1 to 3-35. BG Wiki has a page for each, titled "Rhapsodies of Vanadiel Mission 2-14"; the pages by name are only redirects and not in the local copy. The list, with what is needed from other expansions, is "Category:Rhapsodies of Vanadiel Missions".
- The emulator has scripts only for 1-1 to 2-25, without 2-8 (`scripts/missions/rov/1_01_*.lua` and so on, 42 files; already added to the checkout in `/tmp/qc-lsb.1dGS/server`). The other 52 have no event numbers: wiki only, with positions from `npcs.yaml`.
- Mission numbers: table `log_id.ROV` in `scripts/globals/missions.lua`, 0 to 226 **with gaps**. So a mission is current from its number up to the next one's. Whether the in-between numbers are parts of a mission is not known.
- The game sends it in log 65535 (0xFFFF): a 4-byte number at byte 28 of the stored flags, which is the mission's number + 108. Checked against the owner's real progress file: it gives a mission that fits the owner's other progress. 0 means the start was declined. There are no "completed" bits: finished means that the number has passed. What it becomes after the last mission is not known. The add-on already passes log 65535 on.
- `Escha_ZiTah`, `Escha_RuAun` and the `Reisenjima` meshes are in `~/.local/share/xi-navmeshes`.

**Has to change in the code first:** `current_mission`, `active` and `completed` in `guide.py` know only the Wings log and look at `quest["completed"]` bits; `check_quest.py` has the Wings table, logs and script folders fixed in it; `test_story_order` counts on one mission series; `docs/adding-quests.md` names only the Wings logs.

**Ideas, not decided or tried:**
- Put RoV after Wings in the story (`order` from 72), but let a chosen RoV mission be followed by the next RoV mission: now `follow` in `app.py` goes back to the first unfinished one in the story. 2-14 needs *Cait Sith* to be the current Wings mission, 2-16 *In the Name of the Father*.
- Mission names become links in all texts (`links` in `wiki.py`), so names like Sin, Sacrifice, Banished or The Beginning would link ordinary words, and *Escha - Ru'Aun* is also a zone. Point names to their "Rhapsodies of Vanadiel Mission N-N" page through `PAGES`.
- "Eddies of Despair" exists twice (1-10 and 2-35); the server calls them `EDDIES_OF_DESPAIR_I` and `_II`.
- A step without a known event could have `"done": []`, so that the player ticks it or a later step does. The last step stays `{"completed": true}`.

**Pipeline of the last batch,** in `/tmp/qc-wotg/tools` (gone after a restart): `plan.py` makes the list (`plan.json`), `prompt.py` the prompt for one mission, `run.sh ID` runs `agy` in its own copy, `show.py` prints the results for reading, `merge.py` collects quest files, spots and terms, `spot.py` gives the map and square of a position. `fix.py` and `docs.py` were for that batch only. Paths, folders and log numbers in them are for Wings: copy them for RoV.

**Next step:** make the code changes with tests, then plan, run a few missions of both kinds (with and without a script) as a trial, read them, then the rest six at a time. After that roads (`DRAWN`), checks, a look at the demo, and the notes.

## Before that: quests by another agent
Written 2026-12-27.

**Goal:** the owner wants another agent to write the quests, to save Claude's tokens, and prefers cheap settings: "High" used too much.

**Done** (commit 9057dec, pushed; tests pass): `docs/adding-quests.md` (instructions, with the `agy` command at the end) and `tools/check_quest.py` (checks numbers against LandSandBoat, with tests).

**Trial with `agy`,** on two quests we already had, hidden from it:
- Gemini Neon Low is the one to use: about 2 minutes and 60,000 to 75,000 tokens per quest, no mistakes found. Its harder quest (*Daughter of a Knight*) had help: the instructions then held an example with one step's answer. That example is general now, so this step was not tested fairly.
- Hydrogen Low put steps in the wrong order: a `not_item` test alone is true from the start. The checker catches that now.
- Neon High was stopped after 4 minutes without a file.
- `agy`'s own sandbox hides folders outside the project, the wiki copy too. Give them with `--add-dir`.
- Nothing from the trial was tested in the game.

**Since then:** Neon Low wrote missions 11 to 54, Bastok quests 8 to 13 and four *Her Memories* quests, six at a time, each in its own copy of the project. All files were read through and merged with a script; the 54 files took about 10% of the weekly Gemini limit. Checker and tests pass. Nothing was checked in the game.

**Answered:** `quests/fire-in-the-hole.json` is now Neon Low's version: protect Adelheid, as BG Wiki says.

**Next step:** The next work is `TASKS.md`, steps 16 and 17. The LandSandBoat checkout and five navigation meshes of the trial are in `/tmp/qc-lsb.1dGS/server` and `/tmp/qc-lsb.1dGS/nav`; gone after a restart, then clone them again as `docs/adding-quests.md` says.

## The app itself
**Goal:** a live quest guide the owner docks beside the game. Now: test it live with the first missions and quests of Wings of the Goddess.

**Done:** window, autoload, travel, and now missions 1 to 10 and Bastok's first seven quests (the owner asked for six; mission 8 needs the seventh). The app follows them in story order or shows the one chosen. Pushed in cc4e0ee. After that: links to BG Wiki, and walking routes from navigation meshes. Then: teleporters read from the game (add-on 0.3, installed). All 28 tests pass, and the window was looked at in demo mode at 330, 480 and 1500 pixels wide; live mode was not run again after this change. One later style fix (a wider Show list) was not looked at. The teleporter page was looked at with made-up data, and the waypoints and maws were read from the owner's real file. The owner restarts the app and types `//lua reload questcompass`.

**In progress:** nothing. `quests/roads.json` is computed from GPL-2.0 meshes; how that licence applies to it is not certain, and the owner chose to publish it. The owner is still making upscaled maps in another project and will say when they are done.

**Walking distances:** done for all 202 zones with a teleporter or zone line (`quests/walks.json`). `python3 -I tools/build_roads.py ~/.local/share/xi-navmeshes [zone ...]` takes about 35 seconds for everything.
- Lines to draw (`roads.json`) are made only for the 21 zones in `DRAWN`. The others show a dashed straight line. All zones would be a few MB: ask the owner first. For a new quest, add its zones to `DRAWN` and run the tool for those only.
- About a third of the pairs inside a zone have no way (they cost 10 minutes extra, `GAP`). Many are real: separate wings, arenas, Ru'Aun's islands. About 1 in 12 of them opened up when drops off ledges were allowed (counted before touching parts were joined); those are not listed one by one yet. Fix one with `JOINS` when the owner sees a wrong detour.
- Two places have no ground near them and keep the straight line: a spot in Aydeewa Subterrane and waypoint 301 in Cirdas Caverns.

**Next step:** the owner tests in-game, see `TASKS.md`, steps 1 to 3, 6 and 7. Ask what they saw: the right quest after a zone change, steps ticking off, moving on when one is finished. Fix wrong event numbers in `quests/*.json`; progress logic is in `questcompass/guide.py`, following the story in `questcompass/app.py` (`follow`).

**Not certain in the quest data:**
- Most battles after mission 10 are not in the emulator: their texts come only from BG Wiki, and the cutscene after winning is not certain.
- *The Truth Lies Hid*, step 4: the emulator plays the same event for a right and a wrong Elixir trade, so a wrong one ticks the step. The text says to use Undo tick.
- *Bonds of Mythril*, step 5: no event after winning is known, so the step stays until the player talks to Gentle Tiger.
- *Traitor in the Midst*, *Fork in the Road*, *Quelling the Storm* and *Homecoming Queen* have parts in any order, but a later step ticks off those before it. The texts say to keep the order shown.
- Castle Zvahl Keep [S]: no walking line over its teleporters (`PADS` in the tests).
- "Nation quests" was read as Bastok's; the owner has not confirmed it.
- Which of the two Grauberg [S] exits to Pashhow Marshlands [S] is best is unknown (J-3 was chosen, L-4 also exists).
- The step texts were rewritten in own words from the emulator's quest logic. Needed inventory space, exact trades, zone changes and game-day waits come from there and may differ in the real game.
- Battle advice, the answers for Gentle Tiger and the bulb's drop places come from search summaries of walkthroughs; the emulator has no battle for *Fire in the Hole*.
- WebSearch gives usable summaries of wiki pages that refuse direct reading.

**How travel decides:** time estimates plus penalties, constants at the top of `questcompass/travel.py`. `Travel.seconds` gives each walk: `quests/walks.json` between known places, else `Roads.length` in `questcompass/guide.py` along the lines, else a straight line. `tools/build_roads.py` makes both files in one run, about 35 seconds for all zones. The owner's wish: recommend quick teleports, and let the player mark each one as had or not had. Left out on purpose: Abyssea, Escha, Voidwatch, teleport earrings, exact Allied Notes prices.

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
- Walking routes: `tools/build_roads.py` reads LandSandBoat's navigation meshes (`xiNavmeshes`, Recast/Detour, one `.nav` per zone, 0.3 to 10 MB). It prints targets it can't reach. A new zone with a quest spot goes in `DRAWN`; a lift, or a drop you must take, goes in `JOINS`. Checked by computer: routes from random points are mostly within 10% of the shortest walk. About one in seven starts with a straight bit over unwalkable ground.

**Looking at the window without disturbing the desktop:** run `gnome-shell --headless --wayland-display=NAME --no-x11 --virtual-monitor 2560x1440` inside `dbus-run-session`, with its own `XDG_RUNTIME_DIR`, `XDG_CONFIG_HOME`, `XDG_STATE_HOME` and `XDG_CACHE_HOME`, start the app in it, and save the page with WebKit's `get_snapshot`. Wait about 2 seconds for the map image to load. The scripts used were temporary (`/tmp/qc-shot2.py`, `/tmp/qc-head2.*/run.sh`) and may be gone.

## Completed (2026-12-27)
- Fastest missing teleports route: `questcompass/collect.py`. `Collector.prepare` makes the travel times (up to half a second, on the main thread), `Order.best` finds the order (up to about 4 seconds with every kind missing, on another thread, see `Window.plan_tour`). Choices are kept per character under `tour` in the app's state. Page and bar: `showTour` and `drawTrip` in `ui/app.js`. All its buttons were clicked in demo mode. Without a position (title screen), `Window.start` uses `last` in the character's state, kept by `Window.remember_place`; it waits for a new progress file after a login, so one character's place is not saved for another.
- Waits for a new day: `wait` in the quest files, `DAYS`, `until`, `Guide.wait` and `Guide.ahead` in `questcompass/guide.py`, `WAITS` in `ui/app.js`. A game day is 3456 seconds, counted from midnight in Japan, 1 January 2002; that count was not compared with the game's clock. Looked at in demo mode at 360 and 1500 pixels; the mark for a real day was not, as no quest has one.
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
Follow `docs/adding-quests.md`; it also says how to start another agent for it.

Copy `quests/better-part-of-valor.json`, or `quests/cait-sith.json` for a mission. `order` is the place in the story, `requires` what comes first, `instead` other quests that make it unnecessary. A step can have `places` (any of these) or `from` (a target in another zone). In `places.json` a spot has `at` (map pixels) or `world` (game position, with `map` for a zone with more maps). Quest log bits: `log` is the packet type in Windower's `quest_mission_log`, `bit` the quest's number.

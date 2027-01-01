# Notes

What was found out and how things work, moved from `HANDOFF.md` on 2026-12-27, word for word. "Now", "Next step" and "Current State" below are as of that day; `HANDOFF.md` and `TASKS.md` say what is current.

**First start** (2026-12-27): `questcompass/setup.py` replaced `install.sh`; the app installs and updates the add-on itself. Lumoria's list of prefixes: `~/.var/app/net.windower.Lumoria/config/lumoria/prefixes.json`.

**Releases** (2026-12-27): every push is tested and packed by `.github/workflows/build.yml`; `main` replaces the `latest` release. After a push, check it with `gh run list --limit 1`.

## Stubs
2026-12-28. `tools/import_wiki.py SERVER rov soa adoulin` made one-step files (`"stub": true`) for the missions and quests without one: 36 Rhapsodies missions, 105 Adoulin missions, 97 Adoulin quests. `tools/build_wiki.py` adds their words; it rewrites the date in every file, so `git checkout` the unchanged ones. SERVER needs `scripts/missions/soa` too.
- 2026-12-28: `agy` replaced 117 of these (all 36 Rhapsodies, 81 Adoulin missions) with real steps. Steps in Empyreal Paradox, Desuetia and Reisenjima Sanctorium have no zone, so no route: these zones have no teleporter or zone line. The counts below are from the import.
- Places: 158 stubs have a spot, 52 only a zone (the route leads there, no point on the map), 28 nothing (15 Rhapsodies, 10 Adoulin missions, 3 quests). The importer takes what the walkthrough's first line (or the quest's "Start") names: a person or thing of that zone, the wiki's map square choosing between namesakes; the second line only after "enter" or "zone into". The wiki's lines were compared with the result once, by eye; not checked in the game.
- 2026-12-28: the same with `toau ahturhgan`: 48 Aht Urhgan missions and 70 quests (31 with only a zone, 26 with no place). Not imported: Lure of the Wildcat and the two Voidwatch ops (no number in this log on the server), Assaults. Their orders are 3000 and 4000, after Adoulin, so that "Next in the story" does not send a Wings player back; the sidebar lists ToAU first.
- Aht Urhgan's current mission is in log 128 at byte 20 (beside Wings at byte 24), its quests are logs 128 (current) and 192 (finished) (emulator). Finished missions are read from the number only. The last one, Eternal Mercenary (47), is where the game stays after the story and is never flagged finished (seen in the game 2026-12-29: current 47, log 216 has bits 0-46), so being on it counts as completed (`EPILOGUES`).
- `tools/check_quest.py` does not know ToAU or Adoulin yet: add them before writing those stubs for real.
- *Gone but Not Forgotten* was changed by hand: its barrel is behind the Sluice Gate, where no walking line reaches, so it points at the gate. Importing that file again would undo it.
- Not imported: *The Silent Forest* and *Winds of Eternity* (no number on the server), and Coalition assignments.
- Seekers of Adoulin's current mission is in log 65535 at byte 24, as number * 2 + 110 (emulator). Its quests are logs 240 (current) and 248 (finished). Not checked in the game.
- 2026-12-28: `crystalwar`: the other 78 Crystal War quests, order 7000, after everything else so nobody is sent back. New series of quests are matched to the server's log by their wiki page (`{{Quest Header}}`, `ALIASES` for different names), not by the wiki's lists, which are incomplete. Orders of new groups: 7000 and up.
- 2026-12-28: `acp amk asa`: 12, 15 and 15 missions, orders 8000, 8100, 8200. Their current mission is in log 65535 at byte 20, four bits each (ACP, AMK, ASA; emulator, `0x056_mission.h`); 0 is both "not started" and the first mission. Finished missions are read from the number only. The last mission of each ("Fin") stays current, so its end is never seen: it is marked "open" (`Guide`) and the whole story passes over it. What the game reports after it is not known.
- 2026-12-28: `tvr`: 46 missions of The Voracious Resurgence, order 8300 (no epilogue). The game reports it in port 0xFFFE of the quest log packet, which the emulator does not fill (`0x056_mission_tvr.cpp`: 0 none, 999 after the old missions), so the app never knows the current or finished one: all are "open", the player picks one under Show, and it does not move on by itself. Missing: the value's meaning, to be read in the game.
- 2026-12-28: `sandoria bastok windurst`: 20 missions each, orders 9000, 9100, 9200. The current one is in log 65535 at byte 4 and counts only for the nation at byte 0 (0 San d'Oria, 1 Bastok, 2 Windurst; 65535: none under way); finished ones are log 208, bit nation * 64 + number (emulator). The server numbers the parts of 2-3 in the other nations on their own; they count as 2-3. Other nations' missions are left out of "next" and of the sidebar's count. Not checked in the game.
- 2026-12-28: `sandoria-quests bastok-quests windurst-quests jeuno other outlands`: 82, 93, 90, 137, 66 and 54 quests, orders 10000 to 15000, logs 80/144, 88/152, 96/160, 104/168, 112/176, 120/184 (emulator, `quest_log.h`). Of pages "X (Bastok)", "X (Windurst)" the log's own is taken. The 20 *Unlocking a Myth* of the log share one page. No number or page: 8 *Mystery of ...*, *Unity Concord*, *The Sahagin's Key*, the repeat of *Divine Might*. Not checked in the game.
- A stub has no tests of its own: a mission moves on by the mission number, a quest by the log of finished quests. Items, waits and most prerequisites are only in the wiki's words; `requires` is the previous mission or quest.
- A stub without a place shows only BG Wiki's words: no heading or step list (`bare` in `Guide.view`). A finished stub keeps the words.
- 2026-12-28: Abyssea, 192 quests (`abyssea`), order 5000 to 5191: the 27 storyline quests, then the others by zone (Konschtat, Tahrongi, La Theine, Attohwa, Misareaux, Vunkerl, Altepa, Uleguerand, Grauberg), BG Wiki's fame level and name, each after the quest it requires (set by hand on 2026-12-29; importing doesn't move them). Its logs are 224 (current) and 232 (finished) (emulator, `src/map/enums/quest_log.h`). Until 2026-12-28 the app read 144 and 208, which are San d'Oria's and the nations' finished logs; importing `abyssea` again moves such stubs and keeps their spots. Not checked in the game. No teleporter or zone line leads into an Abyssea zone yet, so those steps have no route.
- 2026-12-28: `zilart cop`: 17 and 33 missions, orders 6000 and 6100, so that "Next in the story" does not send anyone back. Their current mission is in log 65535 at bytes 8 and 12, as the server's own number (emulator). The chapter titles of Chains of Promathia count as the mission after them; *The Last Verse* has no file. The wiki keeps many of these walkthroughs in layout tables, which `tools/build_wiki.py` unwraps for stubs only. Not checked in the game.
- 2026-12-28: the 17 Zilart and 33 CoP missions have real steps (Claude), from the server's scripts and BG Wiki; not checked in the game. Thin: the steps of 5-3 *Three Paths* come from the script, its wiki walkthrough is in tabs that the local copy leaves empty. Steps without a spot name only the zone; Stellar Fulcrum, Monarch Linn and Empyreal Paradox steps name the zone before them, as the app knows no way in. Unmapped or unreachable spots were left out (Cradle of Rebirth, Warmachine, a Spatial Displacement). `tools/build_wiki.py` also unwraps layout tables for `zilart` and `cop`.
- 2026-12-28: all series imported again on the PC (with the game), so stubs have spots and map squares. Zones that got their first spots are in `DRAWN`; NPCs no walking line reaches are in `ISLANDS` (`tests/test_guide.py`).
- 2026-12-28: the last `agy` run wrote 83 more. Its new spots were matched by name against the server's positions and the game's maps; those not found, or in zones without a teleporter or zone line (268, 269, 272, 276, 277, 284), were left out, so those steps name only the zone.
- 2026-12-29: the last 38 Adoulin quests. Spots in zones 269 and 272 and Hazy Runes on unknown maps (191, 193, 195, 204) were left out. Spots behind a fake wall or a Climbing wall are kept and listed in `ISLANDS` (`tests/test_guide.py`). A few spot labels name BG Wiki's map square, one off the game's.
- 2026-12-29: `agy` wrote the add-on, Voracious Resurgence, first six Bastok and 27 Abyssea files. Spots in zones without a teleporter or zone line were left out (Abyssea's are kept; they have no walking lines). ACP's scripts are empty, so their key items are unproven. The texts that copied ten or more words of BG Wiki in a row were reworded, lists of monsters aside.
- To write one for real, replace the file (same `order`) after `docs/adding-quests.md` and leave out `stub`. The script `run.sh` of the Rhapsodies trial finds the stub in its copy: tell the agent to replace it.
- `tools/check_quest.py` skips stubs. It knows the `zilart` and `cop` scripts.

## Resume here
Written 2026-12-27. The sidebar, the search field and the saved maps are all merged into `main`; no branches or pull requests are open. Tests pass (94).

**In progress:** the last 36 Rhapsodies missions, in another session: see the next section.

**Open:**
- The README screenshots in `docs/screenshots/` are of the demo: the game's own maps, XIPivot overlays off (see `DECISIONS.md`; a script can set `GameMaps.overlays` to return nothing). Take the whole window with `Gtk.WidgetPaintable`, and set `demo.TRIP` to one of its legs to choose the scene. Retaken 2026-12-28.
- The sidebar was not tried with the real game.

**Good to know:** with more than one session at work, make each change in its own git worktree and rebase it on `main` before merging; `TASKS.md` and `DECISIONS.md` are where conflicts come up.

## Now: the missions of Rhapsodies of Vana'diel
Written 2026-12-27. The owner asked: "now do the missions for Rhapsodies of Vanadiel with neon low too" (Gemini Neon Low through `agy`, as below).

**Done:** 58 of the 94 missions, 1-1 to 2-40, written by Neon Low, read through against the scripts and merged. Code: `SERIES` in `questcompass/guide.py` (where each log has its mission number), `following` (a chosen Rhapsodies mission is followed by the next one), the checker, and portals to Escha and Reisenjima in `tools/build_travel.py` (`PORTALS`). Tests and checker pass; three missions were looked at in a headless window at 480 and 1500 pixels. Nothing was checked in the game.

**2026-12-28: these 36 now have stubs (see "Stubs"); own words are still to be written.** Before that: The Gemini limit was reached on 2026-12-27 around 21:40 and resets around 01:36. A background job of that session waits for it and then writes 35 of them into `/tmp/qc-rov/jobs`; *Become Something More* (3-13) is there already, from the trial.

**Next step:** read them (`sh.py ID ...`), then `merge.py --write`, `finish.py`, `tidy.py`, add new zones to `DRAWN` and run `build_roads.py` for them, change 58 to 94 in `test_story_order`, run the checks. `finish.py` takes spots to leave out as `zone:name`: instances and zones without a map get the spot of their entrance.
- The scripts are in `/tmp/qc-rov/tools`, with a copy in `~/.local/share/qc-rov-tools` (they have fixed paths in `/tmp`). `run.sh ID` writes one mission. If `/tmp` is empty after a restart: clone the emulator again as `docs/adding-quests.md` says, run `plan.py`, then `run.sh` for the missions in `todo2.txt` and for `become-something-more`.

**Good to know:**
- After merging new missions, run `tools/build_wiki.py` for BG Wiki's words; it names the ones that need their lines picked in `LOCAL`. A test fails without them.
- BG Wiki's page is "Rhapsodies of Vanadiel Mission 2-14"; the list with what other expansions must have reached is "Category:Rhapsodies of Vanadiel Missions".
- The emulator has scripts for 1-1 to 2-25 only, without 2-8. The rest comes from the wiki alone; a step without a known event has `"done": []` and waits for a tick by hand or for a later step.
- Mission numbers go from 0 to 226 with gaps, so a mission is current from its number up to the next one's (`next`, computed). The game sends the number + 108 at byte 28 of log 65535; it fits the owner's real progress. 0 means not started. There are no "completed" bits. What it becomes after the last mission is not known, so 3-35 may never show as finished.
- Mission names are no links (`page` in the file leaves them out), because "Sin" or "Banished" are ordinary words.
- The portal in Reisenjima counts as one way: where it leads back to is not in the data. Eschan Portals are left out, so the walking line to Portal #15 in Escha - Ru'Aun (2-35, 2-36) is not a real way; the text explains the portals.
- 2-7 sends the player to Bastok. The emulator also lets them skip that at the Imperial Whitegate; BG Wiki says only after all Aht Urhgan missions.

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

**In progress:** nothing. `quests/roads.json` is computed from GPL-2.0 meshes; how that licence applies to it is not certain, and the owner chose to publish it. The upscaled maps of `ffxi-maps-upscaled` are a XIPivot overlay, so the app shows them without extra code.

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
- Walking routes: `tools/build_roads.py` reads LandSandBoat's navigation meshes (`xiNavmeshes`, Recast/Detour, one `.nav` per zone, 0.3 to 10 MB). It prints targets it can't reach. A new zone with a quest spot goes in `DRAWN`; a lift, or a drop you must take, goes in `JOINS`. Checked by computer: routes from random points are mostly within 10% of the shortest walk. About one in seven starts with a straight bit over unwalkable ground. The lines cross without a shared point, so `Roads` cuts them where they cross on the same floor when it loads them (`joined`).

**Looking at the window without disturbing the desktop:** run `gnome-shell --headless --wayland-display=NAME --no-x11 --virtual-monitor 2560x1440` inside `dbus-run-session`, with its own `XDG_RUNTIME_DIR`, `XDG_CONFIG_HOME`, `XDG_STATE_HOME` and `XDG_CACHE_HOME`, start the app in it, and save the page with WebKit's `get_snapshot`. Wait about 2 seconds for the map image to load. The scripts used were temporary (`/tmp/qc-shot2.py`, `/tmp/qc-head2.*/run.sh`) and may be gone.

## Completed (2026-12-27)
- Saved maps: `SavedMaps` and `OfflineMaps` in `questcompass/gamemaps.py`; `saving`, `open_saved` and `look_for_game` in `questcompass/app.py`. On by default, `save_maps` in the app's state. Kept in `~/.local/share/quest-compass/maps`, with the zone table and copies of the add-on's last two files (written on a new zone and on closing). Every map of a visited zone is saved on another thread. Without the game's folder only the last zone and the spawn maps can be seen: there is no list of saved maps. The search (branch `search`, another session's) shows maps of any zone and could fill that gap.
- Search: `questcompass/search.py` finds (`find`) and shows (`show`) names, `openFind` and `showPlace` in `ui/app.js` draw them; the map window is the one of the spawn maps. The page sends `search`, `look` and `go`. A place is a spot named `kind:name:number`, which `Guide.spot` understands. Made on branch `search` in `.claude/worktrees/search`. `tools/build_search.py` makes `quests/search.json` in about 5 seconds. About a tenth of the monsters' places in six dungeons tried have no known map: those get a route to the zone only. Looked at in demo mode at 330, 900, 1250 and 1500 pixels, not with the real game.
- Sidebar: `EXPANSIONS` and `Guide.expansions` in `questcompass/guide.py`, `drawSide` in `ui/app.js`: the sidebar's button and the list beside it (`#games`). The choice is kept per character as `expansion` in the app's state. A quest from a log that is not in `EXPANSIONS` stops the app: add its log there. The button shows the short name. Looked at in demo mode, with the real Rhapsodies missions only at 1500 pixels.
- Fastest missing teleports route: `questcompass/collect.py`. `Collector.prepare` makes the travel times (up to half a second, on the main thread), `Order.best` finds the order (up to about 4 seconds with every kind missing, on another thread, see `Window.plan_tour`). Choices are kept per character under `tour` in the app's state. Page and bar: `showTour` and `drawTrip` in `ui/app.js`. All its buttons were clicked in demo mode. Without a position (title screen), `Window.start` uses `last` in the character's state, kept by `Window.remember_place`; it waits for a new progress file after a login, so one character's place is not saved for another. Without `last`, `prepare` gets no start and begins at the menus of home points and survival guides; the page says so (`anywhere`).
- Vana'diel's time and waits for a new day: `wait` in the quest files, `DAYS`, `day_part`, `until`, `vana_time`, `Guide.wait`, `Guide.ahead` and `Guide.time_waits` (start of each wait, kept per character as `waits` in the app's state) in `questcompass/guide.py`, `WAITS` and the clock in the bottom bar in `ui/app.js`. A game day is 3456 seconds, counted from midnight in Japan, 1 January 2002. The clock shows only `HH:MM` and stays visible on every page and while the game is offline; while the game runs, the add-on's `time` (from `windower.ffxi.get_info()`, minutes into the game day) corrects it through `set_game_clock`; differences up to 2 game minutes are ignored. The last correction stays until the app closes. Not compared in the game. Waits were looked at in demo mode at 360 and 1500 pixels; the mark for a real day was not, as no quest has one.
- Places by floor: `quests/travel.json` has heights (`z`, `to_z`, and the last two numbers of a zone line); `Guide.map_of` asks the ground for the map, once per place, and tries `LIFT` yalms higher when there is no ground. Checked against BG Wiki's page Survival Guide: the 35 guides with a known map in zones with more maps all have the wiki's square. Looked at in a headless window in Tavnazian Safehold at 330, 480 and 1500 pixels. `walks.json` and `roads.json` were not made again: no position changed.
- Map by floor: `questcompass/floors.py` reads the ground (block kind 0x1C) of a zone file, `GameMaps.floor` gives the map, `Window.update` keeps the last one when it is unknown. The number is in the flags at byte 164 of a piece's place: bits 3-5, and bits 26-27 above those; 0 mostly means no map. The numbers were compared with the map table for all 92 zones with more maps, and the ground was drawn over the three maps of Tavnazian Safehold: it fits. The window itself was not looked at after this change.
- First version, built from a mock-up the owner approved: add-on, window, map reader, one quest (*Better Part of Valor*), demo and tests.
- Installed on the owner's machine: add-on in Windower, app menu entry. It loads at every game start, through `init.txt` (backup next to it: `init.txt.bak-questcompass`).
- The mock-up (`quest-compass-mockup.html`, `work/`) is local only, listed in `.git/info/exclude`: it holds game images.
- Claim warning: `Travel.claimable` in `questcompass/travel.py` picks the teleporters, `Guide.claims` words them, `drawClaims` in `ui/app.js` shows them. Looked at in demo mode at 330, 480 and 1500 pixels. Its Route button sends `claim`; `Guide.claim_spot` makes the teleporter a spot and `Guide.to_claim` ends the route once it is claimed. Both buttons were clicked in demo mode at 480 pixels, Route also at 330 and 1500.
- Routes from links: `Guide.destinations` in `questcompass/guide.py` makes the list. A spot counts when its label starts with a name in `wiki.py`; an item needs a line under `sources` in `places.json`.

- Stops and regions in routes: worded in `Guide.travel` (survival guides and home points as a menu path, `MENU_PATH`), regions under `regions` in `quests/travel.json` (made by `tools/build_travel.py`, which now also needs `src/map/utils` of the server). Checked against the owner's real progress file and in a browser at 330 and 1126 pixels, not in the app's own window.
- Tooltip at "Do you have ...?": texts under `CHECK` in `questcompass/travel.py`, shown by `help` in `ui/app.js`. Looked at in demo mode at 330, 480 and 1500 pixels (the demo asks about Retrace at ticks 345 to 360); the other texts were not looked at in the window.
- Warp Ring: `read_warp` in the add-on reads the next use from the item's extdata (bytes 5 to 8, seconds since 2002-01-01 in Japan) into `warps`; `Travel.warp` picks what to warp with, `Travel.cooldown` and `Guide.warp_wait` word the wait while the item cools down. Layout from Windower's `libs/extdata.lua`; the start of the count is 18000 seconds later than in that library, which other add-ons add themselves. Not checked against a real cooldown.
- Undo tick: `Guide.undo` in `questcompass/guide.py`; `undone` in the app's state lists, per quest, the steps whose tick by the game was taken back. Clicked in demo mode at 360 and 1500 pixels wide.

## Current State
- All tests pass. Demo (with the teleporter page and its buttons), and before the travel update also live mode (with files written by the real add-on code in a stand-in for Windower) and the setup page were checked in a headless GNOME Shell, from 330 to 1500 pixels wide.
- Not tested: anything in the real game, and docking on the owner's desktop.
- 627 of 661 map entries match an image file; the other 34 were not looked into.

## Making a quest file
Follow `docs/adding-quests.md`; it also says how to start another agent for it.

Copy `quests/better-part-of-valor.json`, or `quests/cait-sith.json` for a mission. `order` is the place in the story, `requires` what comes first. A step can have `places` (any of these) or `from` (a target in another zone). In `places.json` a spot has `at` (map pixels) or `world` (game position, with `map` for a zone with more maps). Quest log bits: `log` is the packet type in Windower's `quest_mission_log`, `bit` the quest's number.

## The bottom bar
`stats` in `questcompass/guide.py`, `drawBar` in `ui/app.js`: jobs and bag in the bar, gil, EXP and story progress in `#profilestats` on the Character page. The four character pages share the sidebar's person icon and the tabs `#tabs`, which `openPage` moves under the page's header. The add-on sends `gil` and `bag` (used, size) every 10 seconds and `exp` (have, needed for the next level) from incoming packet 0x061: main job at byte 13, EXP at 17, needed at 19 (counted from 1). Not checked in the game, nor that the game sends it again after every EXP gain. `exp` is left out while its job is not the main job.

## Character, bags and equipment
Add-on 0.8 writes `profile.json` and `items.json` every 10 seconds when changed; `questcompass/profile.py` turns them into the three pages, with names from Windower's `res/`. The owner checked the pages in the game on 2026-12-28 and reported no problems.
- From `get_player()`: jobs, job points, merits, skills. From packets: 0x061 (title, rank, home point, item level, Unity, master and exemplar points), 0x01B byte 0x6D on (master level per job), 0x063 order 2 (merit and limit points), 0x00A byte 0xA0 (play time: the emulator calls it `PlayTime`, Windower's library calls it an Abyssea time stamp, so the app drops values over 30 years), 0x112 part 1 (finished records 1024 to 2047).
- Trust Ascension: slots 2 to 4 open with records 1093 to 1095, their levels rise with 1102, 1103, 1109, 1110 and 1116 (`res/roe_objectives.lua`, BG Wiki *Celestite*). No known packet says which celestite is equipped.
- Item icons: `questcompass/items.py`. Records of 0x1400 bytes, every byte turned right by five bits; at 0x280 the size, a type byte, a 16 byte name, then a bitmap header, 256 colours (BGRA, 128 is solid) and 32x32 pixels, bottom up. Which file holds which ids is in `FILES`.

- Expansion banners: `questcompass/banners.py`. DXT3 pictures in menu files, found by their 16 byte name followed by the bitmap header; `ex1us`, `ex2us` and `ex5us` hold strips of 48 rows (other languages have their own files). Half alpha is solid. No banner found for The Voracious Resurgence. The page asks for `banner/<expansion>.png`.

## Upgrades page
`questcompass/upgrades.py` (no GUI), `showUpgrades` in `ui/app.js`. The plan it was built after is in the git history (`docs/upgrades-plan.md`).
- Sources: quest logs (which quest is done), key items (mounts, maps, limit, job and master breaker), `items.json` (bag sizes), `profile.json` (jobs, skills, merits, trusts, spells). A locked job has level 0 in `jobs` (seen in the owner's file).
- Storage: BG Wiki *Inventory 101* and *Mog Locker*. The inventory's size wins over the quest log, as a Goblin Stew 880 also does a part. The Mog Safe's size is often not sent; then the finished quests count. Mog Safe 2 needs all three flower quests. The locker has no size once the lease ran out.
- Weapon skills: the 14 quests of BG Wiki *Category:WSNM*. Merit, relic, mythic, empyrean and ambuscade ones are left out.
- Skill caps: `skills.json` (LandSandBoat `data/skills.yaml`, branch `base`), of main and support job at the levels in effect, plus 2 per merit level and 1 per master level (main job). Automaton skills are left out. Not compared with the game's menu.
- Spells: Windower's `res/spells.lua`: `levels` is job to level, a number over 99 is job points spent; `unlearnable` ones are left out. Some listed ones may still be out of reach.
- Links without a sure page go through `Special:Search`, which jumps to the page when it exists.
- A short name is not linked inside a longer one: `tools/build_longer.py` lists the BG Wiki titles and NPC and monster names that hold a link name and appear in the texts (`questcompass/longer.json`), and both matchers pass over them whole. Left linked: a possessive ("Amchuchu's Laboratory"), a title before the name ("Lady Lilith"), "+1" items, and "Tenshodo H.Q.".

## Currencies
The quest logs (0x056) are sent only on a zone change, so the add-on keeps them in `data/logs-<character>.txt` with the Records of Eminence and merit points; `progress.json` has `kept` while some still come from that file. Zoning: 0x00B (zone out) until 0x01D with byte 5 = 1 (all bags in); not checked in the game.

Dangers on the map: `Search.dangers`, the levels and places of `quests/search.json` and its `notorious` list (`notorious` in `tools/build_search.py`: BG Wiki's category or `Class=NM`; added to the existing file without a new server checkout).

Story doors: `entrances` in `quests/places.json`, opened through `Guide.entered`; `Travel.open` holds those usable now. After changing one, run `tools/build_roads.py` for both zones.

Incoming packets 0x113 (Currencies, 252 bytes) and 0x118 (Currencies 2, 160 bytes), sent when the menu is opened. The add-on writes them as hex to `progress.json` (`currencies`: menu number to [Unix time, packet]) and keeps them in `data/currencies-<character>.txt`. `questcompass/currencies.json` says where each amount stands; make it again with `tools/build_currencies.py FOLDER-OF-WINDOWER` after a Windower update. The amounts matched the game. Not checked: whether the game sends these packets at other times.

## Windows
- `controller.py` holds what the window does; its docstring lists what a window must give it. All of it runs on one thread: GTK's main loop on Linux, the worker in `win.py` on Windows.
- The page is the same. `server.py` adds `ui/windows.js` before `app.js`: it gives `window.webkit.messageHandlers.compass`, the toasts, links to the browser and the "above others" setting. `ui/setup.html` is the first start.
- The game's folder comes from `SOFTWARE\PlayOnline{US,EU,}\InstallFolder`, value `0001` (32-bit view). Windower can be anywhere: the player chooses it, a few usual places are offered.
- `quest-compass.exe.config` allows loading downloaded .NET files; without it pythonnet fails on an unzipped download.
- Notifications are `ScheduledToastNotification`s set through Windows PowerShell; the script gets its texts in environment variables.
- `tools/check_windows.py` runs on Windows only: the build uploads its reports and screenshots as the artifact `windows-check`.
- `tools/fake_game.py FOLDER` makes a made-up game and Windower for the demo and the tests.

## Ring bonus warning

The add-on writes `bonus` to `progress.json`: which of the status effects 249 (Dedication, experience points) and 579 (Commitment, capacity points) you have, from `get_player().buffs`. `Controller.watch_bonus` warns when one has been missing for 10 seconds while you play (the game may send effects late after a zone change), also when it ran out with the app closed. Not checked in the game: whether any zone takes the effect away for a while, which would warn wrongly.

## Cutscene length
- `questcompass/cutscenes.py`, shown as `length` in `Guide.view` for a step whose `done` has an `event`. Read from the player's game while running; no game text is kept.
- Files, by number in VTABLE/FTABLE: a zone's scripts are 5820 + zone (from zone 256: 84735 + zone), its English dialog 6420 + zone (85335 + zone). Dialog: a length word, then XOR 0x80 an offset table and the strings.
- Script file: count, block sizes, then per actor its number, tag count, tag starts, tag (event) numbers, constants, code size, code. An operand with bit 0x8000 is a constant, else a variable.
- Instruction lengths and meanings: atom0s/XiEvents (`OpCodes/*.md`, read 2026-12-30, data of 2022). `LENGTHS` has them; an unknown one ends that path.
- Followed: both sides of every branch, calls, and other actors' parts (0x27 to 0x29, the last byte is the index of the actor's tag). Text: 0x1D, 0x2B, 0x48, 0x49, 0xB0 and the question of 0x24, each line counted once.
- So the number is all a scene can say: more than one play shows where answers or earlier progress pick the lines. 387 of the 405 event numbers in the tests had dialog. The estimate is the words at 200 a minute (or your speed, `questcompass/pace.py`) plus the pauses of instruction 0x1C (60 ticks a second, the actor that waits longest).
- A step may name a `cutscene` ("zone:number") that isn't a test. `tools/build_cutscenes.py SERVER` fills it in where the script leaves one answer (2026-12-30: 284 steps in 254 quests, 240 of them the last step; 278 have dialog). Later the same day, with stubs and the scripts of the other quest logs: 406 more steps in 402 quests (395 have dialog). A stub's one step stands for the whole quest, so its time is shown as "in one of the cutscenes of this quest"; run the tool again after stubs get real steps. Not checked in the game.
- Camera and animation waits can be read too (both forms, since 2027-01-01). Instruction 0x45 loads a scheduler: file 30704 + its number (300 and up: +25937; 600 and up: +39643), name in bytes 11-14; 0x55 waits for it. Its length seems to be the word at byte 28 of that type 7 chunk, in 60ths of a second (a guess, not measured). 8645 of 8659 such waits in the quests' cutscenes resolved; of 2088 scenes with 50+ words the median adds 2 s, one in ten 18 s or more. Summed over branches, and dialog may run during a move, so it can overstate. Waits for an actor's own animation (0x53) are not read. Other load and wait pairs: 0x62/0xA0 5012, 0x9F/0xA2 51183, 0xBB/0xBC 56685, 0xC5/0xC6 67355.
- Abyssea has quest scripts for 71 quests. Their drops and shared code give items the quest script doesn't name, so `tools/check_quest.py` reports those as LOOK. Run it again after importing or writing quests.

## In-game map test
`prototypes/qcmap/` is a test add-on of its own, not packed with the app: it shows the game's map in the game with a square highlighted, to see if the app could live in-game. Copy the folder to Windower's `addons`, `//lua load qcmap`, `//qcm H-7`. Tried on 2026-12-30 with a stand-in for Windower only: all 627 maps of one game folder, with XIPivot overlays, came out the same as the app's. The owner tried it in the game the same day and it works: Windower loads the upscaled 2048-pixel map (DDS), the square and the position dot are in the right place, about 33 ms per map. Other add-ons' text is drawn over it. The game's own 512-pixel BMP was not seen there. It doesn't pick the map by floor (`//qcm next` does).

It is now `companion/`, which is to take over as much of this app as possible; `prototypes/qcmap/` is left as it was tried.

- Map grid: on the game's map images (51 measured, 2027-01-01) the grid lines are centred at 16.5 + 32n of 512, not 16 + 32n. Squares are placed there (`guide.square`, `links.square`), then moved by what is read from the picture shown (`gamemaps.grid_shift`, `map.shift` in the add-on): XIPivot packs differ. Remapster's `remapster-maps` has them at 16 + 32n (all 622 files), its older `Remapster` pack as the game; a few maps of XIVision and ffxi-maps-upscaled have them at 15.5, across or down.

# HANDOFF.md
Renamed to Vana'Suite (2027-01-02): repo `vana-suite`, package `vanasuite/`, app add-on `addon/vanasuitelink`, in-game add-on `ingame/vanasuite` (2.0.0), releases `vanasuite-v…`. Older lines below use the old names. The old project folder name is a symlink. The `agy` server's `repo/` needs `git pull` before a run; jobs written before it use `questcompass/` paths.
Written 2027-01-02. How things work: `docs/notes.md`. Older work: "Recently Completed" in `TASKS.md`.

## Completed
- Companion 1.7.1 and the app: items that can be listed on the Auction House lead to an Auction Counter when no NPC sells them; NPC items have "Auction House instead" (`tools/build_shops.py` on a sparse LandSandBoat clone with `data` and `scripts`, then `companion/tools/build_data.py`). Tests, and the trip bar in a browser; not seen in the app's window or the game.
- Companion 1.5.11 and the app: FastCS advice in the own words of `distant-beliefs`, `kipdrix-the-faithful`, `moon-reading` and `traitor-in-the-midst` (steps 3, 4), so they get the Unload button; the app no longer hides it with BG Wiki's words on. The buttons need FastCS in Windower's `addons` folder; the owner's does not have it. Tests; not seen in the window or the game.
- Companion 1.6.0 and the app: click a square to mark it (three colours), double-click to place your own marker with a route (`mark_square`, `place_marker` in `questcompass/controller.py`; `lib/marks.lua`). Tests, and the app's page in a browser with the demo; not seen in the app's window or the game.
- Companion 1.5.9 and the app: marked squares follow the grid lines of the map pack in use, read from each map picture (`docs/notes.md`, "Map grid"). Checked on every map of the owner's packs and in tests; not seen in the window or the game.
- Companion 1.5.6 and the app: a short name is not linked inside a longer one (`tools/build_longer.py`, `questcompass/longer.json`; run it after adding quests). Tests; not seen in the window or the game.
- Companion 1.5.8 and the app: a route is no longer reused from a nearby start, where a walk to a teleporter could differ a lot (the start as it is in the cache key, `travel.py`, `lib/travel.lua`). An uncached search is about 12 ms in Lua, over 4 ms frames, now on every plan while you move. Tests; not tried in the game.
- Companion 1.5.7 and the app: gear sets ask for `Arc. Braccae +4` and `Plun. Poulaines +4`, the game's names; BG Wiki's sets still use the old ones (`RENAMED` in `companion/tools/build_gearsets.py`). Tests; not tried in the game.
- App: a value of the wrong type in the add-on's files is left out where they are read (`questcompass/shapes.py`: name a new key's shape there to have it checked). Tests; not seen in the window.
- Companion 1.5.5: Settings always shows Reset read speed, as the app does; it was hidden when no timed cutscene was inside the limits (`lib/pages.lua`). Test; not tried in the game.
- App and Companion 1.5.4: the teleports route takes a new order that is less than a second quicker (`questcompass/collect.py`, `lib/collect.lua`). Tests; not tried in the game.
- The app's inventory page: blue border and a list for items that sell for a lot, priced by FFXIAH's medians for a chosen server (`questcompass/prices.py`), off until chosen. Looked at in a browser with demo data; a real read of Asura worked (10,726 items, 64 s). Not seen in the app's window.
- Same page: "only what sells once a day", and "Items to sell or drop" (`upgrades.junk`; `junk.json` from `tools/build_junk.py SERVER`, where SERVER is `sql/` and `scripts/` copied out of the `landsandboat/server` image with `podman cp`).
- App: the gathering spots stay, faint, on the last map after logout (`questcompass/controller.py`). Test; not seen in the window.
- App: a character switch or a new session no longer keeps the step you were reading ahead, the map you picked or the travel option you chose (`questcompass/controller.py`). Tests; not tried in the game.
- Companion 1.5.3: a timed cutscene is no longer lost when you zone or log out before its words are counted (`lib/pace.lua`). Tests; not tried in the game.
- Companion 1.5.2: a missing mob list no longer crashes the gathering point scan (`lib/scan.lua`). Tests; not tried in the game.
- Companion 1.5.1: the talk overlay follows who you talk to; it kept the first NPC while the status stayed 4 (`lib/talk.lua`). Tests; not tried in the game.
- Companion 1.4.1 and the app: no key items at all no longer ticks a `not_key_item` step (`questcompass/guide.py`, `lib/story.lua`). Holding progress while zoning was already in. Not tried in the game.
- App add-on 0.23: loaded during a cutscene, it keeps the `progress.json` it finds for the same character until the scene ends. Not tried in the game.
- App add-on 0.22: the command allowlists (`COMMAND` in `questcompass/controller.py`, `allowed` in `questcompass.lua`) take only Superwarp travel lines and FastCS. Not tried in the game.
- Small gaps between the two forms ported both ways (app add-on 0.21, companion 1.3.5): among others, progress held while zoning in the in-game add-on, the finished quest's words, step notes and links there; campaign monsters, a locked zone's reason and "The whole story" in the app. Larger ones are under "To port" in `TASKS.md`. Not tried in the game.
- The add-on's three styles as a setting in the app, and the map above the step's text (`ui/skins.css`). Looked at in demo mode at narrow and wide sizes, not beside the game; not seen on Windows.
- Add-on 1.3.6: the optional-step hold is skipped while another nation is followed (`hold` in `questcompass/guide.py`, `story.current` in `lib/story.lua`). Not seen in the window or the game.
- The app's inventory page lists stacks in more than one bag (`split` in `questcompass/profile.py`). Looked at in a browser with demo bags; not in the app's window or the game.
- Add-on 1.3.3: the wait-ahead line leaves out other nations' Wings of the Goddess quests (`story.after` in `lib/story.lua`). Not seen in the game.
- Other nations' Wings of the Goddess quests are left out of the app's next quest, list, counts and wait-ahead line (`other_campaign` in `questcompass/guide.py`). Not seen in the window.
- Items not to sell: red border on the app's inventory page and advice on the bag to gather them in (`gather` in `questcompass/upgrades.py` and `lib/upgrades.lua`; the add-on shows it on Upgrades, companion 1.3.4). Looked at in a browser with demo bags; not in the app's window or the game.
- Walking time moved into the goal's label on the map (app, companion 1.3.1). Add-on label not looked at in the game.
- Countdown on timed steps and the square under the mouse on maps (app, add-on 0.20, companion 1.3.0). Not tried in the game.
- Same-zone teleports and mounted travel times (app, add-on 1.2.7; `shortcuts` in `questcompass/travel.py` and `lib/travel.lua`). Not seen in the window or the game.
- Walking time (ETA) under the map, mounted or on foot (app, add-on 1.2.6; `eta` in `questcompass/guide.py` and `lib/route.lua`). The owner's Beaucedine walk matched. Add-on line not looked at in the game. Travel times for ways still count running only.
- Reading speed can be typed in Settings, and two switches count what is below 50 or above 400 words a minute (app, add-on 1.2.5). Not tried in the game: typing the number in the add-on.
- Cutscenes slower than 50 words a minute no longer count towards reading speed (add-on 1.2.3, app). Animation waits now count in the estimates (add-on 1.2.4, app; `docs/notes.md`, "Cutscene length"). Not checked in the game: time a long, animation-heavy scene to check the unit.
- Command buttons in the app (add-on 0.18): Copy, or Send to the game when the player switches it on (`COMMAND` in `questcompass/controller.py`, `allowed` in `questcompass.lua`). The owner confirmed it works in the game; they still want it tested hard (see `TASKS.md`).
- Proof of Valor (app add-on 0.17, in-game add-on 1.2.0 to 1.2.2): where you have the items people take (`needs` under a step's `talk`), the signature total read from chat (`tally`), and the people in walking order (quizzes, single signatures, trades; shortest route within each group, not nearest-next). Files: `quests/proof-of-valor.json`, `questcompass/guide.py`, `ui/`, `addon/questcompass/`, `companion/questcompanion/`.
- Map squares now sit on the grid lines when zoomed in (add-on 1.2.1).

## Current State
- All committed and pushed; tests pass. Release `companion-v1.6.0` is out.
- The installed app (`~/.local/opt/quest-compass`) and the in-game add-on in Windower's `addons` folder are up to date. The owner still has to restart the app and `//lua reload questcompass` / `questcompanion`.
- Not tried in the game: all of the above (above all the signature chat line as `incoming text` gives it, and whether an NPC stays targeted while you answer), and most features ported on 2026-12-31 and 2027-01-01 (see `TASKS.md`). Not seen in the app's own window.
- Traced cliff: the Stone Monument and the exit at (-104, -428) in Sauromugue Champaign [S] have no walking way, in both forms (`ISLANDS`).

## Where things are
- The owner's standing yes: a GitHub release for each new add-on version.
- Windower (`Windower4/`) and the game are below the `drive_c` named in `~/.config/vana-suite/config.json`.
- Test server: `~/Documents/Projects/ffxi/lsb-test-server/server.sh start|stop|status|logs <name>|gm <character>`; Windower profile "Test server".
- The owner's in-game check list for the add-on: `companion/TESTING.local.md` (not committed).
- The GitHub fork `Lua` stays: it carries the open now-playing pull request. Windower pull request 2626 is closed.
- Updating the installed copy: `tools/build_release.sh FOLDER`, keep the old one aside (`cp -a`), unpack over it with `unzip` (Python's `zipfile` drops the executable bit), `test -x` the launcher. Once the new version is in place, delete every old copy in `~/.local/opt/` (the one set aside too): the owner's standing rule.
- With more than one session at work, use a git worktree per change and rebase on `main`.

## `agy` queue
- Small-scripts container, `/root/quest-compass-agy`; all finished jobs collected. 780 stubs left, 36 of them Abyssea side quests. Start a run only after the owner approves; `git pull` in its `repo/` first. `agy usage` is in `/root/.local/bin` (needs `SSH_CONNECTION`, as in `tools/run_side.py`).
- Abyssea side quests: `systemd-run --unit=qc-agy-abyssea --collect /usr/bin/python3 /root/quest-compass-agy/tools/run_side.py abyssea-side` (log `abyssea-side.log`). The rest: unit `qc-agy-chain`, `tools/chain.py`.
- Collecting: copy `repo/` and only the written `jobs/<id>/` into a new empty folder FETCHED, run `python3 -I ~/.local/share/qc-agy-queue/merge.py FETCHED PROJECT --write`, set map squares of new spots (`squares.py` there), `tools/build_wiki.py` (it rewrites every date in `bg-wiki/`: `git restore` the other files), `tools/build_roads.py` (new zones in `DRAWN`), `tools/check_quest.py SERVER`, tests. Reword step texts sharing ten words in a row with `bg-wiki/` (`copied.py QUEST...`).

## Next Step
The owner checks Proof of Valor in the game; fix what is wrong in `quests/proof-of-valor.json`, `questcompass/guide.py` or `companion/questcompanion/questcompanion.lua`.
Then: the Upgrades page check (step 43 in `TASKS.md`) and the owner's other in-game checks there.

## CI
- 2027-01-01: the Python tests also run on every push and pull request with the shared workflow (`.github/workflows/test.yml`), beside `build.yml`.

# HANDOFF.md
Written 2026-12-31. How things work and what was found out: `docs/notes.md` (look up the part you need).

## Merged (2026-12-31)
- `quest-companion` is now `companion/` here, the repository and folder are `ffxi-quest-compass`, paths below naming `../quest-companion` or `source/` mean `companion/` and the top level.
- Porting is done: steps 4 and 5 (2027-01-01, app add-on 0.16) finished the list under "To port to the app" in `TASKS.md`. Neither was tried in the game or in the app's window. The owner has to restart the app and `//lua reload questcompass`, then check: a finished step stays during its cutscene; green squares on a mining step; the Warp Ring bar after zoning with it on; a timed cutscene counted under Settings.
- A zoomed map shows your square and the squares in view, app and add-on 1.0.4. Not tried in the game or in the app's window.
- The owner's next check for the add-on: try it in the game.
- The owner's standing yes: publish a GitHub release for each new version.
- The GitHub fork `Lua` stays: it carries the open now-playing pull request. The local `../windower-lua` clone was removed.
- 1.0.2 is not tried in the game, so neither is Windower's `sqlite3` with it (`tests/sqlite3.lua` stands in for it).
- One test failure seen once, while another session was editing the settings switches ("no text: Warn on new day when waiting"); not seen in 12 more runs.
- Not tried in the game either: 0.50, 0.57 and newer (the owner's list in `companion/TESTING.local.md`, not committed).
- Test server: `~/Documents/Projects/ffxi/lsb-test-server/server.sh start|stop|status|logs <name>|gm <character>`; Windower profile "Test server".
- Windower (`Windower4/`) and the game are below the `drive_c` named in `~/.config/quest-compass/config.json`.

## Completed
- Proof of Valor (2027-01-01): item lines per person (`needs`) and the signature count from chat (`tally`), app (add-on 0.17) and in-game add-on 1.2.0. Not tried in the game: the chat line as `incoming text` gives it, above all.
- Fixed (2027-01-01): marked map squares sat half a map pixel off the grid lines when zoomed in (app and add-on 1.2.1). Not seen in the app's window or in the game.
- Fixed (2027-01-01): a long "Who to talk to" list pushed the map off the window; Route worked but showed nothing. The list and the step are now capped and scroll (`ui/style.css`). Seen in the built-in browser with made-up rows, not in the app's window.
- Who to talk to (a step's `talk`, Proof of Valor so far), app (add-on 0.15) and in-game add-on 1.1.0: a route to each person, and their answers on screen while you talk to them (`lib/talk.lua`, `drawTalk` in `ui/app.js`). Not tried in the game: whether the NPC stays targeted during the conversation and the status is 4 there.
- Add-on 1.0.5 and the app: only one of an exclusive quest pair is asked for, and quests the game never completes no longer hold up the story (`instead`, `open` in `quests/`). From Chronicle's forum and issues. Not tried in the game.
- The Log page (quests under way, Records of Eminence; add-on 0.14), Go back after any link, and the Upgrades page's "Don't sell" lists and map sellers, ported from `../quest-companion` (step 3 of 5). Not tried in the game or in the app's window; the demo was clicked through in a browser at 800 and 1280 pixels.
- Item lines per bag, the way to an item's seller with Go back, and Extra step icons, ported from `../quest-companion` (step 2 of 5). 284 tests pass. Not tried in the game or in the app's window; the demo's page seen in headless Firefox at 420 and 1280 pixels. `tools/build_shops.py` (moved to the shared tools) was not run again: no server checkout here; `shops.json` is unchanged.
- Data patches ported from `../quest-companion` (step 1 of 5): `questcompass/patches.py`, optional steps, game hours, Bring lines. 191 tests pass. Not tried in the game or in the app's window; page seen in headless Firefox at 420 and 1280 pixels. Open: with the traced cliff the Stone Monument and the exit at (-104, -428) in Sauromugue Champaign [S] have no walking way, in the add-on too (`ISLANDS`).
- 32 Abyssea side quests got real steps (`agy`): `quests/`, `quests/places.json`, `bg-wiki/`, `questcompass/wiki.py`, `tools/build_wiki.py`, and walking lines for zone 119 (`tools/build_roads.py`, `quests/roads.json`, `walks.json`). `tools/build_cutscenes.py` found no new numbers in them.
- Before that: routes turn where walkable lines cross, the reading time of a step's cutscene (`questcompass/cutscenes.py`, `docs/notes.md` "Cutscene length"), Warp Ring and Cudgel cooldown under the ways. Older work: "Recently Completed" in `TASKS.md`.

## Active again (2026-12-31)
Maintained again, beside `companion/` (see `AGENTS.md`). The add-on's quest data, shared code and tests since the split are copied in. Its features were ported by 2027-01-01. The notes below are from 2026-12-30. Windower pull request 2626 is closed.

## Current State
- Everything is committed and pushed.
- Installed copy updated on 2027-01-01 with the Proof of Valor checks (add-on 0.17); the owner still has to restart the app and `//lua reload questcompass`.
- The cooldown line was seen in a browser only, not in the app's window or against a real cooldown.
- Not checked in the game: 110 Abyssea side quests (`agy`, not read through either; some texts name the square next to the one on the map), the San d'Oria and Windurst nation quests (the two Castle Oztroja [S] Iron Grilles show as H-7, the step text says E-7 and G-9), the travel times for a second teleport.
- Not seen in the app's own window: the Upgrades and Guides pages, "View map", the sidebar check marks. The new-day notification fix is not seen with a real wait.
- Windower pull request open: https://github.com/Windower/Lua/pull/2626 (add-on 0.12, see `docs/windower-submission.md`; local branch in `~/Documents/Projects/ffxi/windower-lua`).
- `agy` queue (small-scripts container, `/root/quest-compass-agy`): all finished jobs collected. 780 stubs left, 36 of them Abyssea side quests (the run of 2026-12-30 ended at the weekly Gemini limit after 32 of 68). Start a run only after the owner approves; `git pull` in its `repo/` first. The weekly Gemini limit resets 2026-12-30 19:04 UTC (`agy usage`, `/root/.local/bin`, needs `SSH_CONNECTION` set as in `tools/run_side.py`). Abyssea side quests: `systemd-run --unit=qc-agy-abyssea --collect /usr/bin/python3 /root/quest-compass-agy/tools/run_side.py abyssea-side` (log `abyssea-side.log`). Everything else: unit `qc-agy-chain`, `tools/chain.py`.
- Abyssea has scripts for only 71 quests, and its zones have no walking lines (not in `NAMES` of `tools/build_roads.py`).
- Updating the installed copy: `tools/build_release.sh FOLDER`, keep the old one aside (`cp -a`), unpack over it with `unzip` (Python's `zipfile` drops the executable bit), `test -x` the launcher, ask the owner to restart the app.
- With more than one session at work, use a git worktree per change and rebase on `main`.

## Next Step
**The owner's check of the Upgrades page in the game** (step 43 in `TASKS.md`); fix what is wrong in `questcompass/upgrades.py`, `ui/app.js` or `addon/questcompass/questcompass.lua`.

Then:
1. After an approved `agy` run: copy `repo/` and only the written `jobs/<id>/` into a new empty folder FETCHED, run `python3 -I ~/.local/share/qc-agy-queue/merge.py FETCHED PROJECT --write`, set map squares of new spots from the game's maps (`squares.py` there helps), `tools/build_wiki.py` (it rewrites every date in `bg-wiki/`: `git restore` the other files), `tools/build_roads.py` (new zones in `DRAWN`), `tools/check_quest.py SERVER`, tests. Reword step texts that share ten words in a row with `bg-wiki/` (`copied.py QUEST...`).
2. The owner's other in-game checks in `TASKS.md`; step 23 waits for the owner (menu pages of regions).

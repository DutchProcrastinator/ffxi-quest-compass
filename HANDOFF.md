# HANDOFF.md

## Completed (2026-12-31)
Reviewed the 0.86 fixes and the 0.87 import. 0.88/0.89: repeated names removed from `source/quests/places.json` (test `source/tests/test_places.py`),
four wiki links restored, `source/tools/queue/merge.py` builds on the project's files, `check_quest.py` accepts `count`.

## Current State
- 0.93: "In inventory" / "In storage" checkboxes on the Upgrades page filter both Don't sell lists. Copied to Windower's folder, not tried in the game.
- 0.92: "Don't sell" is two sections, quests/missions and upgrades, split by the wiki table's type (`build_uses.py`). Copied to Windower's folder, not tried in the game.
- 0.91: Upgrades page, "Don't sell" (`tools/build_uses.py` writes `questcompanion/bg-wiki/uses.lua` from the wiki dump; `build_data.py` keeps it). Not tried in the game.
- 0.90: "Keep the ..." reminders after quests whose item reward is needed later (`KEEP` in `tools/build_data.py`, from BG Wiki's usage tables). Not tried in the game.
- Add-on and Python tests pass at 0.89; not tried in the game, not copied to Windower's folder. `merge.py` change not tried on a real import.

**Goal (owner, 2026-12-30):** real steps for all stubs, in `quest-companion` only (`quest-compass` is outdated; never write there). All runs on the small-scripts container. Abyssea first, then the main missions from the start of the game, then other quests. Let `agy` run until the weekly Gemini limit is spent (resets 2027-01-06 19:04 UTC). Since 2026-12-31 (owner): both writers run unattended overnight; collect when the owner is up, no 15-minute checks.
**State at 2026-12-31 00:05 UTC:** version 0.87 holds everything written so far; 351 stubs left. Timers `qc-agy-order.timer` and `qc-claude-order.timer` (second Claude login, `-j 4`) start the writers every half hour (:20 and :50) until the end of 2026-12-31 UTC; a start at a spent limit writes nothing. Both can work together: `agy` takes the queue from the front, Claude from the end. Limits reset 02:40 (Claude) and 02:49 UTC (`agy`). Nothing imported from this run yet.

- 2026-12-31 09:11 UTC: full `bg-wiki/` copies per job had used all the container's inodes. Jobs now copy only their own wiki file (`copy_repo` in `run_order.py`); identical copies were deleted, differing ones kept. 170 stubs were left to write, about 1,600 inodes each (`df -i /`). Timers recreated.
- 2026-12-31 09:55 UTC (owner): spare agy's weekly limit. agy's timer and run are stopped (don't restart them). 24 stubs were left for Claude, whose session resets 13:20 UTC; `qc-claude-order.timer` runs until the end of 2026-12-31 UTC. Unfinished agy folders are in `jobs-stopped/` (don't import).
- Status: `systemctl list-timers "qc-*"`, `grep -c ": written" order.log claude.log`, `tail` of both; written jobs are in `jobs/` and `jobs-claude/` (import both).
- Before importing, if no more runs are wanted: `systemctl stop qc-agy-order.timer qc-claude-order.timer`.
- Other sessions may be editing this checkout (`git status` first); only the collecting session edits `source/quests` and `questcompanion/db`.
- Still unchecked in the game: 0.50, 0.57 and newer (`TASKS.md`).
- Test server: `~/Documents/Projects/ffxi/lsb-test-server/server.sh start|stop|status|logs <name>|gm <character>`; Windower profile "Test server".
- Windower (`Windower4/`) and the game are below the `drive_c` named in `~/.config/quest-compass/config.json`.

## Next Step
Check both writers (status above), then import: `source/tools/queue/merge.py`, `source/tools/queue/run_claude.py`, `TASKS.md`.

**Import** (`source/` unless said):
1. Into a new empty folder FETCHED: the container's `repo/` (without `.git`) as `repo/`, and each written job of `jobs/` as `jobs/<id>/` (only `quests/<id>.json`, `quests/places.json`, `questcompass/wiki.py`, `tools/build_wiki.py` are needed).
2. `python3 -I tools/queue/merge.py FETCHED . --write` (skips non-stubs), then `python3 -B tools/queue/squares.py`.
   Then cut travel advice from the new step texts (jobs written before 2026-12-31 may have it; rule in `docs/adding-quests.md`, "Texts").
3. Add `LOCAL` lines it reports missing (`tools/build_wiki.py --lines QUEST`), then `python3 -B tools/build_wiki.py <new quests>` (names only, so other dates stay).
4. `python3 -I tools/build_roads.py ~/.local/share/xi-navmeshes <zones with new spots that are in NAMES>`; add zones with a way in but no lines to `DRAWN` (mesh files are named after the zone, e.g. `Valley_of_Sorrows.nav`).
5. Checker: tar `quests tools questcompass bg-wiki` to a temp folder on the container, `python3 -B tools/check_quest.py /root/quest-compass-agy/server <new quests>`.
6. Reword what `python3 -B tools/queue/copied.py <new quests>` lists.
7. `python3 -B -m unittest discover tests` (needs about 2 min): missing item names go in `TERMS` (`questcompass/wiki.py`); spots no line reaches go in `ISLANDS` (`tests/test_guide.py`) after checking their position.
8. At the root: `python3 -B tools/build_data.py`, `git checkout questcompanion/db/locks.lua`, raise `_addon.version`, `luajit tests/test_addon.lua`, update docs, commit, push, copy `questcompanion/.` to Windower's `addons/questcompanion/`.
9. **Cleanup (owner, 2026-12-31):** once all quests are written, imported, pushed **and verified to be good** (import steps 5-8 pass on all of them; the owner approved the deletion on those terms), free the container's inodes: stop `qc-agy-order.timer` and `qc-claude-order.timer`, then delete `/root/quest-compass-agy` (about 15 GB, 1.9 million inodes; `jobs/` and `jobs-claude/` are nearly all of it). Deleting can't be undone: check no stubs are left first, and keep the other services' files.

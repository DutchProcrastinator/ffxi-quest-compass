# HANDOFF.md

## Resume here
**Goal** (the owner): learn from Windower's rejection of https://github.com/Windower/Lua/pull/2629 and improve the add-on. Publish a GitHub release for each new version (the owner's standing yes). Never open or change a Windower pull request unasked. Commit and push small verified changes (AGENTS.md).

**Done:** 1.0.1, the Superwarp and FastCS buttons can be switched off. 1.0.2, data in `questcompanion/guide.db` and `bg-wiki/words.db` (`lib/db.lua`, `tools/database.py`; the test stands in for Windower's `sqlite3` with `tests/sqlite3.lua`). Not tried in the game.

**Next:** the owner tries 1.0.2 in the game: the window, a quest's steps, the map and route, search, Upgrades.

## Completed (2026-12-31)
0.98 to 0.99.1: preparation for 1.0 (crash-safe saving, two bugs, licence and readme in the add-on folder, `tools/build_release.py`, `docs/windower-submission.md`). Not tried in the game.

## Current State
- Add-on tests pass at 1.0; source tests last run at 0.99.11 (`source/` unchanged since). No known bugs.
- Not tried in the game: 0.50, 0.57 and newer (the owner's list in `TESTING.local.md`, not committed).
- The unused-event, no-test and no-server-script `LOOK` lines were not read one by one. Spots no walking line reaches are in `ISLANDS` (`source/tests/test_guide.py`), why not looked into.
- Server checkout for `check_quest.py`: the small-scripts container's `/root/quest-compass-stubs/server` (2026-12-26); copy its `data` and `scripts` here to check map squares too. It is older than `check_quest.py` expects: it has no `data/items.yaml` (for a run, one was made in the copy from `scripts/enum/item.lua`).
- The `agy` writers are done. `quest-compass` is outdated: never write there. `merge.py`'s last change is not tried on a real import.
- Other sessions may be editing this checkout (`git status` first).
- Test server: `~/Documents/Projects/ffxi/lsb-test-server/server.sh start|stop|status|logs <name>|gm <character>`; Windower profile "Test server".
- Windower (`Windower4/`) and the game are below the `drive_c` named in `~/.config/quest-compass/config.json`.

## Next Step
See "Resume here". In-game checks that turn something up: fix it in `source/quests/*.json` and `source/quests/places.json`.

**Import** (`source/` unless said):
1. Into a new empty folder FETCHED: the container's `repo/` (without `.git`) as `repo/`, and each written job of `jobs/` as `jobs/<id>/` (only `quests/<id>.json`, `quests/places.json`, `questcompass/wiki.py`, `tools/build_wiki.py` are needed).
2. `python3 -I tools/queue/merge.py FETCHED . --write` (skips non-stubs), then `python3 -B tools/queue/squares.py`.
   Then cut travel advice from the new step texts (jobs written before 2026-12-31 may have it; rule in `docs/adding-quests.md`, "Texts").
3. Add `LOCAL` lines it reports missing (`tools/build_wiki.py --lines QUEST`), then `python3 -B tools/build_wiki.py <new quests>` (names only, so other dates stay).
4. `python3 -I tools/build_roads.py ~/.local/share/xi-navmeshes <zones with new spots that are in NAMES>`; add zones with a way in but no lines to `DRAWN` (mesh files are named after the zone, e.g. `Valley_of_Sorrows.nav`).
5. Checker (`<server>` = the checkout named above): tar `quests tools questcompass bg-wiki` to a temp folder on the container, `python3 -B tools/check_quest.py <server> <new quests>`.
6. Reword what `python3 -B tools/queue/copied.py <new quests>` lists.
7. `python3 -B -m unittest discover tests` (needs about 2 min): missing item names go in `TERMS` (`questcompass/wiki.py`); spots no line reaches go in `ISLANDS` (`tests/test_guide.py`) after checking their position.
8. At the root: `python3 -B tools/build_data.py`, raise `_addon.version`, `luajit tests/test_addon.lua`, update docs, commit, push, copy `questcompanion/.` to Windower's `addons/questcompanion/`.

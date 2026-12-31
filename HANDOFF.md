# HANDOFF.md

## Completed (2026-12-31)
0.96, pushed and copied to Windower: read the checker's `ERROR` lines for the 0.94 quests (the 31 left are its limits) and fixed what its `LOOK` lines turned up: missing `requires` on 8 quests, 3 spots' square or map (`source/quests/`), two checker bugs (`source/tools/check_quest.py`). Before that: 0.94 wrote the last stubs, so none are left.

0.97: removed "Not checked in the game yet." from the quests' text; the README's Limits says only a small part was tried.

## Current State
- Add-on and Python tests pass at 0.97; nothing uncommitted. No known bugs.
- Not tried in the game: 0.50, 0.57 and newer (`TASKS.md`).
- The unused-event, no-test and no-server-script `LOOK` lines were not read one by one. Spots no walking line reaches are in `ISLANDS` (`source/tests/test_guide.py`), why not looked into.
- Server checkout for `check_quest.py`: the small-scripts container's `/root/quest-compass-stubs/server` (2026-12-26); copy its `data` and `scripts` here to check map squares too.
- The `agy` writers are done. `quest-compass` is outdated: never write there. `merge.py`'s last change is not tried on a real import.
- Other sessions may be editing this checkout (`git status` first).
- Test server: `~/Documents/Projects/ffxi/lsb-test-server/server.sh start|stop|status|logs <name>|gm <character>`; Windower profile "Test server".
- Windower (`Windower4/`) and the game are below the `drive_c` named in `~/.config/quest-compass/config.json`.

## Next Step
Try the new quests and the 0.96 fixes in the game (`TASKS.md`); fix what is off in `source/quests/*.json` and `source/quests/places.json`.

**Import** (`source/` unless said):
1. Into a new empty folder FETCHED: the container's `repo/` (without `.git`) as `repo/`, and each written job of `jobs/` as `jobs/<id>/` (only `quests/<id>.json`, `quests/places.json`, `questcompass/wiki.py`, `tools/build_wiki.py` are needed).
2. `python3 -I tools/queue/merge.py FETCHED . --write` (skips non-stubs), then `python3 -B tools/queue/squares.py`.
   Then cut travel advice from the new step texts (jobs written before 2026-12-31 may have it; rule in `docs/adding-quests.md`, "Texts").
3. Add `LOCAL` lines it reports missing (`tools/build_wiki.py --lines QUEST`), then `python3 -B tools/build_wiki.py <new quests>` (names only, so other dates stay).
4. `python3 -I tools/build_roads.py ~/.local/share/xi-navmeshes <zones with new spots that are in NAMES>`; add zones with a way in but no lines to `DRAWN` (mesh files are named after the zone, e.g. `Valley_of_Sorrows.nav`).
5. Checker (`<server>` = the checkout named above): tar `quests tools questcompass bg-wiki` to a temp folder on the container, `python3 -B tools/check_quest.py <server> <new quests>`.
6. Reword what `python3 -B tools/queue/copied.py <new quests>` lists.
7. `python3 -B -m unittest discover tests` (needs about 2 min): missing item names go in `TERMS` (`questcompass/wiki.py`); spots no line reaches go in `ISLANDS` (`tests/test_guide.py`) after checking their position.
8. At the root: `python3 -B tools/build_data.py`, `git checkout questcompanion/db/locks.lua`, raise `_addon.version`, `luajit tests/test_addon.lua`, update docs, commit, push, copy `questcompanion/.` to Windower's `addons/questcompanion/`.

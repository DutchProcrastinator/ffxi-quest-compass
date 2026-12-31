# HANDOFF.md

## Completed (2026-12-31)
0.94: every stub is written and imported (351 quests; 97 by `agy`, 254 by Claude). No stubs are left. Python and add-on tests pass; not tried in the game.

## Current State
- 0.96: the checker's `ERROR` lines for the 0.94 quests were read: the 31 left are its limits (other scripts give the event or item, job-offset items, a `???` that moves). Fixed from its `LOOK` lines: missing `requires` on 8 quests, 3 spots' square or map. The event, no-test and no-script `LOOK` lines were not read one by one. A full server checkout (2026-12-26) is on the container in `/root/quest-compass-stubs/server`.
- 0.95: impossibly fast cutscene times are no longer counted in your reading speed (the saved file gives 137 words a minute, so step 7 of Bonds That Never Die is about 4 min). Copied to Windower's folder, not tried in the game.
- 0.94: the last 351 quests. New spots no walking line reaches are in `ISLANDS` (`tests/test_guide.py`), why not looked into.
- 0.93: "In inventory" / "In storage" checkboxes on the Upgrades page filter both Don't sell lists. Copied to Windower's folder, not tried in the game.
- 0.92: "Don't sell" is two sections, quests/missions and upgrades, split by the wiki table's type (`build_uses.py`). Copied to Windower's folder, not tried in the game.
- 0.91: Upgrades page, "Don't sell" (`tools/build_uses.py` writes `questcompanion/bg-wiki/uses.lua` from the wiki dump; `build_data.py` keeps it). Not tried in the game.
- 0.90: "Keep the ..." reminders after quests whose item reward is needed later (`KEEP` in `tools/build_data.py`, from BG Wiki's usage tables). Not tried in the game.
- Add-on and Python tests pass at 0.89; not tried in the game, not copied to Windower's folder. `merge.py` change not tried on a real import.

**Goal (owner, 2026-12-30):** real steps for all stubs, in `quest-companion` only (`quest-compass` is outdated; never write there). All runs on the small-scripts container. Abyssea first, then the main missions from the start of the game, then other quests. Let `agy` run until the weekly Gemini limit is spent (resets 2027-01-06 19:04 UTC). Since 2026-12-31 (owner): both writers run unattended overnight; collect when the owner is up, no 15-minute checks.
The writers are done. The container's `/root/quest-compass-agy` was deleted on 2026-12-31 (owner), with its server checkout: point `check_quest.py` at the one named above (copy its `data` and `scripts`).

- Other sessions may be editing this checkout (`git status` first); only the collecting session edits `source/quests` and `questcompanion/db`.
- Still unchecked in the game: 0.50, 0.57 and newer (`TASKS.md`).
- Test server: `~/Documents/Projects/ffxi/lsb-test-server/server.sh start|stop|status|logs <name>|gm <character>`; Windower profile "Test server".
- Windower (`Windower4/`) and the game are below the `drive_c` named in `~/.config/quest-compass/config.json`.

## Next Step
Try the new quests in the game (`TASKS.md`).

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

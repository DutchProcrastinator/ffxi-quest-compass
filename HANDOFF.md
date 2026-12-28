# HANDOFF.md
Written 2026-12-28. How things work and what was found out: `docs/notes.md` (look up the part you need).

## Completed
- Settings moved from the header bar menu to a page behind a cog in the sidebar (`ecb21ad`: `questcompass/app.py`, `ui/`, `README.md`, `DECISIONS.md`). Pushed, installed copy updated; the running app needs a restart.
- Task 29, first part: stubs for Rise of the Zilart, Chains of Promathia, Treasures of Aht Urhgan, Rhapsodies, Seekers of Adoulin and Abyssea (`docs/notes.md`, "Stubs").

## Current State
- 111 tests passed at `ecb21ad`. Settings page looked at in demo mode at 420 and 1440 pixels; "Choose game folder…" was not clicked. Stubs not checked in the game.
- The Gemini job for Rhapsodies 2-41 to 3-35 (`/tmp/qc-rov`) did not run after the limit reset, as far as seen at 00:45 on 2026-12-28.
- The README screenshots in `docs/screenshots/` lack the sidebar and the search field.
- With more than one session at work, make each change in its own git worktree and rebase it on `main`.

## The `agy` queue on the small-scripts container (retrieve it)
Started 2026-12-28 02:02 CET: Gemini Neon Low (`gemini-4-neon-low`) writes real steps for the 36 Rhapsodies and then the 202 Adoulin stubs, three at a time, in one 5-hour window. It stops at the quota and does not restart by itself. The owner asked for RoV and SoA only.
- Where: `/root/quest-compass-agy/` there (`tools/run.py`, `queue.log`, `jobs/<quest>/` = a copy of the project per quest, `jobs/<quest>.json` = the report; `repo/` = the base, `24cd3c7`: don't pull before merging). A copy of the script: `~/.local/share/qc-agy-queue/run.py`. Running: `systemctl is-active qc-agy-queue`. To go on after the quota resets: `systemd-run --unit=qc-agy-queue --collect --working-directory=/root/quest-compass-agy /usr/bin/python3 -B tools/run.py`.
- Retrieving: read each finished job (`jobs/<quest>/quests/<quest>.json` without `"stub"`) and its report, then merge its quest file, `bg-wiki/<quest>.json`, new spots in `places.json`, and `TERMS`, `PAGES`, `LOCAL` in `questcompass/wiki.py`, against `repo/`. The earlier `merge.py`, `finish.py`, `tidy.py` in `~/.local/share/qc-rov-tools` do most of it (fixed paths, adapt them). Then `tools/build_roads.py`, `tools/check_quest.py` here (the container has no game, so map squares and `map` numbers were not checked) and the tests.

## Task 29 (all quests and missions as stubs, own descriptions later with `agy`)
- Open question, asked and not answered: next the three nations' missions, or routes into the Abyssea zones (no teleporter or zone line leads there, so those steps show no route)?
- Also left: ACP, AMK, ASA, The Voracious Resurgence, town, outland and other-area quests, the other Crystal War quests.
- To add a series: `tools/import_wiki.py SERVER <series>` (new series: add to it, to `SERIES`/`EXPANSIONS` in `questcompass/guide.py` and to the counts in `tests/test_guide.py`), then `tools/build_wiki.py` (stops at an unknown template; rewrites every date, so `git checkout` files where only that changed), then `tools/build_roads.py ~/.local/share/xi-navmeshes <zones>` for new spots (new zones go in `DRAWN`; a zone without teleporter or zone line can't have spots).
- The LandSandBoat checkout was `/tmp/qc-soa.zla5/server`; `/tmp` may be gone, then clone again.

## Installed copy
The owner runs the app from `~/.local/opt/quest-compass`, a release package. After a change they should see: `tools/build_release.sh FOLDER`, unpack over it (keep the old one aside), ask them to restart the app.

## Next Step
Step 22: does `windower.ffxi.get_info()` give the game's time and day?
Files: `addon/questcompass/questcompass.lua` (`position`), `questcompass/guide.py` (`until`).

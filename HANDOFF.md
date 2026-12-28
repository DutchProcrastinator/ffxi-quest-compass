# HANDOFF.md
Written 2026-12-28. How things work and what was found out: `docs/notes.md` (look up the part you need).

## Completed
- Settings moved from the header bar menu to a page behind a cog in the sidebar (`ecb21ad`: `questcompass/app.py`, `ui/`, `README.md`, `DECISIONS.md`). Pushed, installed copy updated; the running app needs a restart.
- Task 29, first part: stubs for Rise of the Zilart, Chains of Promathia, Treasures of Aht Urhgan, Rhapsodies, Seekers of Adoulin and Abyssea (`docs/notes.md`, "Stubs").

## Current State
- 2026-12-28: Zilart and CoP missions split into real steps (`docs/notes.md`, "Stubs"); tests passed, not looked at in the window, installed copy not updated. `tools/check_quest.py` reports 3 older name errors in Adoulin files.
- 111 tests passed at `ecb21ad`. Settings page looked at in demo mode at 420 and 1440 pixels; "Choose game folder…" was not clicked. Stubs not checked in the game.
- The Gemini job for Rhapsodies 2-41 to 3-35 (`/tmp/qc-rov`) did not run after the limit reset, as far as seen at 00:45 on 2026-12-28.
- The README screenshots in `docs/screenshots/` lack the sidebar and the search field.
- With more than one session at work, make each change in its own git worktree and rebase it on `main`.

## The `agy` queue on the small-scripts container (retrieve it)
`gemini-4-neon-low` writes real steps for the Rhapsodies and Adoulin stubs, three at a time, until the quota; it does not restart by itself. The owner asked for RoV and SoA only.
- First run merged on 2026-12-28: 117 of 238 (all 36 Rhapsodies, 81 Adoulin missions). Second run for the other 121 started 10:48 CET that day and was stopped early: 108 of the 117 merged ones are a single step. A look on 2026-12-28 (wiki actions of 44 skimmed, 10 read) found most of those right; likely too short: `life-on-the-frontier`, `arciela-appears-again`, `budding-prospects`, `courier-catastrophe` (not fixed; a rerun skips them, they are no longer stubs). The prompt and `docs/adding-quests.md` (also in `repo/` there) now tell `agy` to split steps itself ("How many steps"), not tried yet. Ask the owner before starting it again.
- Third run started 2026-12-28 11:20 CET, asked by the owner: 106 stubs left, with the splitting rule. Not collected. Check the step counts when retrieving.
- Where: `/root/quest-compass-agy/` there (`tools/run.py`, `queue.log`, `jobs/<quest>/` = a copy of the project per quest, `jobs/<quest>.json` = the report; `repo/` = the base, `24cd3c7`: don't pull it). A copy of the script: `~/.local/share/qc-agy-queue/run.py`. Running: `systemctl is-active qc-agy-queue`. To go on after the quota resets: `systemd-run --unit=qc-agy-queue --collect --working-directory=/root/quest-compass-agy /usr/bin/python3 -B tools/run.py`.
- Retrieving: fetch `repo/` and the finished jobs, then `~/.local/share/qc-agy-queue/merge.py FETCHED PROJECT [--write]` (only jobs not merged yet), `tools/build_wiki.py` (`git checkout` files where only the date changed), `tools/build_roads.py` for zones with new spots (new zones go in `DRAWN`), `tools/check_quest.py` and the tests. Jobs may invent spots in instance zones (36, 290, 293): take `zone` and `spot` out of those steps.
- Merged quests are not checked in the game; their texts were not read through. The container has no game, so map squares and `map` numbers were not checked.

## Task 29 (all quests and missions as stubs, own descriptions later with `agy`)
- Open question, asked and not answered: next the three nations' missions, or routes into the Abyssea zones (no teleporter or zone line leads there, so those steps show no route)?
- Also left: ACP, AMK, ASA, The Voracious Resurgence, town, outland and other-area quests, the other Crystal War quests.
- To add a series: `tools/import_wiki.py SERVER <series>` (new series: add to it, to `SERIES`/`EXPANSIONS` in `questcompass/guide.py` and to the counts in `tests/test_guide.py`), then `tools/build_wiki.py` (stops at an unknown template; rewrites every date, so `git checkout` files where only that changed), then `tools/build_roads.py ~/.local/share/xi-navmeshes <zones>` for new spots (new zones go in `DRAWN`; a zone without teleporter or zone line can't have spots).
- The LandSandBoat checkout was `/tmp/qc-soa.zla5/server`; `/tmp` may be gone, then clone again.

## Installed copy
The owner runs the app from `~/.local/opt/quest-compass`, a release package. After a change they should see: `tools/build_release.sh FOLDER`, unpack over it with `unzip` (keep the old one aside; Python's `zipfile` drops the launcher's executable bit and the app then won't start), check `test -x ~/.local/opt/quest-compass/quest-compass`, ask them to restart the app.

## Next Step
Step 22: does `windower.ffxi.get_info()` give the game's time and day?
Files: `addon/questcompass/questcompass.lua` (`position`), `questcompass/guide.py` (`until`).

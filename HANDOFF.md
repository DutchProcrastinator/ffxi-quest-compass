# HANDOFF.md
Written 2026-12-28. How things work and what was found out: `docs/notes.md` (look up the part you need).

## Completed
- Bar at the bottom of the window (`f10738f`: add-on 0.5 with `gil`, `bag`, `exp`; `questcompass/guide.py` `stats`; `ui/`). 118 tests, add-on and JS checks passed; looked at in demo mode at 330, 480 and 1440 pixels. In-game check: step 37.
- Expansions in the sidebar in order of release (`4a4ce05`); settings behind a cog in the sidebar (`ecb21ad`).
- Zilart and CoP missions split into real steps, four short Adoulin missions split by hand (`2948118`). Not looked at in the window or the game.
- Stubs for Zilart, CoP, Aht Urhgan, Rhapsodies, Adoulin and Abyssea.

## Current State
- Git: clean apart from this handoff. No known bugs; merged stubs and split missions are not checked in the game.
- `tools/check_quest.py` reports 3 older name errors in Adoulin files.
- Installed copy (`~/.local/opt/quest-compass`) may lack the mission splits. To update: `tools/build_release.sh FOLDER`, unpack over it with `unzip` (keep the old one aside; Python's `zipfile` drops the executable bit), `test -x` the launcher, ask the owner to restart the app.
- With more than one session at work, use a git worktree per change and rebase on `main`.
- README screenshots lack the sidebar and search field.

## Jobs on the small-scripts container (both still running at wrap-up, not collected)
**`agy` queue** (`qc-agy-queue`, third run since 11:20 CET, 106 stubs, Rhapsodies and Adoulin only):
- In `/root/quest-compass-agy/`: `queue.log`, `jobs/<quest>/` and `.json` report; `repo/` is the base (`24cd3c7`, don't pull it). It stops at the quota; ask the owner before starting again: `systemd-run --unit=qc-agy-queue --collect --working-directory=/root/quest-compass-agy /usr/bin/python3 -B tools/run.py`.
- Collect: fetch `repo/` and finished jobs, `~/.local/share/qc-agy-queue/merge.py FETCHED PROJECT [--write]`, then `tools/build_wiki.py` (`git checkout` files where only the date changed), `tools/build_roads.py` (new zones go in `DRAWN`), `tools/check_quest.py`, tests.
- Check step counts against the wiki (splitting rule untested). Drop `zone` and `spot` from steps in instance zones (36, 290, 293). The container has no game, so map squares are unchecked.

**Stubs job** (`qc-stubs`, headless `claude` from `4a4ce05`: all missions and quests still missing):
- In `/root/quest-compass-stubs/`: `REPORT.md`, `repo/` (nothing pushed), `run.log`. After a usage limit: `systemd-run --unit=qc-stubs --collect -p ProtectSystem=strict -p ReadWritePaths=/root -p PrivateTmp=yes -p Environment=HOME=/root /root/quest-compass-stubs/run.sh`.
- Collect: `git fetch` its `repo` (branch `main`) over SSH, review, rebase on `main`; delete the new stubs and spots and re-import here with the game (command in `REPORT.md`); then `tools/build_wiki.py`, `tools/build_roads.py`, tests, `luajit` and `node` checks, a look in demo mode.

## Task 29 notes
- Add a series: `tools/import_wiki.py SERVER <series>` (new one: also `SERIES`/`EXPANSIONS` in `questcompass/guide.py`, counts in `tests/test_guide.py`). LandSandBoat checkout: `/tmp/qc-soa.zla5/server`, clone again if gone.
- Open: no route into the Abyssea zones.

## Next Step
When the owner asks, collect the two jobs above. Files: `quests/`, `quests/places.json`, `questcompass/guide.py`.
Otherwise step 22 (does `windower.ffxi.get_info()` give game time and day?): `addon/questcompass/questcompass.lua`, `questcompass/guide.py` (`until`).

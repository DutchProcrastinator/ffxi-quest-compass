# HANDOFF.md
Written 2026-12-28. How things work and what was found out: `docs/notes.md` (look up the part you need).

## Completed
- Collected both jobs of the small-scripts container: stubs for all quests and missions, imported again with the game, and `agy`'s 83 further Adoulin quests (spots verified or left out). Tests, add-on and JS checks passed; not looked at in the window or the game.
- Bar at the bottom of the window (`f10738f`, add-on 0.5). In-game check: step 37.
- Zilart and CoP missions split into real steps.

## Current State
- No known bugs; new stubs and quests are not checked in the game.
- `tools/check_quest.py` reports 3 older name errors in Adoulin files.
- Installed copy (`~/.local/opt/quest-compass`) does not have the new quests. To update: `tools/build_release.sh FOLDER`, unpack over it with `unzip` (keep the old one aside; Python's `zipfile` drops the executable bit), `test -x` the launcher, ask the owner to restart the app.
- With more than one session at work, use a git worktree per change and rebase on `main`.
- README screenshots lack the sidebar and search field.

## The `agy` queue on the small-scripts container
- Collected. 38 Adoulin quests are left: it stopped at the Gemini quota. Ask the owner before starting again: `systemd-run --unit=qc-agy-queue --collect --working-directory=/root/quest-compass-agy /usr/bin/python3 -B tools/run.py` (in `/root/quest-compass-agy/`; `repo/` is the base, `24cd3c7`).
- Collect: fetch `repo/` and the written jobs only (a job whose file is still a stub was not written), `~/.local/share/qc-agy-queue/merge.py FETCHED PROJECT --write`, fix its `NO-SPOT` names, check new spots against the server and the game's maps (`Import.things`, `Import.locate` in `tools/import_wiki.py`), then `tools/build_wiki.py`, `tools/build_roads.py`, `tools/check_quest.py`, tests.
- The stubs job (`/root/quest-compass-stubs/`) is finished and merged.

## Next Step
Step 22: does `windower.ffxi.get_info()` give the game's time and day? Files: `addon/questcompass/questcompass.lua`, `questcompass/guide.py` (`until`).

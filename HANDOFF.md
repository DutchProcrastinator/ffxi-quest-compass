# HANDOFF.md
Written 2026-12-29. How things work and what was found out: `docs/notes.md` (look up the part you need).

## Completed
- The goal's label on the map now keeps off the route and the player arrow, and is slightly see-through (`ui/app.js`, `ui/style.css`). Placement checked with a script, not looked at on screen; tests passed before the rebase onto the Windows commits.
- Windows version (`questcompass/win.py`; `docs/notes.md`, Windows). Tested by the build on a Windows machine with a made-up game, not beside the real one.
- Noted as task 34: warn when a ring's buff runs out (not started).

## Current State
- No failing tests or known bugs; new stubs, quests, the two story doors and the travel card are not checked in the game.
- Installed copy (`~/.local/opt/quest-compass`): has the label fix (restart the app), but not the split into `controller.py`. To update it all: `tools/build_release.sh FOLDER`, keep the old one aside (`cp -a`), unpack over it with `unzip` (Python's `zipfile` drops the executable bit), `test -x` the launcher, ask the owner to restart the app.
- With more than one session at work, use a git worktree per change and rebase on `main`.
- The `agy` queue on the small-scripts container: 38 Adoulin quests are left, it stopped at the Gemini quota. Ask the owner before starting again: `systemd-run --unit=qc-agy-queue --collect --working-directory=/root/quest-compass-agy /usr/bin/python3 -B tools/run.py` (`repo/` there is the base, `24cd3c7`).
- Collect: fetch `repo/` and the written jobs only (a job whose file is still a stub was not written), `~/.local/share/qc-agy-queue/merge.py FETCHED PROJECT --write`, fix its `NO-SPOT` names, check new spots against the server and the game's maps (`Import.things`, `Import.locate` in `tools/import_wiki.py`), then `tools/build_wiki.py`, `tools/build_roads.py`, `tools/check_quest.py`, tests.

## Next Step
The owner's open in-game checks in `TASKS.md`. Step 23 waits for the owner to say which regions are on which menu page (`quests/travel.json`, made by `tools/build_travel.py`).

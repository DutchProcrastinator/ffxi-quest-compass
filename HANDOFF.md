# HANDOFF.md
Written 2026-12-28. How things work and what was found out: `docs/notes.md` (look up the part you need).

## Completed
- Character, Inventories and Equipment pages (add-on 0.8, `docs/notes.md`). Tests passed and looked at in demo mode; nothing checked in the game (`TASKS.md` 40).
- Currencies page (add-on 0.7, step 38) and the done/required/total counter (step 39). The currency amounts match the game; the counter was only looked at in demo mode. The owner checked the quest links: they work.
- Game clock (add-on 0.6, step 22), quest links with ✓/◆ (step 26), checker knows three server names, new README screenshots, installed copy updated. Tests passed; links looked at in demo mode; of this only the clock's time was checked in the game (it matches).
- The owner checked the bar at the bottom: it works (step 37).

## Current State
- Add-on 0.9 keeps home points and survival guides per character (`data/teleports-<id>.txt`). Tested with the Windower stand-in only, not in the game. In the installed copy (restart needed).
- Fixed 2026-12-28, in the installed copy (restart needed): search crash on places off the map, teleporter menus, tour replanning on a new home point. Suspected, unconfirmed: an empty inventory written while zoning may tick `not_item` steps.
- No other known bugs; new stubs and quests are not checked in the game.
- Installed copy (`~/.local/opt/quest-compass`): to update, `tools/build_release.sh FOLDER`, keep the old one aside (`cp -a`), unpack over it with `unzip` (Python's `zipfile` drops the executable bit), `test -x` the launcher, ask the owner to restart the app.
- With more than one session at work, use a git worktree per change and rebase on `main`.

## The `agy` queue on the small-scripts container
- Collected. 38 Adoulin quests are left: it stopped at the Gemini quota. Ask the owner before starting again: `systemd-run --unit=qc-agy-queue --collect --working-directory=/root/quest-compass-agy /usr/bin/python3 -B tools/run.py` (in `/root/quest-compass-agy/`; `repo/` is the base, `24cd3c7`).
- Collect: fetch `repo/` and the written jobs only (a job whose file is still a stub was not written), `~/.local/share/qc-agy-queue/merge.py FETCHED PROJECT --write`, fix its `NO-SPOT` names, check new spots against the server and the game's maps (`Import.things`, `Import.locate` in `tools/import_wiki.py`), then `tools/build_wiki.py`, `tools/build_roads.py`, `tools/check_quest.py`, tests.
- The stubs job (`/root/quest-compass-stubs/`) is finished and merged.

## Next Step
The owner's open in-game checks in `TASKS.md`. Step 23 waits for the owner to say which regions are on which menu page.

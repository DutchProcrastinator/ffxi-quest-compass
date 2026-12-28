# HANDOFF.md
Written 2026-12-28. How things work and what was found out: `docs/notes.md` (look up the part you need).

## Completed
- Windows version (`questcompass/win.py`; `docs/notes.md`, Windows). Tested by the build on a Windows machine with a made-up game, not beside the real one. The installed Linux copy was not updated after the split into `controller.py`.
- Character, Inventories and Equipment pages (add-on 0.8, `docs/notes.md`). Tests passed; the owner checked the pages in the game, no problems reported.
- Currencies page (add-on 0.7, step 38) and the done/required/total counter (step 39). The currency amounts match the game; the counter was only looked at in demo mode. The owner checked the quest links: they work.
- Game clock (add-on 0.6, step 22), quest links with ✓/◆ (step 26), checker knows three server names, new README screenshots, installed copy updated. Tests passed; links looked at in demo mode; of this only the clock's time was checked in the game (it matches).
- The owner checked the bar at the bottom: it works (step 37).

## Current State
- Ways to travel: only the chosen route shows, with its steps and Superwarp commands in the card; "More routes" lists the rest. Looked at in demo mode, not in the game.
- Add-on 0.10: quest logs survive a reload, nothing is written while zoning. Dangers on the map. Tested without the game (stand-in, demo mode). In the installed copy (restart the app, then `//lua reload questcompass`).
- The Blockaded Path (to Leafallia) and Liseran Door (to Outer Ra'Kaznar) are in the travel data, open with the Adoulin missions. Not checked in the game.
- No other known bugs; new stubs and quests are not checked in the game.
- Installed copy (`~/.local/opt/quest-compass`): to update, `tools/build_release.sh FOLDER`, keep the old one aside (`cp -a`), unpack over it with `unzip` (Python's `zipfile` drops the executable bit), `test -x` the launcher, ask the owner to restart the app.
- With more than one session at work, use a git worktree per change and rebase on `main`.

## The `agy` queue on the small-scripts container
- Collected. 38 Adoulin quests are left: it stopped at the Gemini quota. Ask the owner before starting again: `systemd-run --unit=qc-agy-queue --collect --working-directory=/root/quest-compass-agy /usr/bin/python3 -B tools/run.py` (in `/root/quest-compass-agy/`; `repo/` is the base, `24cd3c7`).
- Collect: fetch `repo/` and the written jobs only (a job whose file is still a stub was not written), `~/.local/share/qc-agy-queue/merge.py FETCHED PROJECT --write`, fix its `NO-SPOT` names, check new spots against the server and the game's maps (`Import.things`, `Import.locate` in `tools/import_wiki.py`), then `tools/build_wiki.py`, `tools/build_roads.py`, `tools/check_quest.py`, tests.
- The stubs job (`/root/quest-compass-stubs/`) is finished and merged.

## Next Step
The owner's open in-game checks in `TASKS.md`. Step 23 waits for the owner to say which regions are on which menu page.

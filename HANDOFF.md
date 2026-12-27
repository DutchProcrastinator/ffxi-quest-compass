# HANDOFF.md
Written 2026-12-28. How things work and what was found out: `docs/notes.md` (look up the part you need).

## Completed
- After logging out the app showed no map: the add-on then reports zone 0. It now falls back to the last known position (`last_seen` in `questcompass/guide.py`). Checked headless on saved data, not after a real logout.
- Teleport steps show Superwarp's commands (`superwarp` in `questcompass/travel.py`). The add-on is installed in the game's `Windower4/addons/superwarp` and loaded by `scripts/init.txt` (backup `init.txt.bak-superwarp`). Not used in the game.
- Step 27: "Wait ahead" names another quest only if it is the next one still to do (`ahead` in `questcompass/guide.py`). Tested with made-up progress, not in the game.
- Before that: step 25 in `TASKS.md`, Vana'diel's time in the persistent sidebar. It is time-only, also works offline, and shares its calculation with game-day waits.
- The long notes of this file moved word for word to `docs/notes.md`.
- Before that, in other sessions: the sidebar, the search field and the saved maps, all merged into `main`.

## Current State
- All 99 Python tests, the add-on test and the JavaScript syntax check pass. The demo clock was checked at 330 and 1500 pixels.
- **In progress in another session:** the last 36 Rhapsodies missions, 2-41 to 3-35, written by Gemini Neon Low. A background job waits for the Gemini limit to reset (around 01:36 on 2026-12-28) and writes them into `/tmp/qc-rov/jobs`. Don't start them again without checking there. Scripts: `/tmp/qc-rov/tools`, copy in `~/.local/share/qc-rov-tools`.
- The add-on, routes and quest data are mostly not tested in the real game: the owner's steps in `TASKS.md`.
- The README screenshots in `docs/screenshots/` lack the sidebar and the search field. New ones: demo only, the game's own maps (see `DECISIONS.md`).
- With more than one session at work, make each change in its own git worktree and rebase it on `main`.

## Next Step
Step 22: does `windower.ffxi.get_info()` give the game's time and day?
Files: `addon/questcompass/questcompass.lua` (`position`), `questcompass/guide.py` (`until`).

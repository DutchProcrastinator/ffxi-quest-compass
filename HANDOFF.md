# HANDOFF.md
Written 2026-12-27. How things work and what was found out: `docs/notes.md` (look up the part you need).

## Completed
- This session: step 22 in `TASKS.md`, reading the game's own clock for the wait until a new game day. Only the task was written, no code.
- The long notes of this file moved word for word to `docs/notes.md`.
- Before that, in other sessions: the sidebar, the search field and the saved maps, all merged into `main`.

## Current State
- No code changed in this session and the tests were not run; the session before noted that all 94 passed.
- **In progress in another session:** the last 36 Rhapsodies missions, 2-41 to 3-35, written by Gemini Neon Low. A background job waits for the Gemini limit to reset (around 01:36 on 2026-12-28) and writes them into `/tmp/qc-rov/jobs`. Don't start them again without checking there. Scripts: `/tmp/qc-rov/tools`, copy in `~/.local/share/qc-rov-tools`.
- The add-on, routes and quest data are mostly not tested in the real game: the owner's steps in `TASKS.md`.
- The README screenshots in `docs/screenshots/` lack the sidebar and the search field. New ones: demo only, the game's own maps (see `DECISIONS.md`).
- With more than one session at work, make each change in its own git worktree and rebase it on `main`.

## Next Step
Finish the Rhapsodies missions once they are written (`TASKS.md`, step 19): read, merge and check them as "Now: the missions of Rhapsodies of Vana'diel" in `docs/notes.md` says.
Files: `docs/notes.md`, `docs/adding-quests.md`, `tools/build_wiki.py`.

If that session still has them, take step 22 instead: does `windower.ffxi.get_info()` give the game's time and day?
Files: `addon/questcompass/questcompass.lua` (`position`), `questcompass/guide.py` (`until`).

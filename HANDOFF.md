# HANDOFF.md
Written 2026-12-28. How things work and what was found out: `docs/notes.md` (look up the part you need).

## Completed
- Task 29, first part: stubs for the other 36 Rhapsodies missions, all Seekers of Adoulin missions and Adoulin quests (`docs/notes.md`, "Stubs"). Seekers of Adoulin is in the sidebar.

## Current State
- All 101 tests pass. Stubs looked at in demo mode at 420 and 1400 pixels, not in the game.
- **Waiting for the owner:** judge the stubs before the other expansions are added.
- The Gemini job for Rhapsodies 2-41 to 3-35 (`/tmp/qc-rov`) did not run after the limit reset, as far as seen at 00:45 on 2026-12-28.
- The README screenshots in `docs/screenshots/` lack the sidebar and the search field.
- With more than one session at work, make each change in its own git worktree and rebase it on `main`.

## Next Step
Step 22: does `windower.ffxi.get_info()` give the game's time and day?
Files: `addon/questcompass/questcompass.lua` (`position`), `questcompass/guide.py` (`until`).

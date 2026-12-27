# HANDOFF.md
Written 2026-12-28. How things work and what was found out: `docs/notes.md` (look up the part you need).

## Resume here
Written 2026-12-28.

**Goal (task 29):** add all quests and missions of all expansions from BG Wiki; own descriptions come later with `agy`. The owner said: start with Rhapsodies, then Adoulin, **then stop and evaluate**.

**Done:** both added as stubs (238), pushed to `main`. Then, asked by the owner, more places filled in: 158 stubs have a spot, 52 only a zone, 28 nothing (`docs/notes.md`, "Stubs"). 102 tests pass; zone-only steps not looked at in the window, nothing checked in the game.

**Open question to the owner:** add the other expansions now? Don't add them until answered.

**Where:** done in the worktree `.claude/worktrees/import-wiki` (branch `worktree-import-wiki`). The main folder may be behind `main` with uncommitted `TASKS.md` edits (the owner's tasks 27-29, already in `main`): don't discard them without asking.

**Next step:** if yes, add the next expansion to `tools/import_wiki.py`, then run `tools/build_wiki.py` and `tools/build_roads.py` for zones with new spots. The LandSandBoat checkout was in `/tmp/qc-soa.zla5/server`; navigation meshes in `~/.local/share/xi-navmeshes`.

## Completed
- Task 29, first part: stubs for the other 36 Rhapsodies missions, all Seekers of Adoulin missions and Adoulin quests (`docs/notes.md`, "Stubs"). Seekers of Adoulin is in the sidebar.

## Current State
- All 102 tests pass. Stubs looked at in demo mode at 420 and 1400 pixels, not in the game.
- **Waiting for the owner:** whether to add the other expansions.
- The Gemini job for Rhapsodies 2-41 to 3-35 (`/tmp/qc-rov`) did not run after the limit reset, as far as seen at 00:45 on 2026-12-28.
- The README screenshots in `docs/screenshots/` lack the sidebar and the search field.
- With more than one session at work, make each change in its own git worktree and rebase it on `main`.

## Next Step
Step 22: does `windower.ffxi.get_info()` give the game's time and day?
Files: `addon/questcompass/questcompass.lua` (`position`), `questcompass/guide.py` (`until`).

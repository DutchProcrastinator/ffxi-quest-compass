# HANDOFF.md
Written 2026-12-28. How things work and what was found out: `docs/notes.md` (look up the part you need).

## Resume here
Written 2026-12-28.

**Goal (task 29):** add all quests and missions of all expansions from BG Wiki; own descriptions come later with `agy`.

**Done:** stubs for Rise of the Zilart, Chains of Promathia, Treasures of Aht Urhgan, Rhapsodies, Seekers of Adoulin and Abyssea (`docs/notes.md`, "Stubs"). 104 tests pass; looked at in demo mode, nothing checked in the game.

**Next step:** the rest listed in task 29. To add one: `tools/import_wiki.py`, then `tools/build_wiki.py` (it stops at an unknown template; it rewrites every date, so `git checkout` the files that changed only there) and `tools/build_roads.py` for zones with new spots. The LandSandBoat checkout was in `/tmp/qc-soa.zla5/server`; navigation meshes in `~/.local/share/xi-navmeshes`.

**Installed copy:** the owner runs the app from `~/.local/opt/quest-compass`, a release package, not this folder. A push does not change it: after a change they should see, build with `tools/build_release.sh FOLDER`, unpack over it (keep the old one aside) and ask them to restart the app.

## Completed
- Task 29, first part: stubs for the other 36 Rhapsodies missions, all Seekers of Adoulin missions and Adoulin quests (`docs/notes.md`, "Stubs"). Seekers of Adoulin is in the sidebar.

## Current State
- All 104 tests pass. Stubs looked at in demo mode at 420 and 1400 pixels, not in the game.
- The Gemini job for Rhapsodies 2-41 to 3-35 (`/tmp/qc-rov`) did not run after the limit reset, as far as seen at 00:45 on 2026-12-28.
- The README screenshots in `docs/screenshots/` lack the sidebar and the search field.
- With more than one session at work, make each change in its own git worktree and rebase it on `main`.

## Next Step
Step 22: does `windower.ffxi.get_info()` give the game's time and day?
Files: `addon/questcompass/questcompass.lua` (`position`), `questcompass/guide.py` (`until`).

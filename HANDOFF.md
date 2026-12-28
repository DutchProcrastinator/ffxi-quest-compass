# HANDOFF.md
Written 2026-12-28. How things work and what was found out: `docs/notes.md` (look up the part you need).

## Resume here
Written 2026-12-28.

**Goal (task 29):** add all quests and missions of all expansions from BG Wiki, as stubs; own descriptions come later with `agy`. The owner's latest request: "continue with the quests and missions".

**Done:** stubs for Rise of the Zilart, Chains of Promathia, Treasures of Aht Urhgan, Rhapsodies, Seekers of Adoulin and Abyssea (`docs/notes.md`, "Stubs"), committed and pushed (`a69f2cb`). 104 tests passed, looked at in demo mode at 420 and 1400 pixels, installed copy updated (`2026.12.28-a69f2cb`). Nothing checked in the game.

**Open question, asked and not answered:** next the three nations' missions, or routes into the Abyssea zones (no teleporter or zone line leads there yet, so those steps show no route)?

**Also left (task 29):** ACP, AMK, ASA, The Voracious Resurgence, town, outland and other-area quests, the other Crystal War quests.

**To add a series:** `tools/import_wiki.py SERVER <series>` (support for a new series goes in there, in `SERIES`/`EXPANSIONS` of `questcompass/guide.py` and in the counts of `tests/test_guide.py`), then `tools/build_wiki.py` (it stops at an unknown template; it rewrites every date, so `git checkout` the files where only that changed), `tools/build_roads.py ~/.local/share/xi-navmeshes <zones>` for new spots (new zones go in `DRAWN`; a zone without any teleporter or zone line can't have spots). The LandSandBoat checkout was `/tmp/qc-soa.zla5/server`; `/tmp` may be gone, then clone again.

**Latest:** the new-day notification (task 24, `questcompass/notify.py`), on by default.

**Installed copy:** the owner runs the app from `~/.local/opt/quest-compass`, a release package, not this folder. A push does not change it: after a change they should see, build with `tools/build_release.sh FOLDER`, unpack over it (keep the old one aside) and ask them to restart the app.

## Completed
- Task 29, first part: stubs for the other 36 Rhapsodies missions, all Seekers of Adoulin missions and Adoulin quests (`docs/notes.md`, "Stubs"). Seekers of Adoulin is in the sidebar.

## Current State
- The header bar menu is gone: settings are a page behind the sidebar cog. 111 tests pass; looked at in demo mode at 420 and 1440 pixels. "Choose game folder…" was not clicked.
- All 104 tests pass. Stubs looked at in demo mode at 420 and 1400 pixels, not in the game.
- The Gemini job for Rhapsodies 2-41 to 3-35 (`/tmp/qc-rov`) did not run after the limit reset, as far as seen at 00:45 on 2026-12-28.
- The README screenshots in `docs/screenshots/` lack the sidebar and the search field.
- With more than one session at work, make each change in its own git worktree and rebase it on `main`.

## Next Step
Step 22: does `windower.ffxi.get_info()` give the game's time and day?
Files: `addon/questcompass/questcompass.lua` (`position`), `questcompass/guide.py` (`until`).

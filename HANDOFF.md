# HANDOFF.md
Written 2026-12-28. How things work and what was found out: `docs/notes.md` (look up the part you need).

## Completed
- Settings moved from the header bar menu to a page behind a cog in the sidebar (`ecb21ad`: `questcompass/app.py`, `ui/`, `README.md`, `DECISIONS.md`). Pushed, installed copy updated; the running app needs a restart.
- Task 29, first part: stubs for Rise of the Zilart, Chains of Promathia, Treasures of Aht Urhgan, Rhapsodies, Seekers of Adoulin and Abyssea (`docs/notes.md`, "Stubs").

## Current State
- **Uncommitted, not from the settings session, left alone:** `docs/adding-quests.md` and `tools/check_quest.py` (Seekers of Adoulin support in the checker). Not run or reviewed; maybe another session is at work on it.
- 111 tests passed at `ecb21ad`. Settings page looked at in demo mode at 420 and 1440 pixels; "Choose game folder…" was not clicked. Stubs not checked in the game.
- The Gemini job for Rhapsodies 2-41 to 3-35 (`/tmp/qc-rov`) did not run after the limit reset, as far as seen at 00:45 on 2026-12-28.
- The README screenshots in `docs/screenshots/` lack the sidebar and the search field.
- With more than one session at work, make each change in its own git worktree and rebase it on `main`.

## Task 29 (all quests and missions as stubs, own descriptions later with `agy`)
- Open question, asked and not answered: next the three nations' missions, or routes into the Abyssea zones (no teleporter or zone line leads there, so those steps show no route)?
- Also left: ACP, AMK, ASA, The Voracious Resurgence, town, outland and other-area quests, the other Crystal War quests.
- To add a series: `tools/import_wiki.py SERVER <series>` (new series: add to it, to `SERIES`/`EXPANSIONS` in `questcompass/guide.py` and to the counts in `tests/test_guide.py`), then `tools/build_wiki.py` (stops at an unknown template; rewrites every date, so `git checkout` files where only that changed), then `tools/build_roads.py ~/.local/share/xi-navmeshes <zones>` for new spots (new zones go in `DRAWN`; a zone without teleporter or zone line can't have spots).
- The LandSandBoat checkout was `/tmp/qc-soa.zla5/server`; `/tmp` may be gone, then clone again.

## Installed copy
The owner runs the app from `~/.local/opt/quest-compass`, a release package. After a change they should see: `tools/build_release.sh FOLDER`, unpack over it (keep the old one aside), ask them to restart the app.

## Next Step
Step 22: does `windower.ffxi.get_info()` give the game's time and day?
Files: `addon/questcompass/questcompass.lua` (`position`), `questcompass/guide.py` (`until`).

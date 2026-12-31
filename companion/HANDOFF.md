# HANDOFF.md

## Completed (2026-12-31)
- Windower closed the pull request (https://github.com/Windower/Lua/pull/2629). Not offered to them any more; its build and docs are removed (`tools/build_release.py`).
- 1.0.1: the Superwarp and FastCS buttons can be switched off in Settings (another session).
- 1.0.2, released: data in `questcompanion/guide.db` and `bg-wiki/words.db` instead of 510 files (`lib/db.lua`, `tools/database.py`, `tools/build_*`, `tests/test_addon.lua`). Copied to Windower.
- The owner's standing yes: publish a GitHub release for each new version.
- The GitHub fork `Lua` stays: it carries the open now-playing pull request. The local `../windower-lua` clone was removed.

## Current State
- `quest-compass` got the Log, Go back and the Upgrades lists; `source/` has `records.py`, `locks.json` and `bg-wiki/items/uses.json`. The add-on did not change: no new version. `build_uses.py` was broken since the data patches moved, and is fixed (it gives the same 4890 items).
- `quest-compass` now has the bag lines, sellers and step signs (`source/questcompass/guide.py`, `source/tests/test_items.py`). `build_shops.py` is in `source/tools/`, not run since the move (no server checkout). The add-on did not change: no new version.
- The data patches moved to `source/questcompass/patches.py` and the app has them; the built data is the same, so no new version. Open, in both: with the traced cliff the Stone Monument and the exit at (-104, -428) in Sauromugue Champaign [S] have no walking way (not checked in the game).
- `../quest-compass` is maintained again: every change goes into both (`AGENTS.md`). It still lacks features of this add-on (its `TASKS.md`).
- Add-on tests pass at 1.0.2; source tests last run at 0.99.11 (`source/` unchanged since). No uncommitted changes.
- 1.0.2 is not tried in the game, so neither is Windower's `sqlite3` with it (`tests/sqlite3.lua` stands in for it).
- One test failure seen once, while another session was editing the settings switches ("no text: Warn on new day when waiting"); not seen in 12 more runs.
- Not tried in the game either: 0.50, 0.57 and newer (the owner's list in `TESTING.local.md`, not committed).
- The unused-event, no-test and no-server-script `LOOK` lines were not read one by one. Spots no walking line reaches are in `ISLANDS` (`source/tests/test_guide.py`), why not looked into.
- Other sessions may be editing this checkout (`git status` first).
- Test server: `~/Documents/Projects/ffxi/lsb-test-server/server.sh start|stop|status|logs <name>|gm <character>`; Windower profile "Test server".
- Windower (`Windower4/`) and the game are below the `drive_c` named in `~/.config/quest-compass/config.json`.

## Next Step
The owner tries 1.0.2 in the game: the window, a quest's steps, the map and route, search, Upgrades. An error there: `questcompanion/lib/db.lua`.
What checks turn up about quests: fix it in `source/quests/*.json` and `source/quests/places.json`. Importing more written quests: `source/docs/importing.md`.

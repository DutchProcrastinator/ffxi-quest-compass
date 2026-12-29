# HANDOFF.md
Written 2026-12-29. How things work and what was found out: `docs/notes.md` (look up the part you need).

## Completed
- Warp Ring cooldown under the ways (`Guide.warp_wait`). Seen in a browser, not in the app's window or checked against a real cooldown.
- "View map" in the menu of a place link (`Guide.link_maps`, `showMaps` in `ui/app.js`), with the step's square marked. Seen in demo mode in a headless window at 480 pixels; not checked with the game.
- Nation choice for Wings of the Goddess and the original missions (`CAMPAIGNS` in `questcompass/guide.py`, list under the steps). The owner tried it in the app: seems to work (2026-12-29). Not checked further in the game.
- A second teleport now wins over a long walk (`questcompass/travel.py`, `tests/test_guide.py`, `DECISIONS.md`). Its times are estimates, not timed in the game.
- Real steps for 78 Abyssea side quests (`quests/`, `bg-wiki/`), written by `agy`: checked by the tools only, not read through or checked in the game.
- Upgrades page and add-on 0.13 (`questcompass/upgrades.py`, `ui/`). Older work: "Recently Completed" in `TASKS.md`.

- Real steps for the 28 San d'Oria and Windurst nation quests (`agy`; `quests/`, `bg-wiki/`): read through, not checked in the game. The two Castle Oztroja [S] Iron Grilles show as H-7 on their own maps, the step text says E-7 and G-9 (BG Wiki): check in the game.

## Current State
- 167 tests pass. Everything is committed and pushed.
- Installed copy is at `32c2cdc` (View map marks each step's square); the owner still has to restart the app. Add-on 0.13 needs `//lua reload questcompass`.
- Not seen in the app's own window: the Upgrades and Guides pages, the sidebar check marks. The new-day notification fix is not seen with a real wait.
- Windower pull request open: https://github.com/Windower/Lua/pull/2626 (add-on 0.12, see `docs/windower-submission.md`; local branch in `~/Documents/Projects/windower-lua`).
- `agy` queue (small-scripts container, `/root/quest-compass-agy`): all finished jobs collected. 812 stubs left, 68 of them Abyssea side quests. Start a run only after the owner approves; `git pull` in its `repo/` first (it was at `d7d8070`). Abyssea side quests: `systemd-run --unit=qc-agy-abyssea --collect /usr/bin/python3 /root/quest-compass-agy/tools/run_side.py abyssea-side` (log `abyssea-side.log`). Everything else: unit `qc-agy-chain`, `tools/chain.py`.
- Abyssea has no server scripts, and its zones have no walking lines (not in `NAMES` of `tools/build_roads.py`).
- Updating the installed copy: `tools/build_release.sh FOLDER`, keep the old one aside (`cp -a`), unpack over it with `unzip` (Python's `zipfile` drops the executable bit), `test -x` the launcher, ask the owner to restart the app.
- With more than one session at work, use a git worktree per change and rebase on `main`.

## Next Step
**The owner's check of the Upgrades page in the game** (step 43 in `TASKS.md`); fix what is wrong in `questcompass/upgrades.py`, `ui/app.js` or `addon/questcompass/questcompass.lua`.

Then:
1. After an approved `agy` run: copy `repo/` and only the written `jobs/<id>/` into a new empty folder FETCHED, run `python3 -I ~/.local/share/qc-agy-queue/merge.py FETCHED PROJECT --write`, set map squares of new spots from the game's maps (`squares.py` there helps), `tools/build_wiki.py` (it rewrites every date in `bg-wiki/`: `git restore` the other files), `tools/build_roads.py` (new zones in `DRAWN`), `tools/check_quest.py SERVER`, tests. Reword step texts that share ten words in a row with `bg-wiki/` (`copied.py QUEST...`).
2. The owner's other in-game checks in `TASKS.md`; step 23 waits for the owner (menu pages of regions).

# HANDOFF.md
Written 2026-12-29. How things work and what was found out: `docs/notes.md` (look up the part you need).

## Resume here
- **Goal:** the owner wants to play Wings of the Goddess (and the original missions) as another nation than Bastok.
- **Done:** the nation list, and real steps for the 28 San d'Oria and Windurst nation quests (`agy`, collected, read through, reworded where close to BG Wiki). None checked in the game.
- **Doubt:** the two Iron Grille spots in Castle Oztroja [S] are on separate game maps as H-7, while the step text says E-7 and G-9 (from BG Wiki). Check in the game.

## Completed
- Nation choice for Wings of the Goddess and the original missions (`CAMPAIGNS` in `questcompass/guide.py`, list under the steps). Not seen in the app's window or checked in the game.
- A second teleport now wins over a long walk (`questcompass/travel.py`, `tests/test_guide.py`, `DECISIONS.md`). Its times are estimates, not timed in the game.
- Real steps for 78 Abyssea side quests (`quests/`, `bg-wiki/`), written by `agy`: checked by the tools only, not read through or checked in the game.
- Upgrades page and add-on 0.13 (`questcompass/upgrades.py`, `ui/`). Older work: "Recently Completed" in `TASKS.md`.

## Current State
- 164 tests pass. Everything is committed and pushed.
- Installed copy is at `b4b91a2` (Upgrades): the side quests and the teleport fix are not recorded as installed. Add-on 0.13 needs `//lua reload questcompass`.
- Not seen in the app's own window: the Upgrades and Guides pages, the sidebar check marks. The new-day notification fix is not seen with a real wait.
- Windower pull request open: https://github.com/Windower/Lua/pull/2626 (add-on 0.12, see `docs/windower-submission.md`; local branch in `~/Documents/Projects/windower-lua`).
- `agy` queue (small-scripts container, `/root/quest-compass-agy`): all finished jobs collected. 812 stubs left, 68 of them Abyssea side quests. Start a run only after the owner approves; `git pull` in its `repo/` first (it was at `d7d8070`). Abyssea side quests: `systemd-run --unit=qc-agy-abyssea --collect /usr/bin/python3 /root/quest-compass-agy/tools/run_side.py abyssea-side` (log `abyssea-side.log`). Everything else: unit `qc-agy-chain`, `tools/chain.py`.
- Abyssea has no server scripts, and its zones have no walking lines (not in `NAMES` of `tools/build_roads.py`).
- Updating the installed copy: `tools/build_release.sh FOLDER`, keep the old one aside (`cp -a`), unpack over it with `unzip` (Python's `zipfile` drops the executable bit), `test -x` the launcher, ask the owner to restart the app.
- With more than one session at work, use a git worktree per change and rebase on `main`.

## Next Step
**The owner's check of the Upgrades page in the game** (step 43 in `TASKS.md`); fix what is wrong in `questcompass/upgrades.py`, `ui/app.js` or `addon/questcompass/questcompass.lua`.

Then:
1. After an approved `agy` run: copy `repo/` and only the written `jobs/<id>/` into a new empty folder FETCHED, run `python3 -I ~/.local/share/qc-agy-queue/merge.py FETCHED PROJECT --write`, set map squares of new spots from the game's maps (`squares.py` there helps), `tools/build_wiki.py`, `tools/build_roads.py` (new zones in `DRAWN`), `tools/check_quest.py SERVER`, tests. Reword step texts that share ten words in a row with `bg-wiki/` (`copied.py QUEST...`).
2. The owner's other in-game checks in `TASKS.md`; step 23 waits for the owner (menu pages of regions).

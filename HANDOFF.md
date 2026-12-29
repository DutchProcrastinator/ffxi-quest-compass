# HANDOFF.md
Written 2026-12-29. How things work and what was found out: `docs/notes.md` (look up the part you need).

## Completed
- A second teleport now wins over a long walk: a teleporter menu counts 20 s (was 45) and each teleport 10 s extra (was 60), in `questcompass/travel.py`. The owner reported the case (Warp Ring to Windurst, Markets [S] exit). Both numbers are estimates, not timed in the game.
- Upgrades page (step 43, `docs/notes.md` "Upgrades page"), add-on 0.13 (sends known spells); 160 tests passed. Looked at in demo mode in a browser, not in the app's window. Installed copy updated to `b4b91a2` (old one kept as `.old-…-before-upgrades`); the owner was told to restart the app.
- New-day notification fixed (`questcompass/notify.py`): never give `notify-send` a `desktop-entry` hint, GNOME Shell then closes the notification as soon as `notify-send` exits. Not yet seen with a real wait. Installed copy updated to `18b9154` (old one kept as `.old-…-before-notification-fix`); restart the app.
- Guides page in the sidebar (links to BG Wiki, in `ui/index.html`; 152 tests passed). Looked at in a browser, not in the app's window.
- Windower pull request opened 2026-12-29: https://github.com/Windower/Lua/pull/2626 (`docs/windower-submission.md`): add-on 0.12 with BSD header and readme, local branch in `~/Documents/Projects/windower-lua`. The owner tested the app in the game with Wings of the Goddess only. Installed copy not updated.
- Bug hunt: four fixes and a faster view, see "Recently Completed" in `TASKS.md`. A run of every quest step, route and search result against the real game files gave no errors. Not read: `items.py`, `banners.py`, `demo.py`, `ui/*.css`, `tools/`. Installed copy updated to `96a0718`, with these and the 19 Abyssea storyline quests (old one kept as `.old-…-before-abyssea-storyline`).
- Sidebar check mark for a finished story, bar unchanged until all is done (was step 42). Looked at in a browser with the owner's progress, not in the app's window. Installed copy updated to `b3b6145` (old one kept as `.old-…-before-checkmarks`); the owner was told to restart the app.
- Any nation's mission 9-2 now finishes Final Fantasy XI (`questcompass/guide.py`, `ui/app.js`, `tests/test_guide.py`; 148 tests passed). Checked against the owner's progress, not looked at in the window.
- Earlier today: tidier window, every Adoulin quest has its own steps, ring warning (add-on 0.11), Windows version. None of it checked in the game.

## Current State
- 161 tests pass.
- **`agy` queue** (small-scripts container, `/root/quest-compass-agy`): all finished jobs are collected, checked and pushed (add-ons, TVR, Bastok 1-1 to 2-3, 124 Abyssea). 840 stubs left, 68 of them Abyssea side quests. Its `repo/` is at `d7d8070` (`git pull` there before a run). Start a run only after the owner approves. Rest of the Abyssea side quests: `systemd-run --unit=qc-agy-abyssea --collect /usr/bin/python3 /root/quest-compass-agy/tools/run_side.py abyssea-side` (log `abyssea-side.log`). Everything else: unit `qc-agy-chain`, `tools/chain.py`.
- The 78 side quest texts (2026-12-29) were not read through, only checked by the tools; none are checked in the game. No server scripts exist for Abyssea, and its zones have no walking lines (not in `NAMES` of `tools/build_roads.py`). Installed copy not updated with them.
- Besides `merge.py`, `~/.local/share/qc-agy-queue/` has `squares.py` (map squares of new spots) and `copied.py QUEST...` (sentences copied from the wiki); run both from the project root.
- With more than one session at work, use a git worktree per change and rebase on `main`.

## Next Step
**First: the owner's check of the Upgrades page** (step 43).

Then:
1. After the owner approves another `agy` run: collect it the same way. Copy `repo/` and only the written `jobs/<id>/` into a new empty folder FETCHED, run `python3 -I ~/.local/share/qc-agy-queue/merge.py FETCHED PROJECT --write`, set map squares of new spots from the game's maps, `tools/build_wiki.py`, `tools/build_roads.py` (new zones in `DRAWN`), `tools/check_quest.py SERVER`, tests. Reword step texts that share ten words in a row with `bg-wiki/`.
2. Then the owner's in-game checks in `TASKS.md`; step 23 waits for the owner (menu pages of regions).

## Updating the installed copy
`tools/build_release.sh FOLDER`, keep the old one aside (`cp -a`), unpack over it with `unzip` (Python's `zipfile` drops the executable bit), `test -x` the launcher, ask the owner to restart the app.

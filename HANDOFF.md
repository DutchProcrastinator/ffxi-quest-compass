# HANDOFF.md
Written 2026-12-29. How things work and what was found out: `docs/notes.md` (look up the part you need).

## Completed
- Sidebar check mark for a finished story, bar unchanged until all is done (was step 42). Looked at in a browser with the owner's progress, not in the app's window. Installed copy not updated with it, nor with the new quests.
- Any nation's mission 9-2 now finishes Final Fantasy XI (`questcompass/guide.py`, `ui/app.js`, `tests/test_guide.py`; 148 tests passed). Checked against the owner's progress, not looked at in the window.
- Installed copy (`~/.local/opt/quest-compass`) updated to `90675bd`; the owner was told to restart the app.
- Earlier today: tidier window, every Adoulin quest has its own steps, ring warning (add-on 0.11), Windows version. None of it checked in the game.

## Current State
- 149 tests pass.
- **`agy` queue** (small-scripts container, `/root/quest-compass-agy`): all finished jobs are collected, checked and pushed (add-ons, 27 Abyssea, TVR, Bastok 1-1 to 2-3). 937 stubs left, `rest.log`. Its `repo/` is old (`5bc6f8e`). **Owner's rule:** it runs on one Gemini limit only. It stopped on the quota on 2026-12-29; start it again only after the owner approves: `systemd-run --unit=qc-agy-chain --collect /usr/bin/python3 /root/quest-compass-agy/tools/chain.py`.
- To mention if asked: `agy`'s 27 Abyssea quests are not the 27 storyline ones (its copy had the old order); 19 storyline quests are still stubs.
- Besides `merge.py`, `~/.local/share/qc-agy-queue/` has `squares.py` (map squares of new spots) and `copied.py QUEST...` (sentences copied from the wiki); run both from the project root.
- With more than one session at work, use a git worktree per change and rebase on `main`.

## Next Step
1. Offer to update the installed copy.
2. After the owner approves another `agy` run: collect it the same way. Copy `repo/` and only the written `jobs/<id>/` into a new empty folder FETCHED, run `python3 -I ~/.local/share/qc-agy-queue/merge.py FETCHED PROJECT --write`, set map squares of new spots from the game's maps, `tools/build_wiki.py`, `tools/build_roads.py` (new zones in `DRAWN`), `tools/check_quest.py SERVER`, tests. Reword step texts that share ten words in a row with `bg-wiki/`.
3. Then the owner's in-game checks in `TASKS.md`; step 23 waits for the owner (menu pages of regions).

## Updating the installed copy
`tools/build_release.sh FOLDER`, keep the old one aside (`cp -a`), unpack over it with `unzip` (Python's `zipfile` drops the executable bit), `test -x` the launcher, ask the owner to restart the app.

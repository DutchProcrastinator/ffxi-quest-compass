# HANDOFF.md
Written 2026-12-29. How things work and what was found out: `docs/notes.md` (look up the part you need).

## Completed
- Any nation's mission 9-2 now finishes Final Fantasy XI (`questcompass/guide.py`, `ui/app.js`, `tests/test_guide.py`; 148 tests passed). Checked against the owner's progress, not looked at in the window. **The sidebar still misses it, see Next Step.**
- Installed copy (`~/.local/opt/quest-compass`) updated to `90675bd`; the owner was told to restart the app.
- Earlier today: tidier window, every Adoulin quest has its own steps, ring warning (add-on 0.11), Windows version. None of it checked in the game.

## Current State
- Bug (`TASKS.md` step 42): no check mark or green bar for Final Fantasy XI in the sidebar. Cause: the sidebar in `ui/app.js` (`full = e.done === e.total`, the gauge's width and label) ignores `e.finished`.
- No failing tests. No uncommitted changes of this session.
- **`agy` on the small-scripts container** (`/root/quest-compass-agy`; owner's goal: real steps for the stubs, merged, checked, documented, pushed). All 42 add-on missions are written, not collected (`queue.log`). Unit `qc-agy-chain` then writes 27 Abyssea quests (`abyssea.log`), 46 Voracious Resurgence missions (`tvr.log`) and 943 other stubs (`rest.log`). **Owner's rule:** it runs on one Gemini limit only. A quota stop (or six failures in a row) ends the unit; start it again only after the owner approves: `systemd-run --unit=qc-agy-chain --collect /usr/bin/python3 /root/quest-compass-agy/tools/chain.py`.
- Its `repo/` is at `5bc6f8e`: merge onto the current `main` with care.
- With more than one session at work, use a git worktree per change and rebase on `main`.

## Next Step
1. Fix step 42 in `ui/app.js`, look at the sidebar with the owner's progress, then offer to update the installed copy.
2. Collect `agy`'s work (owner asked to after waking up), in batches:
   - Copy `repo/` and only the written `jobs/<id>/` of the batch into a new empty folder FETCHED (not the 238 older jobs).
   - `python3 -I ~/.local/share/qc-agy-queue/merge.py FETCHED PROJECT --write`; fix its `NO-SPOT`, `HEAD` and `CHANGED-SPOT` lines.
   - Check new spots against the server and the game's maps (`Import.things`, `Import.locate` in `tools/import_wiki.py`); leave out those not found or in zones without a teleporter or zone line (keep Abyssea ones). New zones go in `DRAWN`.
   - TVR and the other stubs: extend `tools/check_quest.py` and `docs/adding-quests.md` first.
   - `tools/build_wiki.py`, `tools/build_roads.py`, `tools/check_quest.py SERVER` (local checkout with the add-on scripts: `/tmp/qc-lsb.ZfJAsP/server`), tests. Don't commit `bg-wiki/` files where only the date changed. ACP scripts are partly TODO: those steps come from BG Wiki alone, with `"done": []`.
   - Update `TASKS.md` step 30 and `docs/notes.md`; commit and push.
3. Then the owner's in-game checks in `TASKS.md`; step 23 waits for the owner (menu pages of regions).

## Updating the installed copy
`tools/build_release.sh FOLDER`, keep the old one aside (`cp -a`), unpack over it with `unzip` (Python's `zipfile` drops the executable bit), `test -x` the launcher, ask the owner to restart the app.

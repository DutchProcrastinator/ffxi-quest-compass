# HANDOFF.md
Written 2026-12-29. How things work and what was found out: `docs/notes.md` (look up the part you need).

## Resume here
**Goal (owner):** "do A Crystalline Prophecy, A Moogle Kupo d'Etat, A Shantotto Ascension now with agy": real steps for those 42 mission stubs, merged, checked, documented, committed and pushed to `main`.

**Done:** `tools/check_quest.py` and `docs/adding-quests.md` know the three series (`5bc6f8e`, pushed; 145 tests passed, checker had no ERROR).

**Written on the container, not collected yet:** all 42 add-on missions (`end: 42 of 42 written` in `/root/quest-compass-agy/queue.log`). After them the unit `qc-agy-chain` (`tools/chain.py` there) writes the 27 quests Abyssea's completion needs (orders 5000 to 5026, `tools/run_abyssea.py`, log `abyssea.log`), started 01:41 on 2026-12-29. It tries again every 30 minutes after a Gemini quota stop; `journalctl -u qc-agy-chain` says `run_abyssea.py complete` when done. The owner asked to collect the data after waking up.
- Queued after Abyssea in the same unit (owner's order): the 46 Voracious Resurgence missions (`tvr.log`), then the other 943 stubs (`rest.log`: nation and Aht Urhgan missions, then quests; `tools/run_more.py`). `tools/check_quest.py` and `docs/adding-quests.md` don't cover these series yet: extend them before merging, and collect in batches. The `server/` checkout there now has all of `scripts/missions`, `quests` and `zones`.
- Its `repo/` is at `5bc6f8e`, so merge onto the current `main` with care.
- Abyssea: collect the same way (the 27 `jobs/<id>/`). Keep spots in Abyssea zones although no teleporter or zone line leads there yet. Then update `TASKS.md` step 30.

**Next step:** merge and check.
1. Copy `repo/` and the written `jobs/<id>/` of these 42 into a new empty folder FETCHED (not the 238 older jobs).
2. `python3 -I ~/.local/share/qc-agy-queue/merge.py FETCHED PROJECT --write`; fix its `NO-SPOT`, `HEAD` and `CHANGED-SPOT` lines.
3. Check new spots against the server and the game's maps (`Import.things`, `Import.locate` in `tools/import_wiki.py`); leave out those not found or in zones without a teleporter or zone line. New zones go in `DRAWN`.
4. `tools/build_wiki.py`, `tools/build_roads.py`, `tools/check_quest.py SERVER` (local checkout with the add-on scripts: `/tmp/qc-lsb.ZfJAsP/server`), tests. Don't commit `bg-wiki/` files where only the date changed.
5. Update `TASKS.md` (step 30) and `docs/notes.md`; commit and push. Then offer to update the installed copy (see Current State).

ACP scripts for several missions are only a TODO, so those steps come from BG Wiki alone, with `"done": []`.

## Completed
- Tidier window (all five points of the owner's cleanup): expansions in a list behind one button (banners unfold there), one character icon with tabs, shorter quest column and bottom bar. README screenshots retaken with headless Firefox. Not looked at in the app's own window.
- The last 38 Adoulin quests (`agy`) are merged: every Adoulin quest has our own steps. Not checked in the game, texts not read through.
- Ring warning (task 34, add-on 0.11): committed and pushed (`8069816`), banner looked at in the built-in browser. Not checked in the game.
- Task 31 answered: possible with a LandSandBoat server, but the owner has to play with the real client. Advice given: leave it. No answer yet.
- The goal's label on the map now keeps off the route and the player arrow, and is slightly see-through (`ui/app.js`, `ui/style.css`). Placement checked with a script, not looked at on screen; tests passed before the rebase onto the Windows commits.
- Windows version (`questcompass/win.py`; `docs/notes.md`, Windows). Tested by the build on a Windows machine with a made-up game, not beside the real one.

## Current State
- No failing tests or known bugs; new stubs, quests, the two story doors and the travel card are not checked in the game.
- Installed copy (`~/.local/opt/quest-compass`): at `90675bd`, with Final Fantasy XI finished by any 9-2; older copies are kept beside it. The owner was told to restart the app. To update it all: `tools/build_release.sh FOLDER`, keep the old one aside (`cp -a`), unpack over it with `unzip` (Python's `zipfile` drops the executable bit), `test -x` the launcher, ask the owner to restart the app.
- With more than one session at work, use a git worktree per change and rebase on `main`.
- The `agy` queue on the small-scripts container (`/root/quest-compass-agy`, unit `qc-agy-queue`) wrote all 238 jobs. For other series it needs new jobs.
- Collect: fetch `repo/` and the written jobs only (a job whose file is still a stub was not written), `~/.local/share/qc-agy-queue/merge.py FETCHED PROJECT --write`, fix its `NO-SPOT` names, check new spots against the server and the game's maps (`Import.things`, `Import.locate` in `tools/import_wiki.py`), then `tools/build_wiki.py`, `tools/build_roads.py`, `tools/check_quest.py`, tests.

## Next Step
The owner's open in-game checks in `TASKS.md`. Step 23 waits for the owner to say which regions are on which menu page (`quests/travel.json`, made by `tools/build_travel.py`).

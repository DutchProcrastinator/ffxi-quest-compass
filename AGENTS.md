# AGENTS.md

`quest-compass`: a live quest guide window for Final Fantasy XI. A Windower 4 add-on (Lua) writes what the game knows to two files; a Linux app (Python, GTK 4, libadwaita, WebKitGTK) shows the next step, the map and the route.

## Cold start
Read `HANDOFF.md`, `TASKS.md` and `DECISIONS.md` before exploring or editing.

## Layout
- `addon/questcompass/`: the add-on. Read-only towards the game: it never sends anything.
- `questcompass/gamemaps.py`: the game's map table and map images. `guide.py`: progress and the view; `travel.py`: fastest ways and owned teleporters; no GUI code in either. `app.py`: the window. `demo.py`: made-up trip.
- `quests/`: one JSON file per quest or mission (`order` is the place in the story), `places.json` (spots, roads, hints, zone lines to avoid) and `travel.json` (teleporters, zone lines; made by `tools/build_travel.py`, don't edit by hand). `roads.json`: lines to walk along, made by `tools/build_roads.py`; run it again after adding a spot.
- `bg-wiki/`: BG Wiki's words for each step, one file per quest, made by `tools/build_wiki.py` from the add-on Chronicle (don't edit by hand). Not GPL.
- `ui/`: the page inside the window.

## Rules
- Never commit game images, DATs, add-on output, character names or ids.
- No names, usernames or home folder paths in committed files: use `~` or an argument.
- Never write to the game's folders, except the add-on's own folder through `install.sh`.
- The add-on must stay read-only: no injected packets, no commands to the game.
- Mark quest data and routes that were not checked in-game as such.
- BG Wiki text may be used, under its licence (see below). Text from other wikis and guides: write it in own words.
- Keep this file under 60 lines.

## BG Wiki licence
The owner checked BG Wiki's copyright notice (2026-12-27): a Creative Commons licence, Attribution, Noncommercial, Share Alike. Copying and adapting its text is fine, if you:
- Attribute: name BG Wiki and link the source page, say if the text was changed, and don't suggest they endorse this project.
- Keep it noncommercial.
- Share alike: copied or adapted text stays under the same or a similar licence, not this repository's GPL-3.0. Keep it in its own files, marked as such.
- Give notice: link the licence, CC BY-NC-SA 3.0: https://creativecommons.org/licenses/by-nc-sa/3.0/ (BG Wiki's page BGWiki:Copyrights). The texts themselves are local only: don't commit them unless the owner says so.

The notice covers the wiki's work; it doesn't change the rule on game images. BG Wiki refuses automated reading (403): don't get around it, ask the owner for the text.

## Verify
- `python3 -B -m unittest discover tests`
- `T=$(mktemp -d); mkdir "$T/data"; QC_TMP=$T luajit tests/test_addon.lua`
- `node --check ui/app.js; bash -n install.sh`
- By eye: `./quest-compass --demo`, at a narrow and a wide size.

## Wrap-up
Verify first. Keep `README.md`, `TASKS.md`, `DECISIONS.md` and `HANDOFF.md` current. Make small commits after verified changes and push to `main`.

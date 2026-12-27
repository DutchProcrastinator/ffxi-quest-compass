# AGENTS.md

`quest-compass`: a live quest guide window for Final Fantasy XI. A Windower 4 add-on (Lua) writes what the game knows to two files; a Linux app (Python, GTK 4, libadwaita, WebKitGTK) shows the next step, the map and the route.

## Cold start
Read `HANDOFF.md`, `TASKS.md` and `DECISIONS.md` before exploring or editing.

## Layout
- `addon/questcompass/`: the add-on. Read-only towards the game: it never sends anything.
- `questcompass/gamemaps.py`: the game's map table and map images. `guide.py`: progress and the view; `travel.py`: fastest ways and owned teleporters; no GUI code in either. `app.py`: the window. `demo.py`: made-up trip.
- `quests/`: one JSON file per quest or mission (`order` is the place in the story), `places.json` (spots, roads, hints, zone lines to avoid) and `travel.json` (teleporters, zone lines; made by `tools/build_travel.py`, don't edit by hand). `roads.json`: lines to walk along, made by `tools/build_roads.py`; run it again after adding a spot.
- `ui/`: the page inside the window.

## Rules
- Never commit game images, DATs, add-on output, character names or ids.
- No names, usernames or home folder paths in committed files: use `~` or an argument.
- Never write to the game's folders, except the add-on's own folder through `install.sh`.
- The add-on must stay read-only: no injected packets, no commands to the game.
- Mark quest data and routes that were not checked in-game as such.
- Don't copy text from wikis into quest files: write it in own words.
- Keep this file under 60 lines.

## Verify
- `python3 -B -m unittest discover tests`
- `T=$(mktemp -d); mkdir "$T/data"; QC_TMP=$T luajit tests/test_addon.lua`
- `node --check ui/app.js; bash -n install.sh`
- By eye: `./quest-compass --demo`, at a narrow and a wide size.

## Wrap-up
Verify first. Keep `README.md`, `TASKS.md`, `DECISIONS.md` and `HANDOFF.md` current. Make small commits after verified changes and push to `main`.

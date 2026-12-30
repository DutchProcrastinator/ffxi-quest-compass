# AGENTS.md

`quest-companion`: a Windower 4 add-on (Lua 5.1) for Final Fantasy XI that shows the game's own map in-game, with a square highlighted and a dot where you are.

## Cold start
Read `HANDOFF.md` (if present), `TASKS.md` and `DECISIONS.md` before exploring or editing.

## Layout
- `questcompanion/`: the add-on, as it goes into Windower's `addons` folder.
- `tests/test_addon.lua`: runs it against a stand-in for Windower and a made-up game folder.
- Sibling project `../quest-compass` (desktop app) reads the same map table (`questcompass/gamemaps.py`) and picks a map by floor (`questcompass/floors.py`).

## Rules
- Read-only towards the game: no injected packets, no commands to the game.
- Write only in the add-on's own `data/` folder.
- Never commit game images, DATs, add-on output, character names or ids, also not in screenshots.
- No names, usernames or home folder paths in committed files.
- Raise `_addon.version` with every change to the add-on.
- Say what was not tried in the game.
- Keep this file under 60 lines.

## Verify
- `luajit tests/test_addon.lua`

## Wrap-up
Verify first. Keep `README.md`, `TASKS.md`, `DECISIONS.md` and `HANDOFF.md` current. Make small commits after verified changes and push to `origin` without asking.

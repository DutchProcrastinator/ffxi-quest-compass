# Quest Companion

A Windower 4 add-on for Final Fantasy XI that shows the zone's map in the game, with a square highlighted and a dot where you are.

The map is the one your own game shows, XIPivot overlays included. The add-on only reads: it sends nothing to the game or the server.

## Install
Copy the folder `questcompanion` into Windower's `addons` folder, then type in the game:

    //lua load questcompanion

## Use
| Command | Does |
|---|---|
| `//qcm` | shows the map |
| `//qcm h-7` | shows it with square H-7 marked |
| `//qcm next` | the zone's next map, in zones with more than one |
| `//qcm size 768` | changes the size |
| `//qcm pos 100 100` | moves it |
| `//qcm off` | hides it |

## Limits
- It doesn't pick the map of your floor yet.
- It has no route lines or quest steps. [Quest Compass](https://github.com/DutchProcrastinator/quest-compass) does those, beside the game.
- Other add-ons' text can be drawn over the map.

## Development
Lua 5.1 as in Windower; test with `luajit tests/test_addon.lua`. See `AGENTS.md`, `TASKS.md`, `DECISIONS.md` and `HANDOFF.md`.

## Licence
GPL-3.0-or-later, see `LICENSE`. © 2026 DutchProcrastinator. Final Fantasy XI and its maps belong to Square Enix.

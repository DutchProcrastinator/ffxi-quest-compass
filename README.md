# Quest Companion

A Windower 4 add-on for Final Fantasy XI that brings [Quest Compass](https://github.com/DutchProcrastinator/quest-compass) into the game: as much of it as can be ported.

So far it shows the zone's map in a window, with a square highlighted and a dot where you are.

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
| `//qcm size 768` | changes the map's size |
| `//qcm pos 100 100` | moves it |
| `//qcm off` | closes it |

With the mouse: drag the title bar to move the window, drag the grey corner at the bottom right to resize it. The buttons in the title bar minimize (`_`), maximize or restore (`O`) and close (`X`). The window stays on the screen, and the map stays square.

## Limits
- It doesn't pick the map of your floor yet.
- No quest steps, travel advice or routes yet; they are planned. Until then Quest Compass does those, beside the game.
- The window's size and position are forgotten when the add-on is reloaded.
- Other add-ons' text can be drawn over the map.

## Development
Lua 5.1 as in Windower; test with `luajit tests/test_addon.lua`. See `AGENTS.md`, `TASKS.md`, `DECISIONS.md` and `HANDOFF.md`.

## Licence
GPL-3.0-or-later, see `LICENSE`. © 2026 DutchProcrastinator. Final Fantasy XI and its maps belong to Square Enix.

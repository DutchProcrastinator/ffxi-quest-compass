# Quest Companion

A Windower 4 add-on for Final Fantasy XI that brings [Quest Compass](https://github.com/DutchProcrastinator/quest-compass) into the game: as much of it as can be ported.

The window follows Quest Compass's: a sidebar, the current step above the zone's map, the quest and its steps below it, and a bar with Vana'diel's time, day and moon, your jobs and your inventory.

What the game already shows you, such as your character, bags, equipment and currencies, is left out.

The map is the one your own game shows, XIPivot overlays included. The add-on only reads: it sends nothing to the game or the server.

## What is carried over
| Part of Quest Compass | In the add-on |
|---|---|
| Step text, step list, ticking, reading ahead, choosing a quest or expansion | yes |
| Progress from your quest logs, key items, inventory and cutscenes | yes, see Progress |
| BG Wiki's words for a step | yes |
| Map with you on it and the step's place | yes; the map of your floor is not picked yet |
| Search | quests and missions, by command |
| My teleporters | your own marks only |
| Character, inventories, equipment, currencies | left out: the game shows them |
| Time, day, moon and resets | yes |
| Guides | yes, opened in your browser |
| Settings | step text |
| Routes, fastest way, teleporters to claim | not yet |
| Missing teleports route, upgrades | a page that says so |
| Links inside texts, spawn maps, dangerous monsters, notifications | not yet |

## Install
Copy the folder `questcompanion` into Windower's `addons` folder, then type in the game:

    //lua load questcompanion

## Use
| Command | Does |
|---|---|
| `//qcm` | shows the window |
| `//qcm find fire in the hole` | searches quests and missions |
| `//qcm h-7` | marks square H-7 on the map |
| `//qcm next` | the zone's next map, in zones with more than one |
| `//qcm size 440 720` | changes the window's size |
| `//qcm pos 100 100` | moves it |
| `//qcm off` | closes it |

With the mouse: click the sidebar, rows and buttons, scroll lists with the wheel, drag the title bar to move the window and the grey corner to resize it (an empty frame while you drag; the contents are drawn when you let go). The buttons in the title bar minimize (`_`), maximize or restore (`O`) and close (`X`).

Ticks, marks, settings and the window's place are kept per character in the add-on's `data` folder.

## Progress
The add-on reads your quest and mission logs, so it shows the first thing you still have to do, and steps tick as you play. Change zones once after loading it the first time: that is when the game sends the logs. They are then kept per character. Cutscenes are only noticed while the add-on runs.

Choose shows another quest or mission of the expansion (`x` done, `>` under way) until you finish it, or until you pick "Next in the story". You can still tick steps yourself, for what the game does not tell.

## Limits
- Waiting for a new game or real day is mentioned, not timed.
- Other add-ons' text can be drawn over the window.

## Development
Lua 5.1 as in Windower; test with `luajit tests/test_addon.lua`. The data and icons are made from a `quest-compass` checkout beside this one, with `python3 tools/build_data.py` and `python3 tools/build_icons.py` (ImageMagick). See `AGENTS.md`, `TASKS.md`, `DECISIONS.md` and `HANDOFF.md`.

## Licence
GPL-3.0-or-later, see `LICENSE`, except `questcompanion/bg-wiki/`: text from [BG Wiki](https://www.bg-wiki.com) under CC BY-NC-SA 3.0, noncommercial use only (see the README there). Positions come from [LandSandBoat](https://github.com/LandSandBoat/server). © 2026 DutchProcrastinator. Final Fantasy XI and its maps belong to Square Enix.

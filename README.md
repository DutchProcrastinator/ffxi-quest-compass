# Vana'Suite

A collection of tools for Final Fantasy XI. It starts with a full quest and mission helper; more tools are added over time.

## Tools

| Tool | What it does | Where it runs |
|---|---|---|
| **Quests and missions** | Shows your next step, where it is and how to get there | In the game, or in its own window on Linux and Windows |

## Quests and missions

A live guide that follows your character.

- **Your next step**, ticked off by itself from your key items, inventory, quest and mission log and cutscenes.
- **The story in order:** missions and the quests they need, then the other quests.
- **Maps** from your own game, with your position, the goal and a route to walk.
- **The fastest way** to another zone, using the teleporters you have.
- **Where monsters appear**, and a search for zones, monsters, NPCs and quests.
- **Your character:** jobs, skills, currencies, bags and equipment, what you can still upgrade, and what not to sell.

**Status: early.** It lists the missions and quests of the original game and its expansions and add-ons, but most only with BG Wiki's words, not yet with our own steps, and the newest without a place on the map. Much has not been tried in the game.

![The window when wide: quest steps, the walking route on the map, and the ways to the next zone](docs/screenshots/travel.png)

The screenshot shows the demo. The map in it is Final Fantasy XI's, © Square Enix, and doesn't fall under this project's licence.

### Pick a form

| | In the game | Separate window |
|---|---|---|
| **Runs as** | A Windower add-on (`vanasuite`) | An app on Linux or Windows, with a small add-on (`vanasuite`) that passes on what the game knows |
| **Needs** | Windower 4 | Windower 4, plus the app |
| **Get it** | The newest `vanasuite` [release](https://github.com/DutchProcrastinator/vana-suite/releases), and read [how to set it up](ingame/README.md) | [Linux](https://github.com/DutchProcrastinator/vana-suite/releases/latest/download/vana-suite.zip) or [Windows](https://github.com/DutchProcrastinator/vana-suite/releases/latest/download/vana-suite-windows.zip) |

The app's install steps and everything it does: [docs/app.md](docs/app.md).

**Coming from Quest Compass or Quest Companion?** Install as above, then load `vanasuite` or `vanasuitelink` instead of the old add-on, also in `scripts/init.txt`. Your settings and progress are taken over. Remove the old add-on folder afterwards.

## More to come

The quest and mission helper is the first tool. Others will be listed in the table above when they are ready to use.

## What is sent to the game

The tools only read. The one exception is a command you click, and in the separate window that is off until you switch it on: [Superwarp](https://github.com/AkadenTK/superwarp) travel, and loading or unloading FastCS. Superwarp is another maker's add-on that sends packets to the server, which Square Enix does not allow.

## Credits and licence

Final Fantasy XI belongs to Square Enix, which is not involved in this project.

Game data comes from [LandSandBoat](https://github.com/LandSandBoat/server). Text from [BG Wiki](https://www.bg-wiki.com/ffxi/) stays under [CC BY-NC-SA 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/), see [`bg-wiki/README.md`](bg-wiki/README.md).

License: GPL-3.0-or-later, except `vanasuite/locks.json` (BSD 3-clause, from [Chronicle](https://github.com/jintawk/ffxi-chronicle)), the maps in `docs/screenshots/` (© Square Enix) and the texts in `bg-wiki/`.

`AGENTS.md` (rules), `TASKS.md` (to do), `DECISIONS.md` (choices), `HANDOFF.md` (where work stopped).

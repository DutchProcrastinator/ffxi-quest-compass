![Vana'Suite: your all-in-one companion for Vana'diel](docs/banner.webp)

A collection of tools for Final Fantasy XI that follow your character, in the game or in a window beside it. It started as a quest and mission guide; more tools are added over time.

![The window when wide: quest steps, the walking route on the map, and the ways to the next zone](docs/screenshots/travel.png)

The screenshot shows the demo. The map in it is Final Fantasy XI's, © Square Enix, and doesn't fall under this project's licence.

![The guide in the game: the walking route on the map and the step below it](docs/screenshots/in-game.webp)

The guide in the game. The game is © Square Enix, and the map is from the Remapster map overlay, © its makers; neither falls under this project's licence.

## Tools

| Tool | What it does |
|---|---|
| [Quests and missions](#quests-and-missions) | Your next step, where it is and what to bring |
| [Maps and routes](#maps-and-routes) | Zoom, drag, mark, and walk or teleport there |
| [Collect all teleporters](#collect-all-teleporters) | The quickest order to claim the ones you miss |
| [Inventory](#inventory) | Every bag, what not to sell and what only takes up space |
| [Character](#character) | Jobs, skills, currencies, Records of Eminence |
| [Upgrades](#upgrades) | What you can still get, and the next step for each |

## Quests and missions

- Ticks off steps by itself from your key items, inventory, quest and mission log and cutscenes. Read ahead or look back whenever you like.
- Follows the story in order: missions and the quests they need, then the other quests.
- Says what to bring and in which bag you have it, when you have to wait for a new game day, and about how long a cutscene takes.
- Each step in this project's own words, or in BG Wiki's.

**Status: early.** It lists the missions and quests of the original game and its expansions and add-ons, but most only with BG Wiki's words, not yet with our own steps, and the newest without a place on the map. Much has not been tried in the game.

## Maps and routes

- Your own game's maps, including XIPivot overlays, with your position and direction.
- Zoom with the mouse wheel, drag the map, or let it zoom to your route by itself.
- Click a square to mark it in one of three colours; double-click to place your own marker with a route to it.
- Walking routes with a walking time, and the fastest way to another zone using the teleporters you have.
- Where monsters appear, with a picture of each; Notorious Monsters and dangers for your level.
- A search for zones, monsters, NPCs, quests and missions.

## Collect all teleporters

Plans a quick order to claim the home points, survival guides, waypoints, Cavernous Maws, telepoints and Runic Portals you don't have, and leads you to each stop. It also warns when the zone you are in has one you can claim.

## Inventory

- Every bag, with a search, and the equipment you wear.
- A red border on items that quests or upgrades will ask for, so you don't sell them.
- A list of items to sell or drop, off by default.
- In the app only: stacks that fit in fewer slots, and what sells for a lot at the Auction House, with FFXIAH's prices.

## Character

- Jobs with master levels and job points, skills, merits, nation, rank, Unity, Trusts and play time.
- Your currencies, from seals and guild points to Bayld and Sparks.
- Records of Eminence: what is ready to claim, what is active, and what you could do next.

## Upgrades

More inventory and storage, jobs and level caps, weapon skills, skills below their cap, spells, Trusts, mounts and maps, each with its next step. At level 99, BG Wiki's item level 119 gear sets, with what you already have ticked off.

## Pick where it runs

| | In the game | Separate window |
|---|---|---|
| **Runs as** | A Windower add-on (`vanasuite`) | An app on Linux or Windows, with a small add-on (`vanasuite`) that passes on what the game knows |
| **Needs** | Windower 4 | Windower 4, plus the app |
| **Get it** | The newest `vanasuite` [release](https://github.com/DutchProcrastinator/vana-suite/releases), and read [how to set it up](ingame/README.md) | [Linux](https://github.com/DutchProcrastinator/vana-suite/releases/latest/download/vana-suite.zip) or [Windows](https://github.com/DutchProcrastinator/vana-suite/releases/latest/download/vana-suite-windows.zip) |

The app's install steps and every detail: [docs/app.md](docs/app.md).

**Coming from Quest Compass or Quest Companion?** Install as above, then load `vanasuite` or `vanasuitelink` instead of the old add-on, also in `scripts/init.txt`. Your settings and progress are taken over. Remove the old add-on folder afterwards.

## More to come

New tools are added to the table above when they are ready to use.

## What is sent to the game

The tools only read. The one exception is a command you click: [Superwarp](https://github.com/AkadenTK/superwarp) travel, and loading or unloading FastCS, both off in the separate window until you switch them on, and that window's Open companion in-game button under About, which loads the in-game version and opens it. Superwarp is another maker's add-on that sends packets to the server, which Square Enix does not allow.

## Credits and licence

Final Fantasy XI belongs to Square Enix, which is not involved in this project.

Game data comes from [LandSandBoat](https://github.com/LandSandBoat/server). Text from [BG Wiki](https://www.bg-wiki.com/ffxi/) stays under [CC BY-NC-SA 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/), see [`bg-wiki/README.md`](bg-wiki/README.md).

License: GPL-3.0-or-later, except `vanasuite/locks.json` (BSD 3-clause, from [Chronicle](https://github.com/jintawk/ffxi-chronicle)), the images in `docs/screenshots/` (© Square Enix and, for the map in `in-game.webp`, the makers of Remapster) and the texts in `bg-wiki/`.

`AGENTS.md` (rules), `TASKS.md` (to do), `DECISIONS.md` (choices), `HANDOFF.md` (where work stopped).

# FFXI Quest Compass

A live quest and mission guide for Final Fantasy XI. It comes in two forms; pick one:

- **In the game:** [Quest Companion](https://github.com/DutchProcrastinator/ffxi-quest-compass/tree/main/companion#readme), a Windower add-on (`questcompanion`) that shows the whole guide in Final Fantasy XI. Nothing else is needed. Download the newest Quest Companion release from the [releases page](https://github.com/DutchProcrastinator/ffxi-quest-compass/releases).
- **Separate app:** Quest Compass, a window outside the game on Linux or Windows. The small `questcompass` add-on only passes on what the game knows. Described below.

## Quest Compass (the separate app)

A live quest guide for Final Fantasy XI on Linux and Windows, in a window you can dock beside the game. It follows your character: it shows what to do next, where that is on the map, how to walk there, and which ways there are to travel to another zone.

**Status: early.** It lists the missions and quests of the original game and its expansions and add-ons that BG Wiki has and the server emulator numbers; most of them only with BG Wiki's words, not yet our own steps, and the newest ones without a place on the map. It knows the teleporters and zone lines of the whole world. The app has been tried in the game with Wings of the Goddess only; what else was checked without the game is marked under Limits. **The Windows version is the newest:** every build starts it on a real Windows machine with a made-up game, but it was never run beside Final Fantasy XI or Windower.

![The window when wide: quest steps, the walking route on the map, and the ways to the next zone](docs/screenshots/travel.png)

| Narrow, docked beside the game | Where a monster appears |
|---|---|
| <img src="docs/screenshots/narrow.png" width="300" alt="The window when narrow: the next step, the map and the quest below each other"> | <img src="docs/screenshots/spawns.png" width="480" alt="Spawn points of Decrepit Gnole on the map of Jugner Forest [S]"> |

The screenshots show the demo. The maps in them are Final Fantasy XI's, © Square Enix, and don't fall under this project's licence.

## What it does
- Shows your position and direction on the zone's map. It uses your own game's maps, including XIPivot overlays such as Remapster.
- Under the goal's name on the map, a walking time for the way on it: on a mount where one can be called, running elsewhere. Worked out from the length of the way (8 and 5 yalms a second, and a little extra); gear that makes you faster is not counted.
- Also when the target is in the zone you are in: if warping and teleporting back is at least 30 seconds quicker than going there yourself, that way is offered first, with Ride there or Walk there last. Only teleporters you surely have count. Travel times count a mount where one can be called.
- A step against the clock, such as a battlefield or the maze of Dungeons and Dancers, counts down from when you get in: time left, time gone and a bar. Only the steps that say so in their data; not tried in the game.
- Click a square on a map to mark it: yellow, green, blue, then off again, so you can tell your marks apart. Double-click a place to put your own marker there, with a route to it, also from another zone; double-click the marker to remove it. Each character has their own marks.
- The mouse wheel zooms a map (twice, four and eight times, around the point under the mouse), a zoomed map can be dragged, and with nowhere to go on it a zoomed map follows you until you drag it. The square under the mouse lights up and shows its name. Zoom to route on the map, or Zoom map to your route in Settings, shows only the part with you, the goal and the way between; Keep zooming in as you get closer goes further. A zoomed map gives your square and the squares in view, bottom left.
- Ticks off quest steps by itself, from your key items, inventory, quest and mission log and finished cutscenes. You can also tick a step by hand, and undo ticks one step at a time, also the app's own. During a cutscene or menu, and while zoning, progress stays as it was, so a finished step's words can still be read.
- Click a step to read it ahead or look back, with its place and the way there; your progress stays as it is. Continue from here goes on from that step, back or ahead.
- Follows the story in order: missions and the quests they need, each when the game allows it, then the other quests. When one is finished it moves on to the next. The whole story starts with Wings of the Goddess once you have finished its first mission; until then, as with a new character, the expansions come in the order they were released. You can also choose one yourself; a quest or expansion you picked lasts until you log out or reload the add-on.
- On a step where you log, mine, harvest or excavate, marks each gathering point your game has loaded, about 50 yalms around you, with a green square; a dotted circle shows that range. The square turns faint once the point is no longer loaded, and stays: points move between set spots. After you log out, the spots stay, faint, on the last map.
- Warns when you arrive in a zone with your Warp Ring still equipped, until you take it off or click OK. Warn when Warp Ring is still equipped in Settings switches this off.
- Says what to bring for a step, also where one of several items will do, or a tool can break and you should carry more than one. Below each item: which of your bags holds it and how many, or that none does; green when it is in your inventory, where trades take it from (two for a tool that can break). Porter Moogle slips, the delivery box and what you have on the Auction House are not looked at.
- Click the name of an item that an NPC sells, and it shows the way to the seller that is quickest to reach, with the price. An item no NPC sells, but that can be listed on the Auction House, leads to the quickest Auction Counter; where both work, **Auction House instead** and **Shop instead** switch. The guide cannot see whether any are for sale. **BG Wiki** on the same bar opens the item's page. Sellers and what can be listed come from a server emulator: check in the game. Other items open BG Wiki.
- Puts signs beside each step when you switch on Extra step icons in Settings (off by default): two arrows where it takes you to another zone, crossed swords for a battle, a bag for something to bring (green once you have it), an hourglass with what you wait for, and a clock with the length of its cutscene.
- Lists what is left to do once a quest is finished, such as a Trust's cutscene, or an item to keep for a later quest, as **Optional** below the steps. The app stays on a quest you were on until you tick them; the game is never asked.
- Says when a step only works at some hours of the game's day, how long that takes, and sends a notification the first time the hours come.
- Draws a route to the next target. When it is in another zone, it shows the fastest way there, with every step, its Superwarp command, the time and the cost; More routes lists the others. A free or cheaper teleport goes first when it is only a little slower, such as a home point inside the city you are in. Don't want routes to use a way of travel? Under My teleporters, press Off at Use Warp in routes, or open a kind and press Off at Use in routes. It stays off for that character, for the teleports route too.
- Shows Vana'diel's time in the bar at the bottom, also while the game is not running. Click it for the day and its element, the date, the moon, the coming days, the next full and new moon, and the time until midnight in Japan and the conquest tally. While you play, it follows the game's own clock; else it is calculated from your computer's clock.
- Warns when a quest or step has to wait for a new game day (or a real day, from midnight in Japan), and how long until it starts. The quest right before it says so too, so you can plan. In the list these quests have a ⏳. Once the new day has started, the warning says so instead, also if the app was closed in the meantime.
- Lists what you have of the game's currencies, from seals and guild points to Bayld and Sparks: the Currencies tab, behind the person icon in the sidebar. The game only sends them when you open Currencies or Currencies 2 under Status, so the page says when each was last seen; they are kept per character, also while you are not playing.
- Sends a desktop notification when the new day your current step waits for starts, also after you closed the app or while the game has the focus. The app must have been open when the wait began, and you must stay logged in to your desktop. On by default: Notify when a new day starts in Settings (the cog in the sidebar). On Linux it uses `systemd-run` and `notify-send`; on Windows the system's scheduled notifications, which also arrive after a restart.
- Only counts on teleporters you have. Most are read from the game: home points, survival guides, waypoints, Cavernous Maws, teleport spells and rings, Unity, warp runes and airship passes. Runic Portals, Campaign Arbiters, outposts and some Unity places are read when you open their menu once. Your own marks under My teleporters count first. When an unmarked one would be much faster, it asks if you have it; the "?" beside the question explains how to let the app check, or how to check it yourself.
- Warns at the top of the window when your experience or capacity point bonus from a ring has run out, until you click OK or have the bonus again.
- Says about how long a step's cutscene takes: its dialog at 200 words a minute, plus the pauses the scene makes, counted from your own game's files (English). The add-on times the cutscenes you watch, and after 5 the app uses your own reading speed: the median of the last 50, leaving out skipped scenes and menus. Settings switches this off or resets it. There you can also type your own speed in words a minute, and, if you read very slowly or fast, count cutscenes slower than 50 or faster than 400 words a minute (two switches, both off by default). Only for steps whose cutscene the app knows; a quest without written steps shows one of its cutscenes.
- Suggests your Warp Ring or Warp Cudgel when it is ready to use, not while it is on cooldown (then, if warping would help, it says how long you have to wait and what the trip would take), and otherwise Warp on Black Mage or a scroll of Instant Warp. Set where it takes you under My teleporters: the game doesn't tell the app your home point.
- Warns when the zone you are in has a teleporter you can claim and don't have yet, and marks it on the map: home points, survival guides, waypoints, telepoints, Runic Portals and, from the past, Cavernous Maws. Press Route for the way to it; once you have it, the app goes back to the quest.
- Plans the fastest missing teleports route: the quickest order to claim the teleporters you don't have. Choose the kinds yourself: home points and survival guides by default, also waypoints, Cavernous Maws, telepoints and Runic Portals. It counts every teleporter you claim as a way back, leads you to each stop, and goes on to the next once you have it. Skip a stop you can't reach yet, and put it back later. With the game closed or at the title screen, it plans from where your character last was, or from any home point or survival guide if it hasn't seen that yet. Open it with the route icon at the bottom of the sidebar.
- Links quests, zones, people and items to their BG Wiki pages, which open in your browser. Click a place, or something with a known place, to choose between that page, a route (the ways to get there, then the walk on the map) and View map, which only shows the map, with the square of the step's target marked when it is in that zone.
- Names of quests and missions in the texts open them in the app, marked ✓ when you completed them and ◆ while you are on them.
- After a click on a link, to a quest, a route or a seller, Go back at the top takes you to where you were.
- The Log (the list icon in the sidebar) shows the quests and missions under way, and your Records of Eminence: those complete but not claimed, those active with their counts, and suggestions (records from Basics you never did, and repeatable combat records you have not set). Search all records by name to see which are done, active or locked, and what opens a locked one. The suggestions leave locked records out. A record that waits for a visit to a zone is not marked locked. The records need add-on 0.14; change zones once. Not checked in the game.
- Shows where a monster appears: click a monster that drops something you need, such as Decrepit Gnole, for a map with all its spawn points, and your own position when you are in that zone. A route and the BG Wiki page are one click further. A picture of the monster stands in the map's corner; click it to make it larger. The app draws it from the model in your own game files. Which model a monster has comes from a server emulator; monsters built from equipment parts, and some others, have none.
- Marks dangers on the map: Notorious Monsters (purple diamonds) and monsters that can be above your main job's level (orange dots). Point at one for its name and level. Settings turns this off. Spawn points come from a server emulator and were not checked in the game. Only mark them where you can't ride shows them just in zones where a mount can't be called.
- Has a search field: press the magnifier in the sidebar, Ctrl+F or /, and type a part of a name. It completes zones, monsters, NPCs and the quests and missions in the app. Pick one to see its places on the map, by zone and floor, and press Route to go there. The places come from a server emulator and were not checked in the game.
- The original missions and Wings of the Goddess follow your nation; choose another in the Nation list under the steps.
- Shows your character (the person icon): jobs with master levels and job points, combat, magic and craft skills, merits, nation and rank, Unity, play time, alter egos and Trust Ascension slots. Some of it only arrives when you change zones, and the page says what is missing.
- Shows every bag (the bag icon), with a search, and what you wear (the shield icon), with the item icons from your own game. Point at an item for its name and description. Augments are not shown.
- With the [Superwarp](https://github.com/AkadenTK/superwarp) add-on in Windower, shows under each teleport step the command that does it, such as `//hp por 1`, with the shortest part of the zone's name that Superwarp takes. Its button copies it, to paste into the game's chat while you stand next to the teleporter. Superwarp is another maker's add-on that sends packets to the server, which Square Enix does not allow. Outposts, airships and boats have no command. Show Superwarp's command at teleports in Settings switches it off.
- With the FastCS add-on in Windower, a step that says it gets in the way of a cutscene shows the commands that unload it and load it again, each with a button that copies it. Say how to unload FastCS at cutscenes in Settings switches this off.
- **Off by default:** the app sends nothing to the game. If you switch on Send these commands to the game in Settings, the buttons of the Superwarp and FastCS commands read Send, and a click runs the command in the game through the add-on. Only Superwarp's travel commands (never for all or your party, and never setting a home point) and loading or unloading FastCS can be sent. Any program on your computer that can write to the add-on's folder could ask for the same commands, also with the setting off. Needs add-on 0.18.
- Has a slim sidebar on the left. The button under the magnifier names the expansion you are in: press it to choose another and see your progress in each. A green check mark means the story there is finished; the bar stays as it is while there are quests left, and turns green once all are done. Point at one, or Tab to it, to see its title banner from your own game. The icons at the bottom open the teleports route, My teleporters, a list of BG Wiki guides (new and returning players, level 99 and more), your character (with tabs for bags, equipment and currencies) and the settings.
- The Upgrades page (the arrow in the sidebar) lists what your character can still get, with the next step for each: more inventory, Mog Safe, Sack and Locker, jobs and level caps, quested weapon skills, skills below their cap, spells, Trusts, mounts and maps. It starts with two **Don't sell** lists, for quests and missions and for upgrades: everything in your bags that they ask for, with what asks for it and where it is; In inventory and In storage filter them. The lists come from BG Wiki and the quests' own Bring lines; crafting is not looked at. Click a map you miss for the way to the quickest NPC that sells it, or to where it is obtained (some zones have no walking line). Spells need add-on 0.13. Once your main job is level 99, **Gear sets** lists BG Wiki's item level 119 sets for it (calculated for damage, not for staying alive), and ticks the pieces you have in any bag. Click a piece for where BG Wiki says it comes from, with a map and route to the NPC or monster where its place is known. Not checked in the game.
- On the Inventories page, items in the **Don't sell** lists have a red border (point at one for what asks for it), and a line on top names the storage bag to gather them in: the one with the least else in it that has room for all. Gear in your wardrobes can stay there. Above the bags, **Stacks in more than one bag** lists the items whose stacks in different bags fit in fewer slots, with how many are where (not in the in-game add-on; temporary items are left out). Choose your server under **Auction House prices** and items that sell for a lot get a blue border, with their price and how often they sell, and are listed on top (a red border wins). The prices are [FFXIAH](https://www.ffxiah.com/)'s medians: the app reads its category pages (about 70, a minute) only after you chose a server, and keeps them a week. **Only what sells at least once a day** leaves out the slow sellers. Off by default; not in the in-game add-on, which can't go online. **List items to sell or drop** (off by default, no server needed) lists what only takes up space: scrolls and ciphers of what you have learned, and a short list of items nothing is known to use (no recipe, quest, trade or upgrade), with what a shop pays; they get a yellow border in the bags. A dropped item is gone, so check before you drop one. Not checked in the game.
- The bar at the bottom shows Vana'diel's time, day and moon, your jobs and how full your inventory is. Click your jobs for the Character page, or the inventory count for Inventories. Gil, EXP to the next level (below level 99) and story progress are on the Character page: done, out of what finishes the story (the missions, in Abyssea the storyline quests, and the quests they wait for), and then everything. Final Fantasy XI counts as finished with any nation's mission 9-2, also with missions left out.
- Shows each step in its own words or in BG Wiki's: choose under Step text in Settings.
- Comes in the three styles of Quest Companion, chosen under Style in Settings: **Mythril** (default, with the sidebar), **Crystal** (framed blue windows like the game's, with named tabs at the bottom) and **Cartographer** (the map first, the icons at the bottom and a bar showing your steps). The step's name stands above the map and its words below it; in Cartographer both are below.
- Saves the maps of the zones you visit, compressed (about 1 MB each), so they open faster and you can still see them, with your last known place, when the game's folder is not there, such as on a drive that is not connected. On by default: Save maps for offline use in Settings. They are in `~/.local/share/quest-compass/maps` (Windows: `%LOCALAPPDATA%\quest-compass\maps`); delete that folder to remove them.
- Adapts to its size: one column when narrow, steps and travel beside the map when wide. It remembers its size.

## Linux

### Needs
- FFXI with Windower 4, in a Wine prefix (made with Lumoria)
- Python 3, PyGObject, GTK 4, libadwaita, WebKitGTK 6.0 and Pillow. On Fedora: `sudo dnf install python3-gobject gtk4 libadwaita webkitgtk6.0 python3-pillow`

### Install
Download [quest-compass.zip](https://github.com/DutchProcrastinator/ffxi-quest-compass/releases/latest/download/quest-compass.zip) from the [latest release](https://github.com/DutchProcrastinator/ffxi-quest-compass/releases/latest). It is built again after every push to `main`. Unpack it where it can stay, because the app runs from that folder:

```bash
mkdir -p ~/.local/opt
unzip ~/Downloads/quest-compass.zip -d ~/.local/opt
~/.local/opt/quest-compass/quest-compass
```
Or unpack it in your file manager and start the file `quest-compass` in it; in GNOME Files, right-click it and choose Run as a Program.

The first time, the app asks where the game is. It shows the games it finds in the usual places of Lumoria, Wine, Bottles and Steam; for another place, choose the folder of the Wine prefix. It then copies its add-on to `Windower4/addons/questcompass` and adds Quest Compass to your app menu. Now type in the game:

```
//lua load questcompass
```

To update, delete the folder `~/.local/opt/quest-compass`, unpack the new download in the same place and start it. It updates the add-on in Windower too, and says so. Your settings and progress are kept elsewhere. `VERSION` in the folder says which one you have.

## Windows

### Needs
- Windows 10 or 11 with the Microsoft Edge WebView2 Runtime (Windows 11 has it)
- FFXI with Windower 4

### Install
Download [quest-compass-windows.zip](https://github.com/DutchProcrastinator/ffxi-quest-compass/releases/latest/download/quest-compass-windows.zip), unpack it where it can stay (not inside `Program Files`), and start `quest-compass.exe` in the folder. It is not signed, so Windows SmartScreen may stop it the first time: choose More info, then Run anyway.

The app asks for Windower's folder, the one with `Windower.exe`, and finds the game itself; if it can't, it asks for the `FINAL FANTASY XI` folder too. It then copies its add-on to `addons\questcompass` in Windower and adds Quest Compass to the Start menu. If it can't copy the add-on, Windower is probably in a folder that needs administrator rights, such as `Program Files`: copy the folder `addon\questcompass` from the app's `_internal` folder to Windower's `addons` yourself. Then type `//lua load questcompass` in the game.

To update, close the app, delete its folder and unpack the new download in the same place. Your settings and progress are kept in `%APPDATA%\quest-compass` and `%LOCALAPPDATA%\quest-compass`; if something goes wrong, `log.txt` in `%LOCALAPPDATA%\quest-compass\cache` says what.

## Load the add-on at every start
Windower runs the commands in `init.txt` each time the game starts. Add the add-on there once:

1. Open `Windower4/scripts/init.txt` in a text editor. It is in Windower's folder (Linux: in the `drive_c` folder of your Wine prefix). If there is no such file, make it.
2. Add this line at the end, without the `//` you type in the game:
   ```
   lua load questcompass
   ```
3. Save it and start the game again. To check it, look at Quest Compass: once your character is in the game, it no longer says it is waiting.

The Addons tab of Windower's launcher can't do this: it only lists add-ons from Windower's own collection, and this one is not in it.

Try it without the game: `~/.local/opt/quest-compass/quest-compass --demo`

## Dock it
On GNOME, snap it with Super+Left or Super+Right, or drop it in a tile of an extension such as Tiling Shell. It can be as narrow as 320 pixels. To keep it above other windows, right-click its title bar and choose Always on Top. An app can't place itself on Wayland, so docking is done by the desktop.

On Windows, snap it with Win+Left or Win+Right, and keep it above other windows with Keep this window above others in Settings. Over a game in full screen no window shows: play in a window or borderless.

## How it works
The add-on writes `position.json` (up to 5 times a second, only on changes), `progress.json`, `profile.json` and `items.json` to its own `data` folder, and remembers there, one file per character, what teleporter menus showed (`menus-….txt`) and which home points and survival guides are open (`teleports-….txt`), and the quest logs, so that reloading the add-on does not empty the app (`logs-….txt`). It sends nothing to the game or the server, unless you switch on sending in Settings (off by default): then a click leaves the command in `command.txt` there, and the add-on runs it. The app reads those files and the map table in `FFXiMain.dll`, which turns world positions into map positions.

## Limits
- Spawn points come from an emulator and were not checked in the game. A dot is the middle of the small area where one monster appears.
- Which bit stands for which teleporter comes from an emulator and another add-on. If one is wrong under My teleporters, mark it yourself.
- After you open a new Runic Portal, Campaign or outpost destination, open that menu again. With assault orders the Runic Portal doesn't show its list.
- A teleporter you just claimed can stay in the warning until the game sends its list again, at the latest expected after a zone change. For a Runic Portal, open the menu in Whitegate again. Or press "I have it".
- The fastest missing teleports route is a very good order, not a proven best one: with up to seven stops it was nearly always the best, with more a much longer search saved about 1%. It doesn't know which zones your missions and expansions open: skip those stops. Only teleporters the game has surely told you miss are in it. Teleport spells and Warp count only for the way to the next stop.
- Charges left on teleport rings are not known.
- The region a teleporter's menu lists a place under comes from the emulator and was not checked in the game. It is left out for Aht Urhgan Whitegate, Bhaflau Thickets, Adoulin and its islands.
- Routes follow walkable ground in every zone with a quest spot, but were not walked in the game. In other zones the line is straight, and drawn with long dashes. The first bit, from you to the nearest line, is straight too and can cross a rock or a ledge.
- Doors and Cavernous Maws that the server lists no zone line for are always shown as open: rank and Traverser stones are not checked.
- The Banishing Gates of Garlaige Citadel [S] count as shut, and the cliff and barrier of Sauromugue Champaign were traced by hand. With that trace the Stone Monument and one Citadel entrance there have no walking way. Not checked in the game.
- Routes know a few drops and lifts, but not monsters. Closed gates are known only in Jugner Forest [S], from player-made maps: its three parts connect through Vunkerl Inlet [S]. The gate at H-7 there counts as closed, also when you have the Sliced Pole. In other zones a route can still lead through a gate.
- Travel times are estimates. Walks between known places are measured along walkable ground in every zone; from where you stand only in the 21 zones with a quest spot, in the others that part is guessed from the straight line. The app knows zone lines, but not the drops or missions you need for a zone.
- Known teleporters: home points, survival guides, teleport spells, Warp, Cavernous Maws, Campaign Arbiters, outposts, waypoints, warp runes, Unity, Runic Portals, airships and boats. Not Abyssea, Escha, Voidwatch or teleport earrings.
- In zones with more than one map, the app shows the map of the floor you are on, read from the ground in your own game files. Checked against the maps, not yet in the game. You can still look at another map; the app goes back to yours when you change floors. Teleporters and exits there are named with their map, like "H-8 (map 3)". For about one in ten the map is not known, and those are not marked.
- Gil, EXP and inventory were not checked in the game. Gil and inventory can be 10 seconds old. EXP is missing until the game has sent it, at the latest expected after a zone change. It does not show limit, capacity or master level points.
- Of The Voracious Resurgence the app can't tell which mission you are on or finished: choose it yourself. It can't see that you finished one of the three add-ons' stories either.
- While you play, Vana'diel time and the waits for a new game day follow the time the add-on reads from the game. This has not been checked in the game yet.
- If the add-on starts while you are logged in, the quest log is known after the next zone change.
- Finished cutscenes are only seen while the add-on runs. Tick such a step by hand if needed.
- After you undo a tick the app made by itself, the same key item, item or cutscene doesn't tick that step again. Tick it by hand, or go on: a later step the game confirms ticks it too. A quest the game reports as finished can't be undone.

## No maps in this repository
The maps and banners are game images and are not included: the app reads them from your own game, and saves copies only on your own computer. Only the screenshots above show some.

## Credits
Quest and mission event numbers, character positions, spawn points, teleporters and zone lines come from [LandSandBoat](https://github.com/LandSandBoat/server) (GPL-3.0). Walking routes are computed from its navigation meshes, [xiNavmeshes](https://github.com/LandSandBoat/xiNavmeshes) (GPL-2.0), which are not included. The layout of the two currency packets comes from [Windower](https://github.com/Windower/Lua)'s packet library (BSD licence). The layout of the unlock packet is documented in [XiPackets](https://github.com/atom0s/XiPackets). How the Campaign, Runic Portal and Unity menus list what is open comes from [Superwarp](https://github.com/AkadenTK/superwarp). Text from [BG Wiki](https://www.bg-wiki.com/ffxi/) stays under its own Creative Commons licence (attribution, noncommercial, share alike), see `bg-wiki/README.md`; it is taken from the copies in [wiki-dumps](https://github.com/ffxi-dev/wiki-dumps) and [Chronicle](https://github.com/jintawk/ffxi-chronicle). What opens a Record of Eminence (`questcompass/locks.json`) comes from Chronicle by jintawk, BSD 3-clause (notice in the file). Auction House prices are read from [FFXIAH](https://www.ffxiah.com/) on your computer and are not part of this project. Who sells which map comes from BG Wiki, where they stand from LandSandBoat. Final Fantasy XI belongs to Square Enix, which is not involved in this project.

The layout of the game's cutscene scripts, used to count their dialog, comes from [atom0s/XiEvents](https://github.com/atom0s/XiEvents).

## Project notes
`AGENTS.md` (rules), `TASKS.md` (to do), `DECISIONS.md` (choices), `HANDOFF.md` (where work stopped).

License: GPL-3.0-or-later, except `questcompass/locks.json` (BSD 3-clause, from Chronicle), the maps in `docs/screenshots/` (© Square Enix) and the texts in `bg-wiki/`: [CC BY-NC-SA 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/)

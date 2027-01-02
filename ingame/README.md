# Vana'Suite

A Windower 4 add-on for Final Fantasy XI that brings [Vana'Suite](https://github.com/DutchProcrastinator/vana-suite#readme) into the game: as much of it as can be ported.

The window shows what Vana'Suite's does: the current step, the zone's map, and the quest and its steps below it. Under Settings you can set its size, text included (80% to 150%), and pick one of three styles:

| Style | Looks like |
|---|---|
| **Mythril** (default) | dark and clean, with a sidebar |
| **Crystal** | the game's own blue windows, with tabs at the bottom |
| **Cartographer** | the map across the whole window, with the icons at the bottom |

| Mythril | Crystal | Cartographer |
|---|---|---|
| ![The window in the Mythril style](screenshots/window-mythril.webp) | ![The window in the Crystal style](screenshots/window-crystal.webp) | ![The window in the Cartographer style](screenshots/window-cartographer.webp) |

What the game already shows you, such as your character, bags, equipment and currencies, is left out.

The map is the one your own game shows, XIPivot overlays included. The add-on only reads: it sends nothing to the game or the server, except a Superwarp command when you click its button. It unloads or loads the FastCS add-on only when you click for that too. While you type in the search field it tells Windower to keep the keyboard from the game.

## What is carried over
| Part of Vana'Suite | In the add-on |
|---|---|
| Step text, step list, ticking, reading ahead, choosing a quest or expansion | yes |
| Progress from your quest logs, key items, inventory and cutscenes | yes, see Progress |
| BG Wiki's words for a step | yes |
| How long a cutscene takes | yes, read from your game's files |
| Map with you on it, the step's place and the walking way as a striped line | yes, with the map of your floor |
| Search for quests, missions, zones, monsters and NPCs | yes, see Search |
| My teleporters | yes, read from the game where it tells; your own marks count first |
| Character, inventories, equipment, currencies | left out: the game shows them |
| Time, day, moon and resets | yes, by command |
| Waits for a new game or real day | yes: how long is left, and a chat line when it starts |
| Ring warning, expansion banners | yes, switch the warning off under Settings |
| Warp Ring still equipped after you arrive somewhere | the add-on's own, switch off under Settings |
| Dangerous monsters on the map | yes, switch off under Settings, or show them only where you can't ride |
| Scanning for gathering points | the add-on's own: on steps that gather, the points near you and those seen before are marked on their own floor when known |
| Guides | left out: a page of links adds nothing |
| Quests and missions under way, Records of Eminence | the add-on's own, see Log |
| Settings | size, style, step text, dangers on the map, warnings, timing of cutscenes, extra step icons |
| Routes, fastest way, teleporters to claim, ring cooldowns, Superwarp commands | yes, see Routes. Vana'Suite copies the commands, also for FastCS, or sends them when you switch that on |
| Fastest missing teleports route | yes, see Teleports route |
| Names in texts as links, with view map, route and BG Wiki | yes, see Links |
| Spawn maps of the monsters a step names | yes, in a window of their own |
| Zooming a map with the mouse wheel | yes: twice, four and eight times, around the point under the mouse |
| Dragging a zoomed map | yes, with the left mouse button |
| A zoomed map follows you | yes: with nowhere to go on the map, it moves along so you stay on it |
| Zoom map to your route | yes, switch on under Settings: only the part with you, the goal and the way between |
| Keep zooming in as you get closer | yes, under that setting: up to eight times, in smaller steps |
| Coordinates on a zoomed map | yes: your square and the squares in view, bottom left, as `(G-7) · F-H 4-6` |
| Pictures of monsters | yes, see Search |
| Upgrades | yes, see Upgrades |
| Item icons | left out: they belong to the bag and equipment pages |
| Desktop notifications | a chat line in the game instead |

## Install
Windower and add-ons are third-party tools, which Square Enix's terms do not allow: use them at your own risk.

Download `vanasuite-VERSION.zip` from the newest **Vana'Suite** release on the [releases page](https://github.com/DutchProcrastinator/vana-suite/releases)
and unpack it. Copy the folder `vanasuite` into Windower's `addons` folder, then type in the game:

    //lua load vanasuite

To load it every time, add `lua load vanasuite` to Windower's `scripts/init.txt`. The window opens by itself once your character is in a zone.

## Use
| Command | Does |
|---|---|
| `//qcm` | shows the window |
| `//qcm times` | the coming days, moons and resets |
| `//qcm quests`, `//qcm records` | the log: what is under way, or your records |
| `//qcm records <name>` | search all records |
| `//qcm find fire in the hole` | searches quests, missions, zones, monsters and NPCs |
| `//qcm go batallia downs` | shows the way to a zone; `//qcm go` follows the quest again |
| `//qcm h-7` | marks square H-7 on the map, until you change zones |
| `//qcm next` | the zone's next map, in zones with more than one |
| `//qcm size 440 720` | changes the window's size, in pixels |
| `//qcm scale 130` | makes everything larger or smaller, text included (80 to 150) |
| `//qcm pos 100 100` | moves it |
| `//qcm off` | closes it |

On a map, a click marks a square: yellow, green, blue, then off again. A double click puts your own marker there, with a route to it, also from another zone; a double click on the marker removes it. Marks are kept per character.

With the mouse: click the sidebar, tabs or icons, rows and buttons, scroll lists with the wheel, drag the title bar to move the window and the lower right corner to resize it (an empty frame while you drag; the contents are drawn when you let go). The buttons in the title bar minimize (`_`), maximize or restore (`O`) and close (`X`).

From any other page, the sidebar's (or tab's) button with the expansion's name takes you back to the quest.

Some quests leave something to do once they are finished, such as picking up an item for the next mission or a Trust's cutscene. Where a quest leaves you an ordinary item that a later quest asks for (an Elixir, a Deathstone, a fishing rod), one of these reminds you to keep it. These stand below the steps as **Optional**.

The **Upgrades** page starts with two **Don't sell** lists, one for quests and missions and one for upgrades: everything in any of your bags that they ask for, with what asks for it and where it is. An item both ask for is in both. A line above the lists names the storage bag (Satchel, Sack, Case, Mog Safe, Storage or Locker) to gather them all in: the one with the least else in it that has room. The **In inventory** and **In storage** checkboxes on top filter both lists; storage is every other bag, Satchel, Sack, Case and wardrobes too. A finished quest no longer counts, also one you can repeat; crafting is not looked at. The list comes from BG Wiki and the quests' own Bring lines. Finish a quest you are on and the add-on stays on it until you tick their boxes yourself; the game is never asked whether you did them. The Cernunnos Bulb step after Dancers in Distress also shows the way to the Wandering Saplings.

With Settings, **Extra step icons** on (off by default), the list of steps shows signs beside each step: two arrows where it takes you to another zone than the step before (for the step you are on: than the one you are in), crossed swords for a battle (going by the step's title), a bag for something to bring (green once it is in your inventory), an hourglass with what you wait for, and a clock with the estimated length of the step's cutscene.

Ticks, marks, settings and the window's place are kept per character in the add-on's `data` folder.

## Log
The Log button has two lists. Quests shows every quest and mission under way, by expansion; a click opens it.

Records shows your Records of Eminence: those complete but not claimed (when a reward could not be given, claim it in the game's menu), those active with their counts, and two kinds of suggestion: records from Basics you never did, and repeatable combat records you have not set, which fill up while you fight. A click on a record says what to do and what it gives. A field searches all records by their name and shows which are done, active or locked; a locked one says what opens it. The suggestions leave locked records out. The add-on can't tell whether you visited a zone, so a record that waits for that is not marked locked.

The names come from Windower's own resources, your progress from what the game sends when you change zones.

## Links
Names of zones, monsters, people, items, quests and missions in the texts are coloured: click one. As in Vana'Suite, you get what it offers: open that quest, a route there, View map, or its BG Wiki page. A name with only a wiki page opens your browser right away, and a monster whose spawns are known shows them on a map. A quest or mission named in a text has a √ behind it when you finished it, and a ♦ while you are on it.

Maps open in a second window, which stays open beside the guide: you are on it while it shows your map, `<` and `>` go through the zones or floors, and you can route from it. Drag its title bar to move it, its corner to resize it. `//qcm off` closes both windows.

After a click on a name, Go back at the top of the list takes you to where you were, also after opening a quest or a route from there.

## Who to talk to
A step that sends you to several people lists them, with what to answer or hand over: click a name or its Route button for the way there. While you talk to one of them, that answer shows at the top of the screen and goes away when the conversation ends. Under someone who takes an item you see where you have it, over all your bags: green when enough is in your inventory. Above the list is your number of signatures, read from the game's chat line after each one; one given before this version shows with the next. So far: Proof of Valor. Not tried in the game.

## Search
Click the field on the Search page and type part of a name, or use `//qcm find` and part of a name. While the field has the keyboard the game gets no keys; Enter, Esc or a click anywhere gives it back, as does a minute without typing, leaving the game's window or zoning. The field reads the keys as a US keyboard has them. A quest or mission opens; a zone, monster or NPC shows on a map in the second window, with a route there. With Notorious Monsters (purple) and monsters above your level (orange) marked on the guide's map, point at one for its name. Monsters that only appear in a Campaign battle are left off. Their positions come from a server emulator and were not checked in the game.

A monster's map window has its picture in the corner; click it to make it larger. The add-on draws it from the monster's model in your own game files and keeps it in `data/`. Which model a monster has comes from the server emulator. Monsters built from equipment parts, and some others, have none.

## Upgrades
What your character can still get: storage, jobs and level cap, quested weapon skills, skills below their cap, spells, Trusts, mounts, maps and craft levels, with the next quest to do. Master levels arrive when you change zones. Click a map you miss and the guide leads you to the quickest NPC to reach that sells it, with the price, or else to where it is obtained. In some zones, Abyssea among them, the map shows no walking line to the vendor. Who sells what comes from BG Wiki and where they stand from the server emulator: check in the game.

Once your main job is level 99, **Gear sets** lists the item level 119 sets for it from BG Wiki's [All Jobs Gear Sets](https://www.bg-wiki.com/ffxi/All_Jobs_Gear_Sets), by Kastra with the community's help. Open a set to see its pieces; those you have in any bag are marked. The sets are calculated for the most damage, not for staying alive, and augments and weapon stages are not checked. Click a piece for where BG Wiki says it comes from: **Where and how to get there** opens the map of that NPC or monster, **Open quest** its quest. Some pieces, most relic, mythic and prime weapons among them, have only the BG Wiki link.

## Progress
The add-on reads your quest and mission logs, so it shows the first thing you still have to do, and steps tick as you play. Change zones once after loading it the first time: that is when the game sends the logs. They and your teleporters are then kept per character and used until the game sends them again. Cutscenes are only noticed while the add-on runs. Nothing moves on during a cutscene or menu: a finished step or quest stays on screen until it is over, so what it says to pick there can still be read.

To show another quest or mission, open the expansions with the expansion's button and click one: its list marks what is done (`x`) and under way (`>`). For Wings of the Goddess and the original story, the Nation buttons above that list choose whose line you follow. Your pick stays until you finish it, log out or press "Back to the story". A picked expansion ends at logout too, so each character opens where its story is. The whole story starts with Wings of the Goddess once you have finished its first mission; until then, as with a new character, it starts with your nation's missions. You can still tick steps yourself, for what the game does not tell: the step you are on has a box beside it in the step list. To go back, click an earlier step and press "Continue from here"; a ticked optional step is taken back by clicking it.

Reading ahead ends when you reach the step you were previewing. A later step can tick early if you already have its item. In Breaking the Ice the Rabbit Hide step ticks once you have three in your inventory.

Below a step's text is how long its cutscene takes: its dialog at 200 words a minute, plus the pauses the scene makes, both from your game's own event scripts. It counts all the scene can say, so one viewing may show less.

Every cutscene you watch is timed, from its start to your last answer, and its pauses and the camera moves and animations it waits for are taken off. After 5, the estimates use your own reading speed instead: the median words a minute of the last 50 cutscenes. Events with less than 50 words (menus) are left out, and so is anything faster than 400 words a minute (a skipped scene, or a menu with many lines) or slower than 50 (you were away). The times are kept in the add-on's `data/reading.lua`; switch it off under Settings, where "Reset read speed" also throws away what was timed, to start over.

If you read very slowly or very fast, Settings has two switches, both off by default, that count the cutscenes slower than 50 words a minute, and faster than 400, as well. This also lets in the times you were away, or the scenes you skipped. A switch counts for the scenes timed while it is on. You can also type your own speed (10 to 2000 words a minute), which is then used instead of the measured one; "Clear" goes back to measuring.

Where a step asks for items, a line below each says which of your bags holds it and how many, or that none does. It is green when it is in your inventory, where trades take it from. Where one of several items will do, the lines say so. Where you gather with a tool that can break, the line says to bring several, and turns green from two in your inventory. Porter Moogle slips, the delivery box and what you have on the Auction House are not looked at. Click the name of an item that an NPC sells and the guide leads you to the seller that is quickest to reach, with the price; Go back returns you. An item no NPC sells, but that can be listed on the Auction House, leads to the quickest Auction Counter; where both work, **Auction House instead** and **Shop instead** switch. The guide cannot see whether any are for sale. **BG Wiki** below the route opens the item's page. The sellers and what can be listed come from the server emulator, so check them in the game; other items open their BG Wiki page.

On a step where you log, mine, harvest or excavate, run around its zone with the map open. The add-on marks each gathering point your game has loaded, about 50 yalms around you, with a green square; a dotted circle shows that range. The square turns faint when the point is no longer loaded, and stays: points move between set spots, so it is worth another look. The spots are kept in the add-on's `data/points.lua`, for all characters. It only reads what the game has sent; you gather yourself. Steps not yet written have no scan.

## Routes
When the step is in another zone, the quickest way is listed below the map: zone lines, home points, survival guides, waypoints, spells, maws, ships and the other teleporters you have. The first walk is drawn on the map as Vana'Suite's line with stripes, with longer stripes where it is only a straight guess. "More routes" shows the alternatives, and "Route" at a teleporter you can claim here leads you to it. If you have the Superwarp add-on, its command is shown with each teleport, with a Superwarp button that types it in chat and sends it. Stand by the teleporter before you click. You can switch the button off in Settings.

If you have the FastCS add-on, a step that says it gets in the way of a cutscene has an "Unload FastCS" button, and after that "Load FastCS" stays on the page until you press it. Windower does not tell add-ons which others are loaded, so the button shows when FastCS is installed, loaded or not. You can switch the "Unload FastCS" button off in Settings.

The add-on reads your teleporters when the game sends them, on changing zones, and keeps them. Some lists only come when you open that teleporter's menu, and the add-on needs to know where your Warp Ring, spell or scroll takes you: under My teleporters, press Change, or Warp at a home point. Don't want routes to use a way of travel? Under My teleporters, press Off at Use Warp in routes, or open a kind and press Off at Use in routes. It stays off for that character until you press On, for the teleports route too. Times are estimates, and positions come from a server emulator, so details can differ from the game.

## Data gathering and About
Report completed quests under Data gathering in Settings saves a list of the quests you have completed (each one's id, name and a checksum of its steps) and opens a new GitHub issue with it, which you submit yourself; it is public, under your GitHub account. No character name or id is in it. A long list can't be filled in, so the folder with the saved file opens too: drag the file into the issue. Settings also has About, with the version, the licences and Report a problem. Not tried in the game.

## Teleports route
The Route page puts the teleporters you do not have yet in the quickest order to claim them. Pick which kinds count, then Start: the window leads you to the next one, and moves on when you have it. You can skip stops and put them back. Planning takes some seconds when much is missing.

## Limits
- Only a small part of the quests and missions have been tried in the game: one person can't check them all by hand. A step can be wrong or incomplete.
- Steps that work at some hours of the game's day say when to wait. Hours that only open a path, a shop or one choice of where to get something are in the step's text alone.
- A wait for a new day is counted from when the add-on first saw it begin, so it can say so later than needed, never sooner.
- Other add-ons' text can be drawn over the window.
- Keep the map window and the guide apart: where they overlap, texts of one show through the other.

## Development
Lua 5.1 as in Windower; test with `luajit ingame/tests/test_addon.lua` (commands here are run from `ingame/` unless they say otherwise). The quest data and the code that reads it are at the top of the repository, shared with the Vana'Suite app. The add-on's data and icons are made from it with `python3 tools/build_data.py` and `python3 tools/build_icons.py` (ImageMagick). The monsters' model numbers are made with `tools/build_models.py` from a LandSandBoat checkout. Who sells what a step asks for or names, and what the Auction House takes, is made with `../tools/build_shops.py`, also from a LandSandBoat checkout; where the maps come from, with `tools/build_maps.py`, from that and a local copy of BG Wiki. What records wait for is made with `luajit tools/build_locks.lua <Windower>/addons/chronicle`. The items not to sell are made with `python3 tools/build_uses.py`. Both also write the files Vana'Suite reads, in `../vanasuite/` and `../bg-wiki/`. `python3 tools/build_release.py` puts the release zip in `dist/`. Test the data with `python3 -B -m unittest discover tests` at the top. See `AGENTS.md`, `TASKS.md`, `DECISIONS.md` and `HANDOFF.md` at the top.

## Licence
GPL-3.0-or-later, see `../LICENSE`, except `vanasuite/bg-wiki/` and `../bg-wiki/`: text from [BG Wiki](https://www.bg-wiki.com) under CC BY-NC-SA 3.0, noncommercial use only (see the README there). Positions come from [LandSandBoat](https://github.com/LandSandBoat/server); the walking lines and distances are computed from its navigation meshes, [xiNavmeshes](https://github.com/LandSandBoat/xiNavmeshes) (GPL-2.0). How teleporter menus list what is open comes from [Superwarp](https://github.com/AkadenTK/superwarp). What opens a Record of Eminence (the `locks` row of `vanasuite/guide.db`) comes from [Chronicle](https://github.com/jintawk/ffxi-chronicle) by jintawk, BSD 3-clause (notice in the file). © 2026 DutchProcrastinator. Final Fantasy XI and its maps belong to Square Enix.

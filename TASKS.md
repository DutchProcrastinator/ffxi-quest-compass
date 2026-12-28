# TASKS.md — Project State & Continuity Tracker

## Current Focus
- A first test in the game of the missions, quests and travel routes.

## Immediate Next Steps
1. Test in-game (the owner): start the game (the add-on loads by itself), then check that the arrow follows you, points the right way, and that steps tick off. Check the event numbers: 87:116, 88:3 and 83:101 come from a server emulator.
2. Check teleporters in-game (the owner): type `//lua reload questcompass`, change zones once, then look at My teleporters. Are the waypoints right, and are the open Cavernous Maws the ones you used from the past? Then use the Runic Portal in Whitegate, ask a Campaign Arbiter for a teleport, and talk to your nation's outpost teleporter and a Unity teleporter: each list should fill in. Outposts are the least certain, they come only from the emulator.
3. Check the missions and quests in-game (the owner): does the app pick the right one after a zone change (mission number from log 0x80, finished missions from 0xD8), does it move on when one is finished, and do steps tick off? All event numbers come from the emulator. Set `checked` to true in a quest file, or remove it, once it was played.
4. Check the map by floor in-game (the owner): in Tavnazian Safehold, does the map change when you take a ramp, and is it the one the game shows? Are the home points and the exits there marked on the right map, and does Route lead to them?
5. Use the owner's upscaled maps as the in-game maps. Waiting: the owner is still making them and will say when they are done. They stay out of this repository (game images).
6. Check the walking routes in-game (the owner): do they follow paths you can really walk, first in North Gustaberg [S], and in the Eldieme Necropolis [S] through the middle hole at G-9?
7. Check the claim warning in-game (the owner): in a zone with an unclaimed survival guide or home point, is the orange diamond in the right place, and does the warning go away after claiming, at once or only after a zone change? Press Route: does the line lead to it, and does the app go back to the quest after claiming?
8. Check the regions in-game (the owner): is each place under the region the route names, in the menus of survival guides, home points and outposts?
9. Check the "?" beside "Do you have ...?" in-game (the owner): does doing what it says make the question go away, and is the advice for checking it yourself right?
10. Check the spawn maps in-game (the owner): click Decrepit Gnole in *Better Part of Valor*. Are there gnoles where the dots are, and does your arrow move on that map?
11. Check the way round in Jugner Forest [S] (the owner): from the north-east part to the Survival Guide at G-11, out at L-6 and through Vunkerl Inlet [S] to its exit at D-10. Is that whole walk possible? Vunkerl Inlet [S] has a river and one-way spots too, which were not checked.
12. Check Undo tick in-game (the owner): press it a few steps into a quest. Does it go back one step each time, stay there, and move on again with the next thing the game reports?
13. Check the Warp Ring in-game (the owner): type `//lua reload questcompass`, set Warp takes me to under My teleporters, and stand far from the goal. Is the ring offered, does it disappear within about 10 seconds after using it, and does it come back when the game says it is ready?
14. Check the walking times in the newly measured zones in-game (the owner): is a way the app calls quick really open? Where it sends you far round while you can walk straight, say from where to where.
15. Check the new travel choices in-game (the owner): is the first way in the list really the quickest, and is the time about right? Try it from the north-east of Jugner Forest [S] to the Survival Guide at G-11: the walk round should say about 17 minutes. If times are off everywhere, change `PATH` in `questcompass/travel.py`.
17. Check the new missions in-game (the owner), above all where the sources are thin: see "Not certain in the quest data" in `docs/notes.md`.
18. Check the waits in-game (the owner): does the time until the next game day match the game's clock, and do the 11 marked quests and missions really wait? Missions 2, 4 and 8 say "wait until the next game day" if nothing happens, but neither source names a wait, so they have no mark: do they wait?

- Check the fastest missing teleports route in-game (the owner): menu, Fastest missing teleports route, Start. Is the list what you miss, does it go on to the next stop after claiming (else press "I have it"), and is the order sensible? Say which stops you couldn't get into.
20. Check Rhapsodies in-game (the owner): choose your current Rhapsodies mission under Show. Is it the one the game says, and does the app move on to the next one when it is finished? Does the way to Escha and Reisenjima go through the portals?

- Check the Superwarp commands in-game (the owner): type `//lua load superwarp` (or restart the game), then use the command under a teleport step, one per kind: home point, survival guide, waypoint, `ca`, `ca port`, `un`, `po`, `ew`. Do you arrive where the step says? Least certain: the two Ru'Aun Gardens home points and the warp runes to Whitegate and Nashmau.
- Look at the sidebar (the owner): are the expansions and the two icons where you want them, and is the slim bar worth its 56 pixels in a narrow, docked window?
- Try the search in the game (the owner): search a monster or NPC you know. Are the dots in the right places, does Route lead there, and in a dungeon, is it the right map? Items are not in the search: which monster drops what is in the emulator's data, if wanted.

- Check the saved maps (the owner): play in a few zones, close the game and disconnect its drive, then start the app. Do you see the last zone's map and the saved-maps notice?
21. Make a Windows version of the companion app (asked by the owner). Not started, nothing decided. What it needs, from a look at the imports:
    - Another window: `questcompass/app.py` uses GTK 4, libadwaita and WebKitGTK. Find out first whether these run on Windows; if not, show the same `ui/` page in another web view (such as WebView2). The other modules have no GUI code.
    - First start: `questcompass/setup.py` looks for the game in Wine and Lumoria folders and makes a Linux app menu entry. On Windows: find the game's and Windower's own folders, and make a Start menu entry.
    - A Windows package in the release (`.github/workflows/build.yml`, `tools/build_release.sh`), and a test on a real Windows PC with the game.
22. Check if the game can report its own day and time, so the app shows how long you have to wait for a new game day (asked by the owner). The app already shows that wait, but works it out from the PC's clock (`until` in `questcompass/guide.py`), never compared with the game's: step 18.
    - Look first at `windower.ffxi.get_info()`, which the add-on already calls in `position()`: Windower should give `time` (minutes into the game day) and `day` there. From memory, not checked.
    - If it does: write it to the add-on's output, count down from it, and keep the PC's clock for when the game is not running. Raise `_addon.version`.
23. Also say on which page of the teleporter's menu the option is, for example: The Gustaberg Front is on page 2 (asked by the owner). The route now names only the region and the stop.
    - Find out first where the page numbers can come from (the local BG Wiki, LandSandBoat or the game), and if they are the same for every player or change with what is unlocked. If they change, don't show a fixed number.
    - Regions are under `regions` in `quests/travel.json`, made by `tools/build_travel.py`: add the pages there, not by hand. Check them in the game (the owner).
26. Let quests and missions link to each other inside the app, in addition to BG Wiki, with a small checkmark if the one named is completed, so the player doesn't have to go and look (asked by the owner). Example: Rhapsodies 2-14, *Cauterize*, waits for the Wings of the Goddess mission *Cait Sith*, which is already in the app.
    - Now: names of quests in the texts link only to BG Wiki (`links` in `questcompass/wiki.py`, `anchor` in `ui/app.js`). A click should offer both, like the menu with Route and BG Wiki.
    - The checkmark can come from `Guide.completed` in `questcompass/guide.py`. No checkmark when it is not completed or not known.
    - A name alone is not enough: Cait Sith is a mission and also a character. *Cauterize* wants *Cait Sith* as the current mission, not completed, so think of a mark for "you are on it" too.
    - It should work in our own step texts and in BG Wiki's words.
28. For the teleports with "no known way". Leafallia #1 requires completion of Seekers of Adoulin Mission 4-3-5 (not included in the app yet). Outer Ra'Kaznar, Enigmatic Device should be able to be unlocked in Seekers of Adoulin Mission 4-3-2.
29. Add all quests and missions of all expansions from BG Wiki, one step each with its words (asked by the owner); our own descriptions come later, with `agy`. Done: Rise of the Zilart, Chains of Promathia, Treasures of Aht Urhgan, Rhapsodies, Seekers of Adoulin and Abyssea, see `docs/notes.md`, "Stubs". Left: the three nations' missions, the add-ons (ACP, AMK, ASA), The Voracious Resurgence, the quests of the towns, outlands and other areas, and the Crystal War quests without a file.
35. Check the Zilart and Chains of Promathia steps in-game (the owner): do they tick off, above all *Headstone Pilgrimage*, *The Road Forks* and *Three Paths*, where the order is free?
30. Write our own steps for the stubs with `agy` (`docs/adding-quests.md`), Rhapsodies first. Done: the Zilart and CoP missions (Claude), the 36 Rhapsodies and 81 Adoulin missions (not checked in the game, texts not read through). The run for the rest is stopped, see `HANDOFF.md`.
31. Test real-time with the server emulator (asked by the owner). Not started, nothing decided.
32. Show dangerous enemies on the map, those above your level or NM (asked by the owner). Not started, nothing decided.
33. Click any step in a quest or mission to read it ahead, or go back a few steps (asked by the owner). Not started, nothing decided.
34. Clicking the time shows more info, such as the day, moon phase and so on, like https://vana-portal.com/timers (asked by the owner). Not started, nothing decided.
36. A bar at the bottom of the window with character stats (gil, level, progress). The time, day and moon phase can go there too, with other useful info (asked by the owner). Not started, nothing decided.

## Active Bugs / Blockers
- None known.

## Final Task
Only when nothing is left above: no open steps, tests in the game included, and no known bugs (asked by the owner).
- Offer the add-on to Windower's own collection, so players can switch it on in the launcher. Prepare the files, then ask the owner before opening the pull request.
  - The owner must agree to the BSD 3-clause licence for `questcompass.lua`; its text goes at the top of that file instead of GPL-3.0. The rest of the app stays GPL.
  - Add a `readme.md` to the add-on's folder and an entry in `addons/addons.xml` (name, author, description, bug tracker), with no personal details.
  - Pull request to the `dev` branch of `Windower/Lua`. They want add-ons small and clean, and maintain them after accepting. Rules: https://github.com/Windower/Lua/wiki/Writing-Addons
  - AI-written code (checked 2026-12-27): no written rule found for or against it in their wiki page, repository or recent pull requests; their Discord was not checked. Byrth, who can merge there, merged fixes found with Gemini (Windower/Lua#2600); reviewers do question unproven claims ("did you use AI?", #2526). So say in the pull request that AI wrote it, test in the game first, and keep it small. Ask on their Discord before preparing it.

## Recently Completed
- [2026-12-28] A desktop notification when the new day the current step waits for starts, also with the app closed (task 24). A test notification was sent through the timer; not seen with a real wait. Check in-game (the owner): finish a quest with a wait after it, close the app, and see if the notification comes within 58 minutes.
- [2026-12-28] A passed wait shows "A new day has dawned" instead of the warning (task 34). Check in-game (the owner): finish a quest with a wait after it, wait 58 minutes, also with the app closed.
- [2026-12-28] Abyssea quests, and Rise of the Zilart and Chains of Promathia missions, as stubs, in the sidebar. Looked at in demo mode. Not checked in the game.
- [2026-12-28] Treasures of Aht Urhgan as stubs: 48 missions and 70 quests, in the sidebar as ToAU. Looked at in demo mode. Not checked in the game.
- [2026-12-28] Step 27: the two Bastok quests *Cait Sith* waits for are now listed before it, and the titles of *Cait Sith* and *Cavernous Maws* link to the mission's page. The other missions already had their quests before them.
- [2026-12-28] The other 36 Rhapsodies missions and Seekers of Adoulin (missions and quests) as stubs: one step with BG Wiki's words, a place where one is known. Looked at in demo mode at 420 and 1400 pixels. Not checked in the game.
- [2026-12-28] More places for those stubs: 158 with a spot, 52 with only a zone, 28 without. Zone-only steps tested, not looked at in the window. Not checked in the game.
- [2026-12-28] Teleport steps show the command of the Superwarp add-on when the player has it. All commands checked against Superwarp's own name matching; not used in the game.
- [2026-12-27] "Wait ahead" names another quest only if it is the next one still to do, no longer one a few quests on. Tested with made-up progress, not in the game.
- [2026-12-27] Vana'diel's time is shown in the persistent sidebar, including when the game is not running. The same clock calculation is used by game-day waits; it uses the computer's clock and has not been compared with the game's clock.
- [2026-12-27] Maps of visited zones are saved compressed, and shown when the game's folder is not there. Tested in a hidden window with the real map files, not while playing.
- [2026-12-27] The app icon shows in the app menu, also when an old icon cache used to hide it. GTK finds it; not looked at in the desktop itself.
- [2026-12-27] First start in the app instead of `install.sh`: finds the game, copies or updates the add-on, adds the menu entry, shows how to load it. Clicked through in a hidden window with a stand-in for Windower, not in the game.
- [2026-12-27] BG Wiki's exact words for all 129 quests and missions, the new ones from the local copy. Steps 2 to 9 of *Her Memories: Homecoming Queen* have none: that page only points to three other quests.
- [2026-12-27] Rhapsodies of Vana'diel, missions 1-1 to 2-40, 58 files written by Gemini Neon Low and read through, and routes through the portals to Escha and Reisenjima. Not checked in the game.
- [2026-12-27] A search field for zones, monsters, NPCs and quests, with a map and a route. Looked at in demo mode at 330, 900, 1250 and 1500 pixels.
- [2026-12-27] A sidebar to choose the expansion, with icons for the teleports route and My teleporters. Looked at in demo mode at 330, 900, 1250 and 1500 pixels.
- [2026-12-27] The teleports route no longer stays on "Planning the route…" when the last place was never saved: it starts at any home point or survival guide, and plans again after a login. Tested in a hidden window with the real game files, logged out; the login was made up.
- [2026-12-27] The fastest missing teleports route can be planned after logging out, from the character's last place. Tested in a hidden window with made-up game files, not in the game.
- [2026-12-27] A download for users: every push is tested and packed on GitHub, and a push to `main` replaces the package in the `latest` release.
- [2026-12-27] The fastest missing teleports route, with a choice of kinds and stops to skip. Looked at in demo mode at 330, 480 and 1500 pixels. Not checked in the game.
- [2026-12-27] Waits for a new game day: a warning at the step with the time left, a line in the quest before it, and a mark in the Show list, for 11 quests and missions. None of them needs a real day; the app can show that too. Not checked in the game.
- [2026-12-27] All 54 Wings of the Goddess missions, Bastok quests 8 to 13 and four *Her Memories* quests, 54 files written by Gemini Neon Low (`docs/adding-quests.md`) and read through. Not checked in the game.
- [2026-12-27] Fixed: finding the current quest took ever longer with more quests in the story, 300 ms per update with 71 of them.
- [2026-12-27] Screenshots of the demo in the README (`docs/screenshots/`), with the game's own maps.
- [2026-12-27] Real walking distances in all 202 zones with a teleporter or zone line, using heights to pick the floor. Also fixed: touching parts of a mesh are joined (Port Bastok's airship dock, Ranguemont Pass), and exits that shared an east-west position no longer replace each other. Not checked in the game.
- [2026-12-27] Teleporters and exits are marked in zones with more than one map, with the map in their name, and have a Route button. 617 of 682 places have a known map; the other 65 (lifts, and spots with no ground right below) stay unmarked. Not checked in the game.
- [2026-12-27] Instructions for other agents to add quests (`docs/adding-quests.md`) and a checker for the numbers (`tools/check_quest.py`), tried with `agy` on two quests we already had.
- [2026-12-27] The map follows the floor you are on, in zones with more than one map. Not checked in the game.
- [2026-12-27] The way between zones uses real walking distances in 21 zones (`quests/walks.json`), and a line that is only a guess is drawn with long dashes. Not checked in the game.
- [2026-12-27] The Warp Ring is suggested when it is not on cooldown (add-on 0.4, reads the time from the item). Not checked in the game.
- [2026-12-27] Undo tick goes back one step at a time, also for steps the app ticked by itself. Not checked in the game.
- [2026-12-27] A local copy of BG Wiki outside the repository, and `tools/search_wiki.py` to search it.
- [2026-12-27] Fixed: routes in Jugner Forest [S] went through closed gates. The app now knows its three parts and goes round by Vunkerl Inlet [S]. Not checked in the game.
- [2026-12-27] A Route button on each teleporter in the claim warning. Not checked in the game.
- [2026-12-27] A click on a monster opens a map with its spawn points: Decrepit Gnole, Fusty Gnole, Lobison and Wandering Saplings. Not checked in the game.
- [2026-12-27] Survival guides and home points are written as the path through their menu: "Survival Guide > Norvallen > Batallia Downs". Not checked in the game.
- [2026-12-27] A "?" beside "Do you have ...?" that explains, per kind of teleporter, how to let the app check it and how to check it yourself. Not checked in the game.
- [2026-12-27] Fixed: the app took Jugner Forest's Cavernous Maw for open while it was closed. The emulator's order of the maws was wrong.
- [2026-12-27] A choice between our step text and BG Wiki's exact words, for all 17 quests and missions. One step has no wiki text (*Storm on the Horizon*, step 1).
- [2026-12-27] Routes name every stop, also on the map, and the region to look under in the menu. Regions not checked in the game.
- [2026-12-27] A warning for teleporters to claim in the current zone, with a mark on the map. Not checked in the game.
- [2026-12-27] A click on a link offers a route as well as BG Wiki: to every zone, to people and monsters with a known spot, and from the Gnole Claw to the four gnoles that drop it. Gnole spots come from FFXIDB's recorded positions. Not checked in the game.
- [2026-12-27] Teleporters read from the game (add-on 0.3): waypoints, maws, spells, rings and Unity by themselves; Runic Portals, Campaign Arbiters and outposts when their menu is opened.
- [2026-12-27] *Better Part of Valor*: where to get the Gnole Claw without the Auction House. Drop rates are from FFXIDB's kill counts (2015), map squares from its recorded positions. Not checked in the game.
- [2026-12-27] Every step of all 17 quests and missions has a fuller explanation: what triggers it, what to bring, the battles, and what to do if nothing happens. Not checked in the game.
- [2026-12-27] Walking routes from navigation meshes for all 20 zones with a quest spot. The way into the Eldieme Necropolis [S] was wrong (J-11 is an island) and is now J-10.
- [2026-12-27] Links to BG Wiki in the texts. Only the address form was checked, not every page: if a link misses, put the right page name under `PAGES` in `questcompass/wiki.py`.
- [2026-12-27] Wings of the Goddess missions 1 to 10 and seven Bastok quests, with a choice of what to show.
- [2026-12-27] Travel: fastest ways over the whole world, only with teleporters the player has, and a page to mark them.
- [2026-12-27] First version: add-on, window, one quest, demo, tests, installer.

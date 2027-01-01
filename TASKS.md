# TASKS.md — Project State & Continuity Tracker

## Current Focus
- The owner's check of the Upgrades page in the game (step 43).
- The checks in the game that are still open; old expansions wait for a server emulator.

- [ ] Check the Auction House prices on the app's inventory page in its own window, against the game's Auction House (2027-01-01).
- [ ] Check "Items to sell or drop" with your own bags: is everything on it really useless? (2027-01-01)
- [ ] Check the gear sets on the Upgrades page in the game and in the app's window, also the pieces' sources and their maps (2027-01-01).

## Auction House routes
- [ ] Check in the game and the app's window (2027-01-02): click Flint Stone in Songbirds in a Snowstorm, then Distilled Water and "Auction House instead".
- [ ] Link item names written in the plural (Black Pearls, Giant Bird Feathers, Hippogryph Tailfeathers, Ice Arrows, La Theine Cabbages, Flint Stones), in both forms; `tools/build_shops.py` has to match them too.
- [ ] Promotion: Second Lieutenant says "Mamool Ja Helmet"; the game calls it "Mamool Ja Helm", so it is not linked.
- [ ] Faded Crystal, Hoptoad and Kupipi's Dilemma's two Rolanberries have no Auction House category in LandSandBoat: check in the game, or give them another source in `places.json`.
- [ ] Items only mentioned in step texts or BG Wiki's words (not asked for or tested) can still open only the wiki.

## To port to the app
The quest data, shared code and tests are copied (2026-12-31). Each item below is in the add-on; its `companion/README.md` and `DECISIONS.md` say how it behaves. Not ported: what the add-on leaves out on purpose.
- [x] The three styles, Mythril (default), Crystal and Cartographer, as a setting, and the map above the step's text (2027-01-01, `ui/skins.css`). Looked at in demo mode, not with the game.
- [x] Data patches (2026-12-31, now shared in `questcompass/patches.py`): doors and Cavernous Maws, cliffs, barrier, shut gates and one-way spots, items to bring, optional steps after quests, items to keep, battles, game hours, gathering steps (data only, the scan is below), hunt spots. Not tried in the game.
- [x] Items a step asks for, per bag; click one to go to its seller (2026-12-31, `shops.json`; `tools/build_shops.py` is shared now). Go back only after a click on an item; after other links it is in the Links item below. Not tried in the game.
- [x] Extra step icons (setting, 2026-12-31). Not tried in the game.
- [x] Records of Eminence and the list of quests under way (2026-12-31, the Log page; `questcompass/records.py`, add-on 0.14). Not tried in the game.
- [x] Links: check marks behind finished and current quests (were there already; now also under the ways to travel); Go back after any link (2026-12-31). Not tried in the game.
- [x] Inventory: list of stacks in more than one bag that fit in fewer slots (app only, 2027-01-01). Looked at in a browser with demo bags; not in the app's window or the game.
- [x] Inventory: red border on items not to sell, and which storage bag to gather them in (app; add-on 1.3.4 gives the advice on its Upgrades page) (2027-01-01). Not tried in the game or in the app's window.
- [x] Upgrades: the "Don't sell" lists; maps you miss lead to their seller (2026-12-31). Not tried in the game.
- [x] Routes: switch a kind of travel or Warp off; Superwarp and FastCS settings (2027-01-01; the app shows the commands, it sends none). Not tried in the game.
- [x] Map: wheel zoom, follow you, zoom to the route, floor choice within 2.5 yalms, mounts setting for dangers; wheel zoom and coordinates on the monster maps too (2027-01-01). Not tried in the game or in the app's window.
- [x] Search: monster pictures (2027-01-01, `questcompass/models.py`). Not tried in the app's window.
- [x] Gathering scan (2027-01-01, `questcompass/gathering.py`, add-on 0.16). Not tried in the game.
- [x] Cutscene times at your own reading speed, with the scripts' pauses (2027-01-01, `questcompass/pace.py`, add-on 0.16). Not tried in the game.
- [x] Progress: held during cutscenes and zoning; story order until Wings of the Goddess; a picked quest or expansion ends at logout; optional steps (the last already with the data patches). Not tried in the game.
- [x] Warp Ring still equipped warning (2027-01-01). Not tried in the game.
- [ ] A size setting for the window and its text (the add-on has 80% to 150%).
- [ ] Mark one square for a moment by its name (the add-on's `//qcm h-7`). Marking by a click is in both (2027-01-01).
- [ ] Cutscenes answered while the app is closed are forgotten after a relog: the app's add-on keeps the last 50 in memory only (the in-game one saves them all per character). The timed ones for reading speed likewise.
- [ ] Settings per character, as in the add-on; the app keeps one set for all. Ask the owner whether they want this.

## To port to the add-on
- [ ] A "Zoom to route" button on the map (there is the setting and the wheel).
- [ ] Gathering points seen are only recorded for the current step's kind, with the quest page open in that zone; the app records all four kinds whenever you play.
- [ ] A countdown shows on the map only, so a zone without a map would have none (the app shows it above the step's text). Not checked whether a timed zone lacks a map.
- [ ] Enter and the arrow keys don't pick a search result.

## Immediate Next Steps
46. Check in the game (the owner): click squares through the three colours, double-click a marker in this zone, on another floor and from the map window, walk its route, and double-click it away.
44. Check in the game (the owner): the countdown in a timed battlefield or instance (does it start at the right moment, and does it match the log's time warnings? Everbloom Hollow itself was finished before the timer existed), and the square under the mouse in the add-on's two maps.
45. Only eight steps have a `timer`. Add one to other steps with a time limit once their zone is known (escorts, assaults, Omen fights).
43. Check the Upgrades page in the game (the owner), after restarting the app and `//lua reload questcompass` (add-on 0.13): are storage, jobs, weapon skills, Trusts, mounts and maps right for your character, are the skill caps the same as in the game's menu, and do the listed spells make sense?
- Windower pull request open (https://github.com/Windower/Lua/pull/2626): answer what they ask, see `docs/windower-submission.md`. The owner has tested the app in the game with Wings of the Goddess only.
2. Check the teleporter menus in-game (the owner): use the Runic Portal in Whitegate, ask a Campaign Arbiter for a teleport, and talk to your nation's outpost teleporter and a Unity teleporter: each list under My teleporters should fill in. Outposts are the least certain, they come only from the emulator. Not tested yet; the rest of this check was (2026-12-28).
3. Test the missions and quests of expansions the owner already finished with a server emulator, later (task 31): they can't be played again. Does the app pick the right one, move on when it is finished, and do steps tick off? Set `checked` to true in a quest file, or remove it, once it was played.
8. Check the regions in-game (the owner): is each place under the region the route names, in the menus of survival guides, home points and outposts?
9. Check the "?" beside "Do you have ...?" in-game (the owner): does doing what it says make the question go away, and is the advice for checking it yourself right?
11. Check the way round in Jugner Forest [S] (the owner): from the north-east part to the Survival Guide at G-11, out at L-6 and through Vunkerl Inlet [S] to its exit at D-10. Is that whole walk possible? Vunkerl Inlet [S] has a river and one-way spots too, which were not checked.
17. Check the new missions in-game (the owner), above all where the sources are thin: see "Not certain in the quest data" in `docs/notes.md`.
18. Check the waits in-game (the owner): does the time until the next game day match the game's clock, and do the 11 marked quests and missions really wait? Missions 2, 4 and 8 say "wait until the next game day" if nothing happens, but neither source names a wait, so they have no mark: do they wait?

- Check the fastest missing teleports route in-game (the owner): menu, Fastest missing teleports route, Start. Is the list what you miss, does it go on to the next stop after claiming (else press "I have it"), and is the order sensible? Say which stops you couldn't get into.
20. Check Rhapsodies in-game (the owner): choose your current Rhapsodies mission under Show. Is it the one the game says, and does the app move on to the next one when it is finished? Does the way to Escha and Reisenjima go through the portals?

- Look at the tidier window (the owner): in the app's own window, are the expansion list and its banners, the character tabs and the shorter bar as you want them?

- Check the saved maps (the owner): play in a few zones, close the game and disconnect its drive, then start the app. Do you see the last zone's map and the saved-maps notice?
23. Also say on which page of the teleporter's menu the option is, for example: The Gustaberg Front is on page 2 (asked by the owner). The route now names only the region and the stop.
    - Looked (2026-12-28): the local BG Wiki names no pages (its Home Point page lists the regions in the menu's order), and LandSandBoat only tells the game which places are unlocked; the game draws the menu itself. So it needs the owner: for each kind of teleporter, which regions are on which page, and whether a region with nothing unlocked still takes a place.
    - If the pages move with what is unlocked, don't show a fixed number.
    - Regions are under `regions` in `quests/travel.json`, made by `tools/build_travel.py`: add the pages there, not by hand. Check them in the game (the owner).
28. Check the two story doors in-game (the owner): does the Blockaded Path still lead into Leafallia after Adoulin 4-3-5, and the Liseran Door into Outer Ra'Kaznar from 4-3-2 on? Where you arrive in Ra'Kaznar is taken to be near Lerene.
29. Stubs for all quests and missions (asked by the owner): all imported with the game's data. Left: look at the sidebar with 12 entries, and check in the game that the nation, add-on, town and Crystal War logs are read right (the owner). Not known: how the game reports The Voracious Resurgence, and an add-on's finished story.
35. Test the Zilart and Chains of Promathia steps with a server emulator, later (task 31): do they tick off, above all *Headstone Pilgrimage*, *The Road Forks* and *Three Paths*, where the order is free?
30. Write our own steps for the stubs with `agy` (`docs/adding-quests.md`). Done: the Zilart and CoP missions (Claude); Rhapsodies, Adoulin, the three add-ons, The Voracious Resurgence, Bastok missions 1-1 to 2-3 and 156 Abyssea quests, the 27 storyline ones and 110 side quests among them, and the 28 San d'Oria and Windurst Crystal War nation quests (`agy`; not checked in the game). Left: 780 stubs, 36 of them Abyssea side quests.
31. Test real-time with the server emulator (asked by the owner). Not started, nothing decided.
32. Check the dangers on the map in-game (the owner): do the marks match where the monsters are, and are there too many in any zone?
33. Check add-on 0.10 in-game (the owner): after `//lua reload questcompass` the app keeps showing your quests, with a banner until you change zones. Do steps with "you no longer have the item" stay unticked while zoning?
34. Check the ring warning in-game (the owner): after `//lua reload questcompass` (add-on 0.11), use an XP or CP ring; does the warning stay away while you have the bonus, also across zones, and appear when it runs out or you cancel it?

40. Check the Windows version beside the game (someone with Windows; the owner can't): does it find the game and Windower, does the add-on load and does the window follow, do the maps show (also with XIPivot), does a new-day notification arrive with the app closed, and is the window's size and place kept?
41. Check Treasures of Aht Urhgan mission 48 in-game (the owner): is it really not completed, as the app shows it? The stub was added from the game's data; see `TASKS.md` "Recently Completed" (ToAU). Test with the owner's own progress, not a guess.
44. Learn the player's own cutscene time (asked by the owner; planned only, build when asked).
    - Add-on (a new version, still read-only): start timing when the status becomes "in event", stop at the end-of-event answer (0x05B, not the automated ones), restart for chained events, drop on logout. Write the last 50 (end time, zone, event, seconds) to `progress.json`.
    - App: keep timings of quest steps' events with at least 100 words (leaves out menus and short chats); save the latest 50 seconds-per-word values with its progress, shared by all characters.
    - Pace: the median of those and 5 starting values of 0.3 s per word (200 words a minute), so breaks and mashing through barely count.
    - Page: "About 3 min of dialog to read" until 5 timings, then "About 4 min of cutscene, at your pace."
    - Later, with plenty of timings: does a fixed time per scene plus a time per word fit better?
    - Check in the game first (the owner): does a cutscene that starts on entering a zone set the status too? If not, time it from zone-in.
    - Tests: the timing in `tests/test_addon.lua`, the median and filtering in Python.

## Asked 2027-01-01 (not started)
- [x] Check for more things that didn't get ported properly, both ways (2027-01-01): small gaps ported (app add-on 0.21, companion 1.3.5); the rest is under "To port" above. Not tried in the game.
- [ ] "Data gathering" button: collect the quests the player has completed into a file, and one button opens a GitHub issue in the browser with the text already pasted, so the player only submits it. Each entry: quest id, name and a checksum, so the owner can match quests without mix-ups. Open questions before building: the issue's URL length limit (a long list may need a file instead), whether a character name or id goes in (no: `AGENTS.md`, and the owner's privacy rule), and where the file is kept. Both forms.
- [ ] Arrow that points the right way in 3D, like Zygor's for WoW: it turns with the character and points at the next step's place, in the game's 3D view if possible. Both forms. Ask the owner about the look before building.
- [ ] About button: an About entry (in the app's settings or sidebar, and in the add-on's Settings page) with the version, the licence, BG Wiki's credit and licence link (CC BY-NC-SA 3.0, as `AGENTS.md` requires), and the project's links. Ask the owner what else goes on it before building. Both forms.

## To test: sending commands to the game (security)
- [ ] Test thoroughly for bugs and security holes, also in the real game (off by default, `sendCommands`): only Superwarp travel and FastCS load/unload can ever run (try to get past `COMMAND` in `questcompass/controller.py` and `allowed` in `addon/questcompass/questcompass.lua`, also from the page, with a changed `command.txt`, and against Superwarp's other subcommands and their aliases); nothing runs with the setting off, twice, late or for another character; two game windows at once; Windows.

## Active Bugs / Blockers
- None known.

## Final Task
Only when nothing is left above: no open steps, tests in the game included, and no known bugs (asked by the owner).
- Offer the add-on to Windower's own collection, so players can switch it on in the launcher. Prepare the files, then ask the owner before opening the pull request.
  - The owner must agree to the BSD 3-clause licence for `questcompass.lua`; its text goes at the top of that file instead of GPL-3.0. The rest of the app stays GPL.
  - Add a `readme.md` to the add-on's folder and an entry in `addons/addons.xml` (name, author, description, bug tracker), with no personal details.
  - Pull request to the `dev` branch of `Windower/Lua`. They want add-ons small and clean, and maintain them after accepting. Rules: https://github.com/Windower/Lua/wiki/Writing-Addons
  - AI-written code (checked 2026-12-27): no written rule found for or against it in their wiki page, repository or recent pull requests; their Discord was not checked. Byrth, who can merge there, merged fixes found with Gemini (Windower/Lua#2600); reviewers do question unproven claims ("did you use AI?", #2526). So say in the pull request that AI wrote it, test in the game first, and keep it small. Ask on their Discord before preparing it.

## Far Future
Ideas asked for by the owner, not planned and not to be built until asked. They don't hold back other tasks.
- A phone app that connects with Quest Compass.
- Grow from a quest companion into a general companion that can do it all.

## Recently Completed
- [2027-01-01] App and Companion 1.5.10: a zoomed map can be dragged. Tried in the app's page in a browser with demo data, not in its window or the game.
- [2027-01-01] *Distorter of Time* is two steps: the way to the Regal Pawprints, and the fight. The first ticks itself while you are in Ruhotz Silvermines (`in_zone`). Tests; not tried in the game.
- [2027-01-01] Companion 1.5.6 and the app: a short name is no longer a link inside a longer one (Lion in Lion Springs, Walnut in Walnut Door). Tests; not seen in the window or the game.
- [2027-01-01] Companion 1.5.8 and the app: ways to travel are worked out from where you stand, not kept from a nearby spot. Tests; not tried in the game.
- [2027-01-01] Companion 1.5.7 and the app: gear sets no longer show owned Arc. Braccae +4 and Plun. Poulaines +4 as missing. Tests; not tried in the game.
- [2027-01-01] App: a value of the wrong type in the add-on's files is left out as unknown (`questcompass/shapes.py`); it stopped the window updating. Tests; not seen in the window or the game.
- [2027-01-01] Companion 1.5.5: Settings always shows Reset read speed, also when nothing timed is inside the limits. Test; not tried in the game.
- [2027-01-01] Companion 1.5.4 and the app: the teleports route no longer drops a new order that saves a second or less. Tests; not tried in the game.
- [2027-01-01] Companion 1.5.3: zoning or logging out keeps a timed cutscene that still waits for its words. Tests; not tried in the game.
- [2027-01-01] Companion 1.5.1: talking to another NPC replaces (or removes) the overlay of the first one. Tests; not tried in the game.
- [2027-01-01] App: an error while following the game no longer stops the Linux window updating, and short or half-written values in the add-on's files are read as unknown. Tests; not seen in the window.
- [2027-01-01] App: a timed cutscene whose words cannot be counted yet (no game files) is tried again; it was marked as seen and lost. Tests; not seen in the window or the game.
- [2027-01-01] App: a typed reading speed of 150.0 or 150.5 is taken as 150, as in the add-on; it cleared the set speed. Tests; not seen in the window.
- [2027-01-01] App and its add-on (0.22): only Superwarp travel lines can be copied or sent; `//hp missing`, `warp`/`w`, `help`, `//ca return`, `//po assault` and the like are refused. Tests; not tried in the game.
- [2027-01-01] App: Send is refused while no character is logged in; it wrote `command.txt` for the last one. Tests; not seen in the window or the game.
- [2027-01-01] Optional steps left over no longer hold their quest after the followed nation changes; switching back brings them back (app, add-on 1.3.6). Tests; not seen in the window or the game.
- [2027-01-01] Add-on 1.3.3: the wait-ahead line no longer looks at another nation's Wings of the Goddess quest, which hid the wait after Better Part of Valor. Tests; not seen in the game.
- [2027-01-01] App: another nation's Wings of the Goddess quests are no longer picked as next, listed or counted (the add-on already left them out). Tests; not seen in the window.
- [2027-01-01] The app's "Tick this step" button is now a checkbox on the current step, as in the add-on; a click anywhere on a ticked optional step unticks it. Tests; the page seen in a browser at narrow and wide sizes (demo), not in the GTK or Windows window.
- [2027-01-01] In the app's bottom bar, the jobs open the Character page and the inventory count opens Inventories; the time already opened the clock window. Tried in the demo in a headless window at 360 and 1300 pixels.
- [2027-01-01] A teleport is offered within the same zone when it saves 30 seconds or more; travel times count mount speed (app, add-on 1.2.7). Tests; not seen in the window or the game.
- [2027-01-01] A walking time (ETA) under the map, mounted or on foot (app, add-on 1.2.6). The owner measured the Beaucedine Glacier [S] walk and it matched. The add-on's line not looked at in the game.
- [2027-01-01] Reading speed: type your own in Settings, and two switches (off by default) count cutscenes below 50 or above 400 words a minute (app, add-on 1.2.5). Tests; the app's page seen in a browser; not tried in the game.
- [2027-01-01] App add-on 0.18: Superwarp and FastCS commands have a Copy button; Send these commands to the game (Settings, off by default) makes it Send. Tests and the page in a browser; the owner confirmed it works in the game. The security testing is still open.
- [2027-01-01] Proof of Valor shows where you have the items people take, and your signature total from chat (app, add-on 0.17 and 1.2.0). Tests; the app's page seen in headless Firefox; not tried in the game.
- [2026-12-31] Proof of Valor lists everyone to talk to, with routes and answers on screen while you talk to them (app, add-on 0.15 and 1.1.0). Tests; the app's page seen in headless Firefox; not tried in the game.
- [2026-12-30] Real steps for 32 more Abyssea side quests, the Altepa and Uleguerand Dominion Ops among them (`agy`, on the owner's last weekly quota). Checked by the tools; not read through or checked in the game.
- [2026-12-30] Reading time for 406 more steps (asked by the owner): stubs included, and the server's scripts of the other quest logs loaded. Tests, `check_quest.py` and the game's files; not checked in the game.
- [2026-12-30] Reading time for 284 more steps (asked by the owner): `cutscene` field and `tools/build_cutscenes.py`. Tests, `check_quest.py` and the game's files; not checked in the game.
- [2026-12-30] Route detour in Southern San d'Oria [S] (reported by the owner): lines that cross are now joined. Test and the route recomputed from the screenshot's position; not seen in the app.
- [2026-12-30] Reading time of a step's cutscene (asked by the owner, `questcompass/cutscenes.py`). Tests and a look at the page in a browser; not compared with a cutscene in the game.
- [2026-12-29] Before every commit, quests the owner completed since the last look lose "Not checked in the game yet." (asked by the owner, `tools/newly_completed.py`). First pass, judged from the app's state: 13 Crystal War quests.
- [2026-12-29] Warp Ring and Cudgel cooldown shown with the way, with what waiting would give (asked by the owner). Tests and a look at the panel in a browser; not checked against a real cooldown in the game.
- [2026-12-29] "View map" in the menu of a place link (asked by the owner).
- [2026-12-29] Real steps for the 28 San d'Oria and Windurst Crystal War nation quests (`agy`). Checked by the tools and read through; not checked in the game.
- [2026-12-29] Nation choice under the steps for Wings of the Goddess and the original missions; one nation's quest 1 counts for all (asked by the owner). Tests and a look at the page in a browser; not seen in the app's window or checked in the game.
- [2026-12-29] The Upgrades page (asked by the owner): inventory, jobs and level cap, quested weapon skills, skills below their cap, spells (add-on 0.13), Trusts, mounts, maps and craft levels. Looked at in demo mode in a browser at 420 and 1280 pixels, and run on the owner's add-on files outside the window. Not looked at in the app's window or checked in the game.
- [2026-12-29] Fixed: the new-day notification never showed on GNOME, which removed it the moment it arrived (the owner got none). Reproduced and checked in a headless GNOME Shell, not yet seen on the desktop.
- [2026-12-29] A Guides page behind a book icon in the sidebar (asked by the owner): links to BG Wiki's guides for levelling, level 99 and more, listed by hand in `ui/index.html`. Looked at in a browser at 420 pixels, not in the app's own window.
- [2026-12-29] Bug hunt (asked by the owner), fixed: a quest chosen under Show stayed when it was finished with the app closed; choosing another game folder left the app thinking it was still on the settings page; closing the demo could overwrite what the app had saved meanwhile; a half-written add-on file could replace the saved copy used without the game. Also: filling the window takes a third of the time (8 ms instead of 22). Covered by tests except the page one; not looked at in the window.
- [2026-12-29] The owner checked the sidebar check marks: they work (step 42).
- [2026-12-29] The upscaled maps are in use (was step 5): they are a XIPivot overlay, which the app already reads. 345 maps come from it, 280 from Remapster, 2 from the game. Counted with the game's files, not looked at in the window.
- [2026-12-29] A green check mark in the sidebar for each expansion whose story is finished; the bar keeps counting the optional quests (asked by the owner, was step 42). Looked at in a browser with the owner's progress, not in the app's own window.
- [2026-12-29] A tidier window (asked by the owner): one expansion button, one character icon with tabs, a shorter quest column and bottom bar. Looked at in demo mode in a browser at 420 and 1280 pixels, not in the app's own window.
- [2026-12-29] Any nation's mission 9-2 counts as finishing Final Fantasy XI (asked by the owner). Checked with the owner's progress outside the window; not looked at in the app.
- [2026-12-29] Expansion banners from the game in the sidebar, on a hover card in the slim bar (asked by the owner). Looked at in demo mode in a browser at 800 and 1500 pixels, not in the app's own window.
- [2026-12-28] A Windows version (asked by the owner, was step 21). The build starts the package on a Windows machine with a made-up game. Never run beside the game.
- [2026-12-28] Routes to Leafallia and Outer Ra'Kaznar through the Blockaded Path and Liseran Door, and why there is no way while they are closed (asked by the owner). Tested with made-up progress, not in the game.
- [2026-12-28] Notorious Monsters and monsters above your level are marked on the map (asked by the owner). Looked at in demo mode at 480 pixels. Not checked in the game.
- [2026-12-28] A reload of the add-on keeps the quest logs (add-on 0.10, asked by the owner), and nothing is written while zoning, when the bags can read as empty. Tested with the Windower stand-in only.
- [2026-12-28] The owner checked the Character, Inventories and Equipment pages in the game: no problems reported.
- [2026-12-28] Character, Inventories and Equipment pages with the game's item icons (add-on 0.8, asked by the owner). Looked at in demo mode at 420 and 1500 pixels.
- [2026-12-28] The owner checked the Currencies page in the game: the amounts match.
- [2026-12-28] A Currencies page behind a coins icon in the sidebar (step 38, add-on 0.7). Looked at in demo mode at 420 and 1500 pixels. Not checked in the game.
- [2026-12-28] The bottom bar counts as `WotG: done/required/total` (step 39).
- [2026-12-28] The owner checked the quest links and their marks in the game: they work (step 26).
- [2026-12-28] The owner checked the game's clock (step 22): the app's time matches the game's.
- [2026-12-28] New README screenshots, with the sidebar and the bottom bar. In a narrow window 940 high the sidebar scrolls to reach Settings.
- [2026-12-28] Names of quests and missions in the texts open them in the app, marked ✓ when completed and ◆ while you are on them (step 26). Looked at in demo mode at 1280 pixels. Not checked in the game.
- [2026-12-28] The app follows the game's own clock while you play (add-on 0.6, step 22). Tested with made-up times, not in the game.
- [2026-12-28] The owner checked the bar at the bottom in the game: it works (step 37).
- [2026-12-28] The quest checker knows the three Adoulin missions the server names differently.
- [2026-12-28] The owner tested in the game, no problems reported: arrow and ticking, Undo tick, maps by floor, spawn maps, walking routes and travel choices, claim warning, Warp Ring, Superwarp commands, search, clock and wait notification.
- [2026-12-28] A bar at the bottom with Vana'diel's time, day and moon, jobs, gil, story progress, EXP to the next level and inventory (task 36). Looked at in demo mode at 330, 480 and 1440 pixels. Not checked in the game.
- [2026-12-28] A click on a step reads it, with Continue from here to go on from it; a click on the time shows the day, date, moon, coming days and resets (tasks 33 and 34). Looked at in demo mode at 420 and 1500 pixels. Tested in the game by the owner.
- [2026-12-28] A desktop notification when the new day the current step waits for starts, also with the app closed (task 24). A test notification was sent through the timer; not seen with a real wait. Tested in the game by the owner.
- [2026-12-28] A passed wait shows "A new day has dawned" instead of the warning (task 34). Tested in the game by the owner.
- [2026-12-28] Abyssea quests, and Rise of the Zilart and Chains of Promathia missions, as stubs, in the sidebar. Looked at in demo mode. Not checked in the game.
- [2026-12-28] Treasures of Aht Urhgan as stubs: 48 missions and 70 quests, in the sidebar as ToAU. Looked at in demo mode. Not checked in the game.
- [2026-12-28] Step 27: the two Bastok quests *Cait Sith* waits for are now listed before it, and the titles of *Cait Sith* and *Cavernous Maws* link to the mission's page. The other missions already had their quests before them.
- [2026-12-28] The other 36 Rhapsodies missions and Seekers of Adoulin (missions and quests) as stubs: one step with BG Wiki's words, a place where one is known. Looked at in demo mode at 420 and 1400 pixels. Not checked in the game.
- [2026-12-28] More places for those stubs: 158 with a spot, 52 with only a zone, 28 without. Zone-only steps tested, not looked at in the window. Not checked in the game.
- [2026-12-28] Teleport steps show the command of the Superwarp add-on when the player has it. All commands checked against Superwarp's own name matching; not used in the game.
- [2026-12-29] Abyssea has a required line: the 15 main storyline quests, the 9 zone quests and the 3 that open them, so its counter reads done/required/total. Tested; not looked at in the window or checked in the game.
- [2026-12-29] The Abyssea quests are in order instead of by name: the storyline first, then by zone, fame level and chain. Tested; not looked at in the window.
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

## Quest Companion (the in-game add-on)

### Current Focus
1.0.2 is released on GitHub. Not tried in the game. The owner tested A1-A4, L1-L3, L6-L9, M1, M2 and M4 of the in-game checks on 2026-12-31; the other checks there wait until after 1.0.


### After 1.0
- The in-game checks not done yet: B to K, L4, L5, M3 (clean install) and N (0.99.9 to 0.99.11) in `TESTING.local.md` (private, not committed).

### Immediate Next Steps
- Spots no walking line reaches (`ISLANDS`): their mesh is cut off there (ledges, doors, warps). The route ends in a straight guess. Fixing one needs the way in, seen in the game (`JOINS` in `tools/build_roads.py`).

### Judged, left as it is (2026-12-31)
- Step notes that name another square than the marked spot: of the far ones, the rest mean another place (a zone entrance, an escort's goal) or have several possible positions on the server (markings, martellos, Memory Flux, Woh Gates and Kuftal Tunnel `???`, the four Quicksand Caves `???`). Only the game can settle those; one-square differences are borders.
- `check_quest.py`'s 41 ERROR lines are false alarms: items and events another server script handles, and incense spots that are one `???` that moves.
- Bug hunt: the generator scripts in `tools/` were read and the shipped texts scanned for wiki markup, nothing found. `questcompass/` apart from `guide.py` and parts of `wiki.py` were not proven (mostly the archived app's code).
- Maps: In some vendor zones (Abyssea among them) there is no walking line. No source for the Nyzul Isle and Colosseum maps.

### Later
- No way known yet: Empyreal Paradox (behind a porter in The Garden of Ru'Hmet; no walking data for the zone), and battle or instance zones such as Dynamis, Nyzul Isle, Walk of Echoes, Provenance.
- Long walk estimates that may be gaps in the walking lines, not real detours: in Reisenjima, Castle Oztroja [S], Castle Zvahl Keep [S], Woh Gates, Rala Waterways. (Abyssea has no walking lines at all: the map shows a straight line there.)
- Bug hunt: every Lua file of the add-on and `tools/*.py` read once (2026-12-31).

### Far Future
Ideas asked for by the owner, not planned and not to be built until asked. They don't hold back other tasks.
- A phone app that connects with Quest Companion.
- Grow from a quest companion into a general companion that can do it all.

### From Quest Compass (relevant here, not yet done)

### Active Bugs / Blockers
- None known.

### Recently Completed
- [2026-12-31] Version 1.0.2: the data is in `guide.db` and `bg-wiki/words.db` instead of 510 files, after Windower's review. Tests; not tried in the game.
- [2026-12-31] Version 1.0.1: the Superwarp and Unload FastCS buttons can be switched off in Settings (both on at first). Tests; not tried in the game.
- [2026-12-31] Versions 0.99.9 to 0.99.11: a map you miss on Upgrades leads to the quickest vendor or to where it is got; In Defiant Challenge's crumb spots and seven squares fixed; routes through Delkfutt's Tower porters. Tests; not tried in the game.
- [2026-12-31] Version 0.99.8: cutscene estimates include the scenes' pauses (Betrayal at Beaucedine's end: 4 min before, 10 now); reading times timed earlier are dropped once. Tests; the owner checked it in the game.
- [2026-12-31] Version 0.99.7: bug hunt in ``: table and battle template code no longer shows in four quests' BG Wiki texts; Wrath of the Opo-opos has its bag sign again; `check_quest.py` knows `scan`, keeps each nation's missions apart and knows six more server spellings. Tests; not tried in the game.
- [2026-12-31] Versions 0.99.3 and 0.99.4: Windower's copy without BG Wiki's text; 137 step sentences reworded (four still match, on long mission and item names); `build_data.py` no longer deletes `db/locks.lua`; the release takes only files in git. Tests; not tried in the game.
- [2026-12-31] Versions 0.98 to 0.99.1: saving is crash-safe; instance maps left off Upgrades; a zone's floors are no longer lost when two planning jobs read them. `LICENSE` and readme in the add-on folder, release build script, Windower files. Tests; not tried in the game.
- [2026-12-31] Version 0.89: removed the 25 older repeated place names; Runic Seal (Aht Urhgan instance map), the Waughroon Shrine exit and Grilau have their right floor or square again. Tests; not checked in the game.
- [2026-12-31] Version 0.88: review of 0.87: removed 16 repeated place names that overrode older spots (floor numbers were lost), restored the Jack of … wiki links, `merge.py` now builds on the project's current files. Tests; not checked in the game.
- [2026-12-31] Version 0.87: real steps for 67 more quests and missions (`agy`), Aht Urhgan missions among them; 351 stubs left. Tests and checker; not read through or checked in the game.
- [2026-12-31] Version 0.99.2: cutscene times for 94 more steps in 77 quests and missions, Crossroads of Time among them: `tools/build_cutscenes.py` now takes a scene that plays on walking into the next zone (13 steps; the rest its older rules found on this run). Tests; not tried in the game.
- Version 0.86: fixed five progress and map bugs with regression tests in `tests/test_addon.lua` and `tests/test_guide.py`.
- [2026-12-31] Version 0.82: regression tests for ending route framing, gathering spots at the same coordinates on different floors and clearing the second map's zoom on logout.
- [2026-12-30] Version 0.74: real steps for 129 more quests and missions (Claude 115, `agy` 14); 418 stubs left. Tests and checker; not read through or checked in the game.
- [2026-12-30] Version 0.69: real steps for 21 more main missions (`agy`); 547 stubs left. Tests; not read through or checked in the game.
- [2026-12-30] Version 0.64: real steps for 212 more quests and missions (Claude 164, `agy` 48). Tests and checker; not read through or checked in the game.
- [2026-12-30] Versions 0.49 and 0.51 to 0.56: the owner reports them checked in the game. Older "not tried" notes below are out of date.
- [2026-12-30] Version 0.51: the items a step asks for are looked for in every bag, and about 50 more quests have them listed (`BRING` in `tools/build_data.py`), Dancers in Distress among them. Run with a stand-in only.
- [2026-12-30] Version 0.49: a picture of the monster in the map window. All 1002 models drawn once with LuaJIT without its compiler: 928 pictures, 74 none, no errors, 0.08 s at most. Not tried in the game.
- [2026-12-30] Version 0.48: a `//qcm` command while there is no player (zoning) no longer swaps the loaded memory for an empty one. The saved file was never at risk. Covered by a test; not tried in the game.
- [2026-12-30] Versions 0.34 to 0.47: the owner tested all open in-game checks on the private test server and reports they work. Not tried on retail there.
- [2026-12-30] Version 0.45: the new ways (the four doors and the Abyssea maws tried) were tested by the owner on the private test server: they seem to work. Not tried on retail.
- [2026-12-30] Version 0.46: cutscenes are timed, and reading times use the median speed of your last 50 (off under Settings). Run with a stand-in only.
- [2026-12-30] Version 0.45: routes checked between all quest steps. Added the ways in that had none or a long detour: Chateau d'Oraguille (was by Bostaunieux Oubliette), Heavens Tower, Celennia Memorial Library, Silver Knife and the nine Abyssea zones. Planned with the add-on's own code; not tried in the game.
- [2026-12-30] Version 0.36: step 3 of In a Haze of Glory says to wait before 18:00, and a chat line comes at 18:00. Tested in the game by the owner: works.
- [2026-12-30] Version 0.35: the Search field takes typing without the game getting the keys. Tested in the game by the owner, including with the chat line open and Alt+Tab while typing: works.
- [2026-12-30] Version 0.20: the ♦ behind a quest you are on, and clicks on names late in a marked line. Tested in the game by the owner: works.
- [2026-12-30] Version 0.44: mission texts said Bastok's quest was needed, also on the San d'Oria or Windurst line. The BG Wiki wording is left as it is. Covered by a test; not tried in the game.
- [2026-12-30] Version 0.43: a step read ahead stayed open on the next quest, so the route could lead to that quest's step. Covered by a test; not tried in the game.
- [2026-12-30] Version 0.42: after switching characters the map window opened where the last one had it. Run with a stand-in only.
- [2026-12-30] Version 0.41: `//qcm next` got stuck on map 1 after one round; a click after typing threw search results back to the top. Both covered by tests; not tried in the game.
- [2026-12-30] Version 0.40: Log, Records: type a name in the field; done, active and locked records say so, and a locked one says what opens it. Tested in the game by the owner against the game's own menu: works.
- [2026-12-30] Version 0.39: a wait's countdown updates by itself. Run with a stand-in only.
- [2026-12-30] Version 0.38: a Superwarp button types a route's command in chat and sends it. Run with a stand-in only.
- [2026-12-30] Version 0.37: 17 more steps with set hours show the wait (Hall of the Gods, night monsters and others). Run with a stand-in only.
- [2026-12-30] Version 0.36: Rholont's step in In a Haze of Glory shows a wait until 18:00 game time. Run with a stand-in only.
- [2026-12-30] Version 0.35: a field on the Search page to type in. The game gets no keys while it has the keyboard. Run with a stand-in only.
- [2026-12-30] Version 0.34: your map no longer changes where only another floor's ground is under you, or when the game briefly gives no position. Checked on the real zone file and with a stand-in; not tried in the game.
- [2026-12-30] Owner tested in the game, and it works: the Garlaige Citadel [S] route, no way back in Ghoyu's Reverie, the warnings, new-day wait, search, danger marks, Upgrades page and teleporter menus. The old Windower pull request is closed.
- [2026-12-30] Version 0.33: in a step's battlefield zone (Ghoyu's Reverie and six other quests' battles) no way back is shown. Run with a stand-in only.
- [2026-12-30] Version 0.31: the way north in Garlaige Citadel [S] goes up the I-8 hallway, as the H hallway only lets you south. Planned with the add-on's own code; not tried in the game.
- [2026-12-30] Version 0.30: the way in Garlaige Citadel [S] no longer goes through the Banishing Gates. Planned with the add-on's own code and drawn on the maps; not tried in the game.
- [2026-12-30] Version 0.29: the Guides page removed. Run with a stand-in only.
- [2026-12-30] Version 0.28: Settings grouped under headings with On/Off switches, among them for the ring warning and a new one for a Warp Ring left equipped. Run with a stand-in only.
- [2026-12-30] Versions 0.24 to 0.27: the rest of Quest Compass — day waits and their notice, ring warning, "?" help, monster and NPC search, danger marks (same as the app on 4 zones with the real maps), Upgrades page, expansion banners (rendered from the real files). Item icons left out with the bag pages. Not tried in the game.
- [2026-12-30] Owner reported these in-game checks as done (versions 0.15 to 0.22: reading time, teleports route, Warp Ring, Crystal tabs, striped line, window at login, Choose, resizing, text, wheel, Go back, Garlaige route, Log page, Size setting). No results given beyond "done".
- [2026-12-30] Version 0.23: text no longer runs past the window (Arial's real widths). Run with a stand-in only.
- [2026-12-30] Version 0.22: a Size setting (80% to 150%) for the windows and their text, and no teleports route row under My teleporters. Run with a stand-in only.
- [2026-12-30] Version 0.21: a Log page with the quests and missions under way and the Records of Eminence (not claimed, active, suggestions). Run with a stand-in only.
- [2026-12-30] Version 0.20: a check mark behind finished quests and missions named in a text, a diamond behind those under way, as in Quest Compass. Run with a stand-in only.
- [2026-12-30] Version 0.19: the way to Sauromugue's Cavernous Maw ([S] and present) goes through Garlaige Citadel, as the barrier at I-9/I-10 can't be passed. Planned with the add-on's own code from both sides; not tried in the game.
- [2026-12-30] Version 0.18: a Go back button after a click on a name, and the way to the Cavernous Maw of Sauromugue Champaign ([S] and present) goes round by H-9. Checked on the game's ground and with a stand-in; not tried in the game.
- [2026-12-30] Version 0.17: names in texts are links, as in Quest Compass, and maps open in a second window. The same names are found as by the app on all 8244 step texts; drawn with the real maps; not tried in the game.
- [2026-12-30] Version 0.16: faster route planning, lighter scrolling, no rebuild of unchanged parts on a redraw. Run with a stand-in only.
- [2026-12-30] Version 0.15: how long a step's cutscene dialog takes to read, as in Quest Compass. Matches the app on all 1070 events; not seen in the game.
- [2026-12-30] Version 0.14: the fastest missing teleports route, a Warp button at each home point, and no Back button. The order matches the app on 30 random trips; the window was run with a stand-in only.
- [2026-12-30] Version 0.13: Crystal's tabs are at the bottom of the window. Run with a stand-in only.
- [2026-12-30] Version 0.12: three styles, Mythril (default), Crystal and Cartographer, picked under Settings. The three styles look right in the game (user's word).
- [2026-12-30] Version 0.11: the way on the map is a striped line, as in Quest Compass, instead of dots. Run with a stand-in only.
- [2026-12-30] Version 0.10: the window opens by itself, what the game sent before a reload is kept right away, the bottom bar is gone (`//qcm times` for the coming days), and Windower loads the add-on at start. Run with a stand-in only.
- [2026-12-30] Version 0.9: routes and teleporting, ported from `travel.py` and `floors.py`. Matches the app on random trips, on floors and on walking lines; drawn with the real maps. Not tried in the game.
- [2026-12-30] Version 0.8: an expansion whose story is over is green, also with side quests left. Run with a stand-in and on the saved game logs; not seen in the game.
- [2026-12-30] Version 0.7: fixed two errors after a reload with a remembered quest (quest list not read yet). Reproduced with a stand-in; works in the game.
- [2026-12-30] Version 0.6: a completed expansion is green on the Expansions page. Run with a stand-in only.
- [2026-12-30] Version 0.5: progress from the quest logs, key items, inventory and cutscenes; character, inventory, equipment and currency pages dropped. Run with a stand-in only; the logic was compared with `guide.py` on random progress.
- [2026-12-30] Version 0.4: resizing drags an empty frame (it lagged in the game); more space between rows and buttons. Run with a stand-in only.
- [2026-12-30] Version 0.3: Quest Compass's window carried over (sidebar, quest view, pages, bottom bar). Run with a stand-in only.
- [2026-12-30] The map sits in a window: drag to move, resize at the corner, minimize, maximize, close. Worked in the game.
- [2026-12-30] Initialized project scaffold and repository, from the map test in `quest-compass`. That test worked in the game; this renamed copy was run with a stand-in only.

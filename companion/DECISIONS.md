# DECISIONS.md — Architecture Decision Log

- [2026-12-31] `quest-compass` has the Log, Go back after any link, "Don't sell" and map sellers too (`source/questcompass/records.py`, `upgrades.py`). `tools/build_locks.lua` also writes `source/questcompass/locks.json`, and `build_uses.py` also `source/bg-wiki/items/uses.json`, for it; `guide.db` and `words.db` did not change.
- [2026-12-31] `quest-compass` has the bag lines, the sellers and the step signs too, from `source/questcompass/guide.py`; the add-on keeps its own Lua. `build_shops.py` moved to `source/tools/`, shared.
- [2026-12-31] The tables once in `tools/build_data.py` (`DOORS`, `MAWS`, `CLIFF`, `BARRIER`, `GATES`, `BRING`, `AFTER`, `KEEP`, `GATHER`, `BATTLES`, `HOURS`, `HUNTS`) are in `source/questcompass/patches.py`, shared with the app, which now has them too. Older entries naming `build_data.py` for these mean that file.
- [2026-12-31] Maps come from `tools/build_maps.py`: who sells them and the price are facts from BG Wiki, positions from LandSandBoat; how to get the unsold ones is in words of our own, so none of it is wiki text and Windower's copy has it too.

- [2026-12-31] Delkfutt's Tower porters are `entrances` in `source/quests/places.json` without a `quest`: always open. Positions are the server's trigger areas.

- [2026-12-31] The size (about 12 MB) is not asked about on Windower's Discord: the owner's call, users choose whether to download.

- [2026-12-31] Two versions, asked by the owner: the GitHub release has everything; Windower's copy has no `bg-wiki/` (the only noncommercial part) and its code is BSD 3-clause. The add-on hides what needs that folder.

- [2026-12-31] 1.0 is also the version offered to Windower (asked by the owner). The repository stays GPL-3.0; `tools/build_release.py` puts the BSD 3-clause text Windower requires on the code in its copy only.

- An inventory test can specify a minimum `count` alongside `item`. It defaults to one. Breaking the Ice uses three for Rabbit Hides, and the trade event still proves the step after the hides are gone.

- [2026-12-31] Step texts no longer say how to get there (warps, Home Points, Survival Guides, "the fastest way"): the route does that — asked by the owner. Ways in that trigger a cutscene and ways through maps and instances stay.
- [2026-12-30] "Keep zooming in as you get closer" (off by default, shown only with "Zoom map to your route" on) takes the smallest part from 128 to 64 map pixels, with steps of 32 and half the margin — asked by the owner.
- [2026-12-30] "Zoom map to your route" (off by default) cuts parts of 128 to 512 map pixels in steps of 64, and keeps one while you are well inside it, so the picture doesn't change at every step; the wheel overrides it until the goal changes. Main map only.
- [2026-12-30] The wheel zooms a map by cutting the part in view out of its image into a file of its own (`lib/zoom.lua`, `map.crop`), in three steps (whole, 2x, 4x) — Windower can't show part of a picture. The part moves in eighths, so there are not too many files.
- [2026-12-30] A quest or mission is picked only from the expansion's button: Expansions, then that expansion's list. The quest page has no Choose bar and no quest name row (the title says it), only Back to the story after a pick — asked by the owner; unlike `quest-compass`. Looking at a list picks nothing.
- [2026-12-30] The quest data, its code and tools moved from `quest-compass` to `source/`, and new steps are written here — asked by the owner: the app is no longer maintained. Older entries naming `quest-compass` now mean `source/`.
- [2026-12-30] An optional step can have places to route to (`hunt` in `tools/build_data.py`): spawn points picked by position, one for each part of the zone — asked by the owner for the saplings. Dancers in Distress has them, and Daughter of a Knight's bulb step (`HUNTS`), where `quest-compass` shows no route.
- [2026-12-30] Each kind of travel, and Warp (ring, spell, scroll), can be switched off for routes under My teleporters, kept per character in `memory.unused` — asked by the owner. It doesn't change which teleporters you have or are told to claim.
- [2026-12-30] Items a step asks for are looked for in every bag but the recycle bin, and named per bag — asked by the owner. Steps still tick on the inventory only, as in `quest-compass`, and only it shows green: trades need the item there.
- [2026-12-30] Items `quest-compass` lists none of are picked by hand from the step texts (`BRING` in `tools/build_data.py`), with Windower's item ids — matching names by script also finds rewards and spells.
- [2026-12-30] Monster pictures are rendered on the player's machine from their own game files (`lib/model.lua`), a still three-quarter view facing you — asked by the owner; a Lua add-on can't draw 3D models, and game images can't be shipped. Model numbers are the emulator's (`db/models.lua`).
- [2026-12-30] The Warp Ring warning comes 5 seconds after you arrive in a zone with the ring on, not while you stand there putting it on — the owner asked for the warning; this moment is my reading of "still equipped".
- [2026-12-30] A Windower 4 add-on on its own, no desktop app — it follows from the in-game test of the map.
- [2026-12-30] Maps are read from the player's own game and XIPivot overlays, never shipped — game images can't be distributed.
- [2026-12-30] GPL-3.0-or-later — the owner's default. Windower's own add-on collection takes BSD only, so submitting there needs a new licence.
- [2026-12-30] `quest-compass` is the source, and as much of it as possible moves into the add-on — asked by the owner.
- [2026-12-30] The window is the add-on's own, from Windower primitives, texts and mouse events — asked by the owner. The map stays square.
- [2026-12-30] Every page is a list that scrolls a row at a time — Windower can't cut drawings off at an edge, and draws all text above all primitives, so nothing pops up over text.
- [2026-12-30] Quest data, BG Wiki text and icons are generated from `quest-compass` by `tools/` and committed — the add-on folder must work by itself.
- [2026-12-30] BG Wiki text ships in `questcompanion/bg-wiki/` under CC BY-NC-SA 3.0 — follows `quest-compass`, and many quests have no other text.
- [2026-12-30] While resizing only an empty frame follows the mouse; contents are drawn on release — redrawing at every step lagged the game.
- [2026-12-30] No pages for what the game shows itself (character, bags, equipment, currencies) — asked by the owner.
- [2026-12-30] No Guides page: the user found a page of BG Wiki links adds nothing
- [2026-12-30] Progress logic is a line-for-line port of `guide.py` in `lib/story.lua`; unlike the app, fully hand-ticked quests are passed over — ticks are what is left when the game tells nothing.
- [2026-12-30] `travel.py`, `floors.py` and the walking lines are ported line for line, so they can be compared with the app on the same input.
- [2026-12-30] Planning runs as a coroutine, a few milliseconds a frame, and pauses only inside that job — searching takes longer than a frame.
- [2026-12-30] Walking lines are cut at their crossings by `tools/build_data.py`, not in the game, and kept per zone.
- [2026-12-30] Superwarp's commands are shown, never sent — the add-on only reads. (Replaced below.)
- [2026-12-30] The window opens by itself once a character is in a zone; closing it lasts until the next login or reload — asked by the owner.
- [2026-12-30] No bottom bar, asked by the owner; the coming days stay reachable with `//qcm times`.
- [2026-12-30] The way on the map is many small squares, not a drawn image — Windower's primitives can't slant, and the stand-in can't tell whether the game reloads a rewritten image.
- [2026-12-30] Three styles, Mythril (default), Crystal and Cartographer, picked under Settings and kept per character — asked by the owner.
- [2026-12-30] Rounded corners and gradients are small images, coloured when built (`tools/build_icons.py`) — Windower only draws plain rectangles and textures.
- [2026-12-30] Crystal's tabs sit at the bottom of the window, as Cartographer's icons do — asked by the owner.
- [2026-12-30] No Back button, asked by the owner: the expansion's button leads to the quest from any other page, as in `quest-compass`.
- [2026-12-30] The teleports route is planned one job at a time with the route to the step, which goes first — both run on the game's thread.
- [2026-12-30] Cutscene reading times are worked out in the game by a port of `cutscenes.py`, over several frames, with no `pcall` around its pauses — no game text may be stored, and Lua 5.1 can't yield across one.
- [2026-12-30] A redraw takes over the objects of the last one (`ui.begin`/`ui.finish`) and sends only what differs — deleting and making everything flashed and left the map white while it loaded.
- [2026-12-30] No native drawing DLL as Chronicle has: scrolling stays on Windower's primitives, redrawing only the list — a DLL would be a second program to build and ship.
- [2026-12-30] Links are colour codes inside one text, and their places come from the estimated widths, scaled by the drawn width — Windower has no rich text, and separate texts would not line up.
- [2026-12-30] What a name offers takes a page of the guide, as Windower can't pop a menu up over text; maps open in a second window on a drawing surface of its own — asked by the owner.
- [2026-12-30] A Go back button after a click on a name, until you go elsewhere yourself — asked by the owner; there is still no general Back button.
- [2026-12-30] Cliffs that quest-compass's lines climb are mended in `tools/build_data.py` (a wall, the climbing lines left out, the way round added, no measured distances for the zone) — quest-compass is no longer kept up, and its meshes are not here to rebuild from.
- [2026-12-30] Sauromugue Champaign's barrier and cliffs are walls in `tools/build_data.py`, with no way round: the maw side is only reached from the Citadel. Replaces the way round by H-9, which crossed the barrier.
- [2026-12-30] The marks behind quest names are √ and ♦, not Quest Compass's ✓ and ◆ — the game's Arial has neither.
- [2026-12-30] Quests under way and Records of Eminence share one Log button with two lists — one more button still fits Crystal's tabs at the narrowest width.
- [2026-12-30] Record names, goals and rewards are read from Windower's resources in the game, not built into `db/` — they are there and stay current with Windower.
- [2026-12-30] Suggested records are the ones from Basics never done and repeatable general combat ones — neither quest-compass nor the game says which records are easy or unlocked.
- [2026-12-30] One Size setting scales the whole window, applied in `lib/ui.lua` to what goes to Windower and to the mouse — a font size alone would not fit the fixed layout. Font sizes are rounded down.
- [2026-12-30] Text widths are Arial's advance widths (from the metric-compatible Liberation Sans) plus 4% — the rough estimate let lines run past the window, and Windower only measures what it has drawn.
- [2026-12-30] The new-day notification is a chat line in the game, also while the window is closed — the add-on only reads and runs no programs.
- [2026-12-30] Item icons are not ported — Quest Compass shows them only on the bag and equipment pages, which are left out.
- [2026-12-30] Monsters and people are kept per zone in `db/zones/`, with one file of names — one table would be more than a Lua chunk may hold.
- [2026-12-30] A monster in more zones than one lists its zones under its name, and the map window shows one zone — working out all their floors at once would freeze the game.
- [2026-12-30] Banners are cut out of the game's compressed textures into DDS files in `data/` — the game's images can't be shipped.
- [2026-12-30] The three Banishing Gates of Garlaige Citadel [S] count as shut: `tools/build_data.py` cuts the lines through them, on their floor only, and adds two missing links — the owner could not open Gate #1. The present-day Citadel is left as it was.
- [2026-12-30] The arrow on the H hallway of Garlaige Citadel [S] map 1 means south only — it is on the game's map, and the owner asked why the way was not by I-8.
- [2026-12-30] A battle in a zone of its own is marked on its step (`BATTLES` in `tools/build_data.py`) instead of split into another step — nothing but the zone would tick such a step, and a lost fight would leave it wrong.
- [2026-12-30] Unlike `floors.py`, your own floor only counts ground within 2.5 yalms below you; else the last known map stays — ground of a lower floor showed through at ledges.
- [2026-12-30] While the search field has the keyboard, Windower's `keyboard_blockinput` blocks all of it — Chronicle's author found in the game that returning true from the keyboard event keeps no key from the game. It is a command to Windower, not to the game.
- [2026-12-30] The field takes the keyboard only on a click in it, not when the Search page opens, and gives it back after a minute without a key — a keyboard blocked by surprise is worse than one click more.
- [2026-12-30] A step that works at some hours is a wait with `from` and `to`, listed in `HOURS` in `tools/build_data.py`, told in chat the first time only — asked by the owner; a game night comes back every hour. Hours that only open a path, a shop or one of several sources get no wait.
- [2026-12-30] A Superwarp button by each command types it in chat (`input //...`), only on a click, one command a click — asked by the owner. No chaining of a whole route: each teleport needs you to stand by it.
- [2026-12-31] On a step whose text names FastCS, an installed FastCS gets an Unload button (`lua unload fastcs`), then Load until pressed — asked by the owner. Installed, not loaded: Windower does not tell. Not saved, as a restart of the game loads it again.
- [2026-12-30] What opens a record is taken from the Chronicle add-on (BSD 3-clause, notice kept in `db/locks.lua`) — the game sends no list of locked records, and `quest-compass` has none. Locked ones are left out of the suggestions.
- [2026-12-30] Doors and Cavernous Maws that the server has no zone line for are added by `tools/build_data.py` (`DOORS`, `MAWS`), unlike `quest-compass`, which shows no route there — they are always shown as open: the game's conditions (rank, Traverser stones) are not checked.
- [2026-12-31] A timed cutscene faster than 400 words a minute is not counted, and ones already saved are dropped on load (user report: Bonds That Never Die said under a minute; 33 of 50 saved times were skips or menus with many lines).
- [2026-12-30] Reading times use your own speed, the median words a minute of the last 50 timed cutscenes (asked by the owner; not in `quest-compass`) — from 5 on, for events of 50 words or more, so menus don't count. One file for all characters; the On/Off setting is per character.
- [2026-12-30] The whole story goes in the order the expansions came out until Wings of the Goddess's first mission is finished, then in `quest-compass`'s order, which starts there — a new character was sent to a Wings mission (the user's report).
- [2026-12-30] A picked expansion or quest lasts until logout or reload; then the window opens where the story is in the game — a character left in Wings of the Goddess opened on the original story (the user's report). Nation choices are kept. Unlike `quest-compass`.
- [2026-12-30] Optional steps after a quest (`AFTER` in `tools/build_data.py`) are ticked by hand only and hold the quest you were on until then (asked by the owner; not in `quest-compass`). Which quests have one was picked by hand from the steps, finishing texts and the full BG Wiki pages (0.55: the end of every walkthrough read, extra and closing dialogue included); advice for later and things to do before the quest ends are left out.
- [2026-12-30] "Only show monsters on map where you can't ride" goes by the zone alone (the emulator's mount flag), not by your level or whether you own a mount; off by default.
- [2026-12-30] Campaign battle units are left off the map's danger marks (asked by the owner; not in `quest-compass`). Which they are comes from BG Wiki and from having a place in a town [S] (`campaign` in `source/tools/build_search.py`), only in [S] zones; a few the wiki does not mark may still show.
- [2026-12-30] Progress from the game is left as it was during a cutscene or menu (player status 4) and while zoning (asked by the owner; not in `quest-compass`) — the game can send what finishes a step when its cutscene starts, which swiped away the step's text.
- [2026-12-30] A step's `cutscene` may list several events that play one after the other; their dialog is added up (user report: A Nation on the Brink said under a minute). The chains are written into the quest files from the server scripts, as only those say what follows what.
- [2026-12-30] A click on an item an NPC sells goes straight to the seller that is quickest to reach (asked by the owner; not in `quest-compass`). Sellers come from LandSandBoat (`source/tools/build_shops.py`); one only open at times (nation ranking, Astral Candescence) is left out when another always sells it; guild shops say their hours.
- [2026-12-30] A step with `scan` marks the gathering points the game has loaded (`lib/scan.lua`), and keeps a faint mark for one you walked away from until you are within 30 yalms and it is gone — asked by the owner for The Price of Valor; the points move, so no fixed positions are stored.
- [2026-12-30] Every gathering step scans, and every spot seen is kept in `data/points.lua` and drawn faint, also where the point has gone — asked by the owner; replaces forgetting a spot once you are close and it is empty.
- [2026-12-31] A cutscene's estimate is its reading time plus the script's pauses (instruction 0x1C, 60 ticks a second, the actor that waits longest) — reported: Betrayal at Beaucedine showed 4 min and took much longer. Motions and camera moves waited for otherwise are not counted. The 60 is from how the game counts frame delay, not measured.

## Formats and ways of checking (moved from HANDOFF.md, 2026-12-31)

**Monster pictures (0.49):** `lib/model.lua`, formats as in `teschnei/lotus-ffxi` (`ffxi/dat/os2`, `sk2`, `mo2`, `dxt3`); a bone's parent is the low byte of its field. `db/models.lua` from `tools/build_models.py <LandSandBoat checkout>` (`git sparse-checkout set data/zones`). Model file: 1300 + model below 1500, 51795 + model - 1500 below 3000, 99907 + model - 3000 from there; most from 3584 up have no model at that place, and equipped looks are left out. Copied to Windower's folder, not tried in the game.

**Checking that routes make sense:** plan from each step's place to the next with `travel.options`, everything owned and the game's real files; flag no way, walks over 7 minutes and ways over 10 minutes.

**Checking the logic without the game:** feed the same random progress to `guide.py` and `lib/story.lua` and compare `current`, `step`, `completed`, `active`. Last run: only differences were in Wings of the Goddess with everything done (which line's last quest is shown).

**Checking the teleports route:** give `Collector.plan` and `collect.plan` the same random progress and start; take the app's `ways` from `guide.Guide(...)`, a bare `Travel` measures no paths. Last run: 30 of 30 the same; 150 stops plan in 2.6 s of CPU without the JIT.

**Checking routes without the game:** give `Travel.options` in `travel.py` and `travel.options` in `lib/travel.lua` the same random trips (Lua node numbers are one higher); the same for `Floors.at` and `Roads.route` with the game folder. Last run: all the same but ties. Scripts were temporary.

**Checking the layout without the game:** dump the stand-in's `prims` and `texts` (positions, sizes, colours) from a copy of `tests/test_addon.lua` and draw them with ImageMagick.
- [2026-12-31] No Windower copy: they closed the pull request and the owner had it removed (BSD 3-clause build, `docs/windower-submission.md`). This replaces the Windower decisions above; one version, GPL-3.0.
- [2026-12-31] `quest-compass` and `quest-companion` are both maintained, and a change in one is made in the other — asked by the owner. Replaces the entries saying the app is archived or no longer kept up.

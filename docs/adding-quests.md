# Adding a quest or mission

Instructions for any agent. Do one quest at a time, in this order. Read `AGENTS.md` first; its rules hold here too.

**The main rule: never fill in a number or fact from memory.** Every event, item, key item, position and claim comes from one of the two sources below. If you can't find something, leave it out and report it. A missing detail is fine; an invented one sends the player the wrong way.

## Sources
1. **LandSandBoat**, a server emulator: all numbers. `SERVER` below is your checkout, outside this repository:
   ```
   git clone --depth 1 --filter=blob:none --sparse https://github.com/LandSandBoat/server.git SERVER
   git -C SERVER sparse-checkout set data/enums data/zones scripts/enum scripts/globals scripts/quests/crystalWar scripts/missions/wotg scripts/missions/rov scripts/missions/soa scripts/quests/adoulin scripts/quests/sandoria scripts/quests/bastok scripts/quests/windurst scripts/quests/jeuno scripts/quests/otherAreas scripts/quests/outlands scripts/quests/ahtUrhgan scripts/quests/abyssea scripts/missions/acp scripts/missions/amk scripts/missions/asa scripts/missions/sandoria scripts/missions/bastok scripts/missions/windurst scripts/missions/tvr
   ```
2. **BG Wiki**, the local copy: what the player does and what to look out for. `python3 tools/search_wiki.py --page "Quest Name"`. Also open the pages of the people, monsters and items in it. Don't fetch wikis from the web. If the tool can't find its files, **stop and say so**: a quest made without the wiki lacks half its content. The agent's own sandbox may be hiding `~/.local/share/bg-wiki`, see "Starting an agent".

When they differ, numbers come from LandSandBoat and what the player experiences from BG Wiki. Name each difference in your report.

## Stubs
A file with `"stub": true` has one step and only BG Wiki's words. Replace it with a real one: keep `order`, `requires`, `current`, `completed` and `finale`, write the steps as below and leave out `stub`. More steps than one need their lines in `LOCAL` (step 7).

## Steps
1. Find the script in `scripts/quests/crystalWar/`, `scripts/missions/wotg/` or `scripts/missions/rov/` and read all of it: each `section` is a stage. A script can say that a part is "not implemented": rely on the wiki there.
2. Read the wiki page. Match every line of its walkthrough with a stage of the script.
3. Write `quests/<name-in-lowercase-with-dashes>.json`. Use `quests/better-part-of-valor.json` as the example for a quest, `quests/cait-sith.json` for a mission.
4. Add missing spots to `quests/places.json`.
5. If you added a spot, run `tools/build_roads.py` for its zone (see the top of that file; a new zone goes in `DRAWN`, to get lines to draw).
6. Add new people, monsters and items named in your texts to `TERMS` in `vanasuite/wiki.py`, if they have a wiki page.
7. Run `tools/build_wiki.py <name>` for BG Wiki's own words. A quest with more than one step needs its lines in `LOCAL` in that file first; `tools/build_wiki.py --lines <name>` prints them with their numbers. Then run `tools/build_longer.py`, so no short name is linked inside a longer one.
8. Run the checks below and fix what they find.
9. Report.

## The quest file
| Field | What |
|---|---|
| `name`, `label`, `about` | The exact name; "Bastok quest 3" or "Mission 4", counting on from the files here (the number in the script's name starts at 0); one short sentence. |
| `order` | Place in the story, a whole number no other file uses. |
| `checked` | Always `false`: only the owner changes it, after playing it. |
| `mission` | Missions only: the number in `scripts/globals/missions.lua` (counted from 0). |
| `current`, `completed` | Quest: `{"log": 136, "bit": N}` and `{"log": 200, "bit": N}`, N from `scripts/globals/quests.lua`. Mission: `{"log": 128}` and `{"log": 216, "bit": 64 + mission}`. Rhapsodies: see below. |
| `requires` | The quest files that must be finished first: see `check` in the script's first section. `getCurrentMission(...) >= X` means the mission before X. |
| `instead` | Optional: the quest files that rule this one out, for quests of which only one can be done. Set it in both. |
| `open` | Optional: `true` where the game never marks the quest completed, so the story does not wait for it. |
| `bring` | Optional: `[{"item": id, "name": "...", "until": step}]`. `until` is the last step, counted from 0, at which the player still needs it. When any of several things you equip will do (a fishing rod), add `"any": "fishing rod"` and `"others": {"id": "name", ...}`; `item` and `name` are then the one to get without any. |
| `finished` | What the player received and what comes next. |
| `steps` | One for each thing the player does. |

Not in the quest file but in `vanasuite/patches.py`: optional steps after a quest, items to keep, battles in a zone of their own, steps that only work at some game hours, hunt spots, and doors, walls and shut gates.

### How many steps
Split the quest yourself: one step for each thing the player does. Before writing, list those things from the wiki page, and the script if there is one:
- a place to go to for something to happen, a person to talk to or a thing to examine;
- an item to get before it can be traded or used;
- something to meet first: Imprimaturs, fame, a level, another quest to do partway, a wait with something to do before it;
- a battle, and a talk or cutscene after it that the player has to start.

One step is right only when the player does a single thing. Choices that do the same job (one of five items, any of three entrances) stay one step, and so does what follows by itself. A step before the last one without a proven test gets `"done": []`. Name in your report each quest you kept at one step, and why.

A step has:
- `title`: the action, short. `note`: place with map square, and what happens or what you get.
- `head`: the action as an instruction. `text`: two to five sentences of help, see "Texts".
- `zone` and `spot`: where to go. Or `places`, `[[zone, "spot"], ...]`, when any of them will do. `zone` alone when the place in it isn't known. Leave both out when there is no one place. `from`, `{"zone": "spot"}`: which exit to take when the player is in that zone.
- `scan`: for a step that gathers, `{"zone": "name"}` with the game's name of the point (`{"81": "Logging Point"}`), one for each zone it can be done in. There the add-on marks the points it has loaded, and says so below the text by itself.
- `wait`: only when the step can't be done before a new day. `{"day": "game", "zone": true, "after": "quest-file"}`. `day` is `game` (Vana'diel day: `VanadielUniqueDay` in the script, "game day" on the wiki) or `earth` (real day, midnight in Japan). `zone` when a zone change is needed too. `after` is the quest whose end starts the wait; leave it out when it is the step before. Not for a wait that only comes after losing or a wrong trade: say that in the `text`. The wait of a next quest goes in that quest's file.
- `timer`: only for a step against the clock: `{"minutes": 30, "zone": 86}`, the zone it is played in. Counting starts on entering that zone. With `"battlefield": true` it starts when the game gives the Battlefield status there, for a battlefield in a zone you can be in before the fight.
- `cutscene`: optional, `"zone:number"`: the event of the step's cutscene when no test names it. A list when several play one after the other by themselves (the script starts the next one, or moves the player into an `onZoneIn` event): their dialog is added up. Only for the reading time; it never ticks the step. `tools/build_cutscenes.py SERVER` fills in the clear ones. It may be in another zone than the step's, as with a scene on entering a zone.
- `done`: a list of tests; the step is finished when **one** of them is true. Within one `{}`, **all** must be true:
  - `{"event": "zone:number"}`: a cutscene or talk has ended. The most used.
  - `{"active": true}`: the quest is in the log. For the step that starts it.
  - `{"key_item": id}`, `{"not_key_item": id}`, `{"item": id}`, `{"not_item": id}`: what the player holds.
    For a minimum quantity, use `{"item": id, "count": 3}`. The default is one.
    Never use a `not_` test alone: it is also true before the player ever had the thing, and then the guide skips to that step. Put the event before it in the same `{}`: `{"event": "zone:number", "not_item": id}`.
  - `{"in_zone": id}`: you are in that zone now. Only for a step that takes you into a battle zone of its own; it counts again once you are out.
  - `{"completed": true}`: only for the last step, and then as the only test.

`until` counts steps from 0; the checker counts them from 1 in its messages.

### Rhapsodies of Vana'diel
The same, except:
- `name` as on the wiki, `label` "Rhapsodies 2-14", `current` always `{"log": 65535}`, and no `completed` field. `mission` is the number in the server's `ROV` table; it has gaps.
- `page`: the wiki page, "Rhapsodies of Vanadiel Mission 2-14". The page by the mission's name is only a redirect and not in the local copy.
- The first step's `text` says what the player needs from other expansions or their nation, where the wiki or script names it.
- From mission 2-26 on, and for 2-8, the server has no script. Then the wiki is the only source for what happens, and `npcs.yaml` for positions. Such a step has no known event: write `"done": []`, and the player or a later step ticks it. Never make up an event. A `key_item` or `item` test is fine when the wiki names it and its number is in `data/enums/key_item.yaml` or `data/items.yaml`.
- If a cutscene plays in any of several towns or zones, use `places`.

### Seekers of Adoulin
Scripts are in `scripts/missions/soa/` and `scripts/quests/adoulin/`; most quests have none. Start from the stub and keep its `name`, `label`, `page`, `order`, `requires`, `current`, `completed` and `mission`.
- Mission: `current` is `{"log": 65535, "series": "soa"}` and there is no `completed` field.
- Quest: `current` is `{"log": 240, "bit": N}`, `completed` `{"log": 248, "bit": N}`.
- Without a script, the rules of the last Rhapsodies bullet but one hold: the wiki is the only source, and a step without a known event has `"done": []`.

### A Crystalline Prophecy, A Moogle Kupo d'Etat, A Shantotto Ascension
Scripts are in `scripts/missions/acp/`, `amk/` and `asa/`; `helpers.lua` there holds what they share. Start from the stub and keep its `name`, `label`, `page`, `order`, `requires`, `current` and `mission`.
- `current` is `{"log": 65535, "series": "acp"}` (or `amk`, `asa`) and there is no `completed` field.
- A script with no events (a "TODO") leaves the wiki as the only source: a step without a known event has `"done": []`.
- The last step's test stays `[{"completed": true}]`.

### Nation missions, The Voracious Resurgence and Abyssea
Start from the stub and keep its `name`, `label`, `page`, `order`, `requires`, `current`, `completed` and `mission`.
- Nation mission: scripts in `scripts/missions/sandoria/`, `bastok/`, `windurst/`. `current` is `{"log": 65535, "series": "bastok"}`, `completed` `{"log": 208, "bit": N}` with N the mission, plus 64 for Bastok and 128 for Windurst.
- The Voracious Resurgence: `scripts/missions/tvr/`. `current` is `{"log": 65534, "series": "tvr"}` and there is no `completed` field.
- Abyssea quest: `current` is `{"log": 224, "bit": N}`, `completed` `{"log": 232, "bit": N}`. There are hardly any scripts, and no teleporter or zone line leads into the zones: still add the spots.

### Choosing events
- Take the event that moves the script on (`setVar`, `setMissionStatus`, `quest:begin`), not the one that only repeats a hint.
- Events that follow each other by themselves (`startEvent` inside `onEventFinish`) are one step.
- An item the player must find is a step of its own, just before the one that uses it: who drops it, where, and at what level. Its `done` is `[{"item": id}, {"event": "..."}]`, with the event of the step that uses it.
- If a step gives a key item, test that too, as a second `{}`: the app forgets events, but a key item stays.
- A battle: use the cutscene after winning, not the event that ends the battle (10000 or 32001), which may also come after losing.
- `quest:begin` in an event means `{"active": true}`; `quest:complete` means the last step.
- A finished step also ticks off all the steps before it, except a step that tests an `item` or has `"any_order": true` (for things the player can do in any order).

### Cutscenes on entering a zone
If the script has `onZoneIn` with `prevZone == X`, the player must walk in from X; a teleporter doesn't start it. Then `zone` is **X, the zone before it**, and `spot` is X's exit to the other zone. Say so in the `text`.

## Spots
In `places.json`, under the zone's number: `"short-name": {"world": [x, north, height], "label": "Name, J-6"}`.
- The position is in `data/zones/<zone>/npcs.yaml`: `at: [x, height, north, rotation]`. **Mind the order**: `world` has north before height. If a name occurs more than once, use the one that the script names in its `!pos` line.
- For an exit, use a spot that exists, or the zone line in `quests/travel.json` (`lines`), labelled "To Bastok, J-9".
- The label's name must be the name in `npcs.yaml`, or the checker can't find it.
- The map square is on the wiki, and the checker compares it with the game's own map when the game is installed.
- A zone with more maps needs `"map"`, counted from 0. If you aren't sure which one, stop and report it.

## Texts
- Simple English, short sentences, spoken to the player ("Talk to..."). Own words: never copy sentences from the wiki.
- Don't write how to get to a step: no "go to G-7", no warps, Home Points, Survival Guides or "the fastest way". The route does that. Write only what a route can't know: an entrance that matters for the cutscene, that teleporting in won't trigger it, and the way through doors, maps and instances.
- Say what triggers it, what to bring, what you get, what a battle is like (levels, dangers, solo or not), waits for a new game day, what to do after losing, and what to check when nothing happens.
- Mention a free inventory slot only when the script gives an item, not for key items.
- If a step needs an item from the Auction House, also say how to get it without.
- The past is written with [S]: "Bastok Markets [S]", never "(S)".
- Give only facts from the sources. No advice of your own.

## Checks
All must pass:
```
python3 -B tools/check_quest.py SERVER quest-name
python3 -B -m unittest discover tests
```
Explain every `LOOK` in your report. An unused event is fine when it is only a hint, or belongs to another step's event; if not, a step is missing.

In the tests you may only change the counts in `test_story_order` (missions, quests and their total). If another test fails, your data is wrong: never change or skip a test for it.

## Stop and report instead of guessing
- The script is missing, or a stage in the wiki is not in it.
- `build_roads.py` prints that it can't reach a spot, or you would need a `JOINS`, `WALLS`, `avoid` or `hints` entry.
- A zone with several maps or floors, or one the player can enter at several places.
- You would have to change anything other than: the quest file, `places.json`, `roads.json` and `walks.json` (by the tool), `bg-wiki/<name>.json` (by the tool), `TERMS`, `LOCAL`, `DRAWN`, and the counts named above.

Don't commit. Never edit `bg-wiki/` by hand: step 7 makes the new quest's file, and the other files there stay as they are. Leave `spawns.json` and `travel.json` alone: their tools make them.

## Report
Short: files changed, what the checks printed, each `LOOK` explained, where the two sources differ, and what you were not sure of.

## Starting an agent
For the owner. An agent in a sandbox may not see folders outside the project. With `agy`, give them by name:
```
agy --model gemini-4-neon-low --mode auto --add-dir ~/.local/share/bg-wiki --add-dir ~/.config/vana-suite --add-dir SERVER --add-dir NAVMESHES --add-dir DRIVE_C \
  -p 'Read AGENTS.md and docs/adding-quests.md and follow them to add one quest: "Quest Name". SERVER is ..., the navigation meshes are in ...'
```
`DRIVE_C` is the folder with the game, as chosen in the app; without it map squares are not checked. In a trial on 2026-12-27 Gemini Neon Low did this well in about two minutes per quest; Hydrogen Low made mistakes in the order of the steps, and Neon High was stopped after four minutes without a file.

## Who to talk to

A step that sends the player to several people may list them: `"talk": [{"spot": "farouel", "gives": "up to 6 signatures", "say": ["Smilodons"]}]`. `spot` is in the step's zone in `places.json`, its label starting with the person's name, which must be a link name (`TERMS` in `vanasuite/wiki.py`). `say` shows on screen while you talk to them; leave it out when there is nothing to choose or hand over. `needs` lists the items they take, any one of them: `[{"item": 4545, "name": "Gysahl Greens", "count": 297}]`; the guide shows where you have them. A step's `"tally": {"key": "petition", "name": "Signatures", "need": 20}` shows a count the game tells only in chat; each `key` needs its chat line read in both add-ons.

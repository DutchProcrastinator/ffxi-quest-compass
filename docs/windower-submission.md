# Submitting to Windower (with 1.0; not sent)

Rules: https://github.com/Windower/Lua/wiki/Writing-Addons (read 2026-12-31): every code file starts with the BSD
3-clause text, add-on in `addons/<lowercase name>/` with `<name>.lua` and a readme, no `data/` committed.
`python3 tools/build_release.py` makes that in `dist/windower/`; put `addons.xml.entry` into `addons/addons.xml`.
Pull request to the `dev` branch of `Windower/Lua`, only when the owner says so.

The earlier request (https://github.com/Windower/Lua/pull/2626) was closed because it needed an app of its own.

## Open before sending (the owner's call)
- BSD 3-clause for the add-on's code in Windower's copy. This repository stays GPL-3.0.
- The data keeps other licences, which Windower's rules don't mention and may not accept: BG Wiki text
  (CC BY-NC-SA 3.0, noncommercial), positions made from LandSandBoat (GPL-3.0) and walking lines from xiNavmeshes
  (GPL-2.0). Ask on their Discord first.
- Size: about 13 MB in 670 files. Ask whether that is fine.

## Title
[questcompanion] new addon

## Text
Adds QuestCompanion, a quest and mission guide inside the game: the current step, its place on the game's own map
and the way there with the teleporters you have. This replaces #2626, which needed an app; this one needs nothing else.

- It injects and sends no packets and opens no network connection. The one command it sends to the game is a Superwarp
  command, when you click its button.
- The code is BSD 3-clause. Data files keep their sources' licences: BG Wiki text (CC BY-NC-SA 3.0) in `bg-wiki/`,
  and tables made from LandSandBoat and xiNavmeshes (GPL) in `db/`.
- About 13 MB, nearly all of it data.
- Only a small part of the quests have been tried in the game.
- The code was written with AI (Claude).

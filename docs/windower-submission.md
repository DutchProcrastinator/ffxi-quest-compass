# Submitting to Windower (sent 2026-12-31: https://github.com/Windower/Lua/pull/2629)

Rules: https://github.com/Windower/Lua/wiki/Writing-Addons (read 2026-12-31): every code file starts with the BSD
3-clause text, add-on in `addons/<lowercase name>/` with `<name>.lua` and a readme, no `data/` committed.
`python3 tools/build_release.py` makes that in `dist/windower/`; put `addons.xml.entry` into `addons/addons.xml`.
Pull request to the `dev` branch of `Windower/Lua`, from the branch `questcompanion` of the owner's fork. An update goes there, only when the owner says so.

The earlier request (https://github.com/Windower/Lua/pull/2626) was closed because it needed an app of its own.

## Decided
- The add-on's code is BSD 3-clause in Windower's copy. This repository stays GPL-3.0.
- Windower's copy has no `bg-wiki/` (noncommercial). The GitHub release has it.

## Title
[questcompanion] new addon

## Text
Adds QuestCompanion, a quest and mission guide inside the game: the current step, its place on the game's own map
and the way there with the teleporters you have. This replaces #2626, which needed an app; this one needs nothing else.

- It injects and sends no packets and opens no network connection. The one command it sends to the game is a Superwarp
  command, when you click its button. A button on some steps unloads or loads the FastCS add-on.
- The code is BSD 3-clause.
- The quest steps and descriptions are the add-on's own, written for it in its own words, with LandSandBoat and
  BG Wiki as sources for the facts. They work without the wiki's text.
- I left out the BG Wiki text, which the GitHub release has: its wording for the steps and the Don't sell lists.
  Its licence (CC BY-NC-SA 3.0) forbids commercial use and can't be changed to BSD, which allows it, and I did not
  want to bring other terms into your repository unasked. I can put it back, in its own marked folder, if you want it.
- About 12 MB, nearly all of it data.
- Only a small part of the quests have been tried in the game.
- The code was written with AI (Claude).

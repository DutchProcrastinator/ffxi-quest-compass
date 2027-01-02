# Vana'Suite

Writes where your character is and how far your quests are to files, for
[Vana'Suite](https://github.com/DutchProcrastinator/vana-suite): a quest guide in a window of its own, on Windows
and Linux. It shows the next step, the map and the way there.

The add-on shows nothing in the game. You need the app to see anything; download it from the link above.

It sends no packets and makes no network connection. It reads what the game client already knows, including some
incoming and outgoing packets, and writes files.

By default it sends no commands either. Only when you switch on Send these commands to the game in the app (off by
default), a click there runs a Superwarp travel command, or loads or unloads FastCS: the app leaves it in `command.txt`
and the add-on runs it. One button sends without that setting: Open companion in-game, under About, which loads the in-game
version and opens it. Nothing else is accepted.

## Load

    //lua load vanasuitelink

## Commands

    //qc              says whether your position was written yet (also //vsl)

## Files

Everything is written to the add-on's `data` folder.

- `position.json`: zone, position, facing and game time, up to 5 times a second while it changes.
- `progress.json`: key items, inventory, quest and mission logs, finished cutscenes, teleporters, currencies,
  Records of Eminence.
- `profile.json` and `items.json`: your character's name, jobs, skills and what is in your bags.
- `menus-*.txt`, `teleports-*.txt`, `logs-*.txt`, `currencies-*.txt`: per character, what the game only sends now and
  then, so that reloading the add-on does not lose it.

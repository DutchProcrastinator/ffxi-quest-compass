# Submitting the add-on to Windower

Sent on 2026-12-29: https://github.com/Windower/Lua/pull/2626, waiting for Windower's answer. It comes from the branch `questcompass` in
`~/Documents/Projects/ffxi/windower-lua` (clone of Windower/Lua, base `dev`, remote `fork`), with `addons/questcompass/` and
its entry in `addons/addons.xml`.

Changes Windower asks for: make them in `addon/questcompass/` here, raise the version, copy the folder to that branch,
commit and `git push fork questcompass`. After it is accepted: say in `README.md` that the launcher's Addons tab has it,
and send every later add-on change to Windower too.

## Title
[questcompass] new addon

## Text
Adds QuestCompass, the game side of [Quest Compass](https://github.com/DutchProcrastinator/ffxi-quest-compass), a quest
guide that runs in its own window on Windows and Linux and shows the next step, the map and the way there.

The add-on writes position and progress to JSON files in its `data` folder, and the app reads them.

- It injects and sends no packets and opens no network connection. It sends no commands to the game, unless the player
  switches that on in the app (off by default): then only Superwarp travel commands and FastCS load or unload, on a click.
- It reads incoming packets, and the outgoing menu answer (0x05B) to see which cutscenes and menus you finished.
- Without the app it shows nothing. The app is a separate download (GPL-3.0); only the add-on (BSD 3-clause) is in this
  pull request.
- The app shows Superwarp commands for teleport steps, with a button that copies them.
- Tested in the game with Wings of the Goddess only.
- The code was written with AI (Claude).

Is an add-on that needs an app of its own something you want in the launcher?

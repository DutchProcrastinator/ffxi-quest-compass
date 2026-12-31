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

- Read-only: it injects and sends no packets, sends no commands to the game and opens no network connection.
- It reads incoming packets, and the outgoing menu answer (0x05B) to see which cutscenes and menus you finished.
- Without the app it shows nothing. The app is a separate download (GPL-3.0); only the add-on (BSD 3-clause) is in this
  pull request.
- The app can show Superwarp commands as text for teleport steps. You type them yourself; neither the app nor this
  add-on sends them.
- Tested in the game with Wings of the Goddess only.
- The code was written with AI (Claude).

Is an add-on that needs an app of its own something you want in the launcher?

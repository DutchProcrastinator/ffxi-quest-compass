# DECISIONS.md — Architecture Decision Log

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
- [2026-12-30] Progress logic is a line-for-line port of `guide.py` in `lib/story.lua`; unlike the app, fully hand-ticked quests are passed over — ticks are what is left when the game tells nothing.
- [2026-12-30] `travel.py`, `floors.py` and the walking lines are ported line for line, so they can be compared with the app on the same input.
- [2026-12-30] Planning runs as a coroutine, a few milliseconds a frame, and pauses only inside that job — searching takes longer than a frame.
- [2026-12-30] Walking lines are cut at their crossings by `tools/build_data.py`, not in the game, and kept per zone.
- [2026-12-30] Superwarp's commands are shown, never sent — the add-on only reads.
- [2026-12-30] The window opens by itself once a character is in a zone; closing it lasts until the next login or reload — asked by the owner.
- [2026-12-30] No bottom bar, asked by the owner; the coming days stay reachable with `//qcm times`.
- [2026-12-30] The way on the map is many small squares, not a drawn image — Windower's primitives can't slant, and the stand-in can't tell whether the game reloads a rewritten image.

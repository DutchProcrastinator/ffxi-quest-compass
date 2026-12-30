# DECISIONS.md — Architecture Decision Log

- [2026-12-30] A Windower 4 add-on on its own, no desktop app — it follows from the in-game test of the map.
- [2026-12-30] Maps are read from the player's own game and XIPivot overlays, never shipped — game images can't be distributed.
- [2026-12-30] GPL-3.0-or-later — the owner's default. Windower's own add-on collection takes BSD only, so submitting there needs a new licence.
- [2026-12-30] `quest-compass` is the source, and as much of it as possible moves into the add-on — asked by the owner.
- [2026-12-30] The window is the add-on's own, from Windower primitives, texts and mouse events — asked by the owner. The map stays square.

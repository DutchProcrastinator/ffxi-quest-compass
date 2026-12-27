# DECISIONS.md — Architecture Decision Log

- [2026-12-27] A resizable window that the desktop docks, not an overlay in the game — asked by the owner.
- [2026-12-27] The add-on and the app talk through two small files — works through Wine and Flatpak without network settings, and is easy to test.
- [2026-12-27] The page is HTML in WebKitGTK — reuses the approved mock-up, and its layout adapts to the window's width.
- [2026-12-27] Positions come from the map table in `FFXiMain.dll`, found by a pattern and not a fixed address — covers 231 zones and should survive game updates. Checked against three known character positions.
- [2026-12-27] Map images are read from the player's own game and overlays — they can't be distributed.
- [2026-12-27] A cutscene counts as finished when the game answers it, not when it starts — a cancelled one would tick a step too early.
- [2026-12-27] Routes follow roads traced by hand per zone — the game has no path data that the app can use.
- [2026-12-27] Public repository with GPL-3.0 — the owner's default.

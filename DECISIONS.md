# DECISIONS.md — Architecture Decision Log

- [2026-12-27] A resizable window that the desktop docks, not an overlay in the game — asked by the owner.
- [2026-12-27] The add-on and the app talk through two small files — works through Wine and Flatpak without network settings, and is easy to test.
- [2026-12-27] The page is HTML in WebKitGTK — reuses the approved mock-up, and its layout adapts to the window's width.
- [2026-12-27] Positions come from the map table in `FFXiMain.dll`, found by a pattern and not a fixed address — covers 231 zones and should survive game updates. Checked against three known character positions.
- [2026-12-27] Map images are read from the player's own game and overlays — they can't be distributed.
- [2026-12-27] A cutscene counts as finished when the game answers it, not when it starts — a cancelled one would tick a step too early.
- [2026-12-27] Routes follow roads traced by hand per zone — the game has no path data that the app can use.
- [2026-12-27] Public repository with GPL-3.0 — the owner's default.
- [2026-12-27] Teleporters and zone lines come from LandSandBoat through a script — BG Wiki refuses automated reading, and the server data has coordinates, so the fastest way can be computed instead of written per zone.
- [2026-12-27] A teleporter is had, not had or unknown; the player's mark wins over the game — asked by the owner. Unknown ones are asked about only when they would be much faster.
- [2026-12-27] Waypoints and Cavernous Maws are marked by hand although the packet has masks for them — the bit order is not confirmed, and a wrong guess sends the player the wrong way.
- [2026-12-27] "Nation quests" are Bastok's, and there are seven of them — the first quest was Bastok's, and mission 8 can't start before the seventh, *Fire in the Hole*.
- [2026-12-27] The app follows one story order of missions and quests and moves on by itself; a choice by the player holds until that one is finished — no clicking while playing.
- [2026-12-27] A later quest that is under way proves the earlier ones, a mission does not — a mission becomes current before the quests it waits for are done.
- [2026-12-27] Cutscenes that play on entering a zone send the player to the zone before it — arriving by teleporter doesn't start them.

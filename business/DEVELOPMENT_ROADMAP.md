# Eclipsebound: Ashen Throne: Development Roadmap

> Checked against the code on 2026-12-15. Eclipsebound is a development build (0.9): playable from start to ending, not ready for sale. There are no sales, players, revenue, reviews or investors. Verified state: [../reports/AUDIT_REPORT.md](../reports/AUDIT_REPORT.md).

## Done (verified)

- Real-time combat, field exploration, 6 regions, bosses with phases, 30-floor tower.
- Visual-novel dialogue: portraits, emotions, typewriter, skip, auto, history, choices.
- Story director with 10 endings, all main endings reachable in automated route tests; New Game+.
- 14 languages including right-to-left Arabic and CJK fonts; hero name in any script.
- SQLite saves with backup; settings; touch controls.
- Windows EXE build with a self test of the built file.

## Next, in order

1. **Art pass** (free generation as quota allows): 6 NPC portraits, 5 region backgrounds, field sprites, icons.
2. **Public repository and first CI run**, fix whatever CI reports.
3. **Android APK** through CI; test on a device; switch to pygame-ce if the pygame recipe fails.
4. **Playtest and balance**: time per region, enemy HP tuned for common gear.
5. **Wire or remove** the unused route system and `story/mechanics.py` (owner decision).
6. **UI style pass**: menus and HUD in the same style as the dialogue screen; skill icons; victory screen.
7. **Release hygiene**: bundled Noto fonts, one-folder build for LGPL, signed EXE, translation review.
8. **Public demo** on itch.io; collect real feedback before any paid release.

# Eclipsebound: Ashen Throne: Technical Overview

> Checked against the code on 2026-12-15. Eclipsebound is a development build (0.9): playable from start to ending, not ready for sale. There are no sales, players, revenue, reviews or investors. Verified state: [../reports/AUDIT_REPORT.md](../reports/AUDIT_REPORT.md).

## Stack

| Part | Choice |
|---|---|
| Language, engine | Python 3.11+ (tested 3.13.14), pygame 2.6.1 (SDL 2.28) |
| Text shaping | arabic-reshaper 3.x plus a small bidi pass in `localization/rtl.py` |
| Data | JSON in `data/` (content in 14 languages) and `localization/` (UI strings) |
| Saves | SQLite with checksum and an automatic backup of the previous save |
| Windows build | PyInstaller 6.22, one-file EXE (`eclipsebound.spec`, `build_windows.bat`) |
| Android build | buildozer + python-for-android, SDL2 bootstrap (`buildozer.spec`), not yet built |
| CI | GitHub Actions: tests on Ubuntu and Windows, EXE build, experimental APK build (not yet run) |

## Layout

`main.py` runs a 1280x720 logical canvas scaled to the window, and a stack of screens.
`engine/` (session, art loader, atmosphere, names, self test), `ui/` (screens, field view, UI manager),
`combat/`, `world/`, `characters/`, `items/`, `quests/`, `story/` (director, endings, NG+), `save/`, `audio/`.
Story logic is data-driven: dialogue choices carry condition and result tokens (`trust_add_5`, `flag:x`,
`give_quest:id`) interpreted by `story/director.py`.

## Quality checks

| Check | Command |
|---|---|
| Unit and route tests (61) | `python -m pytest -q` |
| Lint | `python -m ruff check .` |
| Translation tables and story text | `python tools/i18n/merge.py --check`, `python tools/i18n/content.py check` |
| Full self test with screenshots | `python main.py --selftest --screenshot DIR` |

## Known technical debt

- `story/mechanics.py` and the route system are saved but not used by gameplay.
- Fonts come from the operating system; Noto fonts should be bundled.
- No frame-time measurements on low-end devices.

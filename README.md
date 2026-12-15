# Eclipsebound: Ashen Throne

An original dark-fantasy action RPG with an anime-style presentation, written in Python with pygame.
You play a *Returned*, a hunter who died and came back with memories of earlier cycles of the world.
Real-time combat on the field, visual-novel dialogue scenes, and choices that change hidden story
variables and lead to one of several endings. New Game+ ("Memory Echoes") carries knowledge into the next cycle.

> **Status: development build (0.9).** The game can be played start to finish and passes its
> automated tests. Most art is still a procedural placeholder. Only Elder Marcus and one background are
> painted so far (see [Visual audit](reports/VISUAL_AUDIT.md)). Not a stable release.

| Visual-novel dialogue | Choices that change the story |
|---|---|
| ![dialogue](docs/screenshots/dialogue.jpg) | ![choices](docs/screenshots/dialogue_choices.jpg) |
| **Real-time combat** | **Boss fight with phases** |
| ![combat](docs/screenshots/combat.jpg) | ![boss](docs/screenshots/boss.jpg) |
| **Character creation** | **World map** |
| ![creation](docs/screenshots/character_creation.jpg) | ![map](docs/screenshots/world_map.jpg) |
| **Arabic (right-to-left)** | **Japanese** |
| ![ar](docs/screenshots/lang_ar.jpg) | ![ja](docs/screenshots/lang_ja.jpg) |

*All screenshots were captured from the running game by its self test (`--selftest --screenshot`).*

## What is in the game (verified by tests)

- **Field and combat:** move, attack, 4 skill slots, dash with invulnerability, block and
  perfect block, potions, critical hits, status effects, enemy waves per region, boss lairs with phases.
- **Six regions:** Ashen Capital, Ashen Forest, Sunken Ruins, Scar Desert, Iron Peaks and the Black Castle.
  There are 7 NPCs, 16 quests (8 main, 8 side) and a 30-floor Tower of Trials.
- **Visual-novel scenes:** region background, character portrait with an emotion per line,
  typewriter text with a speed setting, skip, auto mode, history log and choice cards.
  Works with keyboard, mouse and touch.
- **Story:** 16 dialogues and 10 secret-journal entries. Choices change hidden variables
  (trust, knowledge, corruption …). There are 8 main endings plus neutral and "false peace". All 8 main endings
  are reachable through real choices, as tested in `tests/test_gameplay.py`. The True and Veil endings need a
  second cycle (NG+).
- **Progression:** 12 classes (7 starting classes that evolve into 5 more), 48 skills, attributes,
  items with rarities, shop, inventory and equipment.
- **Hero name:** any script (Cyrillic, Kazakh, CJK, Arabic …). It is validated, saved, and used in dialogue
  and endings.
- **14 languages:** ru, en, kk, de, fr, es, pt, it, pl, tr, zh, ja, ko, ar. Both the UI and all story text
  are translated. Arabic is right-to-left with joined letters, and each language uses a font that covers it.
  Translations beyond ru/en were made with AI help and still need native-speaker review.
- **Saves:** SQLite slots with an autosave and an automatic backup of the previous save.

## Running from source

```bash
pip install -r requirements.txt
python main.py
```

Python 3.11+ (tested on 3.13), pygame 2.6.

## Tests

```bash
python -m pytest -q                         # 61 tests: gameplay, story routes, saves, localization, fonts
python main.py --selftest --screenshot shots  # plays through every screen, 15 steps
ruff check .
```

## Builds

| Platform | How | State |
|---|---|---|
| Windows x64 | `build_windows.bat`: tests → PyInstaller → self test of the EXE | **built and tested** (frozen self test 15/15) |
| Android | `buildozer android debug` or the GitHub Actions workflow "Android build (experimental)" | **not verified**: no NDK/JDK on the dev PC, never run on a device |

Saves are stored in `%APPDATA%\Eclipsebound` on Windows and in private app storage on Android.

## Project layout

```
main.py              game loop, state machine, settings
engine/              art loader, names, paths, graphics, self test, session helpers
ui/                  screens (field, dialogue, menus), UI manager
combat/ world/       combat formulas, field simulation, regions
story/ quests/       story director, flags, endings, NG+, quest system
data/                content (world, quests, skills, dialogues, endings, secrets) - all 14 languages
localization/        UI tables per language, RTL support
tools/i18n/          translation sources, merge and content pipelines
tools/art_pipeline.py  turns generated images into game assets (cut-out, trim, manifest)
tests/               pytest suite
reports/             audits and reports
business/            product and ownership documents
```

## Reports

[Audit report](reports/AUDIT_REPORT.md) ·
[Visual](reports/VISUAL_AUDIT.md) ·
[Gameplay](reports/GAMEPLAY_AUDIT.md) ·
[Story](reports/STORY_AUDIT.md) ·
[Story branch map](reports/STORY_BRANCH_MAP.md) ·
[Platforms](reports/PLATFORM_AUDIT.md) ·
[Commercial](reports/COMMERCIAL_AUDIT.md) ·
[Asset licenses](ASSET_LICENSES.md)

## License

Code: MIT ([LICENSE](LICENSE)). Generated art: see [ASSET_LICENSES.md](ASSET_LICENSES.md).
pygame is LGPL-2.1 and arabic-reshaper is MIT.

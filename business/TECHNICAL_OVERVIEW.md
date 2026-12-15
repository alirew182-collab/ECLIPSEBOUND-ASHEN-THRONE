# Eclipsebound: Ashen Throne — Technical Overview

> **Статус документа (проверено 2026-12-15):** игра — сборка разработки 0.9, **не готова к релизу и продаже**. Продаж, пользователей, выручки и инвесторов нет. Все цифры рынка и выручки ниже — непроверенные оценки или гипотетические сценарии, а не факты и не прогноз. Проверенное состояние: [../reports/COMMERCIAL_AUDIT.md](../reports/COMMERCIAL_AUDIT.md), [../reports/AUDIT_REPORT.md](../reports/AUDIT_REPORT.md).

**Document Version:** 1.0  
**Date:** 2026-12-14  
**Status:** Internal draft — development build, not release-ready

---

## Technology Stack

| Layer | Technology | Version | Purpose |
|-------|-----------|---------|---------|
| Language | Python | 3.13 | Primary game logic |
| Game Engine | Pygame | 2.6.1 | Rendering, input, audio, windowing |
| Data Format | JSON | — | Game data (classes, items, skills, world, story) |
| Save Database | SQLite | Built-in | Player profiles, save slots, settings |
| Build Tool | PyInstaller | — | Windows EXE packaging |
| Android Build | Buildozer/Kivy | — | Android APK packaging (planned) |
| Version Control | Git | — | Source code management |
| CI/CD | GitHub Actions | — | Automated builds and tests |

---

## Architecture

### Modular Package Structure

```
dark_fantasy_rpg/
├── main.py                    # Game entry point
├── config.py                  # Game constants and settings
├── requirements.txt           # Python dependencies
├── eclipsebound.spec          # PyInstaller specification
├── build_windows.bat          # Windows build script
├── buildozer.spec             # Android build specification
├── characters/                # Player, enemies, bosses, NPCs, entities
├── combat/                    # Combat engine, effects, statuses, combos
├── items/                     # Item system, inventory, equipment, crafting
├── progression/               # Classes, skills, titles, achievements, awakening
├── quests/                    # Quest system, generator, log
├── world/                     # World map, regions, locations, scheduler
├── ui/                        # User interface, 15+ screens
├── engine/                    # State machine, graphics (particles, sprites)
├── audio/                     # Procedural sound manager
├── db/                        # SQLite save manager
├── story/                     # Story flags, routes, endings, NG+, secret journal
├── localization/              # 14 language JSON files + manager
├── tools/                     # Asset generation tools
├── release/                   # Release documentation
├── reports/                   # QA, build, compatibility reports
└── business/                  # Business and acquisition documentation
```

### Key Architectural Principles

1. **Separation of Concerns** — Each package handles a distinct domain (combat, items, quests, etc.)
2. **Data-Driven Design** — Game balance data in JSON, easily modifiable without code changes
3. **State Machine Pattern** — Screen-based UI with stack-based navigation
4. **Event-Driven Combat** — Turn-based within real-time framework with action queue
5. **Save/Load Abstraction** — All game systems implement as_dict()/from_dict() for serialization
6. **Localization Abstraction** — All UI text passes through t() translation function

---

## System Dependencies

### Runtime Dependencies

| Package | Version | License | Purpose |
|---------|---------|---------|---------|
| pygame | 2.6.1 | LGPL 2.1 | Core game engine |

### Build Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| pyinstaller | 6.22.3 | Windows EXE packaging |
| buildozer | — | Android APK packaging |
| kivy | — | Android UI framework (for Android port) |

### No External Runtime Dependencies

- No external asset packs required
- No external API keys required
- No network connectivity required
- No account system required
- All graphics and audio generated procedurally at runtime or bundled

---

## Save System Architecture

- **Storage:** SQLite database (saves.db)
- **Slots:** 5 save slots
- **Serialization:** JSON within SQLite TEXT field
- **Versioning:** Save format version "1.0.0"
- **Auto-save:** Every 5 minutes of playtime
- **Manual save:** Player-initiated at any time
- **Settings persistence:** Language, volume, fullscreen, graphics quality

---

## Performance Characteristics

| Metric | Value |
|--------|-------|
| Target FPS | 60 |
| Typical memory usage | ~100–150 MB |
| Typical CPU usage | <5% on modern hardware |
| Save file size | ~50–200 KB per slot |
| Install size | ~10–15 MB (Windows EXE) |
| Startup time | <2 seconds |

---

## Portability

- **Windows:** Standalone EXE, no Python installation required
- **Android:** APK via Buildozer/Kivy (build scripts provided)
- **Source:** Runs on any platform with Python 3.12+ and Pygame
- **No hardcoded paths:** Uses relative paths and os.path joins

---

## Extensibility

The architecture supports:

1. **New Classes** — Add to classes.json, create skill tree in skills.json
2. **New Items** — Add to items.json, define affixes and sets
3. **New Quests** — Add to quest_system.py or generate via QuestGenerator
4. **New Regions** — Add to world.json with connections and NPCs
5. **New Routes** — Add to story_routes.json with unlock conditions
6. **New Endings** — Add to story_endings.json with unlock conditions
7. **New Languages** — Add new JSON file to localization/
8. **New Mechanics** — Add to story/mechanics.py, register in Player class

---

## Code Quality

- **Modular design** — 50+ Python modules, each with single responsibility
- **Serialization** — All game state serializable via as_dict()/from_dict()
- **Error handling** — Try/except blocks at resource loading boundaries
- **Logging** — Warning and error logging for missing resources
- **Type hints** — Used where appropriate for maintainability

---

## Known Technical Limitations

1. **Procedural graphics** — All sprites are procedurally generated circles/shapes, not hand-drawn art
2. **Procedural audio** — All sound is synthesized, not recorded
3. **Single-player only** — No multiplayer or networking
4. **2D only** — No 3D graphics support
5. **Pygame engine** — Would need engine migration for console ports
6. **No editor** — Game data edited directly in JSON files

---

**END OF DOCUMENT**

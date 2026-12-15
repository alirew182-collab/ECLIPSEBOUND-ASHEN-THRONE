# Eclipsebound: Ashen Throne — Game Product Overview

> **Статус документа (проверено 2026-12-15):** игра — сборка разработки 0.9, **не готова к релизу и продаже**. Продаж, пользователей, выручки и инвесторов нет. Все цифры рынка и выручки ниже — непроверенные оценки или гипотетические сценарии, а не факты и не прогноз. Проверенное состояние: [../reports/COMMERCIAL_AUDIT.md](../reports/COMMERCIAL_AUDIT.md), [../reports/AUDIT_REPORT.md](../reports/AUDIT_REPORT.md).

**Document Version:** 1.0  
**Date:** 2026-12-14  
**Status:** Internal draft — development build, not release-ready

---

## Product Description

Eclipsebound: Ashen Throne is an original Dark Fantasy Action RPG set in the world of Ashar — a cyclical universe where the "Eclipse" periodically destroys and rebirths civilization. The player assumes the role of a "Returned" — an individual who died and returned to life with fragments of memory from previous cycles. The player must navigate political intrigue, ancient mysteries, and moral dilemmas while deciding the ultimate fate of the world.

---

## Core Gameplay Pillars

### 1. Real-Time Tactical Combat
- Real-time action combat with dodge, block, counter-attack, and combo systems
- Elemental damage types (fire, ice, lightning, poison, shadow, holy)
- Status effects (burn, chill, poison, shadow blight)
- Enemy resistances and armor calculations
- Boss fights with multiple phases and unique abilities
- Critical hits based on LUCK attribute

### 2. Deep Character Progression
- 12 playable classes with unique base attributes and playstyles
- 6 core attributes (STR, AGI, VIT, INT, WIS, LUCK) with free distribution
- Class evolution system (base → advanced → hidden classes)
- Secondary specialization (dual-class system)
- Skill tree with active and passive abilities
- Skill synergy system (combinations unlock bonus effects)
- Awakening system (rare ability unlocks at high levels)
- Titles and achievements system
- Levels 1–100 with XP-based progression

### 3. Item & Economy System
- 8 rarity tiers (Common → Ancient)
- 9 equipment types (sword, dagger, staff, bow, shield, armor, accessory, artifact, rune)
- Random affixes and unique properties
- Equipment sets with set bonuses
- Item upgrading system
- Crafting recipes
- Item dismantling (salvage) system
- Merchant buying/selling with dynamic pricing
- Full inventory management (60-slot capacity)

### 4. Narrative & Quest System
- Main storyline campaign with 4 major arcs
- 7 branching narrative routes with key decision points
- 10+ endings across 8 categories (True, Good, Bad, Worst, False, Neutral, Secret ×2, Eradicated)
- Side quests, daily quests, weekly challenges
- Hidden quests and secret quest chains
- Guild contracts and monster hunting
- Tower of Trials with escalating floors
- NPC relationships and dialogue system
- Quest objectives: kill, collect, talk, reach

### 5. World & Exploration
- 6 regions with distinct biomes (urban, forest, desert, mountain, ruins, dungeon)
- Regional travel system with connection-based accessibility
- Region discovery and visitation tracking
- NPCs with roles and dialogue
- Hidden locations and secret areas
- Boss arenas

### 6. New Game+ with Memory Echoes
- Playthrough history preserved across sessions
- Memory Echoes carry over knowledge between cycles
- Hidden variables persist (trust, betrayal, knowledge, corruption, etc.)
- Additional routes unlock in NG+ (Route 6: Truth, Route 7: Void)
- Alternate events and dialogue in subsequent playthroughs
- True Ending requires investigation across multiple routes

### 7. Full Multilingual Support
- 14 languages with complete UI translation
- CJK font support (Chinese, Japanese, Korean)
- Arabic RTL support
- Dynamic language switching without progress loss
- Variable substitution in dialogue ({player_name})

---

## Technical Architecture

- **Language:** Python 3.13
- **Engine:** Pygame 2.6.1
- **Data Format:** JSON (game data), SQLite (saves)
- **Architecture:** Modular OOP with separate packages:
  - `combat/` — Combat engine, effects, statuses, combos, boss phases
  - `characters/` — Player, enemies, bosses, entities, NPCs, attributes, stats
  - `items/` — Item system, inventory, equipment, crafting, economy, merchant, generator
  - `progression/` — Class tree, class evolution, skills tree, titles, achievements, awakening, synergies
  - `quests/` — Quest system, quest generator, quest log
  - `world/` — World map, regions, locations, scheduler
  - `ui/` — UI manager, 13 screens (main menu, game, pause, character creation, inventory, character, skill tree, quest log, world map, dialogue, boss, settings, save/load, secret journal, endings, NG+)
  - `engine/` — State machine, graphics (particles, sprites)
  - `audio/` — Procedural sound manager (SFX + music)
  - `db/` — SQLite save manager
  - `story/` — Story flags, routes, endings, NG+ system, secret journal, 20+ story mechanics
  - `localization/` — 14 language JSON files + localization manager

---

## Unique Selling Points

1. **Procedural Asset Generation** — All sprites, icons, and audio are procedurally generated, eliminating external asset dependencies
2. **Memory Echoes System** — Proprietary NG+ mechanic where player knowledge persists across cycles
3. **7 Narrative Routes** — Significantly different story experiences based on player choices
4. **True Ending Investigation** — Requires cross-playthrough investigation, not random guessing
5. **14-Language Support** — Including CJK and Arabic with proper font handling
6. **Zero External Asset Dependencies** — No licensed art, music, or code required to run

---

## Platform Support

| Platform | Status | Build Method |
|----------|--------|--------------|
| Windows 10/11 (x64) | ✅ Dev build tested on Windows 11 | PyInstaller one-file EXE |
| Android (API 24+) | ⬜ Not built, not tested | buildozer + python-for-android (pygame, SDL2 bootstrap) |
| macOS | ⬜ Not built | Python source runs natively |
| Linux | ⬜ Not built | Python source runs natively |
| Consoles | ⬜ Not planned | Would require engine migration |

---

**END OF DOCUMENT**

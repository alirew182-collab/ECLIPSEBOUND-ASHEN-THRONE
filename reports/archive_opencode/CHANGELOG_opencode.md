> **Archive.** Changelog written for the OpenCode prototype on 2026-12-14. Several entries describe systems that the code does not have (for example 8 rarity tiers; the game has 6). The current changelog is [CHANGELOG.md](../../CHANGELOG.md).

# Eclipsebound: Ashen Throne — Changelog

All notable changes to Eclipsebound: Ashen Throne will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [1.0.0] — 2026-12-14

### Added

- **Core Game Engine** — Python 3.13 + Pygame 2.6.1 based action RPG engine
- **Character System** — 12 classes (Warrior, Knight, Assassin, Mage, Necromancer, Summoner, Ranger, Paladin, Berserker, Spellblade, Shadow Hunter, Arcane Sovereign) with unique base attributes and playstyles
- **Attributes** — STR, AGI, VIT, INT, WIS, LUCK with free distribution
- **Levels 1–100** — XP-based progression with skill and attribute points
- **Class Evolution** — Base → Advanced → Hidden classes with stat requirements
- **Secondary Specialization** — Dual-class system at level 40+
- **Skill Tree** — Active and passive abilities with prerequisites and levels
- **Skill Synergies** — Combinations that unlock bonus effects
- **Awakening System** — Rare ability unlocks at levels 50, 75, 100
- **Titles and Achievements** — Unlockable titles with bonuses
- **Item System** — 8 rarity tiers (Common → Ancient), 9 equipment types
- **Random Affixes** — Items with random statistics
- **Equipment Sets** — Set bonuses for collecting matching items
- **Item Upgrading** — Increase item level with gold
- **Crafting System** — Recipes with ingredient requirements
- **Dismantling** — Salvage items for materials and gold
- **Merchant System** — Buy/sell with dynamic pricing based on rarity
- **Inventory** — 60-slot capacity with equipment management
- **Real-Time Combat** — Attack, dodge, block, counter-attack, combo system
- **Elemental Damage** — Fire, ice, lightning, poison, shadow, holy
- **Status Effects** — Burn, chill, poison, shadow blight
- **Resistances** — Attribute-based damage reduction
- **Boss Fights** — Multi-phase bosses with unique abilities
- **7 Narrative Routes** — Branching story paths with key decision points
- **10+ Endings** — True, Good, Bad, Worst, False, Neutral, Secret ×2, Eradicated
- **Hidden Variables** — Trust, betrayal, knowledge, corruption, moral alignment, etc.
- **Secret Journal** — 10 discoverable entries about world lore
- **New Game+** — Memory carryover between playthroughs
- **Memory Echoes** — Fragments of previous playthroughs
- **True Ending** — Requires investigation across multiple routes
- **14 Languages** — Russian, English, Kazakh, German, French, Spanish, Portuguese, Italian, Polish, Turkish, Chinese, Japanese, Korean, Arabic
- **CJK Font Support** — Chinese, Japanese, Korean character rendering
- **Arabic RTL Support** — Right-to-left text layout support
- **Dynamic Language Switching** — Change language without losing progress
- **Player Name Integration** — Custom hero name used in all dialogue and endings
- **World Map** — 6 regions with distinct biomes (urban, forest, desert, mountain, ruins, dungeon)
- **Region Travel** — Connection-based travel between regions
- **NPC System** — NPCs with roles, dialogue, and schedules
- **Quest System** — Main, side, daily, weekly, hidden, and secret quests
- **Quest Objectives** — Kill, collect, talk, reach types
- **Tower of Trials** — Escalating floors with rewards
- **Particle System** — Combat effects and damage numbers
- **Procedural Graphics** — All sprites and icons generated at runtime
- **Procedural Audio** — All SFX and music synthesized at runtime
- **SQLite Save System** — 5 save slots with auto-save every 5 minutes
- **Graphics Quality Settings** — Low/Medium/High/Ultra particle scaling
- **Fullscreen/Windowed Mode** — Resizable window support
- **UI Screens** — 13 screens including main menu, game, pause, inventory, character, skill tree, quest log, world map, dialogue, boss, settings, save/load, secret journal, endings, NG+

### Fixed

- Character creation name validation (empty names rejected)
- Save/load compatibility across playthroughs
- Combat engine return value handling (dodge, block, counter)
- Dialogue screen variable substitution ({player_name})
- Localization fallback to English for missing translations
- Multiple JSON parsing errors in localization files

### Changed

- Main menu now shows "New Game +" when previous playthroughs exist
- Game screen controls updated to include all hotkeys
- Settings screen includes graphics quality selection
- Combat log displays 7 recent entries instead of 5

### Removed

- None

### Deprecated

- None

---

## [0.9.0] — 2026-12-13

### Added

- Initial combat system
- Basic character progression
- Item generation
- Quest system
- World map with 6 regions
- 12 UI screens
- 10 language localizations

---

## [0.8.0] — 2026-12-12

### Added

- Core game loop
- Player and enemy classes
- Basic combat (attack, dodge)
- Inventory system
- Main menu

---

## [0.7.0] — 2026-12-10

### Added

- Pygame integration
- Window management
- Basic UI drawing
- State machine

---

## [0.6.0] — 2026-12-08

### Added

- Project structure
- Configuration system
- Basic asset generation

---

## [0.5.0] — 2026-12-06

### Added

- Project initialization
- Basic file structure

---

**END OF DOCUMENT**

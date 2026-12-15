# Eclipsebound: Ashen Throne — Development Roadmap

> **Статус документа (проверено 2026-12-15):** игра — сборка разработки 0.9, **не готова к релизу и продаже**. Продаж, пользователей, выручки и инвесторов нет. Все цифры рынка и выручки ниже — непроверенные оценки или гипотетические сценарии, а не факты и не прогноз. Проверенное состояние: [../reports/COMMERCIAL_AUDIT.md](../reports/COMMERCIAL_AUDIT.md), [../reports/AUDIT_REPORT.md](../reports/AUDIT_REPORT.md).

**Document Version:** 1.0  
**Date:** 2026-12-14  
**Status:** Internal draft — development build, not release-ready

---

## Completed Milestones

### Phase 1: Core Systems (Complete)
- [x] Python/Pygame game engine
- [x] Real-time combat with dodge, block, counter, combos
- [x] Character system (12 classes, 6 attributes, levels 1–100)
- [x] Item system (8 rarities, 9 types, crafting, upgrading, dismantling)
- [x] Inventory and equipment management
- [x] Merchant economy with dynamic pricing
- [x] Quest system (main, side, daily, weekly, hidden)
- [x] World map with 6 regions and biomes
- [x] NPC dialogue system
- [x] Boss fights with multiple phases
- [x] Particle effects and damage numbers
- [x] Procedural graphics and audio

### Phase 2: Narrative Systems (Complete)
- [x] 7 narrative routes with branching decisions
- [x] 10+ endings across 8 categories
- [x] Hidden variables (trust, betrayal, knowledge, corruption, etc.)
- [x] Secret journal with 10 discoverable entries
- [x] New Game+ with Memory Echoes system
- [x] True Ending requiring cross-playthrough investigation
- [x] Class evolution and hidden classes
- [x] Skill synergies
- [x] Titles and achievements

### Phase 3: Localization & UI (Complete)
- [x] 14 languages (Russian, English, Kazakh, German, French, Spanish, Portuguese, Italian, Polish, Turkish, Chinese, Japanese, Korean, Arabic)
- [x] CJK font support
- [x] Arabic RTL support
- [x] Dynamic language switching
- [x] 13 UI screens (main menu, character creation, inventory, character, skill tree, quest log, world map, dialogue, boss, settings, save/load, secret journal, endings, NG+, pause)
- [x] Player name integration in all dialogue and endings

### Phase 4: Build & Release Preparation (Complete)
- [x] Windows build script (build_windows.bat)
- [x] PyInstaller spec (eclipsebound.spec)
- [x] Android build spec (buildozer.spec)
- [x] Build instructions (BUILD_INSTRUCTIONS_RU.md)
- [x] Release README files (Windows + Android)
- [x] QA testing completed
- [x] Bug fixes applied

---

## Short-Term Roadmap (0–3 Months)

| Milestone | Description | Priority |
|-----------|-------------|----------|
| Windows EXE Build | Build and test standalone Windows EXE via PyInstaller | High |
| Android APK Build | Build and test Android APK via Buildozer/Kivy | High |
| GitHub Repository | Publish to GitHub with full documentation | High |
| GitHub Actions CI/CD | Automated Windows and Android builds | Medium |
| Steam Page Preparation | Store page, screenshots, description | Medium |
| QA Pass #2 | Full regression testing on builds | High |

---

## Mid-Term Roadmap (3–9 Months)

| Milestone | Description | Priority |
|-----------|-------------|----------|
| Hand-Drawn Art | Replace procedural sprites with hand-drawn 2D art | Medium |
| Voice Acting | Add voice acting to key dialogue scenes | Medium |
| Additional Regions | Expand world with 2–3 new regions | Medium |
| Additional Classes | Add 2–3 new playable classes | Low |
| Additional Endings | Add 2–3 new secret endings | Low |
| Controller Support | Add gamepad support | Medium |
| Cloud Saves | Add optional cloud save synchronization | Low |

---

## Long-Term Roadmap (9–18 Months)

| Milestone | Description | Priority |
|-----------|-------------|----------|
| Console Ports | Port to Nintendo Switch, PlayStation, Xbox | Low |
| DLC Content | Story DLC with new route and ending | Low |
| Multiplayer | Co-op or competitive multiplayer mode | Low |
| Localization Expansion | Add 5–10 additional languages | Low |
| Modding Support | Official modding tools and API | Low |
| Sequel Development | Eclipsebound: Ashen Throne II | Low |

---

## Resource Requirements

### Short-Term (0–3 Months)
- 1 Python/Pygame developer (builds, CI/CD)
- 1 QA tester (regression testing)
- 1 Technical writer (documentation, store page)
- Estimated cost: $15,000–$25,000

### Mid-Term (3–9 Months)
- 1 2D artist (hand-drawn sprites, UI)
- 1 Audio designer (voice acting, music)
- 1 Game designer (new regions, classes)
- Estimated cost: $60,000–$100,000

### Long-Term (9–18 Months)
- 1–2 Additional developers (console port, multiplayer)
- 1 Producer (project management)
- 1 Marketing manager (store optimization, PR)
- Estimated cost: $150,000–$250,000

---

## Risk Assessment

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| Build failures on Android | Medium | High | Test on multiple devices, use Buildozer best practices |
| Art asset production delays | Medium | Medium | Keep procedural fallback, hire additional artists |
| Steam discovery challenges | High | Medium | Early wishlist campaign, demo release |
| Localization quality issues | Low | Medium | Native speaker review for each language |
| Performance on low-end devices | Medium | Medium | Graphics quality settings, optimization passes |

---

**END OF DOCUMENT**

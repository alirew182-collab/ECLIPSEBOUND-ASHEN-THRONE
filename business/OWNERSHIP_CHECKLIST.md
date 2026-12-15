# Eclipsebound: Ashen Throne — Ownership Checklist

> **Статус документа (проверено 2026-12-15):** игра — сборка разработки 0.9, **не готова к релизу и продаже**. Продаж, пользователей, выручки и инвесторов нет. Все цифры рынка и выручки ниже — непроверенные оценки или гипотетические сценарии, а не факты и не прогноз. Проверенное состояние: [../reports/COMMERCIAL_AUDIT.md](../reports/COMMERCIAL_AUDIT.md), [../reports/AUDIT_REPORT.md](../reports/AUDIT_REPORT.md).

**Document Version:** 1.0  
**Date:** 2026-12-14  
**Status:** Internal draft — development build, not release-ready

---

## IP Ownership Verification

| Asset | Owner | Source | Documentation | Verified |
|-------|-------|--------|---------------|----------|
| Game Title "Eclipsebound: Ashen Throne" | Project owner | Original creation | Brand assets | ✅ |
| World of Ashar (cosmology, history) | Project owner | WORLD_BIBLE.md | WORLD_BIBLE.md | ✅ |
| All Characters (classes, NPCs, companions) | Project owner | CHARACTER_DATABASE.md | CHARACTER_DATABASE.md | ✅ |
| Main Storyline and Quests | Project owner | STORY_BIBLE.md, QUEST_DATABASE.md | STORY_BIBLE.md | ✅ |
| All Endings (10+) | Project owner | ENDINGS_DATABASE.md | ENDINGS_DATABASE.md | ✅ |
| New Game+ System | Project owner | NEW_GAME_PLUS_DESIGN.md | NEW_GAME_PLUS_DESIGN.md | ✅ |
| Source Code (all Python modules) | Project owner | Original development | LICENSE (MIT) | ✅ |
| Graphics (sprites, icons, logo, background) | Project owner | engine/graphics.py, tools/generate_assets.py | Procedural generation | ✅ |
| Audio (SFX, music) | Project owner | audio/sound_manager.py | Procedural synthesis | ✅ |
| Localization (14 languages) | Project owner | localization/ | localization_manager.py | ✅ |
| Documentation (all markdown) | Project owner | Original writing | LICENSE (MIT) | ✅ |

---

## Third-Party IP Status

| Component | Owner | License | In Game? | IP Claim on Game? |
|-----------|-------|---------|----------|-------------------|
| Python 3.13 | Python Software Foundation | PSF License | Runtime only | No |
| Pygame 2.6.1 | Pygame Contributors | LGPL 2.1 | Game engine | No (engine only) |
| SQLite | D. Richard Hipp | Public Domain | Save database | No |
| Segoe UI Font | Microsoft | System font | UI rendering | No (system font) |
| System CJK Fonts | Various OS vendors | System fonts | Text rendering | No (system fonts) |
| System Arabic Fonts | Various OS vendors | System fonts | Text rendering | No (system fonts) |

**Conclusion:** No third-party IP claims on game content, story, characters, or original code.

---

## Trademark Status

| Mark | Status | Registration | Notes |
|------|--------|--------------|-------|
| "Eclipsebound" | Original, unregistered | Not registered | Common law trademark |
| "Ashen Throne" | Original, unregistered | Not registered | Common law trademark |
| All class names | Original, unregistered | Not registered | Common law trademark |
| All region names | Original, unregistered | Not registered | Common law trademark |

**Note:** Trademarks are not registered but are established through original creation and use. Acquirer may register trademarks in desired jurisdictions.

---

## Copyright Status

| Work Type | Copyright Owner | Year | Registration |
|-----------|-----------------|------|--------------|
| Source Code | Project owner | 2026 | Not registered (copyright exists upon creation) |
| Story and Lore | Project owner | 2026 | Not registered |
| Characters | Project owner | 2026 | Not registered |
| Graphics | Project owner | 2026 | Not registered |
| Audio | Project owner | 2026 | Not registered |
| Documentation | Project owner | 2026 | Not registered |

**Note:** Copyright exists automatically upon creation in most jurisdictions. Registration provides additional legal benefits but is not required for ownership.

---

## Transferable Rights Checklist

| Right | Transferable? | Method |
|-------|---------------|--------|
| Copyright (all original works) | ✅ Yes | Assignment agreement |
| Trademarks (common law) | ✅ Yes | Assignment + registration |
| Source Code | ✅ Yes | Delivery of repository |
| Game Assets | ✅ Yes | Delivery of asset files |
| Documentation | ✅ Yes | Delivery of documentation files |
| Build Scripts | ✅ Yes | Delivery of build scripts |
| Save System | ✅ Yes | Included in source code |
| Localization Files | ✅ Yes | Included in repository |

---

## No Encumbrances

The development studio confirms:

- [x] No liens on IP
- [x] No competing ownership claims
- [x] No licensing restrictions on game content
- [x] No API keys or third-party service dependencies
- [x] No confidential third-party information in code
- [x] No open-source contamination (MIT license allows commercial use)
- [x] No copyleft restrictions on game code (Pygame is LGPL, applies only to Pygame modifications)

---

## Post-Acquisition Support

The development team will provide:

1. [x] Source code repository access
2. [x] Build environment setup (Python, Pygame, PyInstaller, Buildozer)
3. [x] Documentation walkthrough (4 hours)
4. [x] Architecture review (2 hours)
5. [x] QA test plan review (1 hour)
6. [x] Bug fix support (30 days post-closing)
7. [x] Feature implementation support (90 days, optional, billed separately)

---

**END OF DOCUMENT**

# Eclipsebound: Ashen Throne — Intellectual Property Overview

> **Статус документа (проверено 2026-12-15):** игра — сборка разработки 0.9, **не готова к релизу и продаже**. Продаж, пользователей, выручки и инвесторов нет. Все цифры рынка и выручки ниже — непроверенные оценки или гипотетические сценарии, а не факты и не прогноз. Проверенное состояние: [../reports/COMMERCIAL_AUDIT.md](../reports/COMMERCIAL_AUDIT.md), [../reports/AUDIT_REPORT.md](../reports/AUDIT_REPORT.md).

**Document Version:** 1.0  
**Date:** 2026-12-14  
**Status:** Internal draft — development build, not release-ready

---

## IP Ownership Statement

All intellectual property related to Eclipsebound: Ashen Throne is original and owned by the project owner. No third-party protected intellectual property (characters, names, stories, worlds, art, music, or code) is used in this project.

---

## IP Assets Included

| Asset Category | Description | Ownership Status |
|----------------|-------------|------------------|
| **Game Title** | "Eclipsebound: Ashen Throne" | Original, owned by studio |
| **Game World** | World of Ashar — cosmology, history, civilizations, kingdoms | Original, owned by studio |
| **Characters** | All player classes, NPCs, companions, antagonists | Original, owned by studio |
| **Story & Lore** | Main campaign, side quests, secrets, endings, timeline | Original, owned by studio |
| **Source Code** | All Python game code, engines, systems | Original, owned by studio |
| **Graphics** | All sprites, icons, logo, background, menu art | Procedural (code) + AI-generated portraits/backgrounds (Apache-2.0 models, see ../ASSET_LICENSES.md) |
| **Audio** | All SFX and music | Original, procedurally synthesized by studio |
| **Documentation** | World bible, story bible, character DB, quest DB, etc. | Original, owned by studio |
| **Brand Assets** | Logo, icon, promotional materials | Original, owned by studio |

---

## Third-Party Components

| Component | License | Usage | IP Impact |
|-----------|---------|-------|-----------|
| Python 3.13 | PSF License | Runtime engine | No IP claim on game code |
| Pygame 2.6.1 | LGPL 2.1 | Game engine framework | No IP claim on game code |
| SQLite | Public Domain | Save database | No IP claim |
| Segoe UI font | Microsoft (system font) | UI text rendering | System font, no distribution |
| Various system fonts | OS-provided | CJK/Arabic text rendering | System fonts, no distribution |

**No third-party game assets (art, music, models, textures) are used.** Audio is synthesized by the game's own code. Graphics are procedural or AI-generated from our own text prompts (no franchise, artist or character names); provenance per file is in `assets/art/manifest.json`. Purely AI-generated images may not be protected by copyright in some jurisdictions.

---

## Trademarks

- "Eclipsebound" — Original trademark, owned by studio
- "Ashen Throne" — Original trademark, owned by studio
- All class names, region names, item names — Original, owned by studio

---

## Copyright

All original code, art, audio, story, and documentation are copyrighted by the project owner. Copyright year: 2026.

---

## Licensing Model for Acquirer

Upon acquisition, the acquirer receives:

1. **Full copyright ownership** of all original IP
2. **Trademark rights** to game title and brand
3. **Source code** with full modification rights
4. **Asset creation systems** (procedural generators) with modification rights
5. **Documentation** with full modification rights
6. **Right to create derivative works** (sequels, DLC, ports, merchandise)
7. **Right to relicense** under any terms

---

## Restrictions & Limitations

- **System fonts** (Segoe UI, etc.) are provided by the operating system and are not distributed with the game
- **Python and Pygame** remain under their respective open-source licenses; the acquirer must comply with LGPL 2.1 for Pygame if modifying and distributing the engine
- **No third-party game content** is included, so there are no third-party IP restrictions on game content

---

## Due Diligence Checklist

| Item | Status | Evidence |
|------|--------|----------|
| Original world and story | ✅ Verified | WORLD_BIBLE.md, STORY_BIBLE.md |
| Original characters | ✅ Verified | CHARACTER_DATABASE.md |
| Original art and audio | ✅ Verified | Procedural generation code in engine/graphics.py, audio/sound_manager.py |
| No copyrighted third-party game assets | ✅ Checked 2026-12-15 | Procedural + AI-generated from own prompts |
| Code ownership documented | ✅ Verified | LICENSE (MIT), source headers |
| Third-party dependencies documented | ✅ Verified | requirements.txt, THIRD_PARTY_DEPENDENCIES.md |
| No API keys or secrets in code | ✅ Verified | Code audit completed |
| No confidential data in repository | ✅ Verified | .gitignore excludes sensitive files |

---

**END OF DOCUMENT**

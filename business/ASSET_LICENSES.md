# Eclipsebound: Ashen Throne — Asset Licenses

> **Статус документа (проверено 2026-12-15):** игра — сборка разработки 0.9, **не готова к релизу и продаже**. Продаж, пользователей, выручки и инвесторов нет. Все цифры рынка и выручки ниже — непроверенные оценки или гипотетические сценарии, а не факты и не прогноз. Проверенное состояние: [../reports/COMMERCIAL_AUDIT.md](../reports/COMMERCIAL_AUDIT.md), [../reports/AUDIT_REPORT.md](../reports/AUDIT_REPORT.md).

**Document Version:** 1.0  
**Date:** 2026-12-14  
**Status:** Internal draft — development build, not release-ready

---

## Asset License Summary

All graphics, audio, story, code, and documentation in Eclipsebound: Ashen Throne are **original creations** of the project owner, made with procedural generators and AI tools. The authoritative, up-to-date list is [../ASSET_LICENSES.md](../ASSET_LICENSES.md). No third-party protected game assets are used.

---

## Original Assets (Owned by the project owner)

| Asset Type | Description | Creation Method | License |
|------------|-------------|-----------------|---------|
| Source Code | All Python game code | Original development | MIT License (project owner) |
| World Design | World of Ashar, cosmology, history | Original writing | Project owner's copyright |
| Story & Dialogue | Main campaign, quests, dialogue | Original writing | Project owner's copyright |
| Characters | All classes, NPCs, companions | Original creation | Project owner's copyright |
| Graphics (Sprites) | Character sprites, item icons | Procedural generation | Project owner's copyright |
| Graphics (AI-generated) | Character portraits, backgrounds (`assets/art/`) | Qwen-Image / Z-Image-Turbo (Apache-2.0 models); provenance in `assets/art/manifest.json` | Copyright status of purely AI-generated images is uncertain — see ../ASSET_LICENSES.md |
| Graphics (Logo) | Game logo | Procedural generation | Project owner's copyright |
| Graphics (Background) | Menu background | Procedural generation | Project owner's copyright |
| Audio (SFX) | All sound effects | Procedural synthesis | Project owner's copyright |
| Audio (Music) | All background music | Procedural synthesis | Project owner's copyright |
| Documentation | All markdown documentation | Original writing | MIT License |

---

## Third-Party Components (Not Distributed with Game)

The following system components are used at runtime but are NOT distributed as part of the game assets:

| Component | Version | License | Distribution | Notes |
|-----------|---------|---------|--------------|-------|
| Python | 3.13.14 | PSF License | Runtime environment | Bundled inside the EXE by PyInstaller |
| Pygame | 2.6.1 | LGPL 2.1 | Game engine framework | Bundled with EXE via PyInstaller |
| SQLite | Built-in | Public Domain | Database engine | Bundled with Python |
| Segoe UI | System font | Microsoft | UI text rendering | System font, not distributed |
| Various system fonts | OS-provided | Various | CJK/Arabic text | System fonts, not distributed |

---

## Font Licensing

| Font | Source | License | Usage |
|------|--------|---------|-------|
| Segoe UI | Microsoft Windows | Proprietary (system) | UI text (default fallback) |
| Microsoft YaHei | Microsoft Windows | Proprietary (system) | CJK text (Windows) |
| SimHei | Microsoft Windows | Proprietary (system) | CJK text (Windows) |
| PingFang | Apple macOS | Proprietary (system) | CJK text (macOS) |
| Noto Sans CJK | Google | SIL OFL 1.1 | CJK text (Linux fallback) |
| DejaVu Sans | DejaVu Project | DejaVu License | Arabic/Latin fallback (Linux) |
| Arial | Microsoft/Monotype | Proprietary (system) | Arabic text (Windows fallback) |

**Note:** All fonts listed are system fonts provided by the operating system. No font files are distributed with the game. The localization manager attempts to load system fonts; if unavailable, Pygame's default font is used.

---

## Third-Party Code Licenses

| Component | License | Obligations |
|-----------|---------|-------------|
| Python 3.13 | PSF License | Include copyright notice |
| Pygame 2.6.1 | LGPL 2.1 | Include copyright notice, allow modification/reverse engineering of Pygame portion |
| SQLite | Public Domain | No obligations |

**Pygame LGPL 2.1 Obligations:**
- If Pygame is modified, changes must be made available
- Users must be able to replace Pygame with a modified version
- Copyright notice must be included in distribution
- PyInstaller bundles Pygame with the EXE, which satisfies distribution requirements

---

## Asset Attribution (For Acquirer)

When distributing Eclipsebound: Ashen Throne, the following attribution should be included:

```
Eclipsebound: Ashen Throne
Copyright (c) 2026 Eclipsebound Studio (project owner)
All rights reserved.

Powered by Python 3.13 and Pygame 2.6.1 (LGPL 2.1)
```

---

## IP Warranty

The project owner states that (unverified by any third party):

1. All original code, art, audio, story, and documentation are created by the project owner with AI coding and art tools (see ASSET_LICENSES.md)
2. No third-party copyrighted game assets (art, music, models, textures) are used
3. All third-party libraries are used in accordance with their respective licenses
4. No trademarked names, characters, or stories from existing franchises are used
5. The project owner intends to hold the right to transfer ownership of all original IP

---

**END OF DOCUMENT**

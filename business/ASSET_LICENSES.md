# Eclipsebound: Ashen Throne — Asset Licenses

**Document Version:** 1.0  
**Date:** 2026-12-14  
**Status:** Internal — Acquisition Ready

---

## Asset License Summary

All graphics, audio, story, code, and documentation in Eclipsebound: Ashen Throne are **original creations** of the autonomous development studio. No third-party protected game assets are used.

---

## Original Assets (Studio-Owned)

| Asset Type | Description | Creation Method | License |
|------------|-------------|-----------------|---------|
| Source Code | All Python game code | Original development | MIT License (studio-owned) |
| World Design | World of Ashar, cosmology, history | Original writing | Studio copyright |
| Story & Dialogue | Main campaign, quests, dialogue | Original writing | Studio copyright |
| Characters | All classes, NPCs, companions | Original creation | Studio copyright |
| Graphics (Sprites) | Character sprites, item icons | Procedural generation | Studio copyright |
| Graphics (Logo) | Game logo | Procedural generation | Studio copyright |
| Graphics (Background) | Menu background | Procedural generation | Studio copyright |
| Audio (SFX) | All sound effects | Procedural synthesis | Studio copyright |
| Audio (Music) | All background music | Procedural synthesis | Studio copyright |
| Documentation | All markdown documentation | Original writing | MIT License |

---

## Third-Party Components (Not Distributed with Game)

The following system components are used at runtime but are NOT distributed as part of the game assets:

| Component | Version | License | Distribution | Notes |
|-----------|---------|---------|--------------|-------|
| Python | 3.13.14 | PSF License | Runtime environment | Not bundled with EXE (PyInstaller includes Python runtime) |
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
Copyright (c) 2026 Autonomous Indie Studio
All rights reserved.

Powered by Python 3.13 and Pygame 2.6.1 (LGPL 2.1)
```

---

## IP Warranty

The development studio warrants that:

1. All original code, art, audio, story, and documentation are created by the studio or its authorized contractors
2. No third-party copyrighted game assets (art, music, models, textures) are used
3. All third-party libraries are used in accordance with their respective licenses
4. No trademarked names, characters, or stories from existing franchises are used
5. The studio has full right to transfer ownership of all original IP

---

**END OF DOCUMENT**

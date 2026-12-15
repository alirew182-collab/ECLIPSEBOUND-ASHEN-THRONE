# Eclipsebound: Ashen Throne — Business Overview

> **Статус документа (проверено 2026-12-15):** игра — сборка разработки 0.9, **не готова к релизу и продаже**. Продаж, пользователей, выручки и инвесторов нет. Все цифры рынка и выручки ниже — непроверенные оценки или гипотетические сценарии, а не факты и не прогноз. Проверенное состояние: [../reports/COMMERCIAL_AUDIT.md](../reports/COMMERCIAL_AUDIT.md), [../reports/AUDIT_REPORT.md](../reports/AUDIT_REPORT.md).

**Document Version:** 1.0  
**Date:** 2026-12-14  
**Status:** Internal draft — development build, not release-ready  
**Classification:** Confidential — For Potential Acquirers, Publishers, and Investors

---

## Executive Summary

Eclipsebound: Ashen Throne is an original Dark Fantasy Action RPG developed for Windows and Android platforms. The game features a fully realized original universe, deep character progression, real-time tactical combat, multiple narrative routes, 10+ endings including a hidden True Ending, full New Game+ with Memory Echoes system, and 14-language localization.

The project is presented as a work-in-progress intellectual property with documented architecture, an automated test suite and a tested Windows build, and full legal documentation.

---

## Product at a Glance

| Attribute | Value |
|-----------|-------|
| **Product Name** | Eclipsebound: Ashen Throne |
| **Genre** | Dark Fantasy Action RPG |
| **Platforms** | Windows 10/11 (x64), Android (API 24+) |
| **Engine** | Python 3.13 + Pygame 2.6.1 |
| **Target Audience** | RPG enthusiasts, ages 16+, fans of dark fantasy, soulslike, and narrative-driven games |
| **Estimated Playtime** | 15–25 hours (single route), 40–60+ hours (full completion incl. NG+) |
| **Replayability** | High — 7 narrative routes, 10+ endings, NG+ with Memory Echoes |
| **Languages** | 14 (Russian, English, Kazakh, German, French, Spanish, Portuguese, Italian, Polish, Turkish, Chinese, Japanese, Korean, Arabic) |
| **Business Model** | Premium single-player purchase (one-time sale) |
| **Development Status** | Playable start to finish, automated tests pass; art mostly placeholder; not release-ready |

---

## Core Value Proposition

1. **Original IP** — All world, characters, story, art, and audio are original. No licensed or third-party protected IP is used.
2. **Deep Narrative Architecture** — 7 branching routes, 10+ endings, player choices with long-term consequences spanning multiple playthroughs.
3. **New Game+ with Memory Echoes** — A proprietary system where knowledge and discoveries persist across playthroughs, unlocking the True Ending only after investigation across multiple routes.
4. **Full Multilingual Support** — 14 languages including CJK and Arabic, with proper font handling and RTL support.
5. **Commercial-Ready Packaging** — Tested Windows EXE; Android APK not yet built; CI workflows written but not yet run; asset provenance documented.
6. **Structured for handover** — Clean architecture, documented code, no hidden dependencies, full IP ownership documentation.

---

## Target Markets

- **Primary:** PC (Steam, GOG, Epic Games Store) — Dark Fantasy RPG audience
- **Secondary:** Mobile (Google Play Store) — Premium RPG segment
- **Tertiary:** Bundle platforms, regional stores (Kazakh, Turkish, etc.)

---

## Competitive Advantages

| Feature | Eclipsebound | Typical Indie RPG |
|---------|-------------|-------------------|
| Original IP | ✅ Yes | Often derivative |
| Multilingual (14 languages) | ✅ Yes | Usually 1–3 |
| NG+ with Memory Echoes | ✅ Yes | Rare |
| Multiple narrative routes (7) | ✅ Yes | Often linear |
| True Ending requiring investigation | ✅ Yes | Rare |
| Commercial-ready builds | ⚠ Windows dev build only | Often prototype-quality |
| Full documentation | ✅ Yes | Often missing |
| IP ownership documentation | ✅ Yes | Often unclear |

---

## Acquisition Considerations

### What the Acquirer Receives

- Complete source code (Python, Pygame)
- All game assets (graphics, audio, JSON data)
- Complete documentation (world bible, story bible, character database, quest database, endings database, route flowchart, hidden variables, NG+ design)
- Windows EXE (built and self-tested); Android build scripts (APK not yet built)
- Localization files (14 languages)
- Marketing materials, screenshots, brand assets
- Full legal documentation (IP ownership, third-party dependencies, licenses)
- Business documents (market analysis, monetization strategy, roadmap)

### Transferable Rights

- Full ownership of Eclipsebound: Ashen Throne IP
- All trademarks, logos, and brand assets
- All story, world, and character rights
- All source code and technical documentation
- All asset creation rights (original procedural generation systems)

### Post-Acquisition Development Path

The architecture is modular and documented. A new development team can:

1. Replace procedural graphics with hand-drawn art
2. Add voice acting to existing dialogue system
3. Expand world regions using existing region system
4. Add multiplayer/co-op using existing state machine architecture
5. Port to consoles (the Python/Pygame base can be wrapped or rewritten)
6. Add DLC content using existing quest and item systems

---

## Contact

For acquisition inquiries, publishing discussions, or investment opportunities, contact the project owner through the GitHub repository.

---

**END OF DOCUMENT**

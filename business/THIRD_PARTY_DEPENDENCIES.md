# Eclipsebound: Ashen Throne — Third-Party Dependencies

> **Статус документа (проверено 2026-12-15):** игра — сборка разработки 0.9, **не готова к релизу и продаже**. Продаж, пользователей, выручки и инвесторов нет. Все цифры рынка и выручки ниже — непроверенные оценки или гипотетические сценарии, а не факты и не прогноз. Проверенное состояние: [../reports/COMMERCIAL_AUDIT.md](../reports/COMMERCIAL_AUDIT.md), [../reports/AUDIT_REPORT.md](../reports/AUDIT_REPORT.md).

**Document Version:** 1.0  
**Date:** 2026-12-14  
**Status:** Internal draft — development build, not release-ready

---

## Runtime Dependencies

| Package | Version | License | Purpose | Critical? | Replaceable? |
|---------|---------|---------|---------|-----------|--------------|
| Python | 3.13.14 | PSF License | Primary programming language | Yes | No (entire codebase) |
| Pygame | 2.6.1 | LGPL 2.1 | Game engine (rendering, input, audio, windowing) | Yes | Yes (but requires rewrite) |
| SQLite | Built-in | Public Domain | Save database | Yes | Yes (could use JSON files) |

---

## Build-Time Dependencies

| Package | Version | License | Purpose | Critical? |
|---------|---------|---------|---------|-----------|
| PyInstaller | 6.22.3 | GPLv2 with exception | Windows EXE packaging | Yes (for Windows build) |
| Buildozer | — | Various | Android APK packaging | Yes (for Android build) |
| Kivy | — | MIT | Android UI framework | Yes (for Android build) |

---

## Development Dependencies

| Package | Version | License | Purpose |
|---------|---------|---------|---------|
| Git | — | GPLv2 | Version control |
| Various text editors | — | Various | Code editing |

---

## No External Runtime Dependencies

The game does NOT depend on:

- External API keys or services
- Cloud storage or databases
- User accounts or authentication
- Network connectivity (single-player offline)
- Third-party asset packs
- Licensed middleware (beyond Pygame)
- Game launcher or store client

---

## Dependency Risk Assessment

| Dependency | Risk Level | Impact if Unavailable | Mitigation |
|------------|------------|----------------------|------------|
| Python | Low | High (entire codebase) | Widely available, stable language |
| Pygame | Medium | High (core engine) | Could migrate to SDL2, Godot, or custom engine |
| SQLite | Low | Medium (saves only) | Could use JSON file storage |
| PyInstaller | Medium | Low (build only) | Alternative: cx_Freeze, manual distribution |
| Buildozer | Medium | Low (Android build only) | Alternative: manual Android setup, Kivy directly |

---

## Migration Path (If Pygame Becomes Unavailable)

If Pygame becomes unavailable or unsuitable, the game could be migrated to:

1. **SDL2 directly** — Pygame is a Python wrapper around SDL2. Core game logic could be ported with moderate effort.
2. **Godot Engine** — Would require complete rewrite in GDScript or C#, but offers better tooling and export options.
3. **Unity** — Would require complete rewrite in C#, offers best platform support.
4. **Custom Python + OpenGL** — Maximum control, maximum development effort.

Estimated migration effort:
- SDL2: 2–4 weeks
- Godot: 1–2 months
- Unity: 2–3 months

---

## No Hidden Dependencies

The project confirms:

- No hidden API keys
- No hidden cloud services
- No hidden authentication requirements
- No hidden subscription services
- No hidden licensing fees
- No hidden geographic restrictions

---

**END OF DOCUMENT**

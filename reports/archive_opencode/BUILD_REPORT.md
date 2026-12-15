> **⚠ НЕДОСТОВЕРНЫЙ АРХИВНЫЙ ДОКУМЕНТ.** Создан первоначальным генератором (OpenCode) до аудита 2026-12-14. Результаты в нём не подтверждены (на тот момент игра падала после «Новой игры»). Актуальные проверенные данные: [../AUDIT_REPORT.md](../AUDIT_REPORT.md).

# BUILD REPORT
# Eclipsebound: Ashen Throne

## Build Information
- **Project Name:** Eclipsebound: Ashen Throne
- **Version:** 1.0.0
- **Build Date:** 2026-12-14
- **Engine:** Python 3.13 + Pygame 2.6.1
- **Platform:** Windows 10/11 (x64), Android (planned)

## Windows Build
### Tool: PyInstaller
### Spec File: eclipsebound.spec
### Status: Prepared (PyInstaller not available in build environment)

The eclipsebound.spec file is configured with:
- Main entry: main.py
- Data assets: assets/, data/, localization/
- Icon: assets/gfx/app_icon.png
- Console: Hidden (windowed application)
- UPX compression: Enabled

### Build Command (to be run on Windows with PyInstaller):
```
pyinstaller eclipsebound.spec
```
or:
```
pyinstaller --noconsole --onefile --name "Eclipsebound" --add-data "assets;assets" --add-data "data;data" --add-data "localization;localization" --icon assets/gfx/app_icon.png main.py
```

### Output: dist/Eclipsebound.exe

## Android Build
### Status: Not built (build environment limitations)

The project is designed to be portable to Android. Possible approaches:
1. **Kivy + Buildozer:** Primary recommendation for Python-to-Android
2. **python-for-android:** Alternative packaging tool
3. **Godot Engine migration:** If Python-to-Android proves too complex

See ANDROID_COMPATIBILITY.md for detailed analysis.

## Dependencies
- pygame>=2.5.0
- Python 3.12+

## Asset Bundles
- assets/gfx/ - Procedural sprites, logo, icon, menu background
- data/ - Game data JSON (classes, items, skills, world, story routes, endings, dialogues, secrets)
- localization/ - 14 language JSON files (ru, en, kk, de, fr, es, pt, it, pl, tr, zh, ja, ko, ar)

## License
MIT License

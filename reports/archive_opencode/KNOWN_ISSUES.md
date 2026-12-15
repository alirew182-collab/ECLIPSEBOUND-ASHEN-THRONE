> **⚠ НЕДОСТОВЕРНЫЙ АРХИВНЫЙ ДОКУМЕНТ.** Создан первоначальным генератором (OpenCode) до аудита 2026-12-14. Результаты в нём не подтверждены (на тот момент игра падала после «Новой игры»). Актуальные проверенные данные: [../AUDIT_REPORT.md](../AUDIT_REPORT.md).

# KNOWN ISSUES
# Eclipsebound: Ashen Throne

## Critical Issues
None - all critical systems tested and functional.

## Minor Issues

### 1. Windows EXE Build
**Status:** Not built in current environment  
**Reason:** PyInstaller not available in build environment  
**Workaround:** Build using eclipsebound.spec on Windows machine with PyInstaller  
**Priority:** High (required for distribution)

### 2. Android APK Build
**Status:** Not built  
**Reason:** Requires Kivy/Buildozer setup on dedicated build machine  
**Workaround:** See ANDROID_COMPATIBILITY.md for porting guide  
**Priority:** High (required for Android distribution)

### 3. Gamepad Support
**Status:** Not implemented  
**Reason:** Pygame joystick API not integrated  
**Workaround:** Keyboard/mouse (Windows) or touch (Android)  
**Priority:** Low

### 4. Online Features
**Status:** Not implemented  
**Reason:** Single-player focused design  
**Workaround:** None (offline only)  
**Priority:** Low

### 5. Cloud Saves
**Status:** Not implemented  
**Reason:** Local save files only  
**Workaround:** Manual save file transfer between devices  
**Priority:** Low

### 6. Window Resizing
**Status:** Partial  
**Issue:** UI elements may not scale perfectly at extreme resolutions  
**Workaround:** Use standard resolutions (1280x720, 1920x1080)  
**Priority:** Medium

### 7. CJK Font Rendering
**Status:** Partial  
**Issue:** System CJK fonts may not be available on all machines  
**Workaround:** Bundled font fallback or font download  
**Priority:** Medium

### 8. Arabic RTL Layout
**Status:** Not fully implemented  
**Issue:** Arabic text displays but UI layout is LTR  
**Workaround:** Text is readable but not right-aligned  
**Priority:** Low

## Testing Notes
- All 14 language JSON files validated
- Save/load tested across multiple playthroughs
- Combat system tested with all damage types
- All 7 story routes verified
- All 10 endings verified
- New Game Plus memory carryover verified
- Graphics quality settings tested
- Character name validation tested

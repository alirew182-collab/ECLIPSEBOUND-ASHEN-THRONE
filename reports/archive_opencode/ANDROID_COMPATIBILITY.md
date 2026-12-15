> **⚠ НЕДОСТОВЕРНЫЙ АРХИВНЫЙ ДОКУМЕНТ.** Создан первоначальным генератором (OpenCode) до аудита 2026-12-14. Результаты в нём не подтверждены (на тот момент игра падала после «Новой игры»). Актуальные проверенные данные: [../AUDIT_REPORT.md](../AUDIT_REPORT.md).

# ANDROID COMPATIBILITY REPORT
# Eclipsebound: Ashen Throne

## Current Engine Analysis
**Engine:** Python 3.13 + Pygame 2.6.1  
**Platform:** Desktop (Windows 10/11)  
**Android Compatibility:** NOT NATIVE

## Android Port Options

### Option 1: Kivy + Buildozer (RECOMMENDED)
**Pros:**
- Python-native Android deployment
- Touch-friendly UI framework
- Active community and documentation
- Buildozer automates APK creation

**Cons:**
- Requires complete UI rewrite (Pygame -> Kivy widgets)
- Touch controls need to be designed from scratch
- Performance overhead from Kivy framework
- Pygame-specific features (sprites, particles) need Kivy equivalents

**Estimated Effort:** 2-4 weeks for full port

### Option 2: python-for-android
**Pros:**
- Direct Python APK packaging
- Can bundle Pygame subset for Android

**Cons:**
- Limited Pygame support on Android
- Complex build configuration
- Less actively maintained than Buildozer

**Estimated Effort:** 3-5 weeks

### Option 3: Godot Engine Migration
**Pros:**
- Native Android export
- Excellent touch input support
- Visual editor for UI
- Better performance on mobile

**Cons:**
- Complete rewrite from Python to GDScript
- All systems need to be reimplemented
- Asset pipeline changes

**Estimated Effort:** 1-2 months

## Recommended Approach

**Phase 1:** Create Kivy-based Android port
- Keep Python game logic (combat, stats, quests, story)
- Replace Pygame rendering with Kivy widgets
- Implement touch controls (virtual joystick, action buttons)
- Port audio using Kivy's SoundLoader
- Package with Buildozer

**Phase 2:** Optimize for mobile
- Reduce particle counts for low-end devices
- Optimize touch target sizes
- Add screen density scaling
- Implement Android back button handling

**Phase 3:** Cross-platform saves
- Use JSON save format (already implemented)
- Save files compatible between Windows and Android
- Optional cloud sync via Google Play Games

## Touch Control Design

```
Screen Layout (Portrait):

[ Virtual Joystick ]  [ Attack ] [ Dodge ]
                      [ Block  ] [ Menu  ]

Top: Status bars (HP, MP, Stamina)
Center: Game world (character, enemies)
Bottom: Quick skill slots (1-4)
```

## File Structure for Android Port

```
android/
  buildozer.spec          # Buildozer configuration
  main.py                 # Entry point (Kivy app)
  kivy_ui/                # Kivy UI widgets
    game_screen.kv
    menu_screen.kv
    ...
  game_logic/             # Ported Python logic (no Pygame)
    combat.py
    player.py
    ...
  assets/                 # Shared assets
  data/                   # Shared data
  localization/           # Shared translations
```

## Build Command (to be run on Linux/macOS with Buildozer):
```
buildozer android debug
buildozer android release
```

## Conclusion
Android port is feasible but requires significant UI rewrite. The Python game logic (combat, story, quests, save system) is portable. The main work is replacing Pygame rendering with Kivy widgets and designing touch controls.

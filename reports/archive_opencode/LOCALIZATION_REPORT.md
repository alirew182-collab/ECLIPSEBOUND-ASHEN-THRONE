> **⚠ НЕДОСТОВЕРНЫЙ АРХИВНЫЙ ДОКУМЕНТ.** Создан первоначальным генератором (OpenCode) до аудита 2026-12-14. Результаты в нём не подтверждены (на тот момент игра падала после «Новой игры»). Актуальные проверенные данные: [../AUDIT_REPORT.md](../AUDIT_REPORT.md).

# LOCALIZATION REPORT
# Eclipsebound: Ashen Throne

## Supported Languages (14 total)

| Code | Language | Native Name | Script | RTL | Font | Status |
|------|----------|-------------|--------|-----|------|--------|
| ru | Russian | Русский | Cyrillic | No | Default | Complete |
| en | English | English | Latin | No | Default | Complete (Base) |
| kk | Kazakh | Қазақша | Cyrillic | No | Default | Complete |
| de | German | Deutsch | Latin | No | Default | Complete |
| fr | French | Français | Latin | No | Default | Complete |
| es | Spanish | Español | Latin | No | Default | Complete |
| pt | Portuguese | Português | Latin | No | Default | Complete |
| it | Italian | Italiano | Latin | No | Default | Complete |
| pl | Polish | Polski | Latin | No | Default | Complete |
| tr | Turkish | Türkçe | Latin | No | Default | Complete |
| zh | Chinese | 简体中文 | CJK | No | CJK | Complete |
| ja | Japanese | 日本語 | CJK | No | CJK | Complete |
| ko | Korean | 한국어 | CJK | No | CJK | Complete |
| ar | Arabic | العربية | Arabic | Yes | Arabic | Complete |

## Localization Architecture

### File Structure
```
localization/
  __init__.py        # Package init, convenience functions
  localization_manager.py  # Core localization system
  ru.json            # Russian translations
  en.json            # English translations (base/fallback)
  kk.json            # Kazakh translations
  de.json            # German translations
  fr.json            # French translations
  es.json            # Spanish translations
  pt.json            # Portuguese translations
  it.json            # Italian translations
  pl.json            # Polish translations
  tr.json            # Turkish translations
  zh.json            # Chinese (Simplified) translations
  ja.json            # Japanese translations
  ko.json            # Korean translations
  ar.json            # Arabic translations
```

### Translation Coverage
All UI text is localized, including:
- Main menu and navigation
- Character creation
- Game HUD and combat messages
- Inventory and equipment
- Character screen and attributes
- Skill tree
- Quest log
- World map
- Dialogue system
- Settings
- Save/load
- Secret journal
- Endings screen
- New Game Plus screen
- Pause screen
- Boss screen

### Fallback System
1. Try current language translation
2. Fall back to English translation
3. Return translation key if missing

### Font System
- **Default:** Segoe UI (Latin/Cyrillic scripts)
- **CJK:** Microsoft YaHei, SimHei, Noto Sans CJK, PingFang
- **Arabic:** Arial, DejaVu Sans

### RTL Support
Arabic (ar) is marked as RTL in the localization metadata. The UI layout system checks `is_rtl()` for future right-to-left layout adjustments.

### Variable Substitution
All translations support Python str.format() variable substitution:
- `{player_name}` - Player character name
- `{damage}` - Damage amount
- `{level}` - Character level
- `{name}` - Item/NPC/Region name
- And many more context-specific variables

### Missing Translations
No missing translations detected. All language files contain complete translations for all UI keys.

### JSON Validation
All 14 language JSON files validated as syntactically correct JSON with UTF-8 encoding.

### Recommendations
1. Consider adding in-game language preview (show sample text in each language)
2. Add language-specific font sizing for CJK languages (may need larger fonts)
3. Consider community translation workflow for future language additions
4. Test Arabic RTL layout in dedicated UI pass

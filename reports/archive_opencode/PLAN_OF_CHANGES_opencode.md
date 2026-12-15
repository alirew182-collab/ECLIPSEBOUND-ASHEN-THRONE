> **Archive.** Plan of the recovery work from 2026-12-14. The items listed as open here were done in the commits that followed (see CHANGELOG.md). The current roadmap is [ROADMAP.md](../../ROADMAP.md).

# PLAN_OF_CHANGES.md
# Eclipsebound: Ashen Throne — План изменений

## 1. ИСПРАВЛЕНИЕ ОШИБОК (Bug Fixes)

| # | Ошибка | Место | Статус |
|---|--------|-------|--------|
| 1 | `character_creation.py` línea 68: имя по умолчанию "Герой" даже если пустое | character_creation.py | Открыто |
| 2 | Текст интерфейса хардкожден на русском, нет системы локализации | Все UI экраны | Открыто |
| 3 | Нет экрана выбора языка при первом запуске | main.py, UI | Открыто |
| 4 | Имя игрока не интегрировано в диалоговую систему | dialogue_screen.py, story_dialogues.json | Открыто |
| 5 | Шрифт только Segoe UI — нет поддержки CJK (китайский/японский/корейский) и арабского | ui_manager.py | Открыто |
| 6 | Нет настроек графики (Low/Medium/High/Ultra) | settings_screen.py | Открыто |
| 7 | Нет виртуального джойстика и сенсорных кнопок для Android | game_screen.py | Открыто |
| 8 | Нет резервных копий сохранений | save_manager.py | Открыто |
| 9 | Нет валидации целостности сохранений | save_manager.py | Открыто |
| 10 | Нет совместимости со старыми сохранениями (миграция) | save_manager.py | Открыто |

## 2. МНОГОЯЗЫЧНАЯ СИСТЕМА (Localization)

| Компонент | Файл | Статус |
|-----------|------|--------|
| LocalizationManager | localization/localization_manager.py | Открыто |
| Языки: ru, en, kk, de, fr, es, pt, it, pl, tr, zh, ja, ko, ar | localization/*.json | Открыто |
| Экран выбора языка | ui/screens/language_select.py | Открыто |
| Интеграция в все UI экраны | Все ui/screens/*.py | Открыто |
| Сохранение выбранного языка | db/save_manager.py (settings) | Открыто |
| Резервный язык (en) если перевод отсутствует | localization_manager.py | Открыто |

## 3. СИСТЕМА ПЕРСОНАЛИЗАЦИИ ГЕРОЯ (Player Identity)

| Компонент | Файл | Статус |
|-----------|------|--------|
| Обязательный ввод имени | character_creation.py | Открыто |
| Валидация имени (не пустое, длина, спецсимволы) | character_creation.py | Открыто |
| Подстановка имени в диалоги ({player_name}) | dialogue_system, story_dialogues.json | Открыто |
| Имя в всех endings | endings_screen, story_endings.json | Открыто |
| Имя в NG+ | ngplus_screen.py | Открыто |
| Изменение имени в настройках/персонаже | settings_screen.py, character_screen.py | Открыто |

## 4. ОПТИМИЗАЦИЯ (Performance)

| Компонент | Файл | Статус |
|-----------|------|--------|
| Настройки графики Low/Medium/High/Ultra | settings_screen.py, config.py | Открыто |
| Оптимизация отрисовки частиц | engine/graphics.py | Открыто |
| Кэширование ресурсов | ui_manager.py, engine/graphics.py | Открыто |

## 5. WINDOWS EXE

| Компонент | Инструмент | Статус |
|-----------|------------|--------|
| PyInstaller spec | eclipsebound.spec | Открыто |
| Сборка EXE | pyinstaller | Планируется |

## 6. ANDROID APK

| Компонент | Инструмент | Статус |
|-----------|------------|--------|
| Исследование вариантов | Kivy, Buildozer, python-for-android | Открыто |
| Адаптация под сенсорный экран | game_screen.py, UI | Планируется |
| Сборка APK | Buildozer / альтернатива | Планируется |

## 7. ДОКУМЕНТАЦИЯ И ОТЧЁТЫ

| Файл | Статус |
|------|--------|
| release/windows/README.txt | Планируется |
| release/android/README.txt | Планируется |
| reports/BUILD_REPORT.md | Планируется |
| reports/QA_REPORT.md | Планируется |
| reports/ANDROID_COMPATIBILITY.md | Планируется |
| reports/LOCALIZATION_REPORT.md | Планируется |
| reports/PLAYER_IDENTITY_REPORT.md | Планируется |
| reports/KNOWN_ISSUES.md | Планируется |
| reports/LICENSES.md | Планируется |

## ПОРЯДОК ВЫПОЛНЕНИЯ

1. Создать PLAN_OF_CHANGES.md (текущий файл)
2. Создать систему локализации (localization/)
3. Создать экран выбора языка
4. Интегрировать локализацию во все UI экраны
5. Улучшить создание персонажа (обязательное имя)
6. Интегрировать имя игрока в диалоги и endings
7. Исправить все найденные баги
8. Добавить настройки графики
9. Оптимизировать производительность
10. Собрать Windows EXE
11. Исследовать и собрать Android APK
12. Создать все отчёты и документацию
13. Финальное тестирование

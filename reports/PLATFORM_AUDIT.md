# PLATFORM_AUDIT — Windows, Android, GitHub, CI

Дата: 2026-12-15.

## Windows — собран и проверен

| Шаг | Результат |
|---|---|
| Сборка | `build_windows.bat` → `builds\windows\Eclipsebound.exe`, 17 МБ, PyInstaller 6.22.3, onefile |
| Тесты перед сборкой | pytest зелёный (сборка прерывается при падении) |
| Selftest EXE | запуск из другой рабочей папки, отдельный `ECLIPSEBOUND_DATA_DIR` в `%TEMP%`: **15/15**, `frozen: true`, код выхода 0 |
| Ресурсы | `data/`, `localization/`, `assets/` (включая арт) внутри EXE, проверено скриншотом диалога из EXE |
| Сохранения | `%APPDATA%\Eclipsebound\` (вне папки игры, переживают обновление) |
| Подпись | нет → SmartScreen предупредит «неизвестный издатель» |
| Совместимость | проверено только на Windows 11 x64; Windows 10 не проверялась |

Старый `dist/Eclipsebound.exe` от 14 декабря (из версии OpenCode, падал после «Новой игры») не трогал.
Его стоит удалить вручную, чтобы не перепутать.

**Риск LGPL (pygame/SDL):** в onefile-EXE библиотеки упакованы внутрь. Для коммерческого распространения проще
и чище сборка one-folder (`--onedir`), где DLL лежат рядом и пользователь может их заменить.

## Android — не собран

| Что | Состояние |
|---|---|
| Инструменты на этой машине | Android SDK есть; **NDK, JDK, WSL/Linux нет** → buildozer запустить нельзя |
| `buildozer.spec` | переписан: старый собирал Kivy (APK упал бы при запуске). Теперь `python3,pygame,arabic-reshaper`, `p4a.bootstrap=sdl2`, landscape, API 34 / minAPI 24, разрешений нет |
| Резервная копия старого spec | сделана перед перезаписью |
| CI | `.github/workflows/android-build.yml`: Ubuntu 22.04, JDK 17, buildozer 1.5.0; артефакт помечен **UNVERIFIED**; ошибки больше не скрываются |
| Код | сенсорное управление (джойстик, кнопки навыков, Auto/Skip/Log в диалогах), масштабирование 1280×720 под экран, сохранения в приватной памяти приложения |
| Устройство | **не тестировалось** |

**Известный риск.** Рецепт `pygame` в python-for-android исторически отставал от pygame 2.x.
Пользователи сообщают о проблемах сборки pygame под Android на Python 3.13.
Источники: обсуждение на discuss.python.org (2024–2025),
документация python-for-android (build options, bootstraps, recipes).
Если сборка CI упадёт на рецепте, план такой: перейти на `pygame-ce`, у которого активная поддержка Android,
или зафиксировать Python 3.11 в p4a.

Ссылки:
- https://discuss.python.org/t/struggling-with-packaging-pygame-python-3-13-5-for-android-apk-under-restricted-network-environment-china/109026
- https://python-for-android.readthedocs.io/en/latest/buildoptions.html

## Шрифты на платформах

Шрифты не встроены, используются системные (подробно — ASSET_LICENSES.md, раздел 4). На Windows тест покрытия глифов
проходит для всех 14 языков. На Android и Linux шрифты подбираются по списку (Noto/Roboto/DejaVu), но это
**не проверено**. Рекомендация: положить OFL-шрифты Noto в `assets/fonts/`, загрузчик берёт их первыми.

## GitHub

| Что | Результат |
|---|---|
| Коннектор `github` (MCP) | работает на чтение (аккаунт подтверждён, список репозиториев читается) |
| `create_repository` | **403 Resource not accessible by integration**: у интеграции нет права создавать репозитории |
| Коннектор `plugin:github` | не подключается (ошибка формата заголовка авторизации) |
| `gh` CLI | не установлен |
| Удалённый репозиторий у проекта | нет (`git remote -v` пуст) |

Секреты в репозитории: проверены `.gitignore` и история. Поиск по всей истории (`git log -p --all`) на шаблоны токенов GitHub/HF/Replicate/AWS, приватных ключей и паролей: совпадений нет. Абсолютный локальный путь удалён из `PROJECT_ANALYSIS.md`.
`builds/`, `dist/`, `build/`, сохранения и `__pycache__` исключены.

## GitHub Actions

| Workflow | Что делает | Запускался |
|---|---|---|
| `tests.yml` | ubuntu и windows; ruff, pytest, проверки локализации, selftest с dummy SDL, скриншоты как артефакт | **нет** |
| `windows-build.yml` | по тегу или вручную: тесты → EXE → selftest EXE → zip + SHA256 → pre-release (только для тегов) | **нет** |
| `android-build.yml` | вручную: buildozer debug APK, артефакт UNVERIFIED | **нет** |

Все три старых workflow были нерабочими: вызывали несуществующие методы и модуль `pyinstaller`, а ошибки
Android прятались через `|| echo`. Локально workflow не исполнялись: `act` не установлен. Проверка будет при первом push.

## Что нужно от владельца

1. Создать пустой репозиторий на GitHub (без README, чтобы не было конфликта).
2. Дать мне его адрес. Я добавлю `origin`, `git push -u origin main` выполняете вы
   (Git Credential Manager откроет вход в браузере).
3. После первого запуска CI я разберу результаты. Android-сборка запускается вручную на вкладке Actions.

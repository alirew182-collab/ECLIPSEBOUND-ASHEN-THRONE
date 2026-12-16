# Сборки 0.13.0

| Платформа | Файл | Размер | Как проверено | Отчёт |
|---|---|---|---|---|
| Windows 10/11 x64 | `Eclipsebound-0.13.0-Windows.exe` | 47,1 МБ | 322 теста; самопроверка собранного EXE 16/16 | [WINDOWS_BUILD_REPORT](WINDOWS_BUILD_REPORT.md) |
| Android 7+ (arm64, armv7) | `eclipsebound-0.13.0-arm64-v8a_armeabi-v7a-debug.apk` | 56,3 МБ | самопроверка 16/16 на Python 3.10 + pygame 2.1.0; установка и запуск в эмуляторе Android 11 | [ANDROID_BUILD_REPORT](ANDROID_BUILD_REPORT.md) |
| Android через Termux | `eclipsebound-0.13.0-termux.zip` + `install.sh` | ~38 МБ | архив создаётся `git archive` из того же коммита; скрипт проверен `bash -n`; на телефоне не запускался | [README](../README.md) |
| Книга (RU, EN) | `eclipsebound-novella-{ru,en}.{epub,fb2}` | 0,5–0,7 МБ | `tools/book/build_book.py --check`: все XML-части корректны | [books/eclipsebound-novella](../books/eclipsebound-novella/README.md) |

## Автоматизация (GitHub Actions)

| Workflow | Когда | Что делает |
|---|---|---|
| Tests | каждый push и PR | ruff, 322 теста, проверка переводов, самопроверка на Ubuntu и Windows; самопроверка на Python 3.10 + pygame 2.1.0 (как в APK) |
| Android build (experimental) | push в main и теги `v*` | APK (buildozer + Rust через cargo-ndk), затем установка и запуск в эмуляторе Android 11 со снимками и logcat; на тегах прикрепляет APK к релизу |
| Windows build | теги `v*` | EXE через PyInstaller, самопроверка собранного EXE, архив и SHA-256 в релиз |

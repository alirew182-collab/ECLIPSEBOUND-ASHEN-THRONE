# Сборка

## Windows EXE

Нужны Windows 10/11 x64 и Python 3.11 или новее (проверено на 3.13).

```
build_windows.bat
```

Скрипт делает четыре шага и останавливается на первой ошибке:

1. ставит зависимости из `requirements.txt` и PyInstaller;
2. запускает тесты (`python -m pytest -q`): если хоть один упал, EXE не собирается;
3. собирает `builds\windows\Eclipsebound.exe` по `eclipsebound.spec` (один файл, около 18 МБ);
4. запускает самопроверку готового EXE (`--selftest`) в отдельной папке данных.

Если все шаги прошли, рядом с EXE лежат `README.txt` и `LICENSE.txt`. Контрольную сумму
последней проверенной сборки смотрите в [reports/AUDIT_REPORT.md](reports/AUDIT_REPORT.md).

`build_exe.bat` оставлен для совместимости и просто вызывает `build_windows.bat`.

## Android APK

Локально APK на этом компьютере не собирается: нет Android NDK и JDK. Есть два пути:

- GitHub Actions, workflow «Android build (experimental)»: запускается вручную на вкладке Actions
  после того, как репозиторий опубликован;
- `buildozer android debug` на Linux или в WSL по `buildozer.spec`.

APK ещё ни разу не запускался на устройстве, поэтому считать его рабочим нельзя.

## Проверки без сборки

```
python -m pytest -q
python -m ruff check .
python main.py --selftest --screenshot shots
python tools/i18n/merge.py --check
python tools/i18n/content.py check
```

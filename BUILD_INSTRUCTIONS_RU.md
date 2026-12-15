# Сборка

## Windows EXE

Нужны Windows 10/11 x64 и Python 3.11 или новее (проверено на 3.13).

```
build_windows.bat
```

Скрипт делает четыре шага и останавливается на первой ошибке:

1. ставит зависимости из `requirements.txt` и PyInstaller;
2. запускает тесты (`python -m pytest -q`): если хоть один упал, EXE не собирается;
3. собирает Rust-библиотеку постобработки (`python native\build.py`; если Rust не установлен,
   пишет предупреждение и EXE работает с упрощённой постобработкой), затем
   `builds\windows\Eclipsebound.exe` по `eclipsebound.spec` (один файл);
4. запускает самопроверку готового EXE (`--selftest`) в отдельной папке данных.

Если все шаги прошли, рядом с EXE лежат `README.txt` и `LICENSE.txt`. Контрольную сумму
последней проверенной сборки смотрите в [reports/AUDIT_REPORT.md](reports/AUDIT_REPORT.md).

`build_exe.bat` оставлен для совместимости и просто вызывает `build_windows.bat`.

## Android APK

Локально APK на этом компьютере не собирается: нет Android NDK, JDK и WSL. Есть два пути:

- GitHub Actions, workflow «Android build (experimental)»: запускается сам при каждом push в `main`
  (и вручную на вкладке Actions). Он собирает `libeclipse_fx.so` для arm64-v8a и armeabi-v7a
  через cargo-ndk, затем APK через buildozer. APK лежит в артефактах запуска; при теге `v*`
  он прикрепляется к пре-релизу;
- `buildozer android debug` на Linux или в WSL по `buildozer.spec` (без Rust-библиотеки, если
  сначала не собрать её через `cargo ndk`).

APK ещё ни разу не запускался на устройстве, поэтому считать его рабочим нельзя.

## Rust-библиотека постобработки

```
rustup-init -y --default-host x86_64-pc-windows-gnu --profile minimal   # один раз, бесплатно
python native/build.py --test
```

Библиотека кладётся в `native/bin/`. Без неё игра работает, но без тоновых кривых.


## Проверки без сборки

```
python -m pytest -q
python -m ruff check .
python main.py --selftest --screenshot shots
python tools/i18n/merge.py --check
python tools/i18n/content.py check
```

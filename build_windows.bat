@echo off
chcp 65001 >nul
title Eclipsebound - Windows Build Script

echo ========================================
echo  ECLIPSEBOUND: ASHEN THRONE - BUILD
echo ========================================
echo.

REM Проверяем Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ОШИБКА: Python не найден в PATH!
    echo Установите Python 3.12+ с https://python.org
    pause
    exit /b 1
)

echo [1/4] Проверяем PyInstaller...
python -m pyinstaller --version >nul 2>&1
if errorlevel 1 (
    echo PyInstaller не найден. Устанавливаем...
    pip install pyinstaller
    if errorlevel 1 (
        echo ОШИБКА: Не удалось установить PyInstaller
        pause
        exit /b 1
    )
)

echo [2/4] Очищаем старые сборки...
if exist "dist" rmdir /s /q dist
if exist "build" rmdir /s /q build
if exist "*.spec" del /q *.spec

REM Копируем spec-файл если его нет
if not exist "eclipsebound.spec" (
    echo Создаём spec-файл...
)

echo [3/4] Собираем EXE...
python -m pyinstaller --noconsole --onefile --name "Eclipsebound" ^
    --add-data "assets;assets" ^
    --add-data "data;data" ^
    --add-data "localization;localization" ^
    --icon "assets/gfx/app_icon.png" ^
    main.py

if errorlevel 1 (
    echo ОШИБКА: Сборка не удалась!
    pause
    exit /b 1
)

echo [4/4] Копируем дополнительные файлы...
if not exist "dist\savegames" mkdir dist\savegames
copy README.md dist\ >nul 2>&1
copy LICENSE dist\ >nul 2>&1
copy release\windows\README.txt dist\README_WINDOWS.txt >nul 2>&1

echo.
echo ========================================
echo  СБОРКА ЗАВЕРШЕНА УСПЕШНО!
echo ========================================
echo.
echo Готовый файл: dist\Eclipsebound.exe
echo.
echo Запустите его — не требуется установка Python.
echo Сохранения будут в папке savegames рядом с EXE.
echo.
pause
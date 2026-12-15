@echo off
chcp 65001 >nul
title Eclipsebound - Windows build
REM Builds builds\windows\Eclipsebound.exe from eclipsebound.spec and runs the automated self test.
cd /d "%~dp0"

python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not in PATH. Install Python 3.11+ from https://python.org
    exit /b 1
)

echo [1/4] Installing build dependencies...
python -m pip install -q -r requirements.txt pyinstaller
if errorlevel 1 exit /b 1

echo [2/4] Running tests...
python -m pytest -q
if errorlevel 1 (
    echo ERROR: tests failed, the EXE is not built.
    exit /b 1
)

echo [3/4] Building the Rust post-processing library (optional) and the EXE...
python native\build.py
if errorlevel 1 echo WARNING: Rust is not installed; the EXE uses the pygame-only post-processing.

python -m PyInstaller --noconfirm --distpath builds\windows --workpath build\pyi eclipsebound.spec
if errorlevel 1 (
    echo ERROR: PyInstaller failed.
    exit /b 1
)

echo [4/4] Self test of the built EXE (separate data folder)...
set "ECLIPSEBOUND_DATA_DIR=%TEMP%\eclipsebound_selftest"
if exist "%ECLIPSEBOUND_DATA_DIR%" rmdir /s /q "%ECLIPSEBOUND_DATA_DIR%"
builds\windows\Eclipsebound.exe --selftest
if errorlevel 1 (
    echo ERROR: self test of the EXE failed, see %ECLIPSEBOUND_DATA_DIR%\selftest_report.json
    exit /b 1
)
set "ECLIPSEBOUND_DATA_DIR="

copy /y release\windows\README.txt builds\windows\README.txt >nul
copy /y LICENSE builds\windows\LICENSE.txt >nul
echo.
echo Done: builds\windows\Eclipsebound.exe  (self test passed)

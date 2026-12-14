@echo off
chcp 65001 >nul
echo Building Eclipsebound EXE...
set PYINSTALLER="C:\Users\memch\AppData\Local\Packages\PythonSoftwareFoundation.Python.3.13_qbz5n2kfra8p0\LocalCache\local-packages\Python313\Scripts\pyinstaller.exe"
%PYINSTALLER% --noconsole --onefile --name "Eclipsebound" --add-data "assets;assets" --add-data "data;data" --add-data "localization;localization" --icon "assets/gfx/app_icon.png" main.py
if errorlevel 1 (
    echo BUILD FAILED!
    pause
    exit /b 1
)
echo BUILD SUCCESSFUL!
echo EXE location: dist\Eclipsebound.exe
pause

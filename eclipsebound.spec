# -*- mode: python ; coding: utf-8 -*-
# Build: python -m PyInstaller --noconfirm eclipsebound.spec   (see build_windows.bat)
import os

# The Rust post-processing library, when native/build.py has built it; the game runs without it.
NATIVE = [(os.path.join('native', 'bin', 'eclipse_fx.dll'), os.path.join('native', 'bin'))]
NATIVE = [entry for entry in NATIVE if os.path.exists(entry[0])]


a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=NATIVE,
    datas=[('assets', 'assets'), ('data', 'data'), ('localization', 'localization')],
    hiddenimports=['arabic_reshaper'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    # Packages installed for tools (art pipeline, font subsetting, docs) that the game never imports.
    excludes=['tkinter', 'unittest', 'pytest', 'numpy', 'PIL', 'fontTools', 'brotli', 'lxml', 'Cython', 'cython',
              'pygments', 'setuptools', 'pkg_resources', 'IPython', 'matplotlib', 'docutils', 'jinja2'],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='Eclipsebound',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['assets/gfx/app_icon.png'],
)

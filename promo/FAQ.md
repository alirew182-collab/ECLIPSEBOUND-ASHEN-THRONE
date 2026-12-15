# FAQ

**Is the game finished?**
It can be played from the first dialogue to an ending and New Game+. Art, sound and translations are
not final; see [ROADMAP.md](../ROADMAP.md).

**How long is it?**
Not measured yet. Nobody outside development has played it.

**Which platforms?**
Windows 10/11 (64-bit). An Android build exists but has never been run on a device.

**Do I need an internet connection or an account?**
No. The game is offline and stores saves in `%APPDATA%\Eclipsebound`.

**Can I lose my save?**
Each slot keeps a copy of the previous save, and a damaged save is restored from it. An autosave runs
every three minutes on the field.

**Windows warns that the file is unrecognised.**
The EXE is not code-signed yet. Choose "More info", then "Run anyway", or build it yourself from the
source with `build_windows.bat`.

**Was AI used to make it?**
Yes. Code was written with AI assistance, the painted art was generated with open models
(Animagine XL 4.0 under Open RAIL++-M, run on our own computer, and Z-Image-Turbo under Apache-2.0) and the translations other than English and Russian are
AI-assisted. Details: [ASSET_LICENSES.md](../ASSET_LICENSES.md).

**Gamepad?**
Not yet. Keyboard, mouse and touch work.

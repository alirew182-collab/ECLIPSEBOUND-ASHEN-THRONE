# Eclipsebound: Ashen Throne: Third-Party Dependencies

> Checked against the code on 2026-12-15. Eclipsebound is a development build (0.9): playable from start to ending, not ready for sale. There are no sales, players, revenue, reviews or investors. Verified state: [../reports/AUDIT_REPORT.md](../reports/AUDIT_REPORT.md).

| Package | Version | License | Used for | Shipped in builds |
|---|---|---|---|---|
| Python | 3.13 | PSF | runtime | yes (inside the EXE) |
| pygame | 2.6.1 | LGPL-2.1 | window, rendering, input, audio | yes |
| SDL2, SDL_ttf, FreeType, HarfBuzz | bundled with pygame | zlib / FTL / MIT | same | yes |
| arabic-reshaper | 3.1 | MIT | Arabic letter joining | yes |
| SQLite | bundled with Python | public domain | saves | yes |
| PyInstaller | 6.22.3 | GPL-2.0 with bootloader exception | Windows build only | bootloader only, permitted |
| buildozer, python-for-android | 1.5.0 / pinned by buildozer | MIT | Android build only | no |
| pytest, ruff, Pillow | dev only | MIT / MIT / HPND | tests, lint, art pipeline | no |

## Obligations

- **LGPL (pygame):** ship the LGPL text and let users replace the pygame/SDL libraries. A one-folder build
  (`--onedir`) makes this simple; the current one-file EXE needs the object files or a relink note.
- **MIT packages:** include their copyright notices in the release folder.

## Risk

The pygame recipe in python-for-android has lagged behind pygame 2.x. If the Android build fails there,
the fallback is pygame-ce, which keeps the same API.

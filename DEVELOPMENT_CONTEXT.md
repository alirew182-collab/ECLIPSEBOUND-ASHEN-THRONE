# Development context

Short map of the project for whoever continues the work (people or AI assistants). Update it after each
large step. Last update: 2026-12-15, version 0.10.0.

## Stack

- Python 3.13, pygame 2.6.1 (SDL 2.28), arabic-reshaper. 1280×720 logical canvas scaled to the window.
- Rust (edition 2021, no crates): `native/eclipse_fx`, a `cdylib` with a C ABI, loaded by `engine/postfx.py`
  through ctypes. Built by `python native/build.py`; optional at run time.
- Builds: PyInstaller (`eclipsebound.spec`, `build_windows.bat`), buildozer / python-for-android
  (`buildozer.spec`, `.github/workflows/android-build.yml`).

## Where things are

| Area | Files |
|---|---|
| Game loop, settings, menu backdrop | `main.py` |
| Screens | `ui/screens/*.py`; shared drawing in `ui/ui_manager.py` (plates, buttons, gauges, titles) |
| Side-view field | `world/side_field.py` (physics, AI), `ui/side_view.py` (camera, drawing), `ui/field_view.py` (HUD, touch) |
| Figures | `engine/avatar.py` (people), `engine/monsters.py` (beasts) |
| Post-processing | `engine/postfx.py` (moods per region, fallback), `native/eclipse_fx/src/lib.rs` |
| Art | `engine/art.py`, `assets/art/` (manifest), `tools/art/` (prompts, local generator), `tools/art_pipeline.py` |
| Story | `story/` (director, flags = hidden variables, routes, endings, NG+, journal), `data/story_*.json` |
| Text | `localization/*.json` built from `tools/i18n/*.json` by `tools/i18n/merge.py`; content in `data/` |
| Fonts | `assets/fonts/` (OFL); display font logic in `localization/localization_manager.py` |
| Checks | `tests/`, `engine/selftest.py` (`python main.py --selftest --screenshot DIR`) |

## Rules that keep the project healthy

- Every visible string goes through `t()`; dynamic keys as f-strings (`t(f"create.look_{field}")`), or the
  localization test fails. After editing `tools/i18n/*.json` run `python tools/i18n/merge.py`.
- Save format 1.1.0: new fields must be optional with a default when an old save loads.
- Hidden story variables live only in `story/story_flags.py`; do not add parallel systems.
- Self-test runs need a fresh `ECLIPSEBOUND_DATA_DIR`.
- The Rust struct `Grade` and `engine/postfx.py::_Grade` must match; bump `VERSION`/`API_VERSION` together.

## State

- Done and checked: see `reports/AUDIT_REPORT.md` (status per requirement) and `CHANGELOG.md`.
- Last local results: 89 pytest, 5 Rust tests, ruff clean, self test 15/15, missing translation keys 0.
- Frame time on the dev laptop (Windows limited to 1 CPU core): median about 11 ms at Medium, 16.5 ms at High.

## Open work

1. Publish the repository on GitHub (needs the owner's sign-in), then let CI build the APK; test it on a phone.
2. Hand-drawn sprite sheets for the hero and enemies (field figures are drawn in code).
3. Hand-made level pieces (rooms, secrets, traps) on top of the generated ground.
4. Native-speaker review of the AI-assisted translations.

ECLIPSEBOUND: ASHEN THRONE - Windows build
==========================================

Dark fantasy action RPG in an anime style: real-time combat, visual-novel dialogue
scenes, branching story with several endings and New Game Plus ("Memory Echoes").

STATUS: development build (not a stable release). Most character portraits and
backgrounds are still procedural placeholders - see VISUAL_AUDIT.md in the repository.

SYSTEM REQUIREMENTS (tested on Windows 11 x64)
- Windows 10/11, 64-bit
- About 100 MB of free disk space
- Any GPU that runs a 1280x720 window (software rendering via SDL)
- Keyboard and mouse, or a touch screen

RUNNING
1. Unpack the archive into any folder.
2. Start Eclipsebound.exe. No Python or installation is needed.
   Windows SmartScreen may warn because the EXE is not code-signed:
   "More info" -> "Run anyway".

CONTROLS (keyboard & mouse)
- WASD / arrows ............ move
- Space / left click ....... attack
- 1-4 ...................... skills
- Shift .................... dash (short invulnerability)
- Ctrl / right button ...... block (press just before a hit = perfect block)
- H ........................ potion
- E ........................ talk / travel through a gate
- I inventory, C hero, K skills, Q quests, M world map, J secret journal
- F5 ....................... quick save
- Esc ...................... pause / back
Dialogue: Enter/click - next, hold Ctrl - skip, A - auto, L - history.

SAVES AND SETTINGS
Stored per user in %APPDATA%\Eclipsebound (saves.db, settings, logs).
Slot 0 is the autosave (every 3 minutes of play on the field).
Each slot keeps a backup of the previous save; a damaged save is restored from it.

LANGUAGES
Russian, English, Kazakh, German, French, Spanish, Portuguese, Italian, Polish,
Turkish, Chinese (Simplified), Japanese, Korean, Arabic (right-to-left).
Translations other than Russian/English were produced with AI assistance and
have not yet been reviewed by native speakers.

SELF TEST
Eclipsebound.exe --selftest --screenshot shots
plays through every screen automatically and writes selftest_report.json.

LICENSE
Code: MIT (see LICENSE). Art: generated for this project, see ASSET_LICENSES.md.

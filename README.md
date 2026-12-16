# Eclipsebound: Ashen Throne

An original dark-fantasy action RPG with an anime-style presentation, written in Python with pygame and a small Rust library for screen post-processing.
You play a *Returned*, a hunter who died and came back with memories of earlier cycles of the world.
Side-scrolling action with platforms, double jumps and dashes, visual-novel dialogue scenes, and choices
that change hidden story variables and lead to one of several endings. New Game+ ("Memory Echoes") carries knowledge into the next cycle.

> **Status: development build (0.10).** The game can be played start to finish and passes its
> automated tests. All 7 story characters have painted portraits and all 6 regions have painted backgrounds.
> Characters and monsters on the field are drawn in code (animated paper-doll figures), not hand-drawn sprites
> (see [Visual audit](reports/VISUAL_AUDIT.md)). Not a stable release.

| Main menu | Visual-novel dialogue |
|---|---|
| ![menu](docs/screenshots/main_menu.jpg) | ![dialogue](docs/screenshots/dialogue.jpg) |
| **Choices** | **What the choice changed** |
| ![choices](docs/screenshots/dialogue_choices.jpg) | ![consequence](docs/screenshots/dialogue_consequence.jpg) |
| **Side-view combat** | **Boss fight with phases** |
| ![combat](docs/screenshots/combat.jpg) | ![boss](docs/screenshots/boss.jpg) |
| **Boss result** | **Skill tree** |
| ![victory](docs/screenshots/boss_victory.jpg) | ![skills](docs/screenshots/skill_tree.jpg) |
| **Character creation: appearance** | **World map** |
| ![creation](docs/screenshots/character_creation.jpg) | ![map](docs/screenshots/world_map.jpg) |
| **Arabic (right-to-left)** | **Japanese** |
| ![ar](docs/screenshots/lang_ar.jpg) | ![ja](docs/screenshots/lang_ja.jpg) |
| **Tower: dialogue over the stratum's painting** | **Tower map: travel, stars, Seals** |
| ![tower dialogue](docs/screenshots/tower_dialogue.jpg) | ![tower map](docs/screenshots/tower_map.jpg) |
| **Haven floor: residents and a master** | **Liar riddle: statues and doors** |
| ![haven](docs/screenshots/tower_haven.jpg) | ![liar](docs/screenshots/tower_liar.jpg) |
| **A master and their techniques** | **The APK on an Android 11 emulator (CI)** |
| ![master](docs/screenshots/tower_master.jpg) | ![android](docs/screenshots/android_emulator.jpg) |

*All screenshots were captured from the running game: by its self test (`--selftest --screenshot`), by a
headless render of the screen, or (the last one) by the emulator job in GitHub Actions.*

## What is in the game (verified by tests)

- **Side-view action:** every region is a side-scrolling level with ground steps and ledges you can jump
  onto and drop through. Jump, double jump, a dash that rolls through enemies with invulnerability, attack,
  4 skill slots, block and perfect block, potions, critical hits, status effects. Walking enemies chase you
  along the ground and hop up steps, wraiths, shadows and drakes fly, bosses have phases and ground strikes.
  Gates to the neighbouring regions stand at the ends of each level.
- **Characters on the field** are animated figures drawn in code (idle, run, jump, fall, attack, cast, dash,
  block, hurt) with outlines and an anime look. NPCs and human enemies have their own looks; wolves, scorpions,
  golems, drakes, wraiths and shadows have their own bodies and animations.
- **Hero appearance editor** on the creation screen: build, skin, hairstyle, hair colour, eyes and outfit
  colour, or a random look. It is saved with the game and shown on the field, in the HUD and on the hero screen.
- **Look:** every region has its own colour grade (tone curves, split toning, vignette, bloom on light sources),
  computed by the Rust library `eclipse_fx`. Menus sit on the region's painting, blurred. Interface plates with
  cut corners and gilt lines, titles and buttons in Cormorant SC, text in Noto Sans; a world map drawn as an
  inked chart with the regions as medallions.
  Older saves get a stable look made from the hero's name.
- **Six regions:** Ashen Capital, Ashen Forest, Sunken Ruins, Scar Desert, Iron Peaks and the Black Castle.
  16 quests (8 main, 8 side), 29 named characters and 89 dialogues.
- **The Tower of Trials** has 100 floors in 10 strata ([TOWER_STRUCTURE.md](TOWER_STRUCTURE.md)). Killing every enemy
  never clears a floor on its own: waves come with a rule (no potions, no techniques, no dashing, techniques only,
  don't get hit), and other floors are rune orders, a liar riddle, finding a traitor among residents, dark floors
  with lanterns, survival by wards, warded duels, master's trials and stratum guardians that can sometimes be talked
  down. Every fifth floor is a haven with a pass phrase, masters and people living their own lives; 21 floors hide a
  secret with an unstated condition.
- **No fixed classes for the Tower:** 13 disciplines, 22 techniques taught by 10 masters or found in relics, and 29
  fusion recipes made five ways: pair, braid (three techniques), seal forging, resonance and echo of a past life,
  plus the older class skills.
- **The ten Numbers:** every tenth floor hides a Stratum Seal behind an unstated condition (be quick, drink nothing,
  spare the guardian, take few hits). Two techniques and a Seal forge a Number, and each Number opens another
  class's skill tree, so a swordsman can learn a mage's spells. Together the ten open all 12 classes.
- **Replay:** a Tower map to travel to any opened floor, up to 3 stars per floor, a daily trial (the same floor for
  everyone that day, with a rule and a time limit, streaks), 15 boons chosen at havens, and after floor 100 the
  Endless Stair with a depth record. A technique grows through 9 mastery stages: use in
  fights raises it to stage 4, a master's exercises to 6, a hidden bonus reveals its hidden property, later stages
  need conditions and later cycles. Incompatible pairs backfire ([ABILITY_SYSTEM.md](ABILITY_SYSTEM.md)).
- **Training minigames** with masters: energy control, sword rhythm, reaction and dodge, rune circuits, meditation
  and turn-based tactics, each with variants and a hidden bonus; keyboard, mouse and touch
  ([MASTERS_AND_TRAINING.md](MASTERS_AND_TRAINING.md)).
- **People remember:** trust, respect, rivalry, debt and affection, plus a memory of what the hero did. Rankers
  with ranks, exams, titles, contracts and a hidden ledger; 10 factions; 12 world events that happen while the hero
  climbs ([FACTIONS_AND_RANKERS.md](FACTIONS_AND_RANKERS.md)). 28 relics, 6 of them carried into the next cycle.
- **Romance (non-explicit, all adults):** five women with their own scenes. Each has her own view on the hero having
  others: one will leave, one will accept, one accepts if she trusts him. Depending on choices the hero ends alone,
  with one partner, married, with two wives or a larger household. Hiding a relationship gets found out.
- **Visual-novel scenes:** region background, character portrait with an emotion per line,
  typewriter text with a speed setting, skip, auto mode, history log and choice cards.
  After a choice the screen names the story variables it moved and which way (gold: the hero gains
  standing or insight; red: the world gets darker). Works with keyboard, mouse and touch.
- **Story:** choices change hidden variables (trust, knowledge, corruption …). Six normal endings, a secret one
  (Lira) and the True ending, which needs all six normal endings and the Knot untied on floor 100. The epilogue
  is shown in pages: the ending, then a page for each thing this run settled (who lived, who left, who stayed with
  the hero) ([ENDINGS_AND_NG_PLUS.md](ENDINGS_AND_NG_PLUS.md)).
- **Progression:** 12 classes (7 starting classes that evolve into 5 more), 48 skills, attributes,
  items with rarities, shop, inventory and equipment.
- **Hero name:** any script (Cyrillic, Kazakh, CJK, Arabic …). It is validated, saved, and used in dialogue
  and endings.
- **14 languages:** ru, en, kk, de, fr, es, pt, it, pl, tr, zh, ja, ko, ar. The 0.10 content is translated
  into all of them; the Tower content added in 0.11 exists in Russian and English only, other languages show it in
  English until it is translated. Arabic is right-to-left with joined letters, and each language uses a font that covers it.
  Translations beyond ru/en were made with AI help and still need native-speaker review.
- **Saves:** SQLite slots with an autosave and an automatic backup of the previous save.
- **Field atmosphere:** painted backdrops with parallax, weather per region (ash, leaves, sand, snow,
  embers, motes) on two parallax depths, a tinted vignette per biome, a day/night cycle (one game day is 24 real minutes; the field
  darkens toward midnight), a short hit-stop on critical hits.
- **Skill icons** are drawn from what the skill does: the emblem shows the damage type, the outer mark
  shows how it hits (projectile, burst, area, sweep), badges show the status it leaves and any stun,
  execute or critical bonus, a gold rim marks heavy skills, the background is tinted by class. Passives
  show the attribute they raise. All 48 icons are different (tested).

## The novella / Книга

The whole story as a novella, in Russian and English, as EPUB and FB2:
[books/eclipsebound-novella](books/eclipsebound-novella/README.md). It follows one playthrough to the True Ending,
so it also works as a walkthrough.

## Running from source

```bash
pip install -r requirements.txt
python main.py
```

Python 3.11+ (tested on 3.13), pygame 2.6.

Optional, for the full post-processing: Rust (https://rustup.rs), then `python native/build.py`.
Without it the game uses a lighter pygame-only version (no tone curves); `ECLIPSEBOUND_NATIVE=0` forces that.
Graphics quality decides how much is applied: Low = none, Medium = grade and vignette, High/Ultra = plus bloom
(Ultra adds film grain).

**Windows build:** Windows 10/11 x64, a single 31 MB EXE, no install. The game draws a 1280×720 frame
and scales it to the window. Minimum hardware has not been measured.

## Tests

```bash
python -m pytest -q                         # 320 tests: gameplay, Tower floors and puzzles, minigames, mastery, relationships, story graph, saves, localization
python native/build.py --test                # 5 Rust unit tests and the library build
python main.py --selftest --screenshot shots  # plays through every screen, 16 steps
ruff check .
```

## Builds

| Platform | How | State |
|---|---|---|
| Windows x64 | `build_windows.bat`: tests → PyInstaller → self test of the EXE | **built and tested** (frozen self test 15/15) |
| Android | GitHub Actions workflow "Android build (experimental)": builds `libeclipse_fx.so` with cargo-ndk, then the APK with buildozer (arm64-v8a + armeabi-v7a), then installs and starts it on an Android 11 emulator | **APK builds** since 0.11 (debug, unsigned); emulator check: see [ANDROID_BUILD_REPORT](reports/ANDROID_BUILD_REPORT.md); not yet played on a real phone |

**Android through Termux (no APK):** install Termux and Termux:X11 from F-Droid or their GitHub releases, copy
`tools/termux/install.sh` to the phone and run `bash install.sh` in Termux. It downloads the game from this public
repository (no account needed) or installs a zip you copied (`bash install.sh game.zip`; make one with
`git archive --format=zip -o eclipsebound.zip HEAD`). Then start the game with `eclipsebound`.
The script has not been run on a phone yet.

Saves are stored in `%APPDATA%\Eclipsebound` on Windows and in private app storage on Android.

## Controls

| Action | Keyboard / mouse | Touch |
|---|---|---|
| Move | A/D, ← → | stick: touch anywhere in the left 45% of the screen |
| Jump (again in the air) | W / ↑ | JUMP, or push the stick up |
| Drop through a ledge | S + W | stick down + JUMP |
| Attack | Space / left mouse | ATK |
| Skills | 1-4 | 1-4 |
| Dash | Shift | DASH |
| Block | Ctrl / right mouse | BLK |
| Potion | H | +HP |
| Talk | E | E |
| Menus | I inventory, C hero, K skills, Q quests, M map, J journal, Esc pause | II |

## Project layout

```
main.py              game loop, state machine, settings
engine/              art loader, avatars, monsters, post-processing (postfx), paths, self test, session helpers
native/eclipse_fx/   Rust library: colour grade, bloom, vignette, grain, blur (C ABI, loaded with ctypes)
ui/                  screens (field, dialogue, menus), UI manager
combat/ world/       combat formulas, field simulation, regions
story/ quests/       story director, flags, endings, NG+, quest system
data/                content (world, quests, skills, dialogues, endings, secrets) - all 14 languages
localization/        UI tables per language, RTL support
tools/i18n/          translation sources, merge and content pipelines
tools/art_pipeline.py  turns generated images into game assets (cut-out, trim, manifest)
tests/               pytest suite
reports/             audits and reports
business/            product and ownership documents
```

## Reports

[Audit report](reports/AUDIT_REPORT.md) ·
[Visual](reports/VISUAL_AUDIT.md) ·
[Gameplay](reports/GAMEPLAY_AUDIT.md) ·
[Story](reports/STORY_AUDIT.md) ·
[Story branch map](reports/STORY_BRANCH_MAP.md) ·
[Platforms](reports/PLATFORM_AUDIT.md) ·
[Commercial](reports/COMMERCIAL_AUDIT.md) ·
[Asset licenses](ASSET_LICENSES.md)

## Known limits

- Art: portraits and backgrounds are AI-generated (see [ASSET_LICENSES.md](ASSET_LICENSES.md)); several characters
  have only 1–4 emotions, the others fall back to the neutral face. Field characters are code-drawn figures,
  not hand-drawn sprite sheets; a human artist would raise the quality most here.
- Masters and other new Tower characters reuse the existing portraits until their own are drawn.
- The side-view levels are generated from a seed per region (ground steps and ledges); there are no hand-made
  rooms, secrets or traps yet.
- Translations other than Russian and English were made with AI help and are not reviewed by native speakers.
- The APK has not been played on a real phone yet; CI only checks that it installs and starts on an emulator.
- On the dev laptop Windows runs on 1 CPU core (boot setting); frame times in the reports were measured that way.
- Balance was checked by simulation, not by playtesters (see [Gameplay audit](reports/GAMEPLAY_AUDIT.md)).

Changes are listed in [CHANGELOG.md](CHANGELOG.md).

## License

Code: MIT ([LICENSE](LICENSE)). Generated art: see [ASSET_LICENSES.md](ASSET_LICENSES.md).
pygame is LGPL-2.1 and arabic-reshaper is MIT.

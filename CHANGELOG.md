# Changelog

Version numbers follow [Semantic Versioning](https://semver.org/). The game is pre-release (0.x).
Save files keep format 1.1.0 throughout 0.9, so saves from earlier builds still load. Fields added later
(story paths, hero appearance) are optional and filled in when an older save is loaded.

## [0.14.1] - 2026-12-22

### Changed
- Premium HUD: the hero panel, notifications, minimap and hotbar share one cached style (dark gradient,
  gold hairline, corner diamonds, gold portrait ring); empty hotbar slots are darker than filled ones.
  Panels are drawn once and cached, so the low-quality field frame is a little faster (2.72 → 2.62 ms).
- The combo counter sits top right under the quest line and no longer overlaps notifications or shows
  through the pause menu; the pause backdrop is darker.
- The minimap is clipped to its frame.

### Added
- The saga in English: 115 chapters, about 400 000 words, EPUB and FB2 (`books/eclipsebound-saga/en/`),
  checked by `tools/book/check_translation.py`.

## [0.14.0] - 2026-12-22

### Added
- **The saga in the game**: every one of the 65 book scenes is playable, told by a narrator in the second
  person; seventeen new people with painted portraits and nine quests. A test checks no scene is empty.
- **The book** "Затмение: Пепельный трон. Семь циклов Кайрена" (Russian): 115 chapters, about 339 000 words
  (≈1 230 pages), EPUB and FB2 in `books/eclipsebound-saga/`. `tools/book/check_chapters.py` checks every
  chapter; `tools/book/build_book.py --saga` builds the e-books with a cover painted locally.

### Changed
- Premium look: cached overlays and vignettes, smooth vignette on the pause screen, eased menu hover,
  gold rule under the title. Dialogue frame ~7.1 → 5.1 ms, menu ~5.7 → 5.3 ms.

## [0.13.0] - 2026-12-16

### Fixed
- **The APK crashed on its first screen** (`pygame.image.tobytes` does not exist in pygame 2.1.0, which the
  Android build ships; releases 0.11 and 0.12 were affected). Found by the new emulator check.
- Nine fusion techniques shared one copied hidden property; each has its own now.
- Local art generation produced blurry images (the model's second tokenizer had lost its vocabulary).
- Per-frame waste: settings were read from SQLite twice a frame, the font path checked on disk ~18 times a
  frame, relic bonuses summed over the whole catalogue ~25 times a frame. Medium p95 frame time 14.7 → 10.3 ms.

### Added
- CI: the APK is installed and started on an Android 11 emulator (screenshots and logcat kept); every
  screen is played on Python 3.10 + pygame 2.1.0, the versions inside the APK.
- Art: portraits for the 14 people of the Tower (two emotions each) and a painting for each of the
  10 strata, used on floors, in Tower dialogues and behind the Tower map.
- Residents, wardens, masters and people on Tower floors are animated figures; statues stand on plinths;
  doors are arched wooden doors. 25 lines of dialogue get facial expressions.
- `tools/audit_assets.py`, `tools/bench_frames.py`; reports in `reports/` (architecture, assets, graphics,
  performance, anti-slop audit, tools, builds).

## [0.12.0] - 2026-12-16

### Added
- Tower map: travel to any cleared floor or the next one; stars per floor (cleared, no mistakes, secret or par time);
  Seals and records per stratum. The Tower gate in the capital opens the map.
- Stratum Seals: a hidden Seal on every tenth floor (new secret kinds: spare the guardian, few hits).
- The ten Numbers: forged from two techniques and a Seal; each opens other classes' skill trees (a warrior can
  learn mage spells). Number X needs the other nine.
- Fusion methods: braid (three techniques), seal forging, resonance (adapted techniques and a master's trust),
  echo (a technique from an earlier cycle). 29 recipes in all; the Arts screen marks up to three techniques and shows
  each recipe's method.
- Daily trial with a rule, a time limit, streaks and a once-a-day reward; 15 Tower boons chosen at havens; the
  Endless Stair after floor 100 with a depth record; 9 new achievements.

### Fixed
- Two recipes shared their parts with older ones and could never be made (found by a new test).
- Leaving a Tower floor with an inscription open paused the next boss fight.
- The "Master of the Tower" achievement still asked for 30 floors; it now asks for 100.
- Russian attribute abbreviations in technique texts now match the interface (ЖИВ, МУД).

## [0.11.0] - 2026-12-15

### Added
- Tower of Trials: 100 floors in 10 strata, 11 kinds of floor challenge, havens with pass phrases and masters,
  stratum guardians with phases and parleys, 21 hidden floor secrets, floor events and 20 memory scenes.
- Training: 6 minigames (energy, rhythm, dodge, rune circuit, meditation, tactics) with variants and hidden bonuses,
  playable with keyboard, mouse and touch. Masters screen, Arts screen (9 mastery stages, hidden properties,
  evolution, fusion and backlash) and Codex (people, factions, public and hidden ranking, contracts, relics, world).
- Relationships with memory, romance with three stances and five outcomes, rankers, contracts, titles,
  factions, a world timeline, 28 relics (6 carried between cycles).
- Epilogue codas by fate and romance, shown page by page. Termux installer (`tools/termux/install.sh`).
- Design docs generated from data: TOWER_STRUCTURE, ABILITY_SYSTEM, MASTERS_AND_TRAINING, FACTIONS_AND_RANKERS,
  SECRET_ITEMS, ENDINGS_AND_NG_PLUS, CHARACTER_DATABASE_TOWER, STORY_TEST_REPORT.
- 213 new tests (301 in total); a self-test step that plays a minigame with key presses.

### Changed
- The True ending also needs the Knot untied on floor 100.
- Tower waves use the stratum's creatures and stay at most 4 waves of up to 10 enemies.

### Fixed
- Energy control gave its hidden bonus to a player who never pressed a key.
- In reaction/dodge standing still avoided most blows; blows now aim at the hero's lane.
- A guardian killed in the arena did not end its floor in some cases (death was read from the wrong flag).
- The wave line on Tower floors showed "enemies left:" with no number.

Save format stays 1.1.0: saves without relationships, ranking or factions load with empty ones.

## [0.10.0] - 2026-12-15

### Added
- Rust library `eclipse_fx` (`native/eclipse_fx`, no dependencies, C ABI loaded with ctypes): colour grade with
  tone curves per channel, split toning, saturation, bloom on light sources, vignette, film grain and blur.
  Each region has its own grade; dialogue and menus have softer ones. A pygame-only fallback is used when the
  library is missing (`ECLIPSEBOUND_NATIVE=0` forces it). Graphics quality: Low none, Medium grade, High bloom,
  Ultra grain. 5 Rust tests and 8 Python tests.
- House UI style: plates with cut corners, a gilt inner line and lozenge studs; slanted gauges; titles with
  fading rules; selected buttons glow. Menus are drawn over the region's painting, blurred and darkened.
- Fonts (SIL OFL): Noto Sans for text, Cormorant SC for titles, names and buttons, Noto Sans SC/JP/KR and
  Noto Sans Arabic for the other scripts. The game no longer depends on the system's fonts.
- World map drawn as an inked chart (contours, grid, compass rose) with regions as medallions of their
  paintings, dashed roads and a banner of the selected region.
- New logo: a black-sun sigil and the name in Cormorant SC.
- Painted field backgrounds are slightly out of focus, so the foreground reads as nearer.
- CI builds the Rust library for Windows and for Android (arm64-v8a, armeabi-v7a via cargo-ndk) and runs the
  Android build on every push to `main`.

### Fixed
- Loading a save reset four hidden story variables (world corruption, ancient truth, hidden reputation,
  timeline stability) that decide endings. The cause was `story/mechanics.py`: 20 classes the game never
  called, duplicating the hidden variables, the journal and NG+ echoes. The file is removed; old saves keep
  their `mechanics` block unchanged.
- The tower showed "Wave 3/2" after the last wave.
- Two self-test screenshots were taken in the middle of a cross-fade.

## [0.9.0] - 2026-12-15

First build that can be played start to finish and is checked by automated tests.

### Added
- Side-view action: each region is a side-scrolling level with ground steps and one-way ledges; jump,
  double jump, drop through ledges, a rolling dash with invulnerability, camera that looks ahead. Walking
  enemies follow you along the ground and hop up steps; wraiths, shadows and drakes fly; boss ground strikes
  rise as pillars. Boss and tower arenas are side-view too. Touch screens get a JUMP button.
- Animated characters drawn in code instead of circles: the hero, all 7 NPCs and human enemies as outlined
  anime-style figures with 9 animation states; wolves, scorpions, golems, drakes, wraiths and shadows with
  their own bodies. Slash smears, dash afterimages, landing dust, double-jump ring.
- Hero appearance editor on the creation screen (build, skin, hairstyle, hair colour, eyes, outfit colour,
  random look), saved with the game and shown on the field, in the HUD and on the hero screen.
- Painted portraits for all 7 story characters (23 in total) and backgrounds for 5 more regions, generated
  locally with Animagine XL 4.0 (free, open model). Each character keeps one seed so the face stays the same.
- Story paths: 7 paths open from choices and flags (some only in later cycles); the journal has a Paths tab.
- NPC daily schedules with a game clock in the HUD; NPCs show what they are doing.
- Real-time combat: attack, 4 skill slots, dash with invulnerability, block and perfect block,
  potions, critical hits with a short hit-stop, enemy waves per region, boss lairs with phases.
- Story director driven by data: 16 dialogues, 16 quests, 10 secret-journal entries, hidden variables,
  8 main endings plus neutral and "false peace", New Game+ ("Memory Echoes").
- Visual-novel dialogue: region backgrounds, portraits with an emotion per line, typewriter text,
  skip, auto, history log, choice cards for keyboard, mouse and touch.
- After a choice, ribbons show which story variables moved and which way.
- Weather per region on two parallax depths and a vignette tinted per biome.
- Skill icons drawn from what each skill does: damage type, how it hits, status, special effect,
  class; passives show the attribute they raise. All 48 are distinct.
- Main menu over the painted Black Castle with its ember weather.
- Skill effects that were only in the text now work: Backstab +25% critical chance, Execution up to
  +80% damage to wounded targets, Power Strike stuns ordinary enemies for 0.6 s. The skill screen lists them.
- Berserker rage: up to +60% damage as health runs out (it was described but not implemented).
- A 0.3 s cross-fade when the scene changes (field, dialogue, arena, ending, region travel);
  menus open instantly.
- Boss result panel: fight time, damage taken, best combo, potions, rewards; after a defeat the
  boss health left, the phase reached, the gold lost and one hint based on what happened.
- 14 languages for UI and all story text; right-to-left Arabic; a font per script.
- Hero name in any script, validated and used in dialogue and endings.
- Windows build pipeline: tests, PyInstaller, then a self test of the finished EXE.
- CI on GitHub Actions: ruff, pytest, translation checks, self test on Linux and Windows,
  EXE build, experimental APK build.

### Fixed
- Worst and Bad endings could not be reached; every main ending now has a tested route.
- The question "Who are the Returned?" was locked behind a value the game never reaches;
  it now opens in the second cycle.
- Notifications covered open menus; they now wait for the screen they belong to.
- Arabic letters were not joined and ran left to right; Korean and Japanese showed empty boxes.
- Elder Marcus greeted the hero twice in one line.
- Class descriptions promised summons, traps, healing, stealth and allies that the game does not
  have; 10 classes rewritten from their actual skills, in 14 languages.
- The character creation button "Begin the Journey" is now "Rise": the hero is one of the Returned.
- Dialogue scenes always showed the capital background: they read a region attribute that does not exist.
- Russian story text used the word "Пеленка" (swaddling cloth) for the Veil.
- NPC schedules only matched the exact hour an activity started; the rest of the day showed nothing.
- Self-test screenshots were taken during the 0.3 s cross-fade and showed two screens at once.

### Known limits
- Portraits and backgrounds are AI-generated; field characters are code-drawn, not hand-drawn sprite sheets.
- Side-view levels are generated from a seed; no hand-made rooms or secrets yet.
- Translations other than Russian and English need native-speaker review.
- The Android build has never run on a device.

The prototype's history before the recovery rewrite is in
[reports/archive_opencode/CHANGELOG_opencode.md](reports/archive_opencode/CHANGELOG_opencode.md).

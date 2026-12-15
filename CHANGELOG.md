# Changelog

Version numbers follow [Semantic Versioning](https://semver.org/). The game is pre-release (0.x).
Save files keep format 1.1.0 throughout 0.9, so saves from earlier builds still load.

## [0.9.0] - 2026-12-15

First build that can be played start to finish and is checked by automated tests.

### Added
- Real-time field combat: attack, 4 skill slots, dash with invulnerability, block and perfect block,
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

### Known limits
- Only Elder Marcus and one background are painted; the rest of the art is procedural.
- Translations other than Russian and English need native-speaker review.
- The Android build has never run on a device.

The prototype's history before the recovery rewrite is in
[reports/archive_opencode/CHANGELOG_opencode.md](reports/archive_opencode/CHANGELOG_opencode.md).

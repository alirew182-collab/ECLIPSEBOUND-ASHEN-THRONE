# Roadmap

What is done is in [CHANGELOG.md](CHANGELOG.md). This list is what is missing, in the order it blocks
a public release. There are no dates: the project has one developer and no budget.

## Before a public demo
- [ ] Painted portraits for the other six characters (Lira, Elena, the Keeper, Kain, Nexus, the Oracle).
      Prompts and fixed seeds are ready in `tools/art/`; generation waits for free GPU quota.
- [ ] Painted backgrounds for the five regions that still use procedural art.
- [ ] A playtest by people who did not make the game: time to finish, where they get stuck,
      whether the balance in [the gameplay audit](reports/GAMEPLAY_AUDIT.md) holds.
- [ ] Native-speaker review of the 12 AI-assisted translations, starting with the languages
      testers actually use.
- [ ] Recorded or licensed sound; current effects and music are generated in code.

## Before a store release
- [ ] Run the Android build on real devices (it has only been built by CI, never launched).
- [ ] Code-sign the Windows EXE so SmartScreen does not warn.
- [ ] Gamepad support.
- [ ] Measure minimum hardware.

## Not planned, on purpose
- **Day/night cycle.** The story takes place under a permanent eclipse; a sun that rises and sets
  would contradict it. Each region has its own sky and weather instead.
- **A separate loading screen.** The game is ready about 0.3 s after its window opens, so a loading
  screen would only be decoration.

# Eclipsebound: Ashen Throne: Package for Publishers and Buyers

> Checked against the code on 2026-12-15. Eclipsebound is a development build (0.9): playable from start to ending, not ready for sale. There are no sales, players, revenue, reviews or investors. Verified state: [../reports/AUDIT_REPORT.md](../reports/AUDIT_REPORT.md).

## What exists today

- Source code (102 Python files), data in 14 languages, 61 automated tests, self test.
- Windows EXE build pipeline with verification; Android build configuration (APK not built).
- Design documents for world, characters, quests, endings, New Game+.
- Audit reports with evidence: `reports/`.

## What a partner should know first

- Art is mostly placeholder; budget for an art pass.
- The game has not been playtested by outside players.
- Rights notes (AI art, MIT code license, trademark) are in INTELLECTUAL_PROPERTY.md.

## How to evaluate it in one hour

1. `pip install -r requirements.txt` and `python main.py`, play the first region.
2. `python -m pytest -q` and `python main.py --selftest --screenshot shots`.
3. Read reports/AUDIT_REPORT.md and reports/STORY_BRANCH_MAP.md.

## Terms

None offered yet. Any deal structure (license, sale, co-development) is the owner's decision; nothing here is an offer.

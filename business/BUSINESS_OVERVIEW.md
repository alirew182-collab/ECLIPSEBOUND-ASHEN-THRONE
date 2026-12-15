# Eclipsebound: Ashen Throne: Business Overview

> Checked against the code on 2026-12-15. Eclipsebound is a development build (0.9): playable from start to ending, not ready for sale. There are no sales, players, revenue, reviews or investors. Verified state: [../reports/AUDIT_REPORT.md](../reports/AUDIT_REPORT.md).

## What it is

A single-player dark-fantasy action RPG for Windows (Android planned), written in Python with pygame.
The player is a *Returned*, a hunter who came back from death remembering earlier cycles of the world.
Exploration and real-time combat happen on a top-down field; story scenes play as visual-novel dialogue
with portraits and choices. Choices move hidden variables (trust, knowledge, corruption, betrayal) that pick
one of 10 endings. New Game+ carries knowledge into the next cycle and opens the True and Veil endings.

## Facts

| | |
|---|---|
| Content | 6 regions, 7 NPCs, 11 enemy types, 3 bosses, 30-floor tower, 16 quests, 16 dialogues, 10 secrets, 10 endings |
| Progression | 12 classes (7 at start, 5 unlocked by evolution), 48 skills, 6 attributes, items in 6 rarities |
| Languages | 14: ru, en, kk, de, fr, es, pt, it, pl, tr, zh, ja, ko, ar (Arabic right-to-left). AI-assisted translation, not reviewed by native speakers |
| Code | 102 Python files, about 13,200 lines; 61 automated tests; self test plays all 15 main steps |
| Builds | Windows EXE built and self-tested. Android APK not built yet |
| Art | 3 AI-generated images (one character, one background); the rest is procedural placeholder art |
| Audio | Synthesized in code at runtime, no recorded music or voice |
| Playtime | Not measured |

## What it needs before a commercial release

1. Final art in one style: about 60 images (portraits with emotions, region backgrounds, field sprites, icons).
2. An Android build tested on a device.
3. Manual playtesting and balance tuning (difficulty currently depends heavily on gear).
4. Native-speaker review of translations, bundled fonts, signed EXE.
5. Store page, privacy policy, age rating, trademark search.

## Owner

The project owner (repository owner). `LICENSE` currently names "Eclipsebound Studio"; replace it with the
legal name of the person or company that will hold the rights.

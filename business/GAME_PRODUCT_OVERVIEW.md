# Eclipsebound: Ashen Throne: Product Overview

> Checked against the code on 2026-12-15. Eclipsebound is a development build (0.9): playable from start to ending, not ready for sale. There are no sales, players, revenue, reviews or investors. Verified state: [../reports/AUDIT_REPORT.md](../reports/AUDIT_REPORT.md).

## Three modes in one game

| Mode | What the player does | State |
|---|---|---|
| Field and combat | Moves through 6 regions, fights waves in real time: attack, 4 skills, dash with invulnerability, block and perfect block, potions, crits | Works; characters are drawn with simple shapes |
| Visual-novel dialogue | Reads scenes with a background, a portrait per emotion, typewriter text, skip, auto, history, and choice cards | Works; painted portrait only for Elder Marcus |
| Menus | Inventory, equipment, character sheet, skill tree, quest log, world map, secret journal, shop, settings, save slots | Works; default UI style |

## Story structure

Main line: Ashen Capital, Ashen Forest, Sunken Ruins (boss), Scar Desert, Iron Peaks (boss), Black Castle,
the Oracle's choice, the final boss Ashron. Side lines: Lira's brother, the Cult, the Tower of Trials, Nexus's visions.
Endings and conditions: [../reports/STORY_BRANCH_MAP.md](../reports/STORY_BRANCH_MAP.md). Every main ending is
reached in an automated test that plays only real dialogue, quests and fights.

## Platforms

| Platform | State |
|---|---|
| Windows 10/11 x64 | Dev build, self test passes on Windows 11; Windows 10 not tested; not code-signed |
| Android 7+ (API 24) | Build config and CI job written; APK not built, never run on a device |
| macOS, Linux | Runs from source (Linux checked only by the CI config, which has not run yet) |

## Controls

Keyboard and mouse; touch controls (virtual stick, skill buttons, dialogue buttons) for phones. No gamepad.

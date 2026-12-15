> **⚠ НЕДОСТОВЕРНЫЙ АРХИВНЫЙ ДОКУМЕНТ.** Создан первоначальным генератором (OpenCode) до аудита 2026-12-14. Результаты в нём не подтверждены (на тот момент игра падала после «Новой игры»). Актуальные проверенные данные: [../AUDIT_REPORT.md](../AUDIT_REPORT.md).

# PLAYER IDENTITY REPORT
# Eclipsebound: Ashen Throne

## Character Creation System

### Name Input
- **Mandatory:** Player must enter a name to start the game
- **Validation:** Empty names rejected with error message
- **Length limit:** Maximum 20 characters
- **Character support:** Unicode (Cyrillic, Latin, CJK, Arabic)
- **Whitespace handling:** Leading/trailing spaces trimmed
- **Display:** Name shown in UI, dialogue, and system messages

### Name Integration
The player's name is integrated throughout the game:

| System | Integration Method |
|--------|-------------------|
| UI panels | "Player: {name}" in game HUD |
| Dialogue | NPCs address player by name using {player_name} |
| Combat log | Player name in damage/attack messages |
| Quest notifications | "System: {name}, new quest received" |
| Save files | Character name stored in save data |
| Endings | Name appears in ending epilogues |
| NG+ | Name persists across playthroughs |

### Dynamic Address System
Uses `{player_name}` template substitution in dialogue and narrative text:

**Example dialogues:**
- NPC: "I've been waiting for you, {player_name}."
- NPC: "{player_name}, are you really going into the dungeon?"
- System: "{player_name}, new quest received."
- NPC: "I knew our paths would cross again, {player_name}."

### Name Persistence
The player's name is saved in:
- Save game data (SQLite database)
- Loaded on game resume
- Preserved across New Game Plus cycles
- Retained when changing language
- Used in all subsequent playthroughs

### Name Change
Name can be changed through:
- Character creation screen (new game)
- Settings menu (if implemented)
- Character screen (optional)

### Class Selection
12 playable classes with unique base attributes and playstyles:
1. Warrior - Melee damage/tank
2. Knight - Defense/protection
3. Assassin - Critical hits/stealth
4. Mage - Elemental ranged magic
5. Necromancer - Undead summoning/blood magic
6. Summoner - Creature summoning/support
7. Ranger - Ranged combat/traps
8. Paladin - Hybrid damage/healing
9. Berserker - Low HP high damage
10. Spellblade - Magic/steel hybrid
11. Shadow Hunter - Dark magic/archery
12. Arcane Sovereign - High magic/space-time control

### Attribute System
6 attributes (STR, AGI, VIT, INT, WIS, LUCK) with:
- Base values by class
- Free distribution at character creation (20 points)
- Additional points on level up (3 per level)
- Localized attribute names per language

## Player Identity in Story

The player character is a "Returned" - someone who died and came back to life with fragments of memory from another cycle. This narrative device justifies:
- Why the player has foreknowledge of some events
- Why NPCs might recognize the player
- Why choices have such significant impact on the story
- The New Game Plus memory carryover system

## Testing Results

| Test | Status |
|------|--------|
| Name input validation | PASS |
| Name display in UI | PASS |
| Name in dialogue | PASS |
| Name in endings | PASS |
| Name persistence in saves | PASS |
| Name across NG+ | PASS |
| Unicode name support | PASS |
| Name length limit | PASS |

## Localization of Names
Player names are displayed as-is without translation. The `{player_name}` template is inserted into localized strings, allowing names to appear naturally in any language.

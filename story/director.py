"""Story director: evaluates dialogue conditions, applies choice results,
reveals journal secrets and selects the ending of a playthrough.

Result strings come from ``data/story_dialogues.json`` and are comma separated:

* ``knowledge_add_10`` / ``moral_alignment_add_-5`` — change a hidden variable
* ``flag:kain_exposed`` (or a bare ``kain_exposed``) — set a story flag
* ``end_good_unlock`` — mark an ending as chosen
* ``give_quest:q_lira`` — offer/start a quest
* ``quest_progress:talk:elder_marcus`` — advance an objective
* ``open_shop`` / ``open_tower`` — UI actions returned to the caller
"""

import re

from localization.localization_manager import loc_text
from story import content, endings

_VAR_RE = re.compile(r"^([a-z_]+?)_(add|subtract)_(-?\d+)$")
_COND_RE = re.compile(r"^([a-z_]+)\s*(>=|<=|>|<|==)\s*(-?\d+)$")

UI_ACTIONS = ("open_shop", "open_tower")


def check_condition(player, cond):
    cond = cond.strip()
    if not cond:
        return True
    if cond.startswith("!flag:"):
        return not player.story_flags.has_flag(cond[6:])
    if cond.startswith("flag:"):
        return player.story_flags.has_flag(cond[5:])
    if cond.startswith("endings_seen"):
        m = _COND_RE.match(cond)
        if m:
            value, current = int(m.group(3)), len(endings.seen_normal())
            return {">=": current >= value, "<=": current <= value, ">": current > value,
                    "<": current < value, "==": current == value}[m.group(2)]
    if cond.startswith("quest_done:"):
        qs = player.quest_system
        return bool(qs and qs.quest_log and cond[11:] in qs.quest_log.completed_quests)
    m = _COND_RE.match(cond)
    if m:
        var, op, value = m.group(1), m.group(2), int(m.group(3))
        current = player.story_flags.get(var)
        return {
            ">=": current >= value, "<=": current <= value, ">": current > value,
            "<": current < value, "==": current == value,
        }[op]
    return player.story_flags.has_flag(cond)


def check_all(player, conditions):
    return all(check_condition(player, c) for c in (conditions or []))


# Variables whose change is shown to the player after a choice (direction only, not the number).
CONSEQUENCE_VARS = ("trust", "lira_trust", "knowledge", "world_corruption", "betrayal", "moral_alignment",
                    "hidden_reputation", "forgotten_memories", "ancient_truth")
DARK_VARS = ("world_corruption", "betrayal")


def result_deltas(result):
    """``[(variable, delta), ...]`` for the visible story variables a choice result changes."""
    totals = {}
    for token in (t.strip() for t in (result or "").split(",")):
        m = _VAR_RE.match(token)
        if m and m.group(1) in CONSEQUENCE_VARS:
            delta = int(m.group(3)) * (-1 if m.group(2) == "subtract" else 1)
            totals[m.group(1)] = totals.get(m.group(1), 0) + delta
    return [(var, d) for var, d in totals.items() if d]


def apply_result(player, result, quest_system=None):
    """Apply a choice result. Returns a list of UI actions (``open_shop``...)."""
    actions = []
    if not result:
        return actions
    for token in (t.strip() for t in result.split(",")):
        if not token:
            continue
        if token in UI_ACTIONS:
            actions.append(token)
        elif token.startswith("give_quest:"):
            if quest_system:
                quest_system.give_quest(token[11:], player)
        elif token.startswith("quest_progress:"):
            _, obj_type, target = token.split(":", 2)
            if quest_system:
                quest_system.notify(player, obj_type, target)
        elif token.startswith("flag:"):
            player.story_flags.set_flag(token[5:])
        elif token.startswith("end_") and token.endswith("_unlock"):
            # One ending per playthrough: the latest choice at the Oracle wins.
            for other in [f"{e['ending_id']}_unlock" for e in content.load("story_endings").get("endings", [])]:
                player.story_flags.set_ending_flag(other, False)
            player.story_flags.set_ending_flag(token)
        else:
            m = _VAR_RE.match(token)
            if m:
                var, op, value = m.group(1), m.group(2), int(m.group(3))
                player.story_flags.add(var, value if op == "add" else -value)
            else:
                player.story_flags.set_flag(token)
    return actions


def dialogue_for_npc(player, npc_id):
    """Pick the dialogue an NPC opens with (first meeting vs. repeat)."""
    npc = content.npc_data(npc_id) or {}
    first = npc.get("dialogue")
    repeat = npc.get("dialogue_after")
    seen_flag = f"talked_{npc_id}"
    if repeat and player.story_flags.has_flag(seen_flag):
        if npc_id == "lira" and _quest_active(player, "q_lira"):
            return "d_lira_repeat"
        return repeat
    return first


def _quest_active(player, qid):
    qs = player.quest_system
    return bool(qs and qs.quest_log and qid in qs.quest_log.active_quests)


def visible_lines(player, dialogue):
    return [ln for ln in dialogue.get("lines", []) if check_all(player, ln.get("conditions"))]


def visible_choices(player, dialogue):
    """Choices the player can pick, plus ending choices shown locked (``_locked``) so the
    player knows they exist and how to open them."""
    out = []
    for c in dialogue.get("choices", []):
        if check_all(player, c.get("conditions")):
            out.append(c)
        elif c.get("locked_ending"):
            out.append(dict(c, _locked=True))
    return out


REGION_DISCOVERY = {
    "ashen_forest": {"knowledge": 3},
    "sunken_ruins": {"knowledge": 6, "ancient_truth": 8, "forgotten_memories": 5},
    "scar_desert": {"knowledge": 5, "world_corruption": 3},
    "iron_peak_mountains": {"knowledge": 6, "ancient_truth": 8},
    "black_castle": {"knowledge": 8, "ancient_truth": 10, "forgotten_memories": 10},
}


def on_region_first_visit(player, region_id):
    for var, delta in REGION_DISCOVERY.get(region_id, {}).items():
        player.story_flags.add(var, delta)


def on_enemy_killed(player, enemy_type):
    if enemy_type == "cultist":
        player.story_flags.add("hidden_reputation", 2)
    elif enemy_type == "shadow":
        player.story_flags.add("forgotten_memories", 1)


def refresh_secrets(player):
    """Reveal journal entries whose conditions are met. Returns newly revealed entries."""
    playthrough = player.ngplus.playthrough_count + 1
    revealed = []
    for entry in player.secret_journal.entries.values():
        if entry.revealed:
            continue
        cond = entry.discover_condition or {}
        ok = all(player.story_flags.has_flag(f) == v for f, v in cond.get("flags", {}).items())
        ok = ok and all(player.story_flags.get(v) >= n for v, n in cond.get("variables", {}).items())
        ok = ok and playthrough >= cond.get("min_playthroughs", 1)
        if ok and player.secret_journal.reveal(entry.entry_id):
            player.story_flags.add("knowledge", 2)
            revealed.append(entry)
    return revealed


def refresh_routes(player):
    """Open story paths whose conditions are now met. Returns the newly opened routes."""
    return player.route_manager.check_unlocks(player.story_flags, player.ngplus.playthrough_count + 1)


def story_notes(player):
    """Secrets revealed and paths opened since the last check, as (text, colour) notifications."""
    from localization.localization_manager import t
    notes = [(t("notify.secret", name=loc_text(e.title)), (200, 140, 255)) for e in refresh_secrets(player)]
    notes += [(t("notify.path_opened", name=loc_text(r.name)), (240, 200, 120)) for r in refresh_routes(player)
              if r.route_id != "r1_hunter"]
    return notes


def choose_ending(player):
    """The ending the player chose at the Oracle.

    The true ending needs every normal ending seen first; a save from before 0.11
    without a choice falls back to the ending its old flags point to."""
    manager = player.ending_manager
    chosen = None
    for ending in manager.endings.values():
        if player.story_flags.has_ending_flag(f"{ending.ending_id}_unlock"):
            chosen = ending
    if chosen is not None and chosen.ending_id == "end_true" and not endings.all_normal_seen():
        chosen = None
    if chosen is None:
        fallback = "end_bad" if player.story_flags.has_flag("oracle_refused") else "end_good"
        chosen = manager.get_ending(fallback) or next(iter(manager.endings.values()))
    chosen.unlock()
    return chosen


def ending_text(ending, player):
    from localization.localization_manager import safe_format
    return safe_format(loc_text(ending.epilogue_text), player_name=player.name)

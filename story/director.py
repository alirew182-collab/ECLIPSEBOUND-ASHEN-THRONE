"""Story director: evaluates dialogue conditions, applies choice results,
reveals journal secrets and selects the ending of a playthrough.

Result strings come from ``data/story_dialogues.json`` and are comma separated:

* ``knowledge_add_10`` / ``moral_alignment_add_-5`` — change a hidden variable
* ``flag:kain_exposed`` (or a bare ``kain_exposed``) — set a story flag
* ``end_good_unlock`` — mark an ending as chosen
* ``give_quest:q_lira`` — offer/start a quest
* ``quest_progress:talk:elder_marcus`` — advance an objective
* ``open_shop`` / ``open_tower`` — UI actions returned to the caller

Since 0.11 (Tower, relationships, factions, techniques, relics):

* ``rel:lira.trust+10`` — change a relationship axis (trust, respect, rivalry, debt, affection)
* ``mem:lira:saved_at_bell`` — the character remembers a deed
* ``romance:lira:partner`` (``romance:lira:partner:hide`` keeps it secret) / ``romance:lira:end``
* ``fate:ivo:dead`` — a character's status (alive, dead, missing, gone)
* ``faction:registry+10`` / ``join:registry``
* ``renown+20`` / ``relic:index_shard`` / ``learn:tech_id`` / ``hint_fusion:fusion_id``
* ``open_master:odran`` / ``open_training:...`` — UI actions

and conditions: ``cycle >= 2``, ``floor >= 30`` (highest floor reached), ``rank >= 3``,
``renown >= 50``, ``rel:lira.trust >= 20``, ``mem:lira:saved_at_bell``, ``romance:lira >= 4``
(stage index), ``partners >= 2``, ``relic:index_shard``, ``archive:fusions:f_id``,
``mastery:tech_id >= 5``, ``knows:tech_id``, ``faction:registry >= 20``, ``member:registry``,
``ending_seen:end_good``, ``alive:ivo``.
"""

import re

from localization.localization_manager import loc_text
from story import content, endings

_VAR_RE = re.compile(r"^([a-z_]+?)_(add|subtract)_(-?\d+)$")
_COND_RE = re.compile(r"^([a-z_]+)\s*(>=|<=|>|<|==)\s*(-?\d+)$")

UI_ACTIONS = ("open_shop", "open_tower")
_OPS = {">=": lambda a, b: a >= b, "<=": lambda a, b: a <= b, ">": lambda a, b: a > b,
        "<": lambda a, b: a < b, "==": lambda a, b: a == b}
_CMP_RE = re.compile(r"^(.+?)\s*(>=|<=|>|<|==)\s*(-?\d+)$")


def _number(player, name):
    """Numeric sources for conditions beyond story variables; None if ``name`` is not one."""
    if name == "cycle":
        return player.ngplus.playthrough_count + 1
    if name == "floor":
        return player.tower.max_floor_reached
    if name in ("rank", "renown") and hasattr(player, "ranking"):
        return player.ranking.rank if name == "rank" else player.ranking.renown
    if name == "numbers" and hasattr(player, "skill_tree"):
        from progression import techniques
        return len(techniques.numbers_known(player))
    if name == "seals" and hasattr(player, "story_flags"):
        return sum(1 for i in range(1, 11) if player.story_flags.has_flag(f"relic_seal_{i}"))
    if name == "stars" and hasattr(player, "ranking"):
        from tower import stars
        return stars.total(player)
    if name == "partners" and hasattr(player, "relations"):
        return len(player.relations.partners())
    if name == "spouses" and hasattr(player, "relations"):
        return len(player.relations.spouses())
    if name.startswith("rel:") and hasattr(player, "relations"):
        char_id, _, axis = name[4:].partition(".")
        return player.relations.get(char_id, axis)
    if name.startswith("romance:") and hasattr(player, "relations"):
        from progression.relations import stage_index
        return stage_index(player.relations.stage(name[8:]))
    if name.startswith("mastery:"):
        node = player.skill_tree.nodes.get(name[8:])
        return node.stage if node is not None and node.unlocked else 0
    if name.startswith("faction:") and hasattr(player, "factions"):
        return player.factions.get(name[8:])
    return None


def _extended(player, cond):
    """0.11 conditions; returns None when ``cond`` is not one of them."""
    m = _CMP_RE.match(cond)
    if m:
        value = _number(player, m.group(1).strip())
        if value is not None:
            return _OPS[m.group(2)](value, int(m.group(3)))
    if cond.startswith("mem:") and hasattr(player, "relations"):
        char_id, _, event = cond[4:].partition(":")
        return player.relations.remembers(char_id, event)
    if cond.startswith("relic:"):
        return player.story_flags.has_flag(f"relic_{cond[6:]}")
    if cond.startswith("archive:"):
        kind, _, item = cond[8:].partition(":")
        return player.ngplus.remembers(kind, item)
    if cond.startswith("knows:"):
        node = player.skill_tree.nodes.get(cond[6:])
        return bool(node and node.unlocked)
    if cond.startswith("member:") and hasattr(player, "factions"):
        return player.factions.member == cond[7:]
    if cond.startswith("ending_seen:"):
        return cond[12:] in endings.seen_all() or cond[12:] in {
            r.get("ending_id") for r in player.ngplus.completed_playthroughs}
    if cond.startswith("alive:") and hasattr(player, "relations"):
        return player.relations.status(cond[6:]) == "alive"
    if cond.startswith("romance_ended:") and hasattr(player, "relations"):
        return cond[14:] in player.relations.ended
    return None


def check_condition(player, cond):
    cond = cond.strip()
    if not cond:
        return True
    if " | " in cond:
        return any(check_condition(player, part) for part in cond.split(" | "))
    if " & " in cond:
        return all(check_condition(player, part) for part in cond.split(" & "))
    if cond.startswith("!"):
        return not check_condition(player, cond[1:])
    extended = _extended(player, cond)
    if extended is not None:
        return extended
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
        if token in UI_ACTIONS or token.startswith(("open_master:", "open_training:")):
            actions.append(token)
        elif _apply_extended(player, token, actions):
            continue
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


def scene_for(player, char_id):
    """The next unseen scene of a character (data/characters.json -> scenes) whose condition holds:
    romance stages and other turning points play before the character's ordinary dialogue."""
    for scene in (content.characters().get(char_id) or {}).get("scenes", []):
        if not player.story_flags.has_flag(f"scene_{scene['id']}") and check_condition(player, scene.get("if", "")):
            return scene["id"]
    return None


def dialogue_for_npc(player, npc_id):
    """Pick the dialogue an NPC opens with (a pending scene, first meeting or repeat)."""
    if hasattr(player, "relations"):
        player.relations.meet(npc_id)
        scene = scene_for(player, npc_id)
        if scene:
            player.story_flags.set_flag(f"scene_{scene}")
            return scene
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
        elif c.get("locked_ending") or c.get("lock_hint"):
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
    if chosen is not None and chosen.ending_id == "end_true" and not (
            endings.all_normal_seen() and player.story_flags.has_flag("loom_unknotted")):
        chosen = None
    if chosen is None:
        fallback = "end_bad" if player.story_flags.has_flag("oracle_refused") else "end_good"
        chosen = manager.get_ending(fallback) or next(iter(manager.endings.values()))
    chosen.unlock()
    return chosen


def ending_codas(ending, player):
    """Extra epilogue paragraphs (data/story_endings.json -> codas) for what this run did."""
    from localization.localization_manager import safe_format
    rel = getattr(player, "relations", None)
    names = [rel.name(c) for c in rel.partners()] if rel else []
    joined = names[0] if len(names) == 1 else (", ".join(names[:-1]) + " & " + names[-1] if names else "")
    out = []
    for coda in content.ending_codas():
        if coda.get("endings") and ending.ending_id not in coda["endings"]:
            continue
        if check_condition(player, coda.get("if", "")):
            out.append(safe_format(loc_text(coda["text"]), player_name=player.name, partners=joined))
    return out


def ending_text(ending, player):
    from localization.localization_manager import safe_format
    text = safe_format(loc_text(ending.epilogue_text), player_name=player.name)
    return "\n\n".join([text] + ending_codas(ending, player))


_DELTA_RE = re.compile(r"^(.+?)([+-]\d+)$")


def _apply_extended(player, token, actions):
    """0.11 result tokens; True when ``token`` was one of them."""
    if token.startswith("rel:") and hasattr(player, "relations"):
        m = _DELTA_RE.match(token[4:])
        if m:
            char_id, _, axis = m.group(1).partition(".")
            player.relations.change(char_id, axis, int(m.group(2)))
            return True
    if token.startswith("mem:") and hasattr(player, "relations"):
        char_id, _, event = token[4:].partition(":")
        player.relations.remember(char_id, event)
        return True
    if token.startswith("fate:") and hasattr(player, "relations"):
        _, char_id, status = token.split(":", 2)
        player.relations.set_status(char_id, status)
        return True
    if token.startswith("romance:") and hasattr(player, "relations"):
        parts = token.split(":")
        char_id, action = parts[1], parts[2]
        if action == "end":
            notes = player.relations.end(char_id)
        else:
            honest = not (len(parts) > 3 and parts[3] == "hide")
            notes = player.relations.advance(char_id, action, honest=honest, floor=player.tower.max_floor_reached)
        player.pending_notes.extend(player.relations.note_text(k, c) for k, c in notes)
        return True
    if token.startswith("faction:") and hasattr(player, "factions"):
        m = _DELTA_RE.match(token[8:])
        if m:
            player.factions.change(m.group(1), int(m.group(2)))
            return True
    if token.startswith("join:") and hasattr(player, "factions"):
        player.factions.join(player, token[5:])
        return True
    if token.startswith("renown") and hasattr(player, "ranking"):
        m = _DELTA_RE.match(token)
        if m:
            player.ranking.add_renown(int(m.group(2)))
            return True
    if token.startswith("relic:"):
        from progression import relics
        player.pending_notes.extend(text for text, _ in relics.grant(player, token[6:]))
        return True
    if token.startswith("learn:"):
        from progression import techniques
        player.pending_notes.extend(text for text, _ in techniques.learn(player, token[6:]))
        return True
    if token.startswith("hint_fusion:"):
        player.story_flags.set_flag(f"fusion_hint_{token[12:]}")
        return True
    return False

"""Classless techniques: disciplines, mastery stages, learning, evolution and fusion.

There are no class limits. The class picked at character creation is only the hero's origin:
it decides the first techniques. Every technique of every discipline (the 48 origin arts in
data/skills.json and the techniques in data/abilities/techniques.json) can be learned by anyone
who meets its requirements. What limits growth is time, practice, compatibility, knowledge,
teachers and materials.

Mastery has nine stages. Points come from use and from training, never from kill counts:

* practice — a technique that hits gains 1 point, at most ``PRACTICE_CAP`` per fight; practice
  alone carries it to stage 4 (Confident use);
* training — a master's exercise (a minigame) turns its score into points, up to stage 6;
* stage 7 (Personal adaptation) needs the hidden bonus of a training exercise with that technique;
  it reveals the technique's hidden property;
* stage 8 (Evolution) needs the technique's evolution condition (an item, a floor, a story fact);
* stage 9 (Unique form) needs its own condition, usually from a later cycle (NG+).

Fusion binds two or three techniques into a new one by one of five methods (pair, braid, seal,
resonance, echo; see below). Recipes are in data/abilities/fusions.json; hidden recipes are not
listed until found. Incompatible pairs backfire. The ten Numbers, forged with the Stratum Seals,
open other classes' skill trees: a swordsman can learn a mage's spells.
"""

from localization.localization_manager import loc_text, t
from story import content

THRESHOLDS = (0, 25, 70, 140, 240, 380, 560, 800, 1100)  # points to reach stages 1..9
PRACTICE_CAP = 15  # practice points per technique per fight
PRACTICE_MAX_STAGE = 4
TRAINING_MAX_STAGE = 6
FUSION_MIN_STAGE = 4
STAGE_KEYS = ("acquaintance", "first_grasp", "basic_use", "confident", "advanced", "mastery",
              "adaptation", "evolution", "unique_form")

# Origin (old class) arts belong to a discipline, so they too are learnable by anyone.
LEGACY = {"Warrior": "blade", "Knight": "ward", "Paladin": "ward", "Berserker": "blood", "Assassin": "step",
          "Shadow Hunter": "veil", "Ranger": "gale", "Mage": "ember", "Arcane Sovereign": "void",
          "Spellblade": "storm", "Necromancer": "blood", "Summoner": "bond"}


def legacy_discipline(class_name):
    return LEGACY.get(class_name)


def disciplines():
    return content.load("abilities/disciplines").get("disciplines", {})


def techniques():
    """Every learnable technique: new ones plus the origin arts, keyed by id."""
    merged = {}
    skills = content.load("skills").get("skills", {})
    for sid, data in skills.items():
        rec = dict(data)
        rec.setdefault("discipline", legacy_discipline(data.get("class")))
        rec.setdefault("source", f"origin:{data.get('class')}")
        merged[sid] = rec
    merged.update(content.load("abilities/techniques").get("techniques", {}))
    return merged


def combat_records():
    """Technique records in the shape SkillNode reads (combat fields at the top level)."""
    out = {}
    for tid, data in content.load("abilities/techniques").get("techniques", {}).items():
        rec = dict(data)
        rec.update(data.get("combat", {}))
        out[tid] = rec
    return out


def fusions():
    return content.load("abilities/fusions").get("fusions", {})


def technique(tid):
    return techniques().get(tid)


def name(tid):
    return loc_text((technique(tid) or {}).get("name"), tid)


# ---------------------------------------------------------------- stages
def stage_of(node):
    points = getattr(node, "mastery", 0)
    stage = 1
    for i, need in enumerate(THRESHOLDS):
        if points >= need:
            stage = i + 1
    gates = getattr(node, "gates", set())
    if stage >= 7 and "adapted" not in gates:
        stage = 6
    if stage >= 8 and "evolved" not in gates:
        stage = 7
    if stage >= 9 and "unique" not in gates:
        stage = 8
    return stage


def stage_name(stage):
    return t(f"arts.stage_{STAGE_KEYS[stage - 1]}")


def _cap(node, max_stage):
    """Points may not pass the threshold of ``max_stage + 1``."""
    if max_stage >= len(THRESHOLDS):
        return None
    return THRESHOLDS[max_stage] - 1


def _add_points(node, points, max_stage):
    cap = _cap(node, max_stage)
    before = stage_of(node)
    if cap is not None and node.mastery >= cap:
        return before, before
    node.mastery += points
    if cap is not None:
        node.mastery = min(node.mastery, cap)
    return before, stage_of(node)


def practice(player, skill, field):
    """Called by the battlefield when a technique hits. Returns the new stage on a stage-up."""
    node = player.skill_tree.nodes.get(skill.skill_id)
    if node is None or not node.unlocked:
        return None
    spent = field.__dict__.setdefault("practice_spent", {})
    if spent.get(node.skill_id, 0) >= PRACTICE_CAP:
        return None
    spent[node.skill_id] = spent.get(node.skill_id, 0) + 1
    before, after = _add_points(node, 1, PRACTICE_MAX_STAGE)
    if after > before:
        field.emit("message", "arts.stage_up", {"name": node.display_name, "stage": stage_name(after)})
        return after
    return None


def training_points(score, difficulty, bonus):
    return round(score * 0.6 * (1 + 0.25 * max(0, difficulty - 1))) + (20 if bonus else 0)


def train(player, tid, score, difficulty, bonus):
    """Apply a training result to technique ``tid``. Returns [(text, color)] notes."""
    node = player.skill_tree.nodes.get(tid)
    if node is None or not node.unlocked:
        return []
    notes = []
    before = stage_of(node)
    if bonus and stage_of(node) >= 6 and "adapted" not in node.gates:
        node.gates.add("adapted")
        node.apply_gates()
        notes.append((t("arts.adapted", name=node.display_name), (255, 210, 120)))
    max_stage = 9 if "adapted" in node.gates else TRAINING_MAX_STAGE
    _add_points(node, training_points(score, difficulty, bonus), max_stage)
    check_gates(player, node)
    after = stage_of(node)
    if after > before:
        notes.append((t("arts.stage_up", name=node.display_name, stage=stage_name(after)), (150, 220, 255)))
    else:
        notes.append((t("arts.trained", name=node.display_name, points=node.mastery), (200, 200, 220)))
    return notes


def check_gates(player, node):
    """Evolution (stage 8) and unique form (stage 9) open when their conditions hold."""
    from story import director
    data = technique(node.skill_id) or {}
    if "adapted" in node.gates and "evolved" not in node.gates:
        cond = (data.get("evolve") or {}).get("condition")
        if cond and director.check_condition(player, cond):
            node.gates.add("evolved")
            node.apply_gates()
    if "evolved" in node.gates and "unique" not in node.gates:
        cond = (data.get("unique") or {}).get("condition")
        if cond and director.check_condition(player, cond):
            node.gates.add("unique")


def hidden_property(node):
    data = technique(node.skill_id) or {}
    return loc_text(data.get("hidden"), "") if "adapted" in node.gates else None


# ---------------------------------------------------------------- learning
def requirements(player, tid):
    """[(condition text, met)] for learning ``tid``."""
    from story import director
    data = technique(tid) or {}
    return [(cond, director.check_condition(player, cond)) for cond in data.get("requires", [])]


def can_learn(player, tid):
    node = player.skill_tree.nodes.get(tid)
    if node is not None and node.unlocked:
        return False
    return all(met for _, met in requirements(player, tid))


def learn(player, tid, source=""):
    """Learn a technique (after its exercise was passed). Returns notes."""
    node = player.skill_tree.learn_technique(tid)
    if node is None:
        return []
    node.mastery = max(node.mastery, 0)
    if node.skill_type == "active" and len(player.hotbar) < player.MAX_HOTBAR and tid not in player.hotbar:
        player.hotbar.append(tid)
    player.story_flags.set_flag(f"knows_{tid}")
    player.ngplus.remember("techniques", tid)
    notes = [(t("arts.learned", name=node.display_name), (150, 230, 160))]
    if (technique(tid) or {}).get("grants_classes"):
        for cls in apply_numbers(player):
            notes.append((t("arts.class_opened", cls=t(f"classes.{cls}.name", default=cls)), (255, 210, 120)))
    return notes


def known(player):
    return [n for n in player.skill_tree.get_unlocked()]


# ---------------------------------------------------------------- fusion
# Five methods (data/abilities/fusions.json -> "method"):
#   pair       two techniques at stage 4
#   braid      three techniques at stage 5
#   seal       two techniques at stage 5 + a Stratum Seal (relic) as catalyst: forges a Number
#   resonance  two techniques of one discipline, both adapted (stage 7), with their master's trust
#   echo       a technique known in an earlier cycle + one known now (cycle 2+)
METHODS = ("pair", "braid", "seal", "resonance", "echo")


def _key(parts):
    return tuple(sorted(parts))


def fusion_for(*parts):
    """The recipe made of exactly these techniques (any order). ``fusion_for(a, b)`` still works."""
    if len(parts) == 1 and isinstance(parts[0], (list, tuple)):
        parts = tuple(parts[0])
    for fid, f in fusions().items():
        if _key(f["parts"]) == _key(parts):
            return fid, f
    return None, None


def incompatible(a, b):
    ta, tb = technique(a) or {}, technique(b) or {}
    if b in ta.get("incompatible", []) or a in tb.get("incompatible", []):
        return True
    da = (disciplines().get(ta.get("discipline")) or {})
    return tb.get("discipline") in da.get("opposes", [])


def visible_fusions(player):
    """Recipes the hero knows about: found before (this or an earlier cycle), hinted, or not hidden
    with one of their parts already known."""
    known_ids = {n.skill_id for n in known(player)}
    out = []
    for fid, f in fusions().items():
        found = player.ngplus.remembers("fusions", fid) or player.story_flags.has_flag(f"fusion_{fid}")
        # a Seal in hand reveals the recipe of its Number
        hinted = player.story_flags.has_flag(f"fusion_hint_{fid}") or (
            bool(f.get("catalyst")) and player.story_flags.has_flag(f"relic_{f['catalyst']}"))
        if found or hinted or (not f.get("hidden") and set(f["parts"]) & known_ids):
            out.append((fid, f, found))
    return out


def _check_method(player, recipe):
    """None when the method's own condition holds, else the verdict key."""
    from progression import relics
    from story import director
    if recipe.get("catalyst") and not relics.has(player, recipe["catalyst"]):
        return "need_catalyst"
    if recipe.get("requires") and not director.check_condition(player, recipe["requires"]):
        return "need_condition"
    method = recipe.get("method", "pair")
    nodes = player.skill_tree.nodes
    if method == "resonance" and not all("adapted" in nodes[p].gates for p in recipe["parts"]):
        return "need_adapted"
    if method == "echo" and not player.ngplus.remembers("techniques_past", recipe.get("echo", "")):
        return "need_echo"
    return None


def attempt(player, *parts):
    """Check a fusion attempt before its exercise. ``parts``: 2 or 3 technique ids (or one list).
    Returns (verdict, fusion id, recipe); verdict is one of
    'ready' | 'low_stage' | 'nothing' | 'backlash' | 'known' | 'need_catalyst' | 'need_condition' |
    'need_adapted' | 'need_echo'."""
    if len(parts) == 1 and isinstance(parts[0], (list, tuple)):
        parts = tuple(parts[0])
    nodes = player.skill_tree.nodes
    if len(set(parts)) != len(parts) or not 2 <= len(parts) <= 3:
        return "nothing", None, None
    if not all(nodes.get(p) is not None and nodes[p].unlocked for p in parts):
        return "nothing", None, None
    fid, recipe = fusion_for(parts)
    if recipe is None:
        if len(parts) == 2 and incompatible(*parts):
            if min(stage_of(nodes[p]) for p in parts) >= FUSION_MIN_STAGE:
                return "backlash", None, None
        return ("low_stage" if min(stage_of(nodes[p]) for p in parts) < FUSION_MIN_STAGE else "nothing"), None, None
    if min(stage_of(nodes[p]) for p in parts) < int(recipe.get("min_stage", FUSION_MIN_STAGE)):
        return "low_stage", fid, recipe
    result = nodes.get(recipe["result"])
    if result is not None and result.unlocked:
        return "known", fid, recipe
    blocked = _check_method(player, recipe)
    if blocked:
        return blocked, fid, recipe
    return "ready", fid, recipe


def backlash(player, a, b):
    """An incompatible pair tears: both lose mastery and the hero is hurt."""
    for tid in (a, b):
        node = player.skill_tree.nodes.get(tid)
        if node:
            node.mastery = max(0, node.mastery - 30)
    player.stats.hp = max(1, int(player.stats.hp - player.stats.max_hp() * 0.2))
    return [(t("arts.backlash", a=name(a), b=name(b)), (235, 110, 95))]


def complete_fusion(player, fid):
    recipe = fusions()[fid]
    notes = learn(player, recipe["result"], source="fusion")
    player.story_flags.set_flag(f"fusion_{fid}")
    if player.ngplus.remember("fusions", fid):
        notes.append((t("arts.fusion_new", name=name(recipe["result"])), (255, 210, 120)))
    return notes


# ---------------------------------------------------------------- the Numbers
def numbers_known(player):
    """Numbers I..X the hero has forged (technique ids number_1..number_10)."""
    return sorted(int(tid.split("_")[1]) for tid, n in player.skill_tree.nodes.items()
                  if tid.startswith("number_") and n.unlocked)


def borrowed_classes(player):
    out = []
    for n in numbers_known(player):
        out += (technique(f"number_{n}") or {}).get("grants_classes", [])
    return out


def apply_numbers(player):
    """Open the skill trees the hero's Numbers grant (also after loading a save).
    Returns the classes that were newly opened."""
    tree = player.skill_tree
    opened = []
    for cls in borrowed_classes(player):
        before = len(tree.nodes)
        tree.add_class_skills(cls)
        if len(tree.nodes) > before:
            opened.append(cls)
    return opened

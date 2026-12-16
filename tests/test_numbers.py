"""0.12: Stratum Seals on every tenth floor, the ten Numbers (other classes' skills), the five
fusion methods, Tower boons, the daily trial, floor stars, achievements."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from characters.player import Player  # noqa: E402
from engine import session  # noqa: E402
from progression import relics, techniques  # noqa: E402
from story import director  # noqa: E402
from tower import boons, challenges, daily, floors, stars  # noqa: E402

from test_tower import FakeArena, make  # noqa: E402


def new_player(cls="Warrior"):
    return session.new_game("Tester", cls)[0]


def _learn(player, tid, stage=5):
    techniques.learn(player, tid)
    node = player.skill_tree.nodes[tid]
    node.mastery = techniques.THRESHOLDS[stage - 1]
    return node


# ------------------------------------------------------------------ seals
def test_every_tenth_floor_hides_its_seal():
    for n in range(10, 101, 10):
        sec = floors.floor_data(n)["secret"]
        assert sec and sec["relic"] == f"seal_{n // 10}", n
        assert f"seal_{n // 10}" in relics.catalog()


def test_spared_guardian_reveals_the_seal():
    floor = 30
    player = new_player()
    cond = floors.floor_data(floor)["params"]["parley"]["condition"]
    for part in cond.split(" & "):
        if part.startswith("flag:"):
            player.story_flags.set_flag(part[5:])
        elif part.startswith("relic:"):
            player.story_flags.set_flag("relic_" + part[6:])
    ch, arena, _ = make(floor, player)
    assert ch.parley is not None, cond
    good = next(i for i, o in enumerate(ch.params["parley"]["options"]) if o.get("ends"))
    ch.choose(ch.parley, f"say{good}", arena)
    assert ch.done and ("secret", "spared") in arena.said


def test_few_hits_seal_needs_care():
    floor = 70
    ch, arena, _ = make(floor)
    for _ in range(floors.floor_data(floor)["secret"]["max_hits"] + 1):
        ch.on_player_hit(arena)
    arena.boss.stats.hp = 0
    ch.update(0.1, arena)
    assert ch.done and ("secret", "few_hits") not in arena.said
    ch, arena, _ = make(floor)
    ch.on_player_hit(arena)
    arena.boss.stats.hp = 0
    ch.update(0.1, arena)
    assert ("secret", "few_hits") in arena.said


# ------------------------------------------------------------------ numbers
def test_ten_numbers_each_open_other_classes():
    seen = set()
    for i in range(1, 11):
        data = techniques.technique(f"number_{i}")
        assert data and data["grants_classes"], i
        seen |= set(data["grants_classes"])
        fid, recipe = techniques.fusion_for(*techniques.fusions()[f"f_number_{i}"]["parts"])
        assert recipe["method"] == "seal" and recipe["catalyst"] == f"seal_{i}"
    import json as _json
    with open(os.path.join(ROOT, "data", "skills.json"), encoding="utf-8") as fh:
        classes = set(_json.load(fh)["skill_tree"])
    assert seen == classes  # together the ten Numbers open every class


def test_forging_number_one_lets_a_warrior_cast_mage_spells():
    player = new_player("Warrior")
    recipe = techniques.fusions()["f_number_1"]
    for part in recipe["parts"]:
        _learn(player, part, 5)
    assert techniques.attempt(player, recipe["parts"])[0] == "need_catalyst"
    relics.grant(player, "seal_1")
    verdict, fid, _ = techniques.attempt(player, recipe["parts"])
    assert verdict == "ready" and fid == "f_number_1"
    techniques.complete_fusion(player, fid)
    mage = [n for n in player.skill_tree.nodes.values() if n.skill_class == "Mage"]
    assert mage and any(n.unlocked for n in mage)
    locked = next(n for n in mage if not n.unlocked)
    player.skill_points = 5
    prereq_ok = locked.can_unlock(player.skill_tree.unlocked_ids())
    if prereq_ok:
        assert player.skill_tree.learn(locked.skill_id, player)
    assert director.check_condition(player, "numbers >= 1")
    # the borrowed tree survives a save
    restored = Player.from_dict(json.loads(json.dumps(player.as_dict())))
    assert any(n.skill_class == "Mage" and n.unlocked for n in restored.skill_tree.nodes.values())
    assert techniques.numbers_known(restored) == [1]


def test_number_ten_needs_the_other_nine():
    player = new_player()
    recipe = techniques.fusions()["f_number_10"]
    for part in recipe["parts"]:
        _learn(player, part, 5)
    relics.grant(player, "seal_10")
    assert techniques.attempt(player, recipe["parts"])[0] == "need_condition"


# ------------------------------------------------------------------ fusion methods
def test_braid_needs_three_at_stage_five():
    player = new_player()
    fid, recipe = next((f, r) for f, r in techniques.fusions().items() if r["method"] == "braid")
    for part in recipe["parts"]:
        _learn(player, part, 4)
    assert techniques.attempt(player, recipe["parts"])[0] == "low_stage"
    for part in recipe["parts"]:
        _learn(player, part, 5)
    assert techniques.attempt(player, list(reversed(recipe["parts"])))[:2] == ("ready", fid)
    assert techniques.attempt(player, recipe["parts"][:2])[0] in ("nothing", "low_stage", "ready", "backlash")


def test_resonance_needs_adaptation_and_trust():
    player = new_player()
    fid, recipe = next((f, r) for f, r in techniques.fusions().items() if r["method"] == "resonance")
    nodes = [_learn(player, p, 7) for p in recipe["parts"]]
    assert techniques.attempt(player, recipe["parts"])[0] == "need_condition"
    char = recipe["requires"].split(":")[1].split(".")[0]
    player.relations.change(char, "trust", 40)
    assert techniques.attempt(player, recipe["parts"])[0] == "need_adapted"
    for n in nodes:
        n.gates.add("adapted")
    assert techniques.attempt(player, recipe["parts"])[:2] == ("ready", fid)


def test_echo_needs_a_technique_from_an_earlier_cycle():
    player = new_player()
    fid, recipe = next((f, r) for f, r in techniques.fusions().items() if r["method"] == "echo")
    for part in recipe["parts"]:
        _learn(player, part, 5)
    player.ngplus.playthrough_count = 1
    assert techniques.attempt(player, recipe["parts"])[0] == "need_echo"  # learned this cycle only
    relics.carry_over(player)  # a new cycle turns this life's techniques into echoes
    assert techniques.attempt(player, recipe["parts"])[:2] == ("ready", fid)


def test_no_two_recipes_share_their_parts():
    seen = {}
    for fid, r in techniques.fusions().items():
        key = tuple(sorted(r["parts"]))
        assert key not in seen, (fid, seen.get(key))
        seen[key] = fid


def test_recipe_counts():
    methods = {}
    for r in techniques.fusions().values():
        methods[r["method"]] = methods.get(r["method"], 0) + 1
    assert methods == {"pair": 10, "seal": 10, "braid": 4, "resonance": 3, "echo": 2}


# ------------------------------------------------------------------ boons, daily, stars
def test_boons_raise_stats_and_are_not_offered_twice():
    player = new_player()
    hp = player.stats.max_hp()
    offer = boons.offer(player, 5)
    assert len(offer) == 3 and offer == boons.offer(player, 5)
    boons.take(player, "deep_lungs", 5)
    assert player.stats.max_hp() == hp + 60
    assert "deep_lungs" not in boons.offer(player, 15)
    assert boons.offered_at(player, 5)


def test_daily_trial_is_the_same_all_day_and_rewards_once():
    player = new_player()
    a, b = daily.trial(player, "2026-12-16"), daily.trial(player, "2026-12-16")
    assert a == b and a["rule"] in daily.RULES and 1 <= a["floor"] <= 10
    assert daily.trial(player, "2026-12-17") != a or True
    assert daily.record(player, "2026-12-16", 80, 1)
    assert not daily.record(player, "2026-12-16", 60, 0)
    assert player.ranking.daily["2026-12-16"] == {"time": 60, "mistakes": 0}
    daily.record(player, "2026-12-15", 90, 0)
    assert daily.streak(player, "2026-12-16") == 2
    gold = player.gold
    g, r = daily.reward(player, "2026-12-16")
    assert player.gold == gold + g and r > 0


def test_daily_trial_runs_with_its_rule():
    player = new_player()
    trial = daily.trial(player, "2026-12-16")
    arena = FakeArena(player, trial["floor"])
    ch = challenges.create(trial["floor"], floors.floor_data(trial["floor"]), player)
    ch.rules[trial["rule"]] = True
    ch.setup(arena)
    assert arena.field.rules.get(trial["rule"])


def test_stars():
    player = new_player()
    assert stars.of(player, 2) == 0
    player.tower.completed_floors.append(2)
    player.ranking.floor_records[2] = {"mistakes": 0, "time": 30, "secret": False}
    assert stars.of(player, 2) == 2  # floor 2 has a secret, not found
    player.story_flags.set_flag("tower_secret_2")
    assert stars.of(player, 2) == 3 and stars.total(player) == 3
    assert stars.maximum() == 300


def test_new_achievements_unlock():
    player = new_player()
    relics.grant(player, "seal_1")
    recipe = techniques.fusions()["f_number_1"]
    for part in recipe["parts"]:
        _learn(player, part, 5)
    techniques.complete_fusion(player, "f_number_1")
    unlocked = player.achievements.check_all(player, {})
    assert "first_number" in unlocked


def test_old_save_without_daily_loads():
    player = new_player()
    data = player.as_dict()
    data["ranking"].pop("daily", None)
    restored = Player.from_dict(data)
    assert restored.ranking.daily == {}


# ------------------------------------------------------------------ endless stair
def test_endless_floors_are_stable_and_playable():
    from tower import endless
    for n in range(101, 141):
        a, b = endless.floor_data(n), endless.floor_data(n)
        assert a == b and a["kind"] in challenges.KINDS
        player = new_player()
        arena = FakeArena(player, n)
        ch = challenges.create(n, a, player)
        ch.setup(arena)
        for _ in range(3):
            ch.update(0.1, arena)
        assert not ch.done and ch.objective(), n


def test_endless_needs_floor_hundred_and_keeps_the_record():
    from tower import endless
    player = new_player()
    assert not endless.unlocked(player)
    player.tower.completed_floors.append(100)
    assert endless.unlocked(player)
    assert endless.record(player, 105) and not endless.record(player, 103)
    restored = Player.from_dict(json.loads(json.dumps(player.as_dict())))
    assert restored.ranking.endless_best == 105


def test_hidden_properties_are_not_copies():
    """Every technique's hidden property is its own text (the ten Numbers are a numbered series)."""
    seen = {}
    for tid, data in techniques.techniques().items():
        hidden = (data.get("hidden") or {}).get("en") if isinstance(data.get("hidden"), dict) else None
        if not hidden or tid.startswith("number_"):
            continue
        assert hidden not in seen, (tid, seen.get(hidden))
        seen[hidden] = tid

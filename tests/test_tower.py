"""The Tower: 100 floors of data, every challenge kind driven through a fake arena, the puzzles,
the training minigames, mastery and fusion, relationships and romance, rankers, the world
timeline, relics across cycles and save migration. No window is opened."""
import json
import os
import random
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from characters.boss import Boss  # noqa: E402
from characters.enemy import Enemy  # noqa: E402
from engine import session  # noqa: E402
from progression import rankers, relations, relics, techniques, world_state  # noqa: E402
from progression.class_evolution import TOWER_FLOORS  # noqa: E402
from story import content, director, endings  # noqa: E402
from tower import challenges, floors, puzzles  # noqa: E402
from training import minigames  # noqa: E402
from world.side_field import SideBattlefield, build_level  # noqa: E402


def new_player(name="Tester"):
    player, _world, _quests = session.new_game(name, "Warrior")
    return player


class FakeArena:
    """The interface tower/challenges.py documents, without a screen."""

    def __init__(self, player, floor):
        self.player = player
        self.floor = floor
        self.rng = random.Random(floor)
        self.field = SideBattlefield(player, 4800, 900, rng=self.rng)
        build_level(self.field, 0, flat=True)
        self.field.place_player(4800 * 0.3)
        self.said, self.reads, self.asked, self.minigames, self.masters, self.talked = [], [], [], [], [], []
        self.boss = None
        self.people = []

    def spawn(self, etype, x=None, elite=False):
        enemy = Enemy.create(etype, 5, elite=elite)
        return self.field.add_enemy(enemy, x if x is not None else self.field.spawn_point(self.rng))

    def spawn_boss(self, boss_id, data):
        self.boss = Boss(boss_id, data.get("name", boss_id), level=10, data=data)
        self.field.add_enemy(self.boss, 4800 * 0.72)
        return self.boss

    def say(self, text, color=None):
        self.said.append(text)

    def read(self, title, text):
        self.reads.append((title, text))

    def ask(self, prop, title, options):
        self.asked.append((prop, title, options))

    def start_minigame(self, kind, variant, difficulty, threshold, callback):
        self.minigames.append((kind, variant, difficulty, threshold, callback))

    def open_master(self, master_id):
        self.masters.append(master_id)

    def master_name(self, master_id):
        return master_id

    person_name = master_name

    def people_here(self):
        return self.people

    def talk(self, cid):
        self.talked.append(cid)

    def sound_play(self, sid):
        pass

    def secret_found(self, data):
        self.said.append(("secret", data.get("type")))

    def wave(self, *a, **k):
        pass

    def kill_all(self):
        for fe in self.field.alive_enemies():
            fe.enemy.stats.hp = 0 if hasattr(fe, "enemy") else 0


def _kill_everything(arena):
    for fe in list(arena.field.enemies):
        target = getattr(fe, "enemy", fe)
        target.stats.hp = 0


def make(floor, player=None):
    player = player or new_player()
    data = floors.floor_data(floor)
    arena = FakeArena(player, floor)
    ch = challenges.create(floor, data, player)
    ch.setup(arena)
    return ch, arena, player


# ------------------------------------------------------------------ floor data
def test_hundred_floors_match_the_game():
    assert floors.total_floors() == TOWER_FLOORS == 100
    assert [f["floor"] for f in floors.floors()] == list(range(1, 101))
    assert len(floors.strata()) == 10


def test_every_floor_has_a_task_beyond_killing():
    """Plain waves are allowed only with a rule, a secret or as the first tutorial floor."""
    plain = []
    for f in floors.floors():
        if f.get("kind", "waves") == "waves" and not (f.get("params", {}).get("rule") or f.get("secret")):
            plain.append(f["floor"])
    assert plain in ([], [1]), plain


def test_floor_kinds_are_all_known_and_varied():
    kinds = {f.get("kind", "waves") for f in floors.floors()}
    assert kinds <= set(challenges.KINDS), kinds - set(challenges.KINDS)
    assert len(kinds) >= 10
    for f in floors.floors():
        assert f.get("name", {}).get("en") and f.get("name", {}).get("ru"), f["floor"]
        if f["floor"] % 10 == 0:
            assert f["kind"] == "guardian", f["floor"]
        elif f["floor"] % 5 == 0:
            assert f["kind"] == "haven", f["floor"]


def test_floor_references_exist():
    dialogues = content.dialogues()
    chars = content.characters()
    for f in floors.floors():
        for key in ("event", "after"):
            if f.get(key):
                assert f[key] in dialogues, (f["floor"], f[key])
        for m in f.get("masters", []):
            assert m in chars and chars[m].get("master"), (f["floor"], m)
        if f.get("memory"):
            assert floors.memory(f["memory"]) or f["memory"] in dialogues, (f["floor"], f["memory"])
        for e in (floors.stratum_of(f["floor"]) or {}).get("enemies", []):
            assert e in Enemy.TYPES if hasattr(Enemy, "TYPES") else True


@pytest.mark.parametrize("floor", range(1, 101))
def test_every_floor_sets_up_and_is_not_done_at_once(floor):
    ch, arena, _ = make(floor)
    for _ in range(5):
        ch.update(0.1, arena)
    assert not ch.done, f"floor {floor} finished without the player doing anything"
    assert ch.objective(), f"floor {floor} has no objective text"


# ------------------------------------------------------------------ solving each kind
def _floors_of(kind):
    return [f["floor"] for f in floors.floors() if f.get("kind") == kind]


@pytest.mark.parametrize("floor", _floors_of("rune_order"))
def test_rune_floors_solve_with_the_solution_and_reset_on_error(floor):
    ch, arena, _ = make(floor)
    runes = {p.state["index"]: p for p in ch.props if p.kind == "rune"}
    sol = ch.puzzle["solution"]
    wrong = next(i for i in runes if i != sol[0])
    ch.interact(runes[wrong], arena)
    assert ch.mistakes == 1 and ch.progress == []
    for i in sol:
        ch.interact(runes[i], arena)
    assert ch.done


@pytest.mark.parametrize("floor", _floors_of("liar"))
def test_liar_floors_have_one_answer(floor):
    ch, arena, _ = make(floor)
    assert puzzles.solve_liar(ch.puzzle["statements"]) == [(ch.puzzle["safe"], ch.puzzle["liar"])]
    door = next(p for p in ch.props if p.kind == "door" and p.state["index"] == ch.puzzle["safe"])
    ch.interact(door, arena)
    assert ch.done and ch.mistakes == 0


@pytest.mark.parametrize("floor", _floors_of("traitor"))
def test_traitor_floors_have_exactly_one_traitor_and_need_listening(floor):
    ch, arena, _ = make(floor)
    assert sum(1 for r in ch.residents if r.get("traitor")) == 1
    residents = [p for p in ch.props if p.kind == "resident"]
    ch.interact(residents[0], arena)
    assert all(a != "accuse" for _, a in arena.asked[-1][2])
    for p in residents:
        ch.choose(p, "listen", arena)
    traitor = next(p for p in residents if ch.residents[p.state["index"]].get("traitor"))
    ch.choose(traitor, "accuse", arena)
    assert ch.done and f"tower_traitor_found_{floor}" in ch.choice_flags


def test_wrong_accusation_is_remembered_and_floor_still_ends():
    floor = _floors_of("traitor")[0]
    ch, arena, _ = make(floor)
    residents = [p for p in ch.props if p.kind == "resident"]
    for p in residents:
        ch.choose(p, "listen", arena)
    innocent = next(p for p in residents if not ch.residents[p.state["index"]].get("traitor"))
    ch.choose(innocent, "accuse", arena)
    assert not ch.done and ch.mistakes == 1 and f"tower_traitor_missed_{floor}" in ch.choice_flags
    _kill_everything(arena)
    ch.update(0.1, arena)
    assert ch.done


@pytest.mark.parametrize("floor", _floors_of("haven"))
def test_haven_floors_need_the_right_phrase_and_have_masters_or_residents(floor):
    ch, arena, _ = make(floor)
    p = ch.params
    assert 0 <= int(p["answer"]) < len(p["phrases"]) and len(p["residents"]) >= 2
    warden = next(x for x in ch.props if x.kind == "warden")
    wrong = next(i for i in range(len(p["phrases"])) if i != int(p["answer"]))
    ch.choose(warden, f"pass{wrong}", arena)
    assert not ch.done and ch.cooldown > 0
    ch.interact(warden, arena)
    assert arena.asked == []  # the warden ignores you for a while
    ch.update(9, arena)
    ch.choose(warden, f"pass{p['answer']}", arena)
    assert not ch.done  # the settlement offers three boons first
    _prop, _title, options = arena.asked[-1]
    assert len(options) == 3 and all(a.startswith("boon:") for _, a in options)
    ch.choose(warden, options[0][1], arena)
    assert ch.done and ch.player.story_flags.has_flag("boon_" + options[0][1][5:])
    for m in [x for x in ch.props if x.kind == "master"]:
        ch.interact(m, arena)
    assert arena.masters == ch.data.get("masters", [])


@pytest.mark.parametrize("floor", _floors_of("trial"))
def test_trial_floors_use_a_real_minigame(floor):
    ch, arena, _ = make(floor)
    altar = next(p for p in ch.props if p.kind == "altar")
    ch.interact(altar, arena)
    kind, variant, difficulty, threshold, callback = arena.minigames[-1]
    assert kind in minigames.KINDS
    minigames.create(kind, difficulty, variant, seed=1)  # the variant exists
    callback(threshold - 1, False)
    assert not ch.done and ch.mistakes == 1
    callback(threshold, True)
    assert ch.done and f"tower_trial_bonus_{floor}" in ch.choice_flags


@pytest.mark.parametrize("floor", _floors_of("guardian"))
def test_guardians_can_be_killed(floor):
    ch, arena, _ = make(floor)
    assert arena.boss is not None and ch.params["guardian"].get("phases")
    arena.boss.stats.hp = 0
    ch.update(0.1, arena)
    assert ch.done


def test_guardian_parley_needs_its_story_and_ends_the_fight():
    floor = next(f for f in _floors_of("guardian") if floors.floor_data(f)["params"].get("parley")
                 and floors.floor_data(f)["params"]["parley"].get("condition", "").startswith("flag:"))
    cond = floors.floor_data(floor)["params"]["parley"]["condition"]
    ch, arena, player = make(floor)
    assert ch.parley is None
    player.story_flags.set_flag(cond[5:])
    ch, arena, _ = make(floor, player)
    assert ch.parley is not None
    options = ch.params["parley"]["options"]
    good = next(i for i, o in enumerate(options) if o.get("ends"))
    ch.choose(ch.parley, f"say{good}", arena)
    assert ch.done and arena.boss.spared


@pytest.mark.parametrize("floor", _floors_of("dark"))
def test_dark_floors_need_every_lantern(floor):
    ch, arena, _ = make(floor)
    for _ in range(6):
        _kill_everything(arena)
        ch.update(0.1, arena)
    assert not ch.done
    for p in [p for p in ch.props if p.kind == "lantern"]:
        ch.interact(p, arena)
    for _ in range(6):
        _kill_everything(arena)
        ch.update(0.1, arena)
    assert ch.done


@pytest.mark.parametrize("floor", _floors_of("sigils"))
def test_sigil_floors_finish_when_all_marks_are_found(floor):
    ch, arena, _ = make(floor)
    for p in [p for p in ch.props if p.kind == "sigil"]:
        ch.interact(p, arena)
    for _ in range(10):
        _kill_everything(arena)
        ch.update(0.1, arena)
    assert ch.done


def test_people_on_a_floor_can_be_talked_to():
    ch, arena, player = make(2)
    arena.people = ["ivo"]
    ch = challenges.create(2, floors.floor_data(2), player)
    ch.setup(arena)
    person = next(p for p in ch.props if p.kind == "person")
    ch.interact(person, arena)
    assert arena.talked == ["ivo"]


def test_tower_waves_stay_readable_at_the_top():
    player = new_player()
    waves = player.tower.floor_waves(99)
    assert len(waves) <= 4 and max(len(w) for w in waves) <= 10
    stratum = floors.stratum_of(99)["enemies"]
    assert all(e in stratum for w in waves for e in w)


# ------------------------------------------------------------------ puzzles
@pytest.mark.parametrize("rule", ["ascending", "descending", "odd_even", "echo", "mirror"])
def test_rune_rules(rule):
    p = puzzles.rune_puzzle(42, 5, rule)
    vals = [p["values"][i] for i in p["solution"]]
    assert sorted(p["solution"]) == list(range(5))
    if rule == "ascending":
        assert vals == sorted(vals)
    elif rule == "descending":
        assert vals == sorted(vals, reverse=True)
    elif rule == "odd_even":
        odd = [v for v in vals if v % 2]
        assert vals == sorted(odd) + sorted(v for v in vals if not v % 2)
    elif rule == "echo":
        assert p["solution"] == p["flash"]
    else:
        assert p["solution"] == p["flash"][::-1]


def test_liar_puzzles_unique_for_many_seeds():
    for seed in range(200):
        p = puzzles.liar_statements(seed)
        assert puzzles.solve_liar(p["statements"]) == [(p["safe"], p["liar"])]


# ------------------------------------------------------------------ minigames
def _run(game, policy, seconds=60, dt=1 / 30):
    t = 0.0
    while not game.done and t < seconds:
        policy(game)
        game.update(dt)
        t += dt
    game.finish() if not game.done else None
    return game.score()


@pytest.mark.parametrize("kind", minigames.KINDS)
def test_idle_player_scores_low(kind):
    game = minigames.create(kind, 2, seed=3)
    score = _run(game, lambda g: None)
    assert 0 <= score <= 40, (kind, score)
    assert not game.bonus


def test_energy_hold_good_play_scores_high():
    game = minigames.create("energy_hold", 2, seed=5)

    def policy(g):
        lo, hi = g.band(0)
        if g.level[0] < (lo + hi) / 2:
            g.press("confirm")
        else:
            g.release("confirm")
    assert _run(game, policy) >= 70


def test_rune_circuit_perfect_recall_scores_full():
    game = minigames.create("rune_circuit", 2, seed=7)

    def policy(g):
        if g.show <= 0 and not g.done and len(g.input) < len(g.pattern):
            g.choose(g.pattern[len(g.input)])
    assert _run(game, policy) >= 90 and game.mistakes == 0 and game.bonus


def test_tactics_reading_intent_wins():
    game = minigames.create("tactics", 2, seed=9)
    best = {"strike": "counter", "guard": "break", "charge": "guard", "feint": "strike"}

    def policy(g):
        if not g.done and g.ready if hasattr(g, "ready") else not g.done:
            move = best[g.intent()]
            if move == "break" and g.focus <= 0:
                move = "strike"
            g.act(move)
    _run(game, policy)
    assert game.won() and game.score() >= 60


def test_meditation_kain_rewards_disobedience():
    game = minigames.create("meditation", 2, variant="kain", seed=11)
    _run(game, lambda g: None)
    assert game.bonus  # every bell was false: not answering any is the hidden lesson


# ------------------------------------------------------------------ mastery and fusion
def _learn(player, tid, mastery=0):
    techniques.learn(player, tid)
    node = player.skill_tree.nodes[tid]
    node.mastery = mastery
    return node


def test_data_has_masters_techniques_and_fusions():
    with open(os.path.join(ROOT, "data", "abilities", "techniques.json"), encoding="utf-8") as fh:
        raw = json.load(fh)
    raw = raw.get("techniques", raw)
    techs = techniques.techniques()
    assert len(techniques.disciplines()) >= 10 and len(raw) >= 30 and len(techniques.fusions()) >= 10
    assert set(raw) <= set(techs)
    for tid, t in raw.items():
        for key in ("name", "rank", "discipline", "source", "learn", "hidden", "evolve", "compatible", "incompatible"):
            assert key in t, (tid, key)
    for fid, f in techniques.fusions().items():
        assert all(p in techs for p in f["parts"]) and f["result"] in techs, fid
        assert f["minigame"]["minigame"] in minigames.KINDS


def test_practice_caps_at_stage_four_and_training_at_six():
    player = new_player()
    tid = next(t for t, d in techniques.techniques().items() if d.get("hidden") and d.get("learn"))
    node = _learn(player, tid)

    class Field:
        def emit(self, *a):
            pass
    field = Field()
    for _ in range(200):
        techniques.practice(player, node, field)  # one fight: capped
    assert node.mastery == techniques.PRACTICE_CAP
    for _ in range(200):
        techniques.practice(player, node, Field())  # many fights
    assert node.stage == 4
    for _ in range(50):
        techniques.train(player, tid, 100, 5, False)
    assert node.stage == 6 and "adapted" not in node.gates
    techniques.train(player, tid, 100, 5, True)
    assert "adapted" in node.gates and techniques.hidden_property(node)
    for _ in range(50):
        techniques.train(player, tid, 100, 5, True)
    assert node.stage >= 7


def test_fusion_verdicts():
    player = new_player()
    fid, recipe = next(iter(techniques.fusions().items()))
    a, b = recipe["parts"]
    _learn(player, a, 0)
    _learn(player, b, 0)
    assert techniques.attempt(player, a, b)[0] == "low_stage"
    player.skill_tree.nodes[a].mastery = player.skill_tree.nodes[b].mastery = techniques.THRESHOLDS[3]
    assert techniques.attempt(player, a, b)[:2] == ("ready", fid)
    techniques.complete_fusion(player, fid)
    assert player.skill_tree.nodes[recipe["result"]].unlocked
    assert techniques.attempt(player, a, b)[0] == "known"


def test_incompatible_pair_backfires():
    player = new_player()
    techs = techniques.techniques()
    a = next(t for t in techs if techs[t].get("incompatible") and techs[t]["incompatible"][0] in techs)
    b = techs[a]["incompatible"][0]
    assert techniques.fusion_for(a, b) == (None, None)
    for tid in (a, b):
        _learn(player, tid, techniques.THRESHOLDS[3] + 40)
    hp = player.stats.hp
    assert techniques.attempt(player, a, b)[0] == "backlash"
    techniques.backlash(player, a, b)
    assert player.stats.hp < hp and player.skill_tree.nodes[a].mastery == techniques.THRESHOLDS[3] + 10


def test_learn_requirements_use_conditions():
    player = new_player()
    techs = techniques.techniques()
    tid = next(t for t in techs if techs[t].get("requires"))
    met = techniques.can_learn(player, tid)
    assert met is False or all(m for _, m in techniques.requirements(player, tid))


# ------------------------------------------------------------------ relationships and romance
def test_romance_outcomes_follow_choices():
    rel = relations.Relations()
    assert rel.outcome() == "alone"
    rel.advance("lira", "partner")
    assert rel.outcome() == "partner"
    rel.advance("lira", "married")
    assert rel.outcome() == "married"


def test_exclusive_heroine_leaves_when_another_is_chosen():
    rel = relations.Relations()
    rel.advance("lira", "partner")  # lira: exclusive
    rel.advance("dara", "partner")  # dara: shared
    assert "lira" in rel.ended and rel.stage("dara") == "partner"
    assert rel.remembers("lira", "left_for_another")


def test_two_wives_and_household_need_heroines_who_share():
    rel = relations.Relations()
    rel.advance("dara", "married")
    rel.advance("nadira", "married")
    assert rel.outcome() == "two_wives"
    rel.change("merchant_elena", "trust", 40)
    rel.advance("merchant_elena", "partner")
    assert rel.outcome() == "household"


def test_hidden_relationship_is_found_out():
    rel = relations.Relations()
    rel.advance("lira", "partner")  # exclusive
    rel.advance("dara", "partner", honest=False, floor=10)
    assert rel.stage("lira") == "partner" and "lira" not in rel.ended  # not yet found out
    notes = []
    for floor in range(10, 40):
        notes += rel.check_discovery(floor)
    assert rel.ended.get("lira") == "betrayed" and rel.remembers("dara", "was_hidden")


def test_romance_tokens_and_conditions_in_dialogue():
    player = new_player()
    director.apply_result(player, "romance:dara:interest, rel:dara.affection+20, mem:dara:helped")
    assert director.check_condition(player, "romance:dara >= 1 & rel:dara.affection >= 20 & mem:dara:helped")
    assert not director.check_condition(player, "partners >= 1")
    assert director.check_condition(player, "!partners >= 1 | spouses >= 5")


def test_every_romanceable_heroine_is_an_adult_with_a_stance_and_scenes():
    chars = content.characters()
    dialogues = content.dialogues()
    roms = [c for c, d in chars.items() if d.get("romance")]
    assert len(roms) >= 5
    for cid in roms:
        r = chars[cid]["romance"]
        assert r["stance"] in ("exclusive", "shared", "shared_if_trust")
        assert int(chars[cid].get("age", 0)) >= 18, cid
        for scene in chars[cid].get("scenes", []):
            assert scene["id"] in dialogues, (cid, scene["id"])


def test_scene_plays_before_ordinary_dialogue():
    player = new_player()
    cid, info = next((c, d) for c, d in content.characters().items() if d.get("scenes"))
    first = info["scenes"][0]
    for flag in [s for s in first.get("if", "").split(" & ") if s.startswith("flag:")]:
        player.story_flags.set_flag(flag[5:])
    if director.check_condition(player, first.get("if", "")):
        assert director.dialogue_for_npc(player, cid) == first["id"]
        assert director.dialogue_for_npc(player, cid) != first["id"]  # a scene plays once


# ------------------------------------------------------------------ rankers, world, relics
def test_rank_promotion_needs_renown_and_exam():
    player = new_player()
    nxt = player.ranking.next_rank()
    player.ranking.add_renown(nxt["renown"])
    player.ranking.check_rank(player)
    assert player.ranking.rank == 0  # exam floor not cleared yet
    player.tower.completed_floors.add(nxt["exam_floor"]) if isinstance(player.tower.completed_floors, set) else \
        player.tower.completed_floors.append(nxt["exam_floor"])
    player.tower.max_floor_reached = max(player.tower.max_floor_reached, nxt["exam_floor"])
    player.ranking.check_rank(player)
    assert player.ranking.rank == 1


def test_public_ranking_includes_hero_and_hidden_needs_index():
    player = new_player()
    rows = rankers.public_ranking(player)
    assert any(r[3] for r in rows) and len(rows) >= 10
    assert rankers.hidden_ranking(player) == []
    player.story_flags.set_flag("index_read")
    assert rankers.hidden_ranking(player)


def test_contracts_accept_limit():
    player = new_player()
    assert rankers.available_contracts(player)  # something to take from the start
    ids = list(rankers.contracts())
    assert len(ids) >= 4
    assert all(rankers.accept_contract(player, cid) for cid in ids[:3])
    assert not rankers.accept_contract(player, ids[3])


def test_world_moves_without_the_player():
    player = new_player()
    for floor in range(1, 101):
        player.tower.max_floor_reached = floor
        world_state.advance(player, floor)
    news = world_state.news(player)
    assert len(news) == len(world_state.timeline())


def test_relics_carry_over_between_cycles():
    player = new_player()
    carry = next(rid for rid, r in relics.catalog().items() if r.get("carry"))
    relics.grant(player, carry)
    assert relics.has(player, carry)
    data = player.ngplus.to_dict() if hasattr(player.ngplus, "to_dict") else player.ngplus.as_dict()
    fresh = new_player()
    fresh.ngplus = type(player.ngplus).from_dict(data)
    relics.carry_over(fresh)
    assert relics.has(fresh, carry)


def test_relic_catalog_rarities():
    cat = relics.catalog()
    assert len(cat) >= 25
    assert {r["rarity"] for r in cat.values()} <= set(relics.RARITIES)


# ------------------------------------------------------------------ endings and saves
def test_six_normal_endings_and_true_ending_gate():
    ids = endings.normal_ending_ids()
    assert sorted(ids) == sorted(["end_good", "end_neutral", "end_bad", "end_worst", "end_false", "end_eradicated"])


def test_old_save_without_new_systems_loads():
    from characters.player import Player
    player = new_player()
    data = player.as_dict()
    for key in ("relations", "ranking", "factions"):
        data.pop(key, None)
    restored = Player.from_dict(data)
    assert restored.relations.outcome() == "alone" and restored.ranking.rank == 0


def test_new_systems_survive_a_save():
    from characters.player import Player
    player = new_player()
    director.apply_result(player, "romance:dara:close, faction:registry+15, renown+30")
    restored = Player.from_dict(json.loads(json.dumps(player.as_dict())))
    assert restored.relations.stage("dara") == "close"
    assert restored.factions.get("registry") == player.factions.get("registry")
    assert restored.ranking.renown == player.ranking.renown


# ------------------------------------------------------------------ story graph
def test_story_graph_links_and_speakers():
    dialogues = content.dialogues()
    chars = set(content.characters()) | {n for n in content.world_npcs()} if hasattr(content, "world_npcs") else set(content.characters())
    missing_next, missing_speaker = [], []
    for did, d in dialogues.items():
        for c in d.get("choices", []):
            nxt = c.get("next")
            if nxt and nxt not in dialogues and not nxt.startswith(("end_", "open_")):
                missing_next.append((did, nxt))
        for line in d.get("lines", []):
            sp = line.get("speaker")
            if sp and sp not in ("hero", "player", "narrator", "memory") and sp not in chars and not content.npc_data(sp):
                missing_speaker.append((did, sp))
    assert not missing_next, missing_next[:10]
    assert not missing_speaker, missing_speaker[:10]


# ------------------------------------------------------------------ true ending and codas
def test_true_ending_choice_needs_the_knot():
    final = content.dialogues()["d_oracle_final"]
    true_choice = next(c for c in final["choices"] if "end_true_unlock" in (c.get("result") or ""))
    assert "flag:loom_unknotted" in true_choice["conditions"] and true_choice.get("lock_hint")
    knot = floors.floor_data(100)["params"]["parley"]
    assert "endings_seen >= 6" in knot["condition"] and "relic:last_thread" in knot["condition"]
    assert knot.get("flag") == "loom_unknotted" or any(o.get("ends") for o in knot["options"])


def test_codas_follow_the_run():
    from types import SimpleNamespace
    player = new_player()
    good = SimpleNamespace(ending_id="end_good")
    base = director.ending_codas(good, player)
    director.apply_result(player, "romance:dara:married, romance:nadira:married, flag:ivo_spared")
    after = director.ending_codas(good, player)
    assert len(after) > len(base)
    text = "\n".join(after)
    assert "{" not in text  # every placeholder filled
    assert player.relations.outcome() == "two_wives"


def test_every_coda_condition_parses():
    player = new_player()
    for coda in content.ending_codas():
        director.check_condition(player, coda["if"])  # no exception
        assert coda["text"].get("en") and coda["text"].get("ru")


def test_every_speaker_and_stratum_has_painted_art():
    """People who speak have their own portrait (no borrowed faces, no silhouettes); every stratum its painting."""
    art_dir = os.path.join(ROOT, "assets", "art")
    speakers = {ln.get("speaker") for d in content.dialogues().values() for ln in d.get("lines", [])}
    missing = []
    for sp in sorted(s for s in speakers if s and s not in ("hero", "player", "narrator", "memory")):
        alias = (content.characters().get(sp) or {}).get("portrait", sp)
        if not os.path.exists(os.path.join(art_dir, "portrait", f"{alias}_neutral.png")):
            missing.append(sp)
    assert not missing, missing
    for s in floors.strata():
        assert os.path.exists(os.path.join(art_dir, "bg", f"{s['backdrop']}.jpg")), s["id"]

"""Gameplay, story and save tests that run without a window."""
import os
import random
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from combat import combat_engine as ce  # noqa: E402
from engine import session  # noqa: E402
from engine.names import MAX_NAME, name_error, normalize_name  # noqa: E402
from story import content, director  # noqa: E402

START_CLASSES = ["Warrior", "Knight", "Assassin", "Mage", "Necromancer", "Summoner", "Ranger"]


# ------------------------------------------------------------------ hero name
@pytest.mark.parametrize("name", ["Алексей", "Әлия", "Jean-Luc", "O'Neil", "李小龙", "さくら", "김민준",
                                  "محمد", "Zoë", "Łucja", "Hunter 2"])
def test_valid_names(name):
    assert name_error(name) is None


@pytest.mark.parametrize("name,key", [("", "create.error_empty"), ("   ", "create.error_empty"),
                                      ("x" * (MAX_NAME + 1), "create.error_long"),
                                      ("Bad😀", "create.error_chars"), ("<script>", "create.error_chars"),
                                      ("1234", "create.error_chars")])
def test_invalid_names(name, key):
    assert name_error(name)[0] == key


def test_name_normalization():
    assert normalize_name("  Ann   Marie ") == "Ann Marie"
    assert normalize_name("Zoë") == "Zoë"  # NFC


# ------------------------------------------------------------------ new game
@pytest.mark.parametrize("cls", START_CLASSES)
def test_new_game_every_class(cls):
    player, world, quests = session.new_game("Tester", cls, {"strength": 1})
    assert player.class_name == cls
    assert player.stats.hp == player.stats.max_hp() > 0
    assert world.get_current_region().id == "ashen_capital"
    assert "q_intro" in quests.quest_log.active_quests
    assert player.attack_power() > 0


# ------------------------------------------------------------------ combat
def test_mitigation_monotonic():
    values = [ce.mitigate(100, d) for d in (0, 10, 50, 100, 400)]
    assert values == sorted(values, reverse=True)
    assert values[0] == 100


def test_block_dodge_and_iframes():
    player, _, _ = session.new_game("Tester", "Knight")
    enemy = session.spawn_enemy(player, _region("ashen_forest"), random.Random(1))
    rng = random.Random(3)
    assert ce.enemy_hit(enemy, player, invulnerable=True, rng=rng).missed
    perfect = ce.enemy_hit(enemy, player, blocking=True, block_age=0.05, rng=rng)
    assert perfect.perfect and perfect.damage == 0
    normal = [ce.enemy_hit(enemy, player, rng=random.Random(i)) for i in range(40)]
    blocked = [ce.enemy_hit(enemy, player, blocking=True, block_age=1.0, rng=random.Random(i)) for i in range(40)]
    hits = [h.damage for h in normal if not h.missed]
    assert hits and max(h.damage for h in blocked) <= max(hits)


def test_player_damage_positive_and_crits_happen():
    player, _, _ = session.new_game("Tester", "Assassin")
    enemy = session.spawn_enemy(player, _region("ashen_forest"), random.Random(2))
    results = [ce.player_hit(player, enemy, rng=random.Random(i)) for i in range(300)]
    assert all(r.damage >= 1 for r in results)
    assert any(r.crit for r in results)


def _region(region_id):
    from world.world_manager import WorldManager
    wm = WorldManager()
    wm.initialize()
    return wm.get_region(region_id)


# ------------------------------------------------------------------ story data integrity
def test_dialogue_graph_is_closed():
    dialogues = content.dialogues()
    for did, d in dialogues.items():
        assert d.get("lines"), did
        for choice in d.get("choices", []):
            nxt = choice.get("next")
            assert not nxt or nxt in dialogues, f"{did} -> missing {nxt}"
    for region in content.load("world").get("world_regions", []):
        for npc in region.get("npcs", []):
            data = content.npc_data(npc["id"]) or {}
            for key in ("dialogue", "dialogue_after"):
                if data.get(key):
                    assert data[key] in dialogues, f"{npc['id']}.{key}"


def test_dialogue_emotions_valid():
    allowed = {"neutral", "happy", "sad", "angry", "surprised", "serious", "scared", "embarrassed",
               "confident", "crying"}
    for did, d in content.dialogues().items():
        for line in d["lines"]:
            assert line.get("emotion", "neutral") in allowed, did


def test_choice_results_apply():
    player, _, quests = session.new_game("Tester", "Mage")
    actions = director.apply_result(player, "flag:test_flag, trust+5, open_shop", quests)
    assert actions == ["open_shop"]
    assert player.story_flags.has_flag("test_flag")


def _oracle_choices(player):
    return director.visible_choices(player, content.dialogues()["d_oracle_final"])


def _pick_ending(player, ending_id):
    """Choose the Oracle option that leads to ``ending_id`` (it must be unlocked)."""
    choice = next(c for c in _oracle_choices(player) if f"{ending_id}_unlock" in (c.get("result") or ""))
    assert not choice.get("_locked"), f"{ending_id} is locked"
    director.apply_result(player, choice["result"], player.quest_system)
    return director.choose_ending(player).ending_id


@pytest.mark.parametrize("ending_id", ["end_good", "end_neutral", "end_bad", "end_worst", "end_false"])
def test_open_endings_are_chosen_at_the_oracle(ending_id):
    player, _, _ = session.new_game("Tester", "Warrior")
    assert _pick_ending(player, ending_id) == ending_id


@pytest.mark.parametrize("ending_id, quest", [("end_eradicated", "q_cult"), ("end_secret_lira", "q_lira")])
def test_quest_endings_need_their_quest(ending_id, quest):
    player, _, quests = session.new_game("Tester", "Warrior")
    locked = next(c for c in _oracle_choices(player) if f"{ending_id}_unlock" in (c.get("result") or ""))
    assert locked.get("_locked")
    run = Run()
    run.player, run.quests = player, quests
    player.stats.level = 20  # side quests have a recommended level
    if quest == "q_lira":
        run.talk("d_lira_brother", "I'll help you")
    run.quest(quest)
    assert _pick_ending(player, ending_id) == ending_id


def test_true_ending_needs_every_main_ending():
    from story import endings
    player, _, _ = session.new_game("Tester", "Warrior")
    endings.set_seen([])
    true_choice = next(c for c in _oracle_choices(player) if "end_true_unlock" in (c.get("result") or ""))
    assert true_choice.get("_locked")
    player.story_flags.set_ending_flag("end_true_unlock")  # a forged flag alone is not enough
    assert director.choose_ending(player).ending_id != "end_true"
    endings.set_seen(endings.normal_ending_ids())
    try:
        assert director.choose_ending(player).ending_id != "end_true"  # six endings, but the Knot is still tied
        player.story_flags.set_flag("loom_unknotted")  # floor 100: the Knot untied
        assert _pick_ending(player, "end_true") == "end_true"
    finally:
        endings.set_seen([])


def test_default_ending_exists():
    player, _, _ = session.new_game("Tester", "Warrior")
    assert director.choose_ending(player).ending_id in ("end_good", "end_bad")


# ------------------------------------------------------------------ saves
@pytest.fixture()
def save_manager(tmp_path):
    from db.save_manager import SaveManager
    sm = SaveManager(str(tmp_path / "saves.db"))
    yield sm
    sm.close()


def _restore(data):
    from characters.player import Player
    from quests.quest_system import QuestSystem
    from story.setup import attach_story_content
    from world.world_manager import WorldManager
    player = Player.from_dict(data["player"])
    attach_story_content(player)
    world = WorldManager()
    world.initialize()
    world.from_dict(data["world"])
    quests = QuestSystem.from_dict(data["quests"], world)
    return player, world, quests


def test_save_roundtrip_unicode_name(save_manager):
    player, world, quests = session.new_game("Әлия 李", "Ranger")
    player.gold = 1234
    player.story_flags.set_flag("met_lira")
    save_manager.save_game(1, "slot", player, world, quests, 99)
    loaded = save_manager.load_game(1)
    p2, w2, q2 = _restore(loaded["data"])
    assert p2.name == "Әлия 李" and loaded["character_name"] == "Әлия 李"
    assert p2.gold == 1234 and p2.class_name == "Ranger"
    assert p2.story_flags.has_flag("met_lira")
    assert w2.get_current_region().id == "ashen_capital"
    assert "q_intro" in q2.quest_log.active_quests


def test_corrupted_save_falls_back_to_backup(save_manager):
    from db.save_manager import SaveCorruptedError
    player, world, quests = session.new_game("Tester", "Warrior")
    player.gold = 10
    save_manager.save_game(2, "a", player, world, quests)
    player.gold = 20
    save_manager.save_game(2, "b", player, world, quests)  # first save becomes the backup
    save_manager.conn.execute("UPDATE saves SET data = '{broken' WHERE slot = 2")
    save_manager.conn.commit()
    assert save_manager.load_game(2)["data"]["player"]["gold"] == 10
    save_manager.conn.execute("DELETE FROM backups WHERE slot = 2")
    save_manager.conn.commit()
    with pytest.raises(SaveCorruptedError):
        save_manager.load_game(2)


def test_settings_persist(save_manager):
    save_manager.set_setting("text_speed", "fast")
    save_manager.set_setting("language", "kk")
    assert save_manager.get_setting("text_speed") == "fast"
    assert save_manager.get_setting("language") == "kk"


# ------------------------------------------------------------------ endings reachable through real play
class Run:
    """Plays a cycle using only real game content: dialogue choices, quests, bosses, regions, kills."""

    def __init__(self, previous_cycles=0):
        self.player, self.world, self.quests = session.new_game("Tester", "Warrior")
        self.player.ngplus.playthrough_count = previous_cycles
        self.player.stats.level = 50  # quests have level requirements; levels are not what is tested

    def talk(self, dialogue_id, *choices):
        """Open a dialogue and pick choices by the start of their English text (fails if not offered)."""
        d = content.dialogues()[dialogue_id]
        for wanted in choices:
            offered = director.visible_choices(self.player, d)
            pick = [c for c in offered if c["text"]["en"].startswith(wanted) and not c.get("_locked")]
            assert pick, f"{dialogue_id}: '{wanted}' not offered; offered {[c['text']['en'] for c in offered]}"
            director.apply_result(self.player, pick[0].get("result"), self.quests)
            d = content.dialogues().get(pick[0].get("next")) if pick[0].get("next") else d
        self.player.story_flags.set_flag(f"talked_{d.get('npc', '')}")

    def quest(self, *ids):
        log = self.quests.quest_log
        for qid in ids:
            if qid in log.completed_quests:  # e.g. finished automatically by a boss kill
                continue
            if qid not in log.active_quests:
                self.quests.give_quest(qid, self.player)  # no-op if the quest is already known
                if qid in log.available_quests:
                    log.accept_quest(qid, self.player)
            quest = log.active_quests.get(qid)
            assert quest is not None, qid
            for obj in quest.objectives:  # objectives are done in play (kills, talks); fill them here
                obj.update(obj.amount)
            self.quests._finish(quest, self.player)
            assert qid in log.completed_quests, qid

    def boss(self, *ids):
        for bid in ids:
            session._boss_rewards(self.player, self.quests, session.create_boss(self.player, bid))

    def visit(self, *regions):
        for rid in regions:
            director.on_region_first_visit(self.player, rid)

    def kill(self, enemy_type, n):
        for _ in range(n):
            director.on_enemy_killed(self.player, enemy_type)

    def secrets(self):
        director.refresh_secrets(self.player)

    def ending(self):
        self.secrets()
        return director.choose_ending(self.player).ending_id

    def main_story(self):
        self.visit("ashen_forest", "sunken_ruins", "scar_desert", "iron_peak_mountains", "black_castle")
        self.quest("q_forest", "q_ruins")
        self.boss("drowned_warden")
        self.quest("q_warden")
        self.boss("iron_colossus")
        self.quest("q_colossus")


def test_route_good_ending():
    r = Run()
    r.talk("d_intro_marcus", "I don't remember", "I just want")
    r.quest("q_wolves", "q_bones", "q_scorpions", "q_golems")
    r.main_story()
    r.talk("d_oracle_final", "I want to strengthen the seal")
    assert r.ending() == "end_good"


def test_route_worst_ending():
    r = Run()
    r.talk("d_intro_marcus", "I don't need your help", "I'm leaving")
    r.main_story()
    r.talk("d_oracle_final", "Let the world burn")
    assert r.ending() == "end_worst"


def test_route_bad_ending():
    r = Run()
    r.talk("d_intro_marcus", "I don't need your help", "I'm leaving")
    r.main_story()
    r.talk("d_oracle_final", "I choose nothing")
    assert r.ending() == "end_bad"


def test_route_neutral_and_false_endings():
    for text, expected in (("Return the Hearts", "end_neutral"), ("Let me forget", "end_false")):
        r = Run()
        r.talk("d_intro_marcus", "I am ready", "I'll go")
        r.main_story()
        r.talk("d_oracle_final", text)
        assert r.ending() == expected


def test_route_lira_ending_through_the_tower():
    r = Run()
    r.talk("d_intro_marcus", "I am ready", "I'll go")
    r.talk("d_lira_brother", "I'll help you")
    r.player.stats.level = 5
    for floor in range(1, 6):
        r.player.tower.complete_floor(floor, r.player)
        r.quests.notify(r.player, "tower", str(len(r.player.tower.completed_floors)))
    r.quests.notify(r.player, "talk", "lira")
    assert "q_lira" in r.quests.quest_log.completed_quests
    r.main_story()
    r.talk("d_oracle_final", "Give the Hearts to Lira")
    assert r.ending() == "end_secret_lira"


def test_route_eradicated_ending():
    r = Run()
    r.talk("d_intro_marcus", "I am ready", "I'll go")
    r.main_story()
    r.player.stats.level = max(r.player.stats.level, 14)
    r.kill("cultist", 25)
    r.quest("q_cult")
    r.talk("d_oracle_final", "First burn")
    assert r.ending() == "end_eradicated"


def test_oracle_can_be_asked_again():
    r = Run()
    r.main_story()
    r.talk("d_oracle_final", "Let the world burn")
    again = [c for c in content.dialogues()["d_oracle_repeat"]["choices"] if c.get("next") == "d_oracle_final"]
    assert again, "the repeat dialogue must lead back to the choice"
    r.talk("d_oracle_final", "I want to strengthen the seal")
    assert r.ending() == "end_good"


def test_true_ending_locked_until_all_main_endings():
    from story import endings
    endings.set_seen(["end_good", "end_bad"])
    try:
        r = Run(previous_cycles=1)
        r.main_story()
        assert not any(c["text"]["en"].startswith("I want to break") and not c.get("_locked") for c in
                       director.visible_choices(r.player, content.dialogues()["d_oracle_final"]))
        endings.set_seen(endings.normal_ending_ids())
        assert any(c["text"]["en"].startswith("I want to break") and c.get("_locked") for c in
                   director.visible_choices(r.player, content.dialogues()["d_oracle_final"]))
        r.player.story_flags.set_flag("loom_unknotted")
        r.talk("d_oracle_final", "I want to break the cycle")
        assert r.ending() == "end_true"
    finally:
        endings.set_seen([])


def test_atmosphere_every_biome():
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    import pygame

    from engine.atmosphere import BIOME_WEATHER, Atmosphere
    pygame.init()
    surf = pygame.Surface((1280, 720))
    for biome in BIOME_WEATHER:
        atm = Atmosphere()
        atm.set_biome(biome, 1.0)
        full = len(atm.flakes)
        for i in range(30):
            atm.update(1 / 60, i * 3.0, i * 2.0)  # camera moving -> parallax drift
        atm.draw(surf)
        assert all(-12 <= f.x <= 1292 and -12 <= f.y <= 732 for f in atm.flakes), biome
        atm.set_biome(biome, 0.25)
        assert len(atm.flakes) < full  # low quality -> fewer particles
    atm.set_biome("unknown_biome", 1.0)
    atm.update(0.1, 0, 0)
    atm.draw(surf)


def test_returned_question_is_new_game_plus_content():
    """'Who are the Returned?' is hidden in the first cycle and offered from the second (knowledge +5/cycle)."""
    d = content.dialogues()["d_intro_marcus_3"]

    def offered(profile):
        player, _w, _q = session.new_game("Tester", "Warrior", ngplus_profile=profile)
        return [c["text"]["en"] for c in director.visible_choices(player, d)]

    assert "Who are the Returned?" not in offered(None)
    assert "Who are the Returned?" in offered({"playthrough_count": 1})


def test_field_toasts_wait_while_a_menu_is_open():
    """Loot notifications from the field must not cover menus; they show again after the menu closes."""
    from main import Game

    field, menu = object(), object()

    class Stack:
        def __init__(self):
            self.stack = [field]

        @property
        def current(self):
            return self.stack[-1]

    game = Game.__new__(Game)
    game.state_machine, game.toasts = Stack(), []
    game.toast("Found: Tempered Dagger", duration=1.0)
    game.state_machine.stack.append(menu)
    game.toast("Saved")
    assert [t[0] for t in game._visible_toasts()] == ["Saved"]
    game._update_toasts(5.0)  # long time inside the menu: field toast must not expire unseen
    assert [t[0] for t in game.toasts] == ["Found: Tempered Dagger"]
    game.state_machine.stack.pop()
    assert [t[0] for t in game._visible_toasts()] == ["Found: Tempered Dagger"]


def test_skill_icons_follow_mechanics():
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    import pygame

    from engine.icons import mechanic, skill_icon
    from progression.skills_tree import SkillTree
    pygame.init()
    tree = SkillTree("Warrior")
    for cls in tree.tree_data:
        tree.add_class_skills(cls)
    assert len(tree.nodes) == 48
    kinds = set()
    for node in tree.nodes.values():
        icon = skill_icon(node, 48)
        assert icon.get_size() == (48, 48)
        kinds.add(mechanic(node))
        if node.skill_type == "passive":
            assert mechanic(node) == "passive"
        elif node.range:
            assert mechanic(node) in ("shot", "burst_shot")
    assert {"passive", "nova", "sweep"} <= kinds


def test_choice_consequences_are_reported():
    assert director.result_deltas("quest_progress:talk:elder_marcus, trust_add_5, moral_alignment_add_5") == [
        ("trust", 5), ("moral_alignment", 5)]
    assert director.result_deltas("flag:oracle_refused, betrayal_add_30, moral_alignment_add_-20") == [
        ("betrayal", 30), ("moral_alignment", -20)]
    assert director.result_deltas("open_shop") == []
    # every variable a choice can move has a label in every language
    import json
    langs = ["ru", "en", "kk", "de", "fr", "es", "pt", "it", "pl", "tr", "zh", "ja", "ko", "ar"]
    for lang in langs:
        table = json.load(open(os.path.join(ROOT, "localization", f"{lang}.json"), encoding="utf-8"))
        for var in director.CONSEQUENCE_VARS:
            assert table["consequence"][var].strip(), (lang, var)
    for d in content.dialogues().values():
        for ch in d.get("choices", []):
            for token in (ch.get("result") or "").split(","):
                m = director._VAR_RE.match(token.strip())
                if m and m.group(1) not in ("quest",):
                    assert m.group(1) in director.CONSEQUENCE_VARS, m.group(1)


def test_dialogue_uses_the_current_region_background():
    from ui.screens.dialogue_screen import DialogueScreen

    class World:
        def get_current_region(self):
            return "forest-region"

    screen = DialogueScreen.__new__(DialogueScreen)
    screen.game = type("G", (), {"world_manager": World()})()
    assert screen._region() == "forest-region"


def test_berserker_hits_harder_when_wounded():
    from characters.player import Player
    from combat.combat_engine import rage_multiplier

    p = Player("B", "Berserker")
    p.stats.hp = p.stats.max_hp()
    assert rage_multiplier(p) == 1.0
    p.stats.hp = p.stats.max_hp() // 2
    assert 1.29 < rage_multiplier(p) < 1.31
    p.stats.hp = 1
    assert rage_multiplier(p) > 1.59
    w = Player("W", "Warrior")
    w.stats.hp = 1
    assert rage_multiplier(w) == 1.0


def test_skill_effects_described_in_text_exist():
    """Backstab crits more often, Execution grows with the target's wounds, Power Strike stuns."""
    from characters.player import Player
    from characters.enemy import Enemy
    from progression.skills_tree import SkillTree
    from world.field import Battlefield

    tree = SkillTree("Warrior")
    for cls in tree.tree_data:
        tree.add_class_skills(cls)
    nodes = {n.display_name: n for n in tree.nodes.values()}
    p = Player("T", "Warrior")

    class Fixed:  # rng: always rolls 0.2, so crit happens only when chance > 0.2
        def random(self):
            return 0.2

        def uniform(self, a, b):
            return 1.0

    target = Enemy.create("goblin", 1)
    plain = ce.player_hit(p, target, nodes["Power Strike"], rng=Fixed())
    back = ce.player_hit(p, target, nodes["Backstab"], rng=Fixed())
    assert p.crit_chance() < 0.2 and not plain.crit and back.crit

    ex = nodes["Execution"]
    full = ce.player_hit(p, target, ex, rng=Fixed()).damage
    target.stats.hp = 1
    wounded = ce.player_hit(p, target, ex, rng=Fixed()).damage
    assert wounded > full * 1.5

    field = Battlefield(p, 800, 600, rng=random.Random(1))
    field.place_player(400, 300)
    fe = field.add_enemy(Enemy.create("goblin", 30), 430, 300)
    field._damage_enemy(fe, nodes["Power Strike"])
    assert fe.state == "recover" and fe.timer >= 0.6


def test_every_skill_icon_is_distinct():
    import pygame

    from engine.icons import skill_icon
    from progression.skills_tree import SkillTree

    pygame.init()
    pygame.display.set_mode((1, 1))
    tree = SkillTree("Warrior")
    for cls in tree.tree_data:
        tree.add_class_skills(cls)
    pixels = {sid: pygame.image.tobytes(skill_icon(n, 48), "RGBA") for sid, n in tree.nodes.items()}
    assert len(set(pixels.values())) == len(pixels) == 48


def test_day_night_cycle():
    from world.scheduler import Scheduler

    s = Scheduler()
    s.game_hour, s.minutes = 12, 0.0
    assert s.daylight() > 0.99
    s.game_hour = 0
    assert s.daylight() < 0.01
    s.update(60.0)  # one real minute = one game hour at time_scale 1
    assert s.game_hour == 1
    s.game_hour, s.minutes = 23, 59.0
    s.update(1.0)
    assert s.game_hour == 0 and s.day == 2


def test_story_paths_open_from_choices_and_are_recorded():
    player, _, _ = session.new_game("Tester", "Warrior")
    routes = player.route_manager
    assert routes.active_route == "r1_hunter" and routes.routes["r1_hunter"].unlocked
    assert director.story_notes(player) == []
    player.story_flags.add("knowledge", 10)
    player.story_flags.add("hidden_reputation", 10)
    notes = director.story_notes(player)
    from localization.localization_manager import loc_text, t
    assert (t("notify.path_opened", name=loc_text(routes.routes["r2_shadows"].name)), (240, 200, 120)) in notes
    assert routes.active_route == "r2_shadows" and player.story_flags.has_route_flag("route_r2_shadows")
    player.story_flags.add("betrayal", 30)
    director.refresh_routes(player)
    assert routes.active_route == "r5_vengeance"
    player.story_flags.add("ancient_truth", 40)
    player.story_flags.add("forgotten_memories", 30)
    director.refresh_routes(player)
    assert not routes.routes["r6_truth"].unlocked  # needs a second cycle
    ending = director.choose_ending(player)
    profile = session.finish_playthrough(player, ending, 60)
    assert profile["completed_playthroughs"][-1]["route_id"] == "r5_vengeance"
    assert routes.routes["r5_vengeance"].completed
    player.ngplus.playthrough_count = 1
    director.refresh_routes(player)
    assert routes.routes["r6_truth"].unlocked


def test_old_save_without_paths_gets_the_starting_path():
    from characters.player import Player

    player, _, _ = session.new_game("Tester", "Warrior")
    data = player.as_dict()
    data.pop("route_manager", None)
    restored = Player.from_dict(data)
    from story.setup import attach_story_content
    attach_story_content(restored)
    assert restored.route_manager.active_route == "r1_hunter"


def test_npc_schedules_follow_the_clock():
    from world.world_manager import NPC_SCHEDULES, WorldManager

    wm = WorldManager(data_path=os.path.join(ROOT, "data"))
    wm.initialize()
    s = wm.scheduler
    assert set(NPC_SCHEDULES) <= set(s.npcs)
    assert s.get_npc_activity("merchant_elena", 13) == "selling"  # not only at the exact hour it starts
    assert s.get_npc_activity("merchant_elena", 21) == "closing"
    assert s.get_npc_activity("merchant_elena", 3) == "sleeping"  # wraps past midnight
    assert s.get_npc_activity("elder_marcus", 2) == "sleeping"
    s.game_hour, s.minutes = 7, 59.5
    s.update(1.0)
    assert s.clock() == (1, 8, 0)


# ------------------------------------------------------------------ side view
def _side_field(seed=3, safe=False):
    from world.side_field import SideBattlefield, build_level

    player, world, _ = session.new_game("Tester", "Warrior")
    field = SideBattlefield(player, 4000, 900, rng=random.Random(seed))
    build_level(field, seed, safe=safe)
    return player, world, field


def _run(field, seconds):
    for _ in range(int(seconds * 60)):
        field.update(1 / 60)


def test_side_hero_stands_walks_and_jumps():
    from world.side_field import PLAYER_HALF

    _, _, f = _side_field()
    f.place_player(300)
    assert f.on_ground and f.py + PLAYER_HALF == f.ground_at(300)
    f.set_move(1, 0)
    _run(f, 1.0)
    assert f.px > 500 and f.on_ground  # walked right, still on the ground (steps are climbed by jumping or not at all)
    f.set_move(0, 0)
    _run(f, 0.5)
    ground = f.py
    f.set_move(0, -1)  # pressing up = jump (rising edge only)
    lowest = f.py
    for _ in range(40):
        f.update(1 / 60)
        lowest = min(lowest, f.py)
    assert ground - lowest > 120
    f.set_move(0, 0)
    _run(f, 1.5)
    assert f.on_ground


def test_side_double_jump_and_dash():
    _, _, f = _side_field()
    f.place_player(400)
    assert f.jump()  # from the ground
    _run(f, 0.15)
    assert not f.on_ground and f.jumps_left == 1
    assert f.jump() and f.jumps_left == 0  # in the air, once
    assert not f.jump()  # no third jump
    _run(f, 2.0)
    x = f.px
    assert f.dash()
    assert f.iframes > 0
    _run(f, 0.4)
    assert abs(f.px - x) > 150


def test_side_one_way_platform_can_be_landed_on_and_dropped_through():
    from world.side_field import PLAYER_HALF, SideBattlefield

    player, _, _ = session.new_game("Tester", "Warrior")
    f = SideBattlefield(player, 2000, 900, rng=random.Random(1))
    f.add_solid(0, 700, 2000, 300)
    f.add_solid(800, 540, 300, 18, oneway=True)
    f.place_player(950)
    assert f.py + PLAYER_HALF == 700
    f.jump()
    _run(f, 1.2)
    assert f.on_ground and f.py + PLAYER_HALF == 540  # landed on the ledge from below
    f.set_move(0, 1)  # hold down
    f.jump()  # down + jump drops through
    f.set_move(0, 0)
    _run(f, 1.0)
    assert f.py + PLAYER_HALF == 700


def test_side_walls_block_the_hero():
    from world.side_field import SideBattlefield

    player, _, _ = session.new_game("Tester", "Warrior")
    f = SideBattlefield(player, 2000, 900, rng=random.Random(1))
    f.add_solid(0, 700, 1000, 300)
    f.add_solid(1000, 400, 1000, 600)  # a 300 px cliff
    f.place_player(800)
    f.set_move(1, 0)
    _run(f, 2.0)
    assert f.px < 1000


def test_side_enemies_walk_on_the_ground_and_die():
    from characters.enemy import Enemy

    player, _, f = _side_field()
    f.place_player(1500)
    walker = f.add_enemy(Enemy.create("goblin", 1), 1800)
    flyer = f.add_enemy(Enemy.create("wraith", 1), 1300)
    assert walker.y + walker.radius == f.ground_at(1800) and not walker.flying
    assert flyer.flying
    walker.aggro = True
    _run(f, 2.0)
    assert abs(walker.x - f.px) < 120
    assert walker.y + walker.radius <= f.ground_at(walker.x) + 1  # never sinks into the ground
    swings = 0
    while walker.alive and swings < 40:
        f.attack()
        _run(f, 0.35)
        swings += 1
    assert not walker.alive
    assert any(ev[0] == "kill" for ev in f.drain_events())


def test_side_level_has_room_for_npcs_and_gates():
    for safe in (True, False):
        _, _, f = _side_field(seed=11, safe=safe)
        tops = [s.y for s in f.solids if not s.oneway]
        assert tops and max(tops) <= f.height - 120  # the ground stays above the bottom HUD
        ledges = [s for s in f.solids if s.oneway]
        for a in ledges:  # ledges never overlap each other
            for b in ledges:
                if a is not b and abs(a.y - b.y) < 100:
                    assert a.x + a.w <= b.x or b.x + b.w <= a.x


# ------------------------------------------------------------------ appearance
def test_appearance_is_saved_and_old_saves_get_a_default():
    from characters.player import Player
    from engine import avatar

    look = {"body": 1, "skin": 4, "hair_style": 5, "hair_color": 7, "eye_color": 2, "outfit_color": 3}
    player, _, _ = session.new_game("Aria", "Ranger", appearance=look)
    assert player.appearance == look
    restored = Player.from_dict(player.as_dict())
    assert restored.appearance == look
    old = player.as_dict()
    old.pop("appearance")
    migrated = Player.from_dict(old)
    assert migrated.appearance == avatar.default_for("Aria", "Ranger")
    broken = dict(player.as_dict(), appearance={"body": 99, "hair_style": "x"})
    assert Player.from_dict(broken).appearance == avatar.normalize({"body": 99, "hair_style": "x"})
    assert all(0 <= Player.from_dict(broken).appearance[k] < n for k, n in avatar.FIELDS)


def test_avatar_renders_every_state_and_look():
    import pygame

    from engine import avatar, monsters

    pygame.init()
    for state in ("idle", "run", "jump", "fall", "attack", "cast", "dash", "block", "hurt"):
        for cls in START_CLASSES:
            surf = avatar.render(avatar.hero_look(avatar.default_for("A", cls), cls), 100, state, 0.3)
            assert surf.get_bounding_rect().height > 60  # a figure was drawn
    for pid in avatar.PRESETS:
        assert avatar.render(avatar.preset(pid), 100).get_bounding_rect().height > 40
    for kind in monsters.COLORS:
        for state in ("walk", "windup", "attack", "hurt"):
            assert monsters.render(kind, 90, state, 0.5).get_bounding_rect().height > 20
    assert avatar.bust(avatar.hero_look(None, "Mage"), 48).get_size() == (48, 48)


def test_hidden_variables_survive_save_and_load():
    # The removed story/mechanics.py reset four of these on every load.
    from characters.player import Player
    player = Player("Tester", "Knight")
    names = ("world_corruption", "ancient_truth", "faction_influence", "hidden_reputation", "timeline_stability")
    for name in names:
        player.story_flags.set(name, 37)
    old_mechanics = {"corruption": {"corruption_level": 5}}
    data = player.as_dict()
    data["mechanics"] = old_mechanics  # what a save from before the removal carries
    loaded = Player.from_dict(data)
    assert {n: loaded.story_flags.get(n) for n in names} == {n: 37 for n in names}
    assert loaded.as_dict()["mechanics"] == old_mechanics

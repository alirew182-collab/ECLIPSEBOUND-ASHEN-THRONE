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


ENDING_SETUPS = {
    "end_true": ({"oracle_truth_told"}, {"knowledge": 70, "ancient_truth": 70}, ["end_true_unlock"], 1),
    "end_secret_veil": ({"nexus_reveal", "nexus_vision"}, {"forgotten_memories": 60}, [], 1),
    "end_secret_lira": ({"lira_secret_quest_done"}, {"lira_trust": 60, "trust": 60}, [], 0),
    "end_secret_guardian": ({"tower_conquered"}, {"knowledge": 40}, [], 0),
    "end_eradicated": ({"cult_eradicated"}, {"hidden_reputation": 40}, [], 0),
    "end_worst": (set(), {"world_corruption": 60}, ["end_worst_unlock"], 0),
    "end_bad": (set(), {"betrayal": 30, "moral_alignment": -25}, [], 0),
    "end_good": (set(), {"trust": 60}, ["end_good_unlock"], 0),
}


@pytest.mark.parametrize("ending_id", sorted(ENDING_SETUPS))
def test_every_ending_is_reachable(ending_id):
    flags, variables, ending_flags, previous_runs = ENDING_SETUPS[ending_id]
    player, _, _ = session.new_game("Tester", "Warrior")
    player.ngplus.playthrough_count = previous_runs
    for f in flags:
        player.story_flags.set_flag(f)
    for var, value in variables.items():
        player.story_flags.add(var, value - player.story_flags.get(var))
    for ef in ending_flags:
        player.story_flags.set_ending_flag(ef)
    assert director.choose_ending(player).ending_id == ending_id


def test_default_ending_exists():
    player, _, _ = session.new_game("Tester", "Warrior")
    assert director.choose_ending(player).ending_id in ("end_neutral", "end_false")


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

"""Game-rule glue that sits between the battlefield and the persistent systems.

Nothing here draws or touches pygame, so it is covered by unit tests.
Notifications are returned as ``(text, color)`` tuples for the HUD.
"""

import math
import random

from characters.boss import Boss
from characters.enemy import Enemy
from items.generator import ItemGenerator
from localization.localization_manager import t
from story import director

GOLD = (230, 190, 80)
GREEN = (120, 230, 140)
BLUE = (140, 190, 255)
PURPLE = (200, 140, 255)
RED = (240, 100, 90)
WHITE = (235, 230, 220)

RARITY_TEXT_COLOR = {
    "Common": WHITE, "Uncommon": GREEN, "Rare": BLUE, "Epic": PURPLE,
    "Legendary": (255, 170, 60), "Mythic": (255, 90, 90), "Divine": (255, 240, 150), "Ancient": (120, 255, 220),
}

PROGRESSION_KEYS = {
    "achievement": "notify.achievement", "title": "notify.title", "awakening": "notify.awakening",
    "hidden_class": "notify.hidden_class", "synergy": "notify.synergy",
}


def difficulty_for(player):
    """NG+ cycles make the world tougher (and more rewarding)."""
    return 1.0 + 0.25 * player.ngplus.playthrough_count


def progression_notes(player):
    return [(t(PROGRESSION_KEYS[kind], name=name), PURPLE) for kind, name in player.check_progression()]


def roll_enemy_level(player, region, rng=random):
    lo, hi = region.level_range
    base = min(max(player.stats.level, lo), hi)
    return max(lo, min(hi, base + rng.randint(-1, 1)))


def spawn_enemy(player, region, rng=random):
    """Create a random enemy for ``region`` (None for safe regions)."""
    if region is None or region.safe or not region.enemies:
        return None
    etype = rng.choice(region.enemies)
    elite = rng.random() < 0.08
    return Enemy.create(etype, roll_enemy_level(player, region, rng), elite=elite,
                        difficulty=difficulty_for(player))


def spawn_point(field, rng=random, min_dist=520):
    if hasattr(field, "spawn_point"):  # side view: on the ground, away from the hero
        return field.spawn_point(rng, min_dist)
    for _ in range(30):
        x = rng.uniform(80, field.width - 80)
        y = rng.uniform(80, field.height - 80)
        if math.hypot(x - field.px, y - field.py) < min_dist:
            continue
        if any(math.hypot(x - o.x, y - o.y) < o.r + 40 for o in field.obstacles):
            continue
        return x, y
    return field.width - 100, field.height - 100


def give_item(player, item):
    """Put a dropped item into the bag, or sell it automatically when the bag is full."""
    if player.inventory.add(item):
        color = RARITY_TEXT_COLOR.get(item.rarity, WHITE)
        return t("notify.loot", name=item.display_name, rarity=item.rarity_name), color
    price = max(1, int(item.value() * 0.4))
    player.gold += price
    return t("notify.bag_full_sold", name=item.display_name, gold=price), GOLD


def grant_kill(player, quest_system, enemy, rng=random):
    """Apply XP, gold, loot, quest progress and story hooks for a defeated enemy."""
    notes = []
    level_before = player.stats.level
    player.kills += 1
    player.kills_by_type[enemy.enemy_type] = player.kills_by_type.get(enemy.enemy_type, 0) + 1
    exp_bonus = 1.0 + player.bonus("EXP") / 100.0
    xp = int(enemy.xp_reward * exp_bonus)
    gold = int(enemy.gold_reward)
    player.add_xp(xp)
    player.gold += gold
    notes.append((t("notify.xp_gold", xp=xp, gold=gold), GOLD))
    # loot
    drop_chance = 1.0 if enemy.is_boss else (0.7 if enemy.elite else 0.22)
    drops = 2 if enemy.is_boss else 1
    for _ in range(drops):
        if rng.random() < drop_chance:
            bonus = 0.6 if enemy.is_boss else (0.25 if enemy.elite else 0.0)
            item = ItemGenerator.generate_loot(enemy.level, luck=player.attr("LUCK"),
                                               class_name=player.class_name, bonus=bonus)
            notes.append(give_item(player, item))
    if rng.random() < (0.5 if enemy.is_boss else 0.07):
        player.potions += 1
        notes.append((t("notify.potion_found"), GREEN))
    director.on_enemy_killed(player, enemy.enemy_type)
    if quest_system:
        quest_system.notify(player, "kill", enemy.enemy_type)
    if enemy.is_boss:
        notes.extend(_boss_rewards(player, quest_system, enemy))
    if player.stats.level > level_before:
        notes.append((t("notify.level_up", level=player.stats.level), GREEN))
    notes.extend(progression_notes(player))
    notes.extend(director.story_notes(player))
    return notes


def _boss_rewards(player, quest_system, boss):
    notes = [(t("notify.boss_defeated", name=boss.display_name), GOLD)]
    if boss.boss_id not in player.bosses_defeated:
        player.bosses_defeated.append(boss.boss_id)
    for flag in boss.rewards.get("flags", []):
        player.story_flags.set_flag(flag)
    for var, delta in boss.rewards.get("variables", {}).items():
        player.story_flags.add(var, delta)
    if quest_system:
        quest_system.notify(player, "boss", boss.boss_id)
    return notes


def _loc(value):
    from localization.localization_manager import loc_text
    return loc_text(value, "")


def create_boss(player, boss_id):
    return Boss.create(boss_id, difficulty=difficulty_for(player))


def on_player_death(player, world_manager):
    """Respawn in the capital, lose 10% gold. Returns notification list."""
    player.deaths += 1
    lost = int(player.gold * 0.10)
    player.gold -= lost
    player.stats.refill()
    if world_manager:
        world_manager.travel_to("ashen_capital", force=True)
    return [(t("notify.death", gold=lost), RED)]


def region_open(player, region):
    """True when the story allows entering ``region`` (regions open in story order)."""
    return region is not None and (not region.requires_flag or director.check_condition(player, region.requires_flag))


def sealed_note(region):
    """'<Region> is sealed.' plus what opens it."""
    hint = _loc(region.unlock_hint) if region.unlock_hint else ""
    name = t("notify.region_sealed", name=region.display_name)
    return f"{name} {hint}" if hint else name


def enter_region(player, world_manager, quest_system, region_id, force=False):
    """Travel to a region; applies first-visit story hooks and quest checks."""
    region = world_manager.get_region(region_id)
    if region is None:
        return None, [(t("notify.travel_blocked"), RED)]
    if not region_open(player, region) and not force:
        return None, [(sealed_note(region), RED)]
    region, first = world_manager.travel_to(region_id, force=force)
    if region is None:
        return None, [(t("notify.travel_blocked"), RED)]
    notes = [(t("notify.entered", name=region.display_name), WHITE)]
    if first:
        director.on_region_first_visit(player, region.id)
    if quest_system:
        quest_system.check_reach(player)
    notes.extend(director.story_notes(player))
    return region, notes


def new_game(name, class_name, attribute_bonus=None, ngplus_profile=None, appearance=None):
    """Create player, world and quests for a new playthrough."""
    from characters.player import Player
    from quests.quest_system import QuestSystem
    from story.ngplus import NGPlusSystem
    from story.setup import attach_story_content
    from world.world_manager import WorldManager

    player = Player(name, class_name)
    if appearance:
        from engine import avatar
        player.appearance = avatar.normalize(appearance)
    for attr, amount in (attribute_bonus or {}).items():
        player.attributes.add(attr, amount)
    player.stats.refill()
    if ngplus_profile:
        player.ngplus = NGPlusSystem.from_dict(ngplus_profile)
        for flag in player.ngplus.persistent_flags:
            player.story_flags.set_flag(flag)
        player.story_flags.add("knowledge", 5 * player.ngplus.playthrough_count)
        player.gold += 200 * player.ngplus.playthrough_count
    attach_story_content(player)
    if ngplus_profile:
        from progression import relics
        relics.carry_over(player)  # relics marked "carry" return in every new cycle
    world = WorldManager()
    world.initialize()
    world.travel_to("ashen_capital", force=True)
    quests = QuestSystem(world)
    quests.initialize()
    player.quest_system = quests
    return player, world, quests


def finish_playthrough(player, ending, playtime_seconds):
    """Record the finished cycle; returns the NG+ profile to persist between games."""
    player.ending_manager.set_current(ending.ending_id)
    ending.unlock()
    if ending.ending_id in ("end_true", "secret_veil"):
        player.ngplus.add_persistent_flag("cycle_remembered")
    director.refresh_routes(player)
    route_id = player.route_manager.active_route or "r1_hunter"
    player.route_manager.complete_route(route_id)
    player.ngplus.unlocked_routes_across_playthroughs.update(
        rid for rid, r in player.route_manager.routes.items() if r.unlocked)
    player.ngplus.record_playthrough(player.ngplus.playthrough_count + 1, ending.ending_id, route_id,
                                     player.story_flags, int(playtime_seconds))
    player.check_progression()
    return player.ngplus.as_dict()

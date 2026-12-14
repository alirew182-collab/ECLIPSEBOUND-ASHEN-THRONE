"""Enemies: stats derived from level and the multipliers in ``data/world.json``."""

import itertools
import random

from characters.entity import Entity
from localization.localization_manager import loc_text
from story import content

_ids = itertools.count(1)


class EnemyStats:
    """Minimal resource pool for monsters (same interface the combat code uses on players)."""

    def __init__(self, max_hp):
        self._max_hp = max(1, int(max_hp))
        self.hp = self._max_hp
        self.level = 1

    def max_hp(self):
        return self._max_hp

    def take_damage(self, amount):
        self.hp = max(0, self.hp - int(amount))
        return self.hp <= 0

    def heal(self, amount):
        self.hp = min(self._max_hp, self.hp + int(amount))

    def as_dict(self):
        return {"hp": self.hp, "max_hp": self._max_hp}


def base_hp(level):
    return 40 + level * 22


def base_damage(level):
    return 5 + level * 3.2


class Enemy(Entity):
    """A monster. ``enemy_type`` is a key of ``world.json -> enemies``."""

    def __init__(self, entity_id, name, level=1, enemy_type="bandit", elite=False, difficulty=1.0):
        super().__init__(entity_id, name, "enemy")
        data = content.enemy_data(enemy_type) or {}
        self.level = max(1, int(level))
        self.enemy_type = enemy_type
        self.elite = elite
        self.data = data
        hp_mult = data.get("hp", 1.0) * (2.2 if elite else 1.0) * difficulty
        dmg_mult = data.get("dmg", 1.0) * (1.3 if elite else 1.0) * difficulty
        self.stats = EnemyStats(base_hp(self.level) * hp_mult)
        self.stats.level = self.level
        self.damage = base_damage(self.level) * dmg_mult
        self.defense = self.level * 0.8
        self.speed = data.get("speed", 110)
        self.attack_range = data.get("range", 50)
        self.damage_type = data.get("dtype", "physical")
        self.ranged = bool(data.get("ranged", False))
        self.attack_cooldown = 1.6 if not self.ranged else 2.1
        self.xp_reward = int((18 + self.level * 9) * data.get("hp", 1.0) * (2.5 if elite else 1.0))
        self.gold_reward = random.randint(self.level * 2, self.level * 5) * (3 if elite else 1)
        self.is_boss = False

    @property
    def display_name(self):
        base = loc_text(self.name, self.enemy_type)
        if self.elite:
            from localization.localization_manager import t
            return t("combat.elite", default="Elite {name}", name=base)
        return base

    def is_dead(self):
        return self.stats.hp <= 0

    @classmethod
    def create(cls, enemy_type, level, elite=False, difficulty=1.0):
        data = content.enemy_data(enemy_type) or {}
        name = data.get("name", {"en": enemy_type.title(), "ru": enemy_type})
        return cls(f"{enemy_type}_{next(_ids)}", name, level, enemy_type, elite=elite, difficulty=difficulty)

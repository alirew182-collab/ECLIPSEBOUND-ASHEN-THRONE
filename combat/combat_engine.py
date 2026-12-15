"""Damage rules shared by the real-time battlefield.

All randomness goes through ``rng`` so the rules can be tested deterministically.
"""

import random

from combat.combo import ComboSystem

ELEMENT_COLORS = {
    "physical": (230, 230, 230),
    "fire": (255, 120, 50),
    "ice": (130, 210, 255),
    "lightning": (210, 220, 255),
    "poison": (140, 220, 80),
    "shadow": (175, 110, 225),
    "holy": (250, 230, 130),
}

# Damage-over-time / control effects applied by skills.
STATUS_RULES = {
    "burn": {"duration": 3.0, "dot": 0.15, "slow": 0.0},
    "poison": {"duration": 4.0, "dot": 0.12, "slow": 0.0},
    "shadow_blight": {"duration": 4.0, "dot": 0.14, "slow": 0.0},
    "chill": {"duration": 2.5, "dot": 0.0, "slow": 0.4},
}

CRIT_MULTIPLIER = 1.75
RAGE_BONUS = 0.6
BLOCK_REDUCTION = 0.7  # normal block removes 70% of damage
PERFECT_BLOCK_WINDOW = 0.22  # seconds after pressing block


class HitResult:
    __slots__ = ("damage", "crit", "missed", "blocked", "perfect", "damage_type")

    def __init__(self, damage=0, crit=False, missed=False, blocked=False, perfect=False, damage_type="physical"):
        self.damage = damage
        self.crit = crit
        self.missed = missed
        self.blocked = blocked
        self.perfect = perfect
        self.damage_type = damage_type

    def __repr__(self):
        return (f"HitResult(damage={self.damage}, crit={self.crit}, missed={self.missed}, "
                f"blocked={self.blocked}, perfect={self.perfect})")


def mitigate(amount, defense):
    """Diminishing-returns armour formula: 100 defense halves damage-ish."""
    return amount * 100.0 / (100.0 + max(0.0, defense) * 1.5)


def combo_multiplier(combo):
    return 1.0 + 0.04 * min(max(combo - 1, 0), 10)


def rage_multiplier(player):
    """Berserker: up to +60% damage as health runs out (linear in missing health)."""
    if getattr(player, "class_name", None) != "Berserker":
        return 1.0
    missing = 1.0 - player.stats.hp / max(1, player.stats.max_hp())
    return 1.0 + RAGE_BONUS * max(0.0, min(1.0, missing))


def player_hit(player, target, skill=None, combo=1, rng=random):
    """Damage the player deals to ``target`` (an Enemy/Boss) with a basic attack or skill."""
    mult = skill.effective_multiplier() if skill else 1.0
    dtype = (skill.damage_type if skill and skill.damage_type else "physical")
    amount = (player.attack_power() * mult * combo_multiplier(combo) * rage_multiplier(player)
              * rng.uniform(0.9, 1.1))
    execute = getattr(skill, "execute_bonus", 0.0) if skill else 0.0
    if execute and getattr(target, "stats", None) is not None:
        missing = 1.0 - target.stats.hp / max(1, target.stats.max_hp())
        amount *= 1.0 + execute * max(0.0, min(1.0, missing))
    crit = rng.random() < player.crit_chance() + (getattr(skill, "crit_bonus", 0.0) if skill else 0.0)
    if crit:
        amount *= CRIT_MULTIPLIER
    amount = mitigate(amount, getattr(target, "defense", 0))
    return HitResult(max(1, int(amount)), crit=crit, damage_type=dtype)


def enemy_hit(enemy, player, blocking=False, block_age=99.0, invulnerable=False, rng=random, multiplier=1.0):
    """Damage ``enemy`` deals to the player, honouring evasion, block and i-frames."""
    dtype = getattr(enemy, "damage_type", "physical")
    if invulnerable:
        return HitResult(0, missed=True, damage_type=dtype)
    if not blocking and rng.random() < player.evade_chance():
        return HitResult(0, missed=True, damage_type=dtype)
    amount = enemy.damage * multiplier * rng.uniform(0.9, 1.1)
    crit = rng.random() < 0.05
    if crit:
        amount *= 1.5
    amount = mitigate(amount, player.resistance(dtype))
    if blocking:
        if block_age <= PERFECT_BLOCK_WINDOW:
            return HitResult(0, crit=crit, blocked=True, perfect=True, damage_type=dtype)
        amount *= (1.0 - BLOCK_REDUCTION)
        return HitResult(max(1, int(amount)), crit=crit, blocked=True, damage_type=dtype)
    return HitResult(max(1, int(amount)), crit=crit, damage_type=dtype)


def status_tick_damage(status_id, source_damage):
    rule = STATUS_RULES.get(status_id)
    if not rule:
        return 0
    return max(1, int(source_damage * rule["dot"])) if rule["dot"] else 0


class CombatEngine:
    """Thin stateful wrapper kept for tools/tests: combo tracking + a text log."""

    def __init__(self):
        self.combo = ComboSystem()
        self.log = []

    def player_attack(self, player, enemy, skill=None, rng=random):
        self.combo.hit(1)
        result = player_hit(player, enemy, skill, self.combo.count, rng=rng)
        dead = enemy.stats.take_damage(result.damage)
        self._log(f"{player.name} -> {enemy.name}: {result.damage}{' CRIT' if result.crit else ''}")
        return dead, result

    def enemy_attack(self, enemy, player, blocking=False, block_age=99.0, rng=random):
        result = enemy_hit(enemy, player, blocking=blocking, block_age=block_age, rng=rng)
        dead = player.stats.take_damage(result.damage) if result.damage else False
        self._log(f"{enemy.name} -> {player.name}: {result.damage}")
        return dead, result

    def _log(self, line):
        self.log.append(line)
        del self.log[:-30]

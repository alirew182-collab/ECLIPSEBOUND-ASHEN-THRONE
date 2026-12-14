import random
import time
from combat.effects import EffectSystem
from combat.combo import ComboSystem
from combat.statuses import StatusEffect, StatusManager


class CombatEngine:
    """Real-time action combat engine with dodge, block, counter, combos, crits, resistances, elemental effects."""

    ELEMENTAL_TYPE = {
        "physical": {"color": (200, 200, 200), "resist_stat": None},
        "fire": {"color": (255, 80, 40), "resist_stat": "WIS"},
        "ice": {"color": (120, 200, 255), "resist_stat": "WIS"},
        "lightning": {"color": (200, 220, 255), "resist_stat": "WIS"},
        "poison": {"color": (140, 220, 80), "resist_stat": "VIT"},
        "shadow": {"color": (160, 100, 200), "resist_stat": "WIS"},
        "holy": {"color": (240, 220, 120), "resist_stat": "WIS"},
    }

    def __init__(self):
        self.effects = EffectSystem()
        self.statuses = StatusManager()
        self.combo = ComboSystem()
        self.active = False
        self.attacker = None
        self.defender = None
        self.log = []
        self.last_attack_time = 0.0
        self.combo_window = 1.5  # seconds to keep combo alive

    def start_combat(self, attacker, defender):
        self.active = True
        self.attacker = attacker
        self.defender = defender
        self.log = [f"Бой начат: {attacker.name} против {defender.name}"]
        self.combo.reset()
        self.statuses.clear(defender)

    def end_combat(self):
        self.active = False
        self.attacker = None
        self.defender = None
        self.combo.reset()
        self.statuses.clear(self.defender)

    # ---- Player actions ----
    def player_attack(self, player, enemy, skill=None):
        if not self.active:
            self.start_combat(player, enemy)
        now = time.time()
        # Combo timing
        if now - self.last_attack_time <= self.combo_window:
            self.combo.hit(1)
        else:
            self.combo.reset()
            self.combo.hit(1)
        self.last_attack_time = now

        # Base damage from stats + weapon
        weapon_dmg = 0
        equipped = player.equipment.slots.get("weapon")
        if equipped:
            weapon_dmg = equipped.get_total_stat("ATTACK")
        base_damage = 6 + player.attributes.STR * 1.8 + weapon_dmg
        if skill:
            base_damage = int(base_damage * skill.get("damage_multiplier", 1.0))

        # Enemy dodge check
        enemy_dodge = self._dodge_chance(enemy)
        if random.random() < enemy_dodge:
            msg = f"{enemy.name} увернулся от атаки!"
            self.log.append(msg)
            self.combo.reset()
            self._trim_log()
            return False, 0, False, "dodged"

        # Player block/counter by enemy? No, enemy is defender here.
        damage, crit = self._calculate_damage(player, enemy, base_damage,
                                              skill.get("damage_type", "physical") if skill else "physical",
                                              skill)
        damage = int(damage * self.combo.get_multiplier())
        # Apply statuses from skill
        if skill:
            self._apply_skill_status(enemy, skill)
        dead = self.statuses.apply_damage(enemy, damage)
        msg = f"{player.name} наносит {damage} урона {enemy.name}"
        if crit:
            msg += " [КРИТ]"
        if self.combo.count > 1:
            msg += f" [Комбо x{self.combo.count}]"
        self.log.append(msg)
        self._trim_log()
        return dead, damage, crit, "hit"

    def player_dodge(self, player):
        """Player attempts to dodge the next incoming attack. Returns dodge chance used."""
        chance = 0.10 + player.attributes.AGI * 0.004
        # Equipment/stats bonus
        return random.random() < chance, chance

    def player_block(self, player):
        """Player blocks. Returns damage multiplier (0.0-1.0) and whether it was a perfect block."""
        base = 0.25 + player.attributes.VIT * 0.003
        equipped_shield = player.equipment.slots.get("shield")
        if equipped_shield:
            base += equipped_shield.get_total_stat("DEFENSE") * 0.01
        # Roll
        rolled = random.random()
        if rolled < base * 0.6:
            return 0.15, True  # perfect block
        elif rolled < base:
            return 0.4, False  # normal block
        return 1.0, False  # no block

    def player_counter(self, player, enemy, incoming_damage):
        """Counterattack after a successful block. Returns damage dealt."""
        chance = 0.10 + player.attributes.STR * 0.003
        if random.random() < chance:
            dmg = int(incoming_damage * 0.8 + player.attributes.STR * 1.5)
            dead = self.statuses.apply_damage(enemy, dmg)
            self.log.append(f"{player.name} контратакует на {dmg} урона!")
            self._trim_log()
            return dmg, dead
        return 0, False

    # ---- Enemy actions ----
    def enemy_attack(self, enemy, player):
        base_damage = 6 + enemy.level * 2.5
        # Enemy unique attacks by type
        dmg_type = "physical"
        if enemy.enemy_type == "shadow":
            dmg_type = "shadow"
        elif enemy.enemy_type == "skeleton":
            dmg_type = "physical"
        elif enemy.enemy_type == "wolf":
            dmg_type = "physical"
        elif enemy.enemy_type == "bandit":
            dmg_type = "physical"
        damage, crit = self._calculate_damage(enemy, player, base_damage, dmg_type)
        # Player dodge
        dodged, _ = self.player_dodge(player)
        if dodged:
            self.log.append(f"{player.name} увернулся от атаки {enemy.name}!")
            self._trim_log()
            return False, 0, True, "dodged"
        # Player block
        mult, perfect = self.player_block(player)
        if mult < 1.0:
            damage = int(damage * mult)
            block_msg = "идеальный блок" if perfect else "блок"
            self.log.append(f"{player.name} использует {block_msg}! Урон снижен.")
            # Counter chance
            cdmg, cdead = self.player_counter(player, enemy, damage)
            if cdmg > 0:
                self.log.append(f"{player.name} контратакует на {cdmg} урона!")
                self._trim_log()
                if cdead:
                    return True, damage, crit, "countered"
                return False, damage, crit, "countered"
            self._trim_log()
            return False, damage, crit, "blocked"
        dead = self.statuses.apply_damage(player, damage)
        msg = f"{enemy.name} наносит {damage} урона {player.name}"
        if crit:
            msg += " [КРИТ]"
        self.log.append(msg)
        self._trim_log()
        return dead, damage, crit, "hit"

    # ---- Damage calculation ----
    def _calculate_damage(self, attacker, defender, base_damage, damage_type="physical", skill=None):
        crit = False
        crit_chance = 0.05
        if hasattr(attacker, 'attributes'):
            crit_chance += attacker.attributes.LUCK * 0.002
        # Skill/gear crit bonus
        if skill:
            crit_chance += skill.get("crit_bonus", 0)
        if random.random() < crit_chance:
            base_damage *= 2.0
            crit = True
        # Resistance from defender
        resistance = 0.0
        info = self.ELEMENTAL_TYPE.get(damage_type, self.ELEMENTAL_TYPE["physical"])
        resist_stat = info["resist_stat"]
        if resist_stat and hasattr(defender, 'attributes'):
            resistance = getattr(defender.attributes, resist_stat) * 0.4
        # Flat defense from armor
        armor_def = 0
        if hasattr(defender, 'equipment'):
            armor_def = defender.equipment.get_total_stats().get("DEFENSE", 0) * 0.5
        final_damage = max(1, int(base_damage - resistance - armor_def))
        return final_damage, crit

    def _dodge_chance(self, target):
        chance = 0.05
        if hasattr(target, 'attributes'):
            chance += target.attributes.AGI * 0.003
        return min(chance, 0.45)

    def _apply_skill_status(self, target, skill):
        dtype = skill.get("damage_type", "physical")
        if dtype == "fire":
            self.statuses.add(target, "burn", duration=4.0, tick_damage=5)
        elif dtype == "ice":
            self.statuses.add(target, "chill", duration=2.0, slow=0.5)
        elif dtype == "poison":
            self.statuses.add(target, "poison", duration=6.0, tick_damage=4)
        elif dtype == "shadow":
            self.statuses.add(target, "shadow_blight", duration=5.0, tick_damage=6)

    def update(self, dt):
        self.combo.update(dt)
        self.effects.update(dt)
        self.statuses.update(dt)
        # Combo decay
        now = time.time()
        if now - self.last_attack_time > self.combo_window:
            self.combo.decay(dt)

    def _trim_log(self):
        if len(self.log) > 30:
            self.log = self.log[-30:]

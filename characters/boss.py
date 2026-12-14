"""Bosses: multi-phase enemies defined in ``data/world.json -> bosses``."""

from characters.enemy import Enemy, EnemyStats, base_damage, base_hp
from localization.localization_manager import loc_text
from story import content


class Boss(Enemy):
    def __init__(self, boss_id, name=None, level=1, data=None, difficulty=1.0):
        data = data if data is not None else (content.boss_data(boss_id) or {})
        super().__init__(boss_id, name or data.get("name", boss_id), level=level,
                         enemy_type=data.get("sprite", "knight"), difficulty=difficulty)
        self.entity_type = "boss"
        self.boss_id = boss_id
        self.boss_data = data
        self.is_boss = True
        self.is_final = bool(data.get("final", False))
        self.stats = EnemyStats(base_hp(self.level) * data.get("hp_mult", 8) * difficulty)
        self.stats.level = self.level
        self.damage = base_damage(self.level) * data.get("dmg_mult", 1.4) * difficulty
        self.defense = self.level * 1.2
        self.damage_type = data.get("dtype", "physical")
        self.speed = 95
        self.attack_range = 90
        self.ranged = False
        self.phase = 1
        self.phases = list(data.get("phases", []))
        self.max_phases = len(self.phases) + 1
        rewards = data.get("rewards", {})
        self.xp_reward = rewards.get("xp", 500)
        self.gold_reward = rewards.get("gold", 200)
        self.rewards = rewards

    @property
    def display_name(self):
        return loc_text(self.name, self.boss_id)

    def phase_name(self):
        if self.phase <= 1 or not self.phases:
            return ""
        return loc_text(self.phases[self.phase - 2].get("name"), "")

    def set_phases(self, thresholds):
        """Compatibility helper: thresholds are HP fractions (0..1)."""
        self.phases = [{"threshold": th, "name": {"en": f"Phase {i + 2}"}} for i, th in enumerate(thresholds)]
        self.max_phases = len(self.phases) + 1

    def check_phase_transition(self):
        """Advance the phase when HP drops below the next threshold. Returns True on change."""
        if self.is_dead() or self.phase > len(self.phases):
            return False
        threshold = self.phases[self.phase - 1].get("threshold", 0.5)
        if self.stats.hp / self.stats.max_hp() <= threshold:
            self.phase += 1
            self.damage *= 1.15
            self.speed *= 1.12
            return True
        return False

    @classmethod
    def create(cls, boss_id, difficulty=1.0):
        data = content.boss_data(boss_id) or {}
        return cls(boss_id, data.get("name", boss_id), level=data.get("level", 10), data=data, difficulty=difficulty)

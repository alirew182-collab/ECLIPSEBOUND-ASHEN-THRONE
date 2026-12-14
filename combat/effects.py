import random


class EffectSystem:
    """Handles active damage-over-time and status effects with ticking."""

    def __init__(self):
        self.active_effects = []
        self.damage_log = []

    def add_effect(self, target, effect):
        self.active_effects.append({"target": target, "effect": effect})

    def update(self, dt):
        expired = []
        for entry in self.active_effects:
            effect = entry["effect"]
            if hasattr(effect, 'update'):
                if effect.update(dt):
                    expired.append(entry)
        for entry in expired:
            self.active_effects.remove(entry)
        return expired

    def apply_damage(self, target, amount, damage_type="physical"):
        if target and getattr(target, 'stats', None):
            dead = target.stats.take_damage(amount)
            self.damage_log.append({"target": target.name, "amount": amount, "type": damage_type})
            return dead
        return False

    def calculate_damage(self, attacker, defender, base_damage, damage_type="physical"):
        crit = False
        crit_chance = 0.05
        if hasattr(attacker, 'attributes'):
            crit_chance += attacker.attributes.LUCK * 0.002
        if random.random() < crit_chance:
            base_damage *= 2.0
            crit = True
        resistance = 0
        if hasattr(defender, 'attributes'):
            resistance = defender.attributes.VIT * 0.5
        final_damage = max(1, int(base_damage - resistance))
        return final_damage, crit

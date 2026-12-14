import time


class StatusEffect:
    """A single status effect with duration and optional tick damage."""

    def __init__(self, effect_id, duration=0.0, tick_damage=0, tick_interval=1.0, slow=0.0, stat_mods=None):
        self.effect_id = effect_id
        self.duration = duration
        self.tick_damage = tick_damage
        self.tick_interval = tick_interval
        self.slow = slow  # movement/attack speed slow factor (0 = none, 1 = full stop)
        self.stat_mods = stat_mods or {}
        self._elapsed = 0.0
        self._tick_accum = 0.0

    def update(self, dt):
        self._elapsed += dt
        self._tick_accum += dt
        if self._elapsed >= self.duration:
            return True  # expired
        return False

    def tick_damage_if_ready(self, dt):
        """Returns tick damage amount if a tick should occur now, else 0."""
        if self.tick_damage <= 0:
            return 0
        self._tick_accum += dt
        if self._tick_accum >= self.tick_interval:
            self._tick_accum = 0.0
            return self.tick_damage
        return 0


class StatusManager:
    """Manages status effects on a single target and applies damage over time."""

    def __init__(self):
        self.effects = {}  # effect_id -> StatusEffect

    def add(self, target, effect_id, duration=0.0, tick_damage=0, tick_interval=1.0, slow=0.0, stat_mods=None):
        self.effects[effect_id] = StatusEffect(
            effect_id, duration=duration, tick_damage=tick_damage,
            tick_interval=tick_interval, slow=slow, stat_mods=stat_mods
        )

    def has(self, effect_id):
        return effect_id in self.effects

    def get(self, effect_id):
        return self.effects.get(effect_id)

    def remove(self, effect_id):
        self.effects.pop(effect_id, None)

    def clear(self, target=None):
        self.effects.clear()

    def update(self, dt):
        expired = []
        for effect_id, effect in list(self.effects.items()):
            if effect.update(dt):
                expired.append(effect_id)
        for effect_id in expired:
            del self.effects[effect_id]
        return expired

    def apply_damage(self, target, amount):
        """Apply direct damage to target's stats. Returns True if target is dead."""
        if target and getattr(target, 'stats', None):
            return target.stats.take_damage(amount)
        return False

    def apply_ticks(self, target):
        """Apply all tick damages to target. Returns total damage dealt and whether target died."""
        total = 0
        dead = False
        for effect in list(self.effects.values()):
            dmg = effect.tick_damage
            if dmg > 0:
                # Simplified: apply once per call; caller controls interval via update tick accumulation handled inside
                if target and getattr(target, 'stats', None):
                    dead = target.stats.take_damage(dmg) or dead
                    total += dmg
        return total, dead

    def get_total_slow(self):
        if not self.effects:
            return 0.0
        return max(e.slow for e in self.effects.values())

    def get_stat_mods(self):
        mods = {}
        for effect in self.effects.values():
            for stat, val in effect.stat_mods.items():
                mods[stat] = mods.get(stat, 0) + val
        return mods

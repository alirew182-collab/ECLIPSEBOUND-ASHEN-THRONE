import time


class ComboSystem:
    """Tracks attack combos and damage multipliers."""

    def __init__(self):
        self.count = 0
        self.multiplier = 1.0
        self.last_hit_time = 0.0
        self.window = 2.0  # seconds before combo resets
        self.max_multiplier = 3.0

    def hit(self, amount=1):
        self.count += amount
        now = time.time()
        self.last_hit_time = now
        # Increase multiplier up to cap
        self.multiplier = min(1.0 + 0.25 * (self.count - 1), self.max_multiplier)

    def get_multiplier(self):
        return self.multiplier

    def reset(self):
        self.count = 0
        self.multiplier = 1.0
        self.last_hit_time = 0.0

    def update(self, dt):
        # Decay multiplier if no hits within window
        now = time.time()
        if self.count > 0 and now - self.last_hit_time > self.window:
            self.count = max(0, self.count - 1)
            self.multiplier = max(1.0, 1.0 + 0.25 * (self.count - 1))
            self.last_hit_time = now

    def decay(self, dt):
        # Gradual decay used by CombatEngine
        now = time.time()
        if self.count > 0 and now - self.last_hit_time > self.window:
            self.reset()

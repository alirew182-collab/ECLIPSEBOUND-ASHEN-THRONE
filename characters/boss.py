from characters.entity import Entity


class Boss(Entity):
    def __init__(self, boss_id, name, level=1):
        super().__init__(boss_id, name, "boss")
        self.level = level
        self.phase = 1
        self.max_phases = 1
        self.phase_hp_thresholds = []
        from characters.stats import Stats
        from characters.attributes import Attributes
        self.stats = Stats(attributes=Attributes(20, 20, 20, 20, 20, 20), level=level)
        self.stats.hp = int(500 + level * 100)
        self.stats.mp = int(100 + level * 20)

    def is_dead(self):
        return self.stats.hp <= 0

    def set_phases(self, thresholds):
        self.max_phases = len(thresholds) + 1
        self.phase_hp_thresholds = thresholds

    def check_phase_transition(self):
        if self.stats is None or self.stats.hp <= 0:
            return False
        for i, threshold in enumerate(self.phase_hp_thresholds):
            if self.stats.hp <= threshold and self.phase <= i + 1:
                self.phase = i + 2
                return True
        return False

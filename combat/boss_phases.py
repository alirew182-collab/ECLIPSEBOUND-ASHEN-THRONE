class BossPhase:
    def __init__(self, phase_id, name, hp_threshold, abilities):
        self.phase_id = phase_id
        self.name = name
        self.hp_threshold = hp_threshold
        self.abilities = abilities

    def should_transition(self, current_hp, max_hp):
        if max_hp <= 0:
            return False
        return (current_hp / max_hp) <= self.hp_threshold


class BossPhaseSystem:
    def __init__(self, boss):
        self.boss = boss
        self.phases = []
        self.current_phase_index = 0

    def add_phase(self, phase):
        self.phases.append(phase)

    def get_current_phase(self):
        if self.phases:
            return self.phases[self.current_phase_index]
        return None

    def check_transition(self):
        if not self.boss.stats:
            return False
        phase = self.get_current_phase()
        if phase and phase.should_transition(self.boss.stats.hp, self.boss.stats.max_hp()):
            self.current_phase_index += 1
            self.boss.phase = self.current_phase_index + 1
            return True
        return False

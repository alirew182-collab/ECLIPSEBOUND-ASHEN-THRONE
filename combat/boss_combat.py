from combat.boss_phases import BossPhase, BossPhaseSystem


class BossCombatManager:
    def __init__(self, boss):
        self.boss = boss
        self.phase_system = BossPhaseSystem(boss)

    def setup_phases(self, phase_configs):
        for config in phase_configs:
            phase = BossPhase(
                phase_id=config.get("id", 0),
                name=config.get("name", "Фаза"),
                hp_threshold=config.get("hp_threshold", 0.5),
                abilities=config.get("abilities", [])
            )
            self.phase_system.add_phase(phase)

    def check_phase_transition(self):
        return self.phase_system.check_transition()

    def get_current_phase(self):
        return self.phase_system.get_current_phase()

class SkillSynergy:
    def __init__(self, synergy_id, name, skill_ids, bonus_description, bonus_stats):
        self.synergy_id = synergy_id
        self.name = name
        self.skill_ids = skill_ids
        self.bonus_description = bonus_description
        self.bonus_stats = bonus_stats
        self.active = False

    def check_active(self, unlocked_skills):
        self.active = all(s in unlocked_skills for s in self.skill_ids)
        return self.active

    def as_dict(self):
        return {
            "synergy_id": self.synergy_id,
            "name": self.name,
            "active": self.active
        }


class SynergySystem:
    def __init__(self):
        self.synergies = {}
        self._init_default_synergies()

    def _init_default_synergies(self):
        self.synergies["fire_combo"] = SkillSynergy(
            "fire_combo", "Гнев Огня", ["mage_fireball"],
            "Увеличивает урон огня на 25%", {"FIRE_DMG": 25}
        )
        self.synergies["shadow_dance"] = SkillSynergy(
            "shadow_dance", "Танец Теней", ["assassin_backstab"],
            "Увеличивает шанс крита из укрытия на 30%", {"CRIT": 30}
        )

    def check_all(self, unlocked_skill_ids):
        for syn in self.synergies.values():
            syn.check_active(unlocked_skill_ids)

    def get_active_bonuses(self):
        total = {}
        for syn in self.synergies.values():
            if syn.active:
                for stat, val in syn.bonus_stats.items():
                    total[stat] = total.get(stat, 0) + val
        return total

    def as_dict(self):
        return {sid: s.as_dict() for sid, s in self.synergies.items()}

    @classmethod
    def from_dict(cls, data):
        ss = cls()
        for sid, sdata in data.items():
            if sid in ss.synergies:
                ss.synergies[sid].active = sdata.get("active", False)
        return ss

from localization.localization_manager import loc_text

AWAKENINGS = {
    1: {"name": {"en": "First Awakening", "ru": "Первое пробуждение"}, "level_req": 25},
    2: {"name": {"en": "Second Awakening", "ru": "Второе пробуждение"}, "level_req": 50},
    3: {"name": {"en": "Third Awakening", "ru": "Третье пробуждение"}, "level_req": 75},
}


class AwakeningSystem:
    """Passive power spikes unlocked automatically at levels 25 / 50 / 75."""

    def __init__(self):
        self.is_awakened = False
        self.awakening_level = 0
        self.awakening_skills = {}
        self.quest_requirements = AWAKENINGS

    def next_requirement(self):
        return self.quest_requirements.get(self.awakening_level + 1)

    def can_awaken(self, level):
        req = self.next_requirement()
        return bool(req) and level >= req["level_req"]

    def awaken(self, level):
        if self.can_awaken(level):
            self.awakening_level += 1
            self.is_awakened = True
            return True
        return False

    def current_name(self):
        data = self.quest_requirements.get(self.awakening_level)
        return loc_text(data["name"]) if data else ""

    def get_awakening_bonus(self):
        return {"ALL_DMG": self.awakening_level * 10, "CRIT": self.awakening_level * 5,
                "HP": self.awakening_level * 50}

    def as_dict(self):
        return {"is_awakened": self.is_awakened, "awakening_level": self.awakening_level,
                "awakening_skills": self.awakening_skills}

    @classmethod
    def from_dict(cls, data):
        aw = cls()
        data = data or {}
        aw.awakening_level = int(data.get("awakening_level", 0))
        aw.is_awakened = aw.awakening_level > 0
        aw.awakening_skills = data.get("awakening_skills", {})
        return aw

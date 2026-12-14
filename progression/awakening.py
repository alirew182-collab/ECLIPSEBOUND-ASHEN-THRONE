class AwakeningSystem:
    def __init__(self):
        self.is_awakened = False
        self.awakening_level = 0
        self.awakening_skills = {}
        self.quest_requirements = {
            1: {"name": "Пробуждение Первое", "level_req": 50, "quest": "Тень Эклипса"},
            2: {"name": "Пробуждение Второе", "level_req": 75, "quest": "Пламя Бездны"},
            3: {"name": "Пробуждение Третье", "level_req": 100, "quest": "Судьба Ашара"},
        }

    def can_awaken(self, level):
        req = self.quest_requirements.get(self.awakening_level + 1)
        if not req:
            return False
        return level >= req["level_req"]

    def awaken(self, level):
        if self.can_awaken(level):
            self.awakening_level += 1
            self.is_awakened = self.awakening_level > 0
            return True
        return False

    def get_awakening_bonus(self):
        return {"ALL_DMG": self.awakening_level * 10, "CRIT": self.awakening_level * 5}

    def as_dict(self):
        return {
            "is_awakened": self.is_awakened,
            "awakening_level": self.awakening_level,
            "awakening_skills": self.awakening_skills
        }

    @classmethod
    def from_dict(cls, data):
        aw = cls()
        aw.is_awakened = data.get("is_awakened", False)
        aw.awakening_level = data.get("awakening_level", 0)
        aw.awakening_skills = data.get("awakening_skills", {})
        return aw

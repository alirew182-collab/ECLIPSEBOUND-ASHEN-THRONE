class Achievement:
    def __init__(self, ach_id, name, description, requirement, reward=None, hidden=False):
        self.ach_id = ach_id
        self.name = name
        self.description = description
        self.requirement = requirement  # dict of conditions
        self.reward = reward or {}
        self.hidden = hidden
        self.unlocked = False
        self.progress = 0

    def check(self, player, game_stats):
        if self.unlocked:
            return True
        # Check requirements
        for key, val in self.requirement.items():
            if key == "level":
                if player.stats.level < val:
                    return False
            elif key == "gold":
                if player.gold < val:
                    return False
        self.unlocked = True
        return True

    def as_dict(self):
        return {
            "ach_id": self.ach_id,
            "name": self.name,
            "description": self.description,
            "requirement": self.requirement,
            "reward": self.reward,
            "hidden": self.hidden,
            "unlocked": self.unlocked,
            "progress": self.progress
        }

    @classmethod
    def from_dict(cls, data):
        ach = cls(
            ach_id=data["ach_id"],
            name=data["name"],
            description=data["description"],
            requirement=data["requirement"],
            reward=data.get("reward"),
            hidden=data.get("hidden", False)
        )
        ach.unlocked = data.get("unlocked", False)
        ach.progress = data.get("progress", 0)
        return ach


class AchievementsSystem:
    def __init__(self):
        self.achievements = {}
        self._init_default_achievements()

    def _init_default_achievements(self):
        defaults = [
            {"id": "first_steps", "name": "Первые шаги", "desc": "Достигните 2 уровня", "req": {"level": 2}, "hidden": False},
            {"id": "seasoned", "name": "Опытный", "desc": "Достигните 50 уровня", "req": {"level": 50}, "hidden": False},
            {"id": "legendary_hero", "name": "Легендарный герой", "desc": "Достигните 100 уровня", "req": {"level": 100}, "hidden": False},
            {"id": "rich", "name": "Богач", "desc": "Накопите 10000 золота", "req": {"gold": 10000}, "hidden": False},
            {"id": "secret_hero", "name": "Тайный герой", "desc": "Разблокируйте скрытый класс", "req": {"hidden_class": True}, "hidden": True},
        ]
        for d in defaults:
            self.achievements[d["id"]] = Achievement(
                ach_id=d["id"], name=d["name"], description=d["desc"],
                requirement=d["req"], hidden=d.get("hidden", False)
            )

    def unlock(self, ach_id, player=None, game_stats=None):
        if ach_id in self.achievements:
            ach = self.achievements[ach_id]
            if not ach.unlocked:
                if ach.check(player, game_stats):
                    return True
        return False

    def get_unlocked(self):
        return [a for a in self.achievements.values() if a.unlocked]

    def get_hidden_unlocked(self):
        return [a for a in self.get_unlocked() if a.hidden]

    def as_dict(self):
        return {aid: a.as_dict() for aid, a in self.achievements.items()}

    @classmethod
    def from_dict(cls, data):
        asys = cls()
        for aid, adata in data.items():
            if aid in asys.achievements:
                asys.achievements[aid] = Achievement.from_dict(adata)
        return asys

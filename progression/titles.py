class TitlesSystem:
    def __init__(self):
        self.titles = {}
        self.equipped_title = None
        self.title_definitions = {
            "Novice": {"desc": "Начало пути", "requirement": {"level": 1}},
            "Veteran": {"desc": "Опытный воин", "requirement": {"level": 50}},
            "Master": {"desc": "Мастер своего дела", "requirement": {"level": 100}},
            "Dragon Slayer": {"desc": "Убил дракона", "requirement": {"boss_kills": 1}},
            "Tower Conqueror": {"desc": "Покоритель башни", "requirement": {"tower_floors": 10}},
        }

    def unlock(self, title_id, player):
        if title_id in self.titles:
            return False  # already unlocked
        if title_id in self.title_definitions:
            req = self.title_definitions[title_id]["requirement"]
            if self._check_requirement(req, player):
                self.titles[title_id] = {"unlocked": True}
                return True
        return False

    def _check_requirement(self, req, player):
        if "level" in req and player.stats.level < req["level"]:
            return False
        if "boss_kills" in req:
            # Would check boss kill count
            pass
        if "tower_floors" in req:
            # Would check tower progress
            pass
        return True

    def equip(self, title_id):
        if title_id in self.titles:
            self.equipped_title = title_id
            return True
        return False

    def get_title_bonus(self, title_id):
        bonuses = {
            "Novice": {"EXP": 5},
            "Veteran": {"EXP": 10, "ALL_ATTR": 2},
            "Master": {"EXP": 20, "ALL_ATTR": 5},
        }
        return bonuses.get(title_id, {})

    def as_dict(self):
        return {"titles": self.titles, "equipped": self.equipped_title}

    @classmethod
    def from_dict(cls, data):
        ts = cls()
        ts.titles = data.get("titles", {})
        ts.equipped_title = data.get("equipped")
        return ts

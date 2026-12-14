"""Titles: unlocked by milestones, one can be equipped for a small bonus."""

from localization.localization_manager import loc_text

TITLE_DEFINITIONS = {
    "Novice": {"name": {"en": "Novice", "ru": "Новичок"}, "requirement": {"level": 1},
               "bonus": {"EXP": 5}},
    "Veteran": {"name": {"en": "Veteran", "ru": "Ветеран"}, "requirement": {"level": 25},
                "bonus": {"EXP": 10, "ALL_ATTR": 2}},
    "Master": {"name": {"en": "Master", "ru": "Мастер"}, "requirement": {"level": 50},
               "bonus": {"EXP": 20, "ALL_ATTR": 5}},
    "Dragon Slayer": {"name": {"en": "Boss Slayer", "ru": "Убийца чудовищ"}, "requirement": {"boss_kills": 1},
                      "bonus": {"ALL_DMG": 5}},
    "Tower Conqueror": {"name": {"en": "Tower Conqueror", "ru": "Покоритель Башни"},
                        "requirement": {"tower_floors": 10}, "bonus": {"DEFENSE": 10}},
    "Cult Breaker": {"name": {"en": "Cult Breaker", "ru": "Сокрушитель культа"},
                     "requirement": {"flag": "cult_eradicated"}, "bonus": {"RESIST_ALL": 8}},
}


class TitlesSystem:
    def __init__(self):
        self.titles = {}
        self.equipped_title = None
        self.title_definitions = TITLE_DEFINITIONS

    @staticmethod
    def display_name(title_id):
        data = TITLE_DEFINITIONS.get(title_id)
        return loc_text(data["name"], title_id) if data else str(title_id)

    def unlock(self, title_id, player):
        """Unlock when the requirement is met; returns True only on a new unlock."""
        if title_id in self.titles or title_id not in self.title_definitions:
            return False
        if self._check_requirement(self.title_definitions[title_id]["requirement"], player):
            self.titles[title_id] = {"unlocked": True}
            return True
        return False

    @staticmethod
    def _check_requirement(req, player):
        stats = player.game_stats() if hasattr(player, "game_stats") else {}
        if "level" in req and player.stats.level < req["level"]:
            return False
        if "boss_kills" in req and stats.get("boss_kills", 0) < req["boss_kills"]:
            return False
        if "tower_floors" in req and stats.get("tower_floors", 0) < req["tower_floors"]:
            return False
        if "flag" in req and not player.story_flags.has_flag(req["flag"]):
            return False
        return True

    def equip(self, title_id):
        if title_id is None or title_id in self.titles:
            self.equipped_title = title_id
            return True
        return False

    def unlocked_ids(self):
        return [tid for tid in self.title_definitions if tid in self.titles]

    def get_title_bonus(self, title_id):
        data = self.title_definitions.get(title_id)
        return dict(data["bonus"]) if data else {}

    def as_dict(self):
        return {"titles": self.titles, "equipped": self.equipped_title}

    @classmethod
    def from_dict(cls, data):
        ts = cls()
        ts.titles = {k: v for k, v in (data or {}).get("titles", {}).items() if k in TITLE_DEFINITIONS}
        equipped = (data or {}).get("equipped")
        ts.equipped_title = equipped if equipped in ts.titles else None
        return ts

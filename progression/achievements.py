"""Achievements with real, checkable requirements.

Supported requirement keys (all must be satisfied):
``level``, ``gold``, ``kills``, ``boss_kills``, ``tower_floors``, ``hidden_class``,
``endings_seen``, ``playthroughs``. Unknown keys never unlock an achievement.
"""

from localization.localization_manager import loc_text

DEFINITIONS = [
    {"id": "first_steps", "name": {"en": "First Steps", "ru": "Первые шаги"},
     "desc": {"en": "Reach level 2.", "ru": "Достигните 2 уровня."}, "req": {"level": 2}, "reward": {"gold": 50}},
    {"id": "seasoned", "name": {"en": "Seasoned Hunter", "ru": "Опытный охотник"},
     "desc": {"en": "Reach level 25.", "ru": "Достигните 25 уровня."}, "req": {"level": 25}, "reward": {"gold": 1000}},
    {"id": "legendary_hero", "name": {"en": "Legendary Hero", "ru": "Легендарный герой"},
     "desc": {"en": "Reach level 50.", "ru": "Достигните 50 уровня."}, "req": {"level": 50}, "reward": {"gold": 5000}},
    {"id": "slayer", "name": {"en": "Slayer", "ru": "Истребитель"},
     "desc": {"en": "Defeat 100 enemies.", "ru": "Победите 100 врагов."}, "req": {"kills": 100}, "reward": {"gold": 300}},
    {"id": "boss_hunter", "name": {"en": "Boss Hunter", "ru": "Охотник на боссов"},
     "desc": {"en": "Defeat 3 bosses.", "ru": "Победите 3 боссов."}, "req": {"boss_kills": 3}, "reward": {"gold": 2000}},
    {"id": "rich", "name": {"en": "Wealthy", "ru": "Богач"},
     "desc": {"en": "Hold 5000 gold.", "ru": "Накопите 5000 золота."}, "req": {"gold": 5000}, "reward": {}},
    {"id": "tower_climber", "name": {"en": "Tower Climber", "ru": "Покоритель этажей"},
     "desc": {"en": "Clear 10 floors of the Tower of Trials.", "ru": "Пройдите 10 этажей Башни Испытаний."},
     "req": {"tower_floors": 10}, "reward": {"gold": 800}},
    {"id": "tower_master", "name": {"en": "Master of the Tower", "ru": "Владыка Башни"},
     "desc": {"en": "Clear all 30 floors.", "ru": "Пройдите все 30 этажей."}, "req": {"tower_floors": 30},
     "reward": {"gold": 5000}},
    {"id": "secret_hero", "name": {"en": "Hidden Path", "ru": "Скрытый путь"},
     "desc": {"en": "Unlock a hidden class.", "ru": "Откройте скрытый класс."}, "req": {"hidden_class": True},
     "reward": {}, "hidden": True},
    {"id": "witness", "name": {"en": "Witness of the Cycle", "ru": "Свидетель цикла"},
     "desc": {"en": "See an ending.", "ru": "Увидьте концовку."}, "req": {"endings_seen": 1}, "reward": {}},
]


class Achievement:
    def __init__(self, ach_id, name, description, requirement, reward=None, hidden=False):
        self.ach_id = ach_id
        self.name = name
        self.description = description
        self.requirement = requirement
        self.reward = reward or {}
        self.hidden = hidden
        self.unlocked = False
        self.progress = 0

    @property
    def display_name(self):
        return loc_text(self.name, self.ach_id)

    @property
    def text(self):
        return loc_text(self.description, "")

    @staticmethod
    def _value(key, player, stats):
        if key == "level":
            return player.stats.level
        if key == "gold":
            return player.gold
        return (stats or {}).get(key)

    def requirements_met(self, player, game_stats):
        if player is None:
            return False
        for key, need in self.requirement.items():
            have = self._value(key, player, game_stats)
            if have is None:
                return False
            if isinstance(need, bool):
                if bool(have) != need:
                    return False
            elif have < need:
                return False
        return True

    def check(self, player, game_stats):
        """Unlock if the requirements are met. Returns True if (now) unlocked."""
        if self.unlocked:
            return True
        if self.requirements_met(player, game_stats):
            self.unlocked = True
        return self.unlocked

    def as_dict(self):
        return {"ach_id": self.ach_id, "unlocked": self.unlocked, "progress": self.progress}


class AchievementsSystem:
    def __init__(self):
        self.achievements = {}
        for d in DEFINITIONS:
            self.achievements[d["id"]] = Achievement(d["id"], d["name"], d["desc"], d["req"],
                                                     d.get("reward"), d.get("hidden", False))

    def unlock(self, ach_id, player=None, game_stats=None):
        """Try to unlock ``ach_id``; returns True only when it becomes unlocked now."""
        ach = self.achievements.get(ach_id)
        if ach is None or ach.unlocked:
            return False
        if ach.check(player, game_stats):
            if player is not None:
                player.gold += ach.reward.get("gold", 0)
            return True
        return False

    def check_all(self, player, game_stats):
        return [aid for aid in self.achievements if self.unlock(aid, player, game_stats)]

    def get_unlocked(self):
        return [a for a in self.achievements.values() if a.unlocked]

    def get_hidden_unlocked(self):
        return [a for a in self.get_unlocked() if a.hidden]

    def as_dict(self):
        return {aid: a.as_dict() for aid, a in self.achievements.items()}

    @classmethod
    def from_dict(cls, data):
        asys = cls()
        for aid, adata in (data or {}).items():
            if aid in asys.achievements and isinstance(adata, dict):
                asys.achievements[aid].unlocked = bool(adata.get("unlocked", False))
                asys.achievements[aid].progress = adata.get("progress", 0)
        return asys

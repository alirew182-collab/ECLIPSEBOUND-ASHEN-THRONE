"""Achievements with real, checkable requirements.

Supported requirement keys (all must be satisfied):
``level``, ``gold``, ``kills``, ``boss_kills``, ``tower_floors``, ``hidden_class``,
``endings_seen``, ``playthroughs``, and since 0.12 ``numbers``, ``seals``, ``stars``,
``daily_streak``, ``borrowed_skills``. Unknown keys never unlock an achievement.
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
     "desc": {"en": "Clear all 100 floors.", "ru": "Пройдите все 100 этажей."}, "req": {"tower_floors": 100},
     "reward": {"gold": 20000}},
    {"id": "first_number", "name": {"en": "The First Number", "ru": "Первое Число"},
     "desc": {"en": "Forge a Number with a Stratum Seal.", "ru": "Выкуйте Число с Печатью яруса."},
     "req": {"numbers": 1}, "reward": {"gold": 1500}},
    {"id": "all_numbers", "name": {"en": "Ten Numbers", "ru": "Десять Чисел"},
     "desc": {"en": "Forge all ten Numbers.", "ru": "Выкуйте все десять Чисел."}, "req": {"numbers": 10},
     "reward": {"gold": 30000}, "hidden": True},
    {"id": "seal_keeper", "name": {"en": "Seal Keeper", "ru": "Хранитель Печатей"},
     "desc": {"en": "Find five Stratum Seals.", "ru": "Найдите пять Печатей ярусов."}, "req": {"seals": 5},
     "reward": {"gold": 4000}},
    {"id": "all_seals", "name": {"en": "Every Seal", "ru": "Все Печати"},
     "desc": {"en": "Find all ten Stratum Seals.", "ru": "Найдите все десять Печатей."}, "req": {"seals": 10},
     "reward": {"gold": 10000}, "hidden": True},
    {"id": "starlit", "name": {"en": "Starlit Stair", "ru": "Звёздная лестница"},
     "desc": {"en": "Earn 100 floor stars.", "ru": "Получите 100 звёзд этажей."}, "req": {"stars": 100},
     "reward": {"gold": 5000}},
    {"id": "perfect_tower", "name": {"en": "Three Hundred Stars", "ru": "Триста звёзд"},
     "desc": {"en": "Earn every star of the Tower.", "ru": "Получите все звёзды Башни."}, "req": {"stars": 300},
     "reward": {"gold": 50000}, "hidden": True},
    {"id": "daily_week", "name": {"en": "Seven Days Up", "ru": "Семь дней подряд"},
     "desc": {"en": "Clear the daily trial seven days in a row.", "ru": "Пройдите испытание дня семь дней подряд."},
     "req": {"daily_streak": 7}, "reward": {"gold": 3000}},
    {"id": "endless_120", "name": {"en": "Past the Margin", "ru": "За полями листа"},
     "desc": {"en": "Clear floor 120 of the Endless Stair.", "ru": "Пройдите 120-й этаж Бесконечной лестницы."},
     "req": {"endless_best": 120}, "reward": {"gold": 15000}, "hidden": True},
    {"id": "borrowed_arts", "name": {"en": "Borrowed Arts", "ru": "Чужие искусства"},
     "desc": {"en": "Know four skills of classes that are not yours.", "ru": "Владейте четырьмя умениями чужих классов."},
     "req": {"borrowed_skills": 4}, "reward": {"gold": 1000}},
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
        if key in ("numbers", "seals", "stars"):
            from story import director
            return director._number(player, key)
        if key == "daily_streak" and hasattr(player, "ranking"):
            from tower import daily
            best, run, prev = 0, 0, None
            import datetime
            for day in sorted(player.ranking.daily):
                d = datetime.date.fromisoformat(day)
                run = run + 1 if prev is not None and (d - prev).days == 1 else 1
                best, prev = max(best, run), d
            return max(best, daily.streak(player))
        if key == "endless_best" and hasattr(player, "ranking"):
            return player.ranking.endless_best
        if key == "borrowed_skills" and hasattr(player, "skill_tree"):
            from progression import techniques
            borrowed = set(techniques.borrowed_classes(player))
            return sum(1 for n in player.skill_tree.get_unlocked() if n.skill_class in borrowed and n.level >= 1
                       and n.skill_class != player.class_name)
        if key == "tower_floors" and stats is not None and "tower_floors" not in stats and hasattr(player, "tower"):
            return len(player.tower.completed_floors)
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

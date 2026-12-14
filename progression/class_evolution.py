import random


class ClassEvolutionSystem:
    """Manages class evolution (base -> advanced -> hidden), secondary specializations."""

    # Base class -> advanced class evolution paths (level req, stat req, description)
    EVOLUTION_PATHS = {
        "Warrior": [
            {"to": "Berserker", "level": 30, "req_stats": {"STR": 40}, "desc": "Путь ярости и разрушения."},
            {"to": "Paladin", "level": 30, "req_stats": {"VIT": 35, "WIS": 30}, "desc": "Путь священного защитника."},
            {"to": "Spellblade", "level": 30, "req_stats": {"STR": 30, "INT": 30}, "desc": "Путь стали и магии."},
        ],
        "Knight": [
            {"to": "Paladin", "level": 30, "req_stats": {"VIT": 40, "WIS": 35}, "desc": "Священный рыцарь."},
        ],
        "Assassin": [
            {"to": "Shadow Hunter", "level": 30, "req_stats": {"AGI": 45, "LUCK": 30}, "desc": "Охотник за тенями."},
        ],
        "Mage": [
            {"to": "Arcane Sovereign", "level": 30, "req_stats": {"INT": 45, "WIS": 35}, "desc": "Властелин арканы."},
        ],
        "Necromancer": [
            {"to": "Arcane Sovereign", "level": 30, "req_stats": {"INT": 40, "WIS": 40}, "desc": "Маг смерти и арканы."},
        ],
        "Summoner": [
            {"to": "Arcane Sovereign", "level": 30, "req_stats": {"INT": 40, "WIS": 35}, "desc": "Повелитель существ."},
        ],
        "Ranger": [
            {"to": "Shadow Hunter", "level": 30, "req_stats": {"AGI": 40, "LUCK": 30}, "desc": "Теневой стрелок."},
        ],
    }

    # Hidden classes (unlocked via rare conditions)
    HIDDEN_CLASSES = {
        "Blood Reaper": {"level_req": 60, "req_stats": {"STR": 50, "VIT": 40}, "desc": "Класс крови и смерти."},
        "Void Walker": {"level_req": 70, "req_stats": {"INT": 55, "AGI": 45}, "desc": "Ходок Пустоты."},
        "Celestial Paladin": {"level_req": 80, "req_stats": {"STR": 45, "WIS": 55}, "desc": "Небесный воздаятель."},
        "Arcane Archmage": {"level_req": 90, "req_stats": {"INT": 60, "WIS": 50}, "desc": "Верховный маг арканы."},
    }

    def __init__(self):
        self.evolved_class = None
        self.secondary_class = None
        self.hidden_class_unlocked = []
        self.evolution_history = []

    def available_evolutions(self, base_class, player):
        paths = self.EVOLUTION_PATHS.get(base_class, [])
        available = []
        for path in paths:
            if player.stats.level >= path["level"]:
                stats_ok = all(getattr(player.attributes, k, 0) >= v for k, v in path["req_stats"].items())
                available.append({**path, "stats_ok": stats_ok})
        return available

    def evolve(self, target_class, player):
        """Evolve to an advanced class. Returns True on success."""
        paths = self.EVOLUTION_PATHS.get(player.class_name, [])
        path = next((p for p in paths if p["to"] == target_class), None)
        if not path:
            return False, "Недопустимая эволюция для этого класса."
        if player.stats.level < path["level"]:
            return False, f"Требуется уровень {path['level']}."
        if not all(getattr(player.attributes, k, 0) >= v for k, v in path["req_stats"].items()):
            return False, "Недостаточно характеристик для эволюции."
        old = player.class_name
        player.class_name = target_class
        self.evolved_class = target_class
        self.evolution_history.append({"from": old, "to": target_class, "level": player.stats.level})
        return True, f"Класс эволюционировал: {old} -> {target_class}!"

    def set_secondary_class(self, class_name, player):
        """Set a secondary specialization (dual class)."""
        allowed = ["Warrior", "Knight", "Assassin", "Mage", "Necromancer", "Summoner",
                   "Ranger", "Paladin", "Berserker", "Spellblade", "Shadow Hunter", "Arcane Sovereign"]
        if class_name not in allowed:
            return False, "Недопустимая вторичная специализация."
        if player.stats.level < 40:
            return False, "Требуется 40 уровень для второй специализации."
        self.secondary_class = class_name
        player.secondary_class = class_name
        return True, f"Вторая специализация: {class_name}."

    def try_unlock_hidden(self, player):
        """Attempt to unlock a hidden class based on rare conditions."""
        unlocked = []
        for cls_id, data in self.HIDDEN_CLASSES.items():
            if cls_id in self.hidden_class_unlocked:
                continue
            if player.stats.level >= data["level_req"]:
                if all(getattr(player.attributes, k, 0) >= v for k, v in data["req_stats"].items()):
                    self.hidden_class_unlocked.append(cls_id)
                    unlocked.append(cls_id)
        return unlocked

    def get_class_bonus(self, class_name):
        """Return passive bonus for a class (advanced/hidden)."""
        bonuses = {
            "Berserker": {"BERSERK_DMG": 20},
            "Paladin": {"HOLY_DMG": 15, "DEFENSE": 10},
            "Spellblade": {"SPELL_DMG": 15, "ATTACK": 10},
            "Shadow Hunter": {"SHADOW_DMG": 20, "CRIT": 10},
            "Arcane Sovereign": {"ARCANE_DMG": 25, "ALL_ATTR": 5},
            "Blood Reaper": {"LIFESTEAL": 15, "DARK_DMG": 20},
            "Void Walker": {"VOID_DMG": 25, "AGI": 8},
            "Celestial Paladin": {"HOLY_DMG": 30, "WIS": 8},
            "Arcane Archmage": {"ARCANE_DMG": 35, "INT": 10},
        }
        return bonuses.get(class_name, {})

    def as_dict(self):
        return {
            "evolved_class": self.evolved_class,
            "secondary_class": self.secondary_class,
            "hidden_class_unlocked": self.hidden_class_unlocked,
            "evolution_history": self.evolution_history,
        }

    @classmethod
    def from_dict(cls, data):
        ces = cls()
        ces.evolved_class = data.get("evolved_class")
        ces.secondary_class = data.get("secondary_class")
        ces.hidden_class_unlocked = data.get("hidden_class_unlocked", [])
        ces.evolution_history = data.get("evolution_history", [])
        return ces


class TowerSystem:
    """Tower of Trials - escalating floors with rewards."""

    def __init__(self):
        self.current_floor = 1
        self.max_floor_reached = 1
        self.completed_floors = []
        self.floor_rewards = {}

    def floor_enemy_level(self, floor):
        return 10 + (floor - 1) * 5

    def complete_floor(self, floor, player):
        if floor in self.completed_floors:
            return False, "Этаж уже пройден."
        self.completed_floors.append(floor)
        self.max_floor_reached = max(self.max_floor_reached, floor)
        self.current_floor = max(self.current_floor, floor + 1)
        xp = 100 + floor * 50
        gold = 50 + floor * 25
        player.add_xp(xp)
        player.gold += gold
        reward = {"xp": xp, "gold": gold, "item": None}
        self.floor_rewards[floor] = reward
        return True, reward

    def as_dict(self):
        return {
            "current_floor": self.current_floor,
            "max_floor_reached": self.max_floor_reached,
            "completed_floors": self.completed_floors,
            "floor_rewards": self.floor_rewards,
        }

    @classmethod
    def from_dict(cls, data):
        ts = cls()
        ts.current_floor = data.get("current_floor", 1)
        ts.max_floor_reached = data.get("max_floor_reached", 1)
        ts.completed_floors = data.get("completed_floors", [])
        ts.floor_rewards = {int(k): v for k, v in data.get("floor_rewards", {}).items()}
        return ts

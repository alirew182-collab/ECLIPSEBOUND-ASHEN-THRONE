"""Class evolution (base -> advanced), hidden aspects and the Tower of Trials."""

from localization.localization_manager import loc_text

EVOLUTION_LEVEL = 20
SECONDARY_LEVEL = 30
TOWER_FLOORS = 100  # data/tower/floors.json; tests check the two agree


class ClassEvolutionSystem:
    """Manages class evolution (base -> advanced), secondary specialisation and hidden aspects."""

    EVOLUTION_PATHS = {
        "Warrior": [
            {"to": "Berserker", "level": EVOLUTION_LEVEL, "req_stats": {"STR": 35},
             "desc": {"en": "The path of fury and ruin.", "ru": "Путь ярости и разрушения."}},
            {"to": "Paladin", "level": EVOLUTION_LEVEL, "req_stats": {"VIT": 30, "WIS": 20},
             "desc": {"en": "The path of the holy guardian.", "ru": "Путь священного защитника."}},
            {"to": "Spellblade", "level": EVOLUTION_LEVEL, "req_stats": {"STR": 25, "INT": 25},
             "desc": {"en": "The path of steel and sorcery.", "ru": "Путь стали и магии."}},
        ],
        "Knight": [
            {"to": "Paladin", "level": EVOLUTION_LEVEL, "req_stats": {"VIT": 30, "WIS": 22},
             "desc": {"en": "A knight blessed by the Dawn.", "ru": "Рыцарь, благословлённый Рассветом."}},
        ],
        "Assassin": [
            {"to": "Shadow Hunter", "level": EVOLUTION_LEVEL, "req_stats": {"AGI": 35, "LUCK": 20},
             "desc": {"en": "A hunter of shadows.", "ru": "Охотник за тенями."}},
        ],
        "Mage": [
            {"to": "Arcane Sovereign", "level": EVOLUTION_LEVEL, "req_stats": {"INT": 35, "WIS": 22},
             "desc": {"en": "Ruler of the arcane.", "ru": "Властелин арканы."}},
        ],
        "Necromancer": [
            {"to": "Arcane Sovereign", "level": EVOLUTION_LEVEL, "req_stats": {"INT": 32, "WIS": 25},
             "desc": {"en": "Death bent to the arcane.", "ru": "Смерть, подчинённая аркане."}},
        ],
        "Summoner": [
            {"to": "Arcane Sovereign", "level": EVOLUTION_LEVEL, "req_stats": {"INT": 32, "WIS": 25},
             "desc": {"en": "Master of bound spirits.", "ru": "Повелитель связанных духов."}},
        ],
        "Ranger": [
            {"to": "Shadow Hunter", "level": EVOLUTION_LEVEL, "req_stats": {"AGI": 35, "LUCK": 20},
             "desc": {"en": "An archer of the night.", "ru": "Теневой стрелок."}},
        ],
    }

    HIDDEN_CLASSES = {
        "Blood Reaper": {"level_req": 35, "req_stats": {"STR": 45, "VIT": 35},
                         "name": {"en": "Blood Reaper", "ru": "Кровавый жнец"}},
        "Void Walker": {"level_req": 40, "req_stats": {"INT": 45, "AGI": 35},
                        "name": {"en": "Void Walker", "ru": "Странник Пустоты"}},
        "Celestial Paladin": {"level_req": 45, "req_stats": {"STR": 40, "WIS": 45},
                              "name": {"en": "Celestial Paladin", "ru": "Небесный паладин"}},
        "Arcane Archmage": {"level_req": 50, "req_stats": {"INT": 55, "WIS": 45},
                            "name": {"en": "Arcane Archmage", "ru": "Верховный архимаг"}},
    }

    CLASS_BONUSES = {
        "Berserker": {"ATTACK": 15, "ALL_DMG": 10},
        "Paladin": {"DEFENSE": 12, "HP": 60},
        "Spellblade": {"ATTACK": 10, "MP": 40},
        "Shadow Hunter": {"CRIT": 10, "ALL_DMG": 8},
        "Arcane Sovereign": {"ALL_ATTR": 5, "MP": 60},
        "Blood Reaper": {"LIFESTEAL": 8, "ALL_DMG": 15},
        "Void Walker": {"AGI": 8, "ALL_DMG": 12},
        "Celestial Paladin": {"WIS": 8, "RESIST_ALL": 10, "HP": 80},
        "Arcane Archmage": {"INT": 10, "MP": 80},
    }

    def __init__(self):
        self.evolved_class = None
        self.secondary_class = None
        self.hidden_class_unlocked = []
        self.active_hidden = None
        self.evolution_history = []

    @staticmethod
    def _stats_ok(player, req):
        return all(player.attributes.get(k) >= v for k, v in req.items())

    def available_evolutions(self, base_class, player):
        """All paths for ``base_class`` with flags ``level_ok`` / ``stats_ok``."""
        if self.evolved_class:
            return []
        result = []
        for path in self.EVOLUTION_PATHS.get(base_class, []):
            result.append({**path, "level_ok": player.stats.level >= path["level"],
                           "stats_ok": self._stats_ok(player, path["req_stats"]),
                           "text": loc_text(path["desc"], "")})
        return result

    def evolve(self, target_class, player):
        """Evolve to an advanced class. Returns ``(ok, message_key)``."""
        if self.evolved_class:
            return False, "evolution.already"
        paths = self.EVOLUTION_PATHS.get(player.class_name, [])
        path = next((p for p in paths if p["to"] == target_class), None)
        if not path:
            return False, "evolution.invalid"
        if player.stats.level < path["level"]:
            return False, "evolution.level"
        if not self._stats_ok(player, path["req_stats"]):
            return False, "evolution.stats"
        old = player.class_name
        player.class_name = target_class
        self.evolved_class = target_class
        self.evolution_history.append({"from": old, "to": target_class, "level": player.stats.level})
        return True, "evolution.done"

    def set_secondary_class(self, class_name, player):
        allowed = ["Warrior", "Knight", "Assassin", "Mage", "Necromancer", "Summoner", "Ranger"]
        if class_name not in allowed or class_name == player.base_class:
            return False, "evolution.invalid"
        if player.stats.level < SECONDARY_LEVEL:
            return False, "evolution.level"
        self.secondary_class = class_name
        player.secondary_class = class_name
        return True, "evolution.secondary_done"

    def try_unlock_hidden(self, player):
        unlocked = []
        for cls_id, data in self.HIDDEN_CLASSES.items():
            if cls_id in self.hidden_class_unlocked:
                continue
            if player.stats.level >= data["level_req"] and self._stats_ok(player, data["req_stats"]):
                self.hidden_class_unlocked.append(cls_id)
                unlocked.append(cls_id)
        return unlocked

    def set_hidden_aspect(self, cls_id):
        if cls_id is None or cls_id in self.hidden_class_unlocked:
            self.active_hidden = cls_id
            return True
        return False

    def hidden_name(self, cls_id):
        data = self.HIDDEN_CLASSES.get(cls_id)
        return loc_text(data["name"], cls_id) if data else str(cls_id)

    def get_class_bonus(self, class_name):
        return dict(self.CLASS_BONUSES.get(class_name, {}))

    def total_bonus(self, stat):
        total = 0
        if self.evolved_class:
            total += self.CLASS_BONUSES.get(self.evolved_class, {}).get(stat, 0)
        if self.active_hidden:
            total += self.CLASS_BONUSES.get(self.active_hidden, {}).get(stat, 0)
        return total

    def as_dict(self):
        return {
            "evolved_class": self.evolved_class,
            "secondary_class": self.secondary_class,
            "hidden_class_unlocked": self.hidden_class_unlocked,
            "active_hidden": self.active_hidden,
            "evolution_history": self.evolution_history,
        }

    @classmethod
    def from_dict(cls, data):
        data = data or {}
        ces = cls()
        ces.evolved_class = data.get("evolved_class")
        ces.secondary_class = data.get("secondary_class")
        ces.hidden_class_unlocked = list(data.get("hidden_class_unlocked", []))
        ces.active_hidden = data.get("active_hidden")
        ces.evolution_history = list(data.get("evolution_history", []))
        return ces


class TowerSystem:
    """Progress in the Tower of Trials (100 floors in ten strata, see tower/ and data/tower/)."""

    ENEMY_POOL = ["goblin", "wolf", "bandit", "skeleton", "wraith", "shadow", "scorpion",
                  "cultist", "golem", "drake", "knight"]

    def __init__(self):
        self.current_floor = 1
        self.max_floor_reached = 0
        self.completed_floors = []
        self.floor_rewards = {}

    @staticmethod
    def floor_enemy_level(floor):
        """Level 3 + N up to floor 30 (as before 0.11), then slower: floor 100 is level 93."""
        if floor <= 30:
            return 3 + floor
        return 33 + round((floor - 30) * 0.86)

    def floor_waves(self, floor):
        """List of waves, each a list of enemy types; deterministic per floor."""
        import random
        rng = random.Random(floor * 7919)
        waves = 2 + min(2, floor // 30)
        from tower import floors as tower_floors  # each stratum has its own creatures
        stratum = tower_floors.stratum_of(floor)
        pool = (stratum or {}).get("enemies") or self.ENEMY_POOL[: min(len(self.ENEMY_POOL), 3 + floor // 3)]
        # enemy level grows with the floor (floor_enemy_level); the count stays readable
        return [[rng.choice(pool) for _ in range(3 + min(4, floor // 15) + w)] for w in range(waves)]

    def is_boss_floor(self, floor):
        return floor % 10 == 0

    def next_floor(self):
        return min(TOWER_FLOORS, len(self.completed_floors) + 1)

    def complete_floor(self, floor, player):
        if floor in self.completed_floors:
            return False, {"xp": 0, "gold": 0}
        self.completed_floors.append(floor)
        self.max_floor_reached = max(self.max_floor_reached, floor)
        self.current_floor = min(TOWER_FLOORS, max(self.current_floor, floor + 1))
        xp = 120 + floor * 60
        gold = 50 + floor * 30
        player.add_xp(xp)
        player.gold += gold
        reward = {"xp": xp, "gold": gold}
        self.floor_rewards[floor] = reward
        if floor >= 30:
            player.story_flags.set_flag("tower_conquered")  # pre-0.11 meaning: the old top floor
        if floor >= TOWER_FLOORS:
            player.story_flags.set_flag("loom_reached")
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
        data = data or {}
        ts = cls()
        ts.current_floor = data.get("current_floor", 1)
        ts.completed_floors = list(data.get("completed_floors", []))
        ts.max_floor_reached = data.get("max_floor_reached", max(ts.completed_floors, default=0))
        if ts.max_floor_reached and not ts.completed_floors:
            ts.max_floor_reached = 0  # legacy saves started at 1 without clearing anything
        ts.floor_rewards = {int(k): v for k, v in data.get("floor_rewards", {}).items()}
        return ts

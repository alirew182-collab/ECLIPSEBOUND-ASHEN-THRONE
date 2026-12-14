import random

from config import RARITY_COLORS
from localization.localization_manager import loc_text, t


RARITIES = ["Common", "Uncommon", "Rare", "Epic", "Legendary", "Mythic", "Divine", "Ancient"]

ITEM_TYPES = ["sword", "dagger", "staff", "bow", "shield", "armor", "accessory", "artifact", "rune"]

EQUIP_SLOTS = {
    "weapon": ["sword", "dagger", "staff", "bow"],
    "shield": ["shield"],
    "armor": ["armor"],
    "accessory": ["accessory"],
    "artifact": ["artifact"],
    "rune": ["rune"],
}

STAT_MAP = {
    "sword": ["ATTACK", "STR"],
    "dagger": ["ATTACK", "AGI", "CRIT"],
    "staff": ["INT", "MP"],
    "bow": ["ATTACK", "AGI"],
    "shield": ["DEFENSE", "VIT"],
    "armor": ["DEFENSE", "VIT", "HP"],
    "accessory": ["ALL_ATTR", "LUCK"],
    "artifact": ["ATTACK", "INT", "ALL_DMG"],
    "rune": ["ALL_ATTR", "RESIST_ALL"],
}


class Item:
    def __init__(self, item_id, name, item_type, rarity="Common", level=1):
        self.item_id = item_id
        self.name = name
        self.item_type = item_type
        self.rarity = rarity
        self.level = level
        self.base_stats = {}
        self.affixes = []
        self.set_bonus = None
        self.is_equipped = False
        self.generate_stats()

    # stat -> (base, per_level)
    STAT_SCALING = {
        "ATTACK": (4, 2.2), "DEFENSE": (3, 1.6), "HP": (15, 8), "MP": (10, 5),
        "STR": (1, 0.35), "AGI": (1, 0.35), "VIT": (1, 0.35), "INT": (1, 0.35), "WIS": (1, 0.35), "LUCK": (1, 0.35),
        "ALL_ATTR": (1, 0.2), "CRIT": (2, 0.1), "ALL_DMG": (3, 0.2), "RESIST_ALL": (2, 0.5),
    }
    RARITY_MULT = {
        "Common": 1.0, "Uncommon": 1.15, "Rare": 1.35, "Epic": 1.6,
        "Legendary": 2.0, "Mythic": 2.5, "Divine": 3.0, "Ancient": 3.6,
    }

    def generate_stats(self):
        mult = self.RARITY_MULT.get(self.rarity, 1.0)
        self.base_stats = {}
        for stat in STAT_MAP.get(self.item_type, ["ATTACK"]):
            base, per = self.STAT_SCALING.get(stat, (3, 1))
            self.base_stats[stat] = max(1, int((base + per * self.level) * mult))
        affix_count = {
            "Common": 0, "Uncommon": 1, "Rare": 2, "Epic": 3,
            "Legendary": 4, "Mythic": 5, "Divine": 6, "Ancient": 7
        }.get(self.rarity, 0)
        self.affixes = self._roll_affixes(affix_count)

    @property
    def display_name(self):
        return loc_text(self.name, str(self.name))

    @property
    def rarity_name(self):
        return t(f"rarity.{self.rarity}", self.rarity)

    @property
    def type_name(self):
        return t(f"item_types.{self.item_type}", self.item_type)

    def required_level(self):
        return max(1, self.level - 2)

    def all_stats(self):
        total = dict(self.base_stats)
        for affix in self.affixes:
            total[affix["stat"]] = total.get(affix["stat"], 0) + affix["value"]
        return total

    def value(self):
        base = 10 + self.level * 6
        mult = {"Common": 1, "Uncommon": 2, "Rare": 4, "Epic": 8, "Legendary": 16,
                "Mythic": 32, "Divine": 64, "Ancient": 128}.get(self.rarity, 1)
        return int(base * mult)

    def _roll_affixes(self, count):
        affix_pool = [
            ("STR", 2, "Common"), ("AGI", 2, "Common"), ("VIT", 2, "Common"),
            ("INT", 2, "Common"), ("WIS", 2, "Common"), ("LUCK", 2, "Common"),
            ("ATTACK", 5, "Uncommon"), ("DEFENSE", 5, "Uncommon"),
            ("CRIT", 3, "Rare"), ("ALL_DMG", 5, "Epic"),
            ("ALL_ATTR", 3, "Legendary"), ("RESIST_ALL", 10, "Mythic"),
        ]
        result = []
        for _ in range(count):
            eligible = [a for a in affix_pool if a[2] == self.rarity or (
                self.rarity in ["Legendary", "Mythic", "Divine", "Ancient"] and a[2] in ["Common", "Uncommon", "Rare", "Epic"]
            )]
            if not eligible:
                eligible = affix_pool
            chosen = random.choice(eligible)
            value = max(1, int(chosen[1] * (1 + self.level / 15)))
            result.append({"stat": chosen[0], "value": value, "rarity": chosen[2]})
        return result

    def get_total_stat(self, stat):
        val = self.base_stats.get(stat, 0)
        for affix in self.affixes:
            if affix["stat"] == stat:
                val += affix["value"]
        return val

    def as_dict(self):
        return {
            "item_id": self.item_id,
            "name": self.name,
            "item_type": self.item_type,
            "rarity": self.rarity,
            "level": self.level,
            "base_stats": self.base_stats,
            "affixes": self.affixes,
            "set_bonus": self.set_bonus,
            "is_equipped": self.is_equipped
        }

    @classmethod
    def from_dict(cls, data):
        item = cls(
            item_id=data["item_id"],
            name=data["name"],
            item_type=data["item_type"],
            rarity=data.get("rarity", "Common"),
            level=data.get("level", 1)
        )
        item.base_stats = data.get("base_stats", {})
        item.affixes = data.get("affixes", [])
        item.set_bonus = data.get("set_bonus")
        item.is_equipped = data.get("is_equipped", False)
        return item

    def get_color(self):
        return RARITY_COLORS.get(self.rarity, (200, 200, 200))

    def __repr__(self):
        return f"Item({self.display_name}, {self.rarity}, {self.item_type}, lvl {self.level})"

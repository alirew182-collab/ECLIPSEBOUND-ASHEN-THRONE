import random
from config import RARETY_COLORS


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

    def generate_stats(self):
        # Base stat from type and level
        base = 5 + self.level * 2
        stats = STAT_MAP.get(self.item_type, ["ATTACK"])
        for stat in stats:
            self.base_stats[stat] = base
        # Rarity multiplier
        rarity_mult = {
            "Common": 1.0, "Uncommon": 1.2, "Rare": 1.5, "Epic": 2.0,
            "Legendary": 3.0, "Mythic": 4.5, "Divine": 6.0, "Ancient": 8.0
        }.get(self.rarity, 1.0)
        for stat in self.base_stats:
            self.base_stats[stat] = int(self.base_stats[stat] * rarity_mult)
        # Add random affixes based on rarity
        affix_count = {
            "Common": 0, "Uncommon": 1, "Rare": 2, "Epic": 3,
            "Legendary": 4, "Mythic": 5, "Divine": 6, "Ancient": 7
        }.get(self.rarity, 0)
        self.affixes = self._roll_affixes(affix_count)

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
            result.append({"stat": chosen[0], "value": chosen[1], "rarity": chosen[2]})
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
        return RARETY_COLORS.get(self.rarity, (200, 200, 200))

    def __repr__(self):
        return f"Item({self.name}, {self.rarity}, {self.item_type}, lvl {self.level})"

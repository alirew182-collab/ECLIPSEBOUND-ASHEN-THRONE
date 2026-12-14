import random


class AffixGenerator:
    PREFIXES = {
        "Common": [("Железный", {"STR": 1}), ("Острый", {"CRIT": 1}), ("Крепкий", {"VIT": 1})],
        "Uncommon": [("Стальной", {"STR": 3}), ("Быстрый", {"AGI": 3}), ("Мудрый", {"INT": 3})],
        "Rare": [("Огненный", {"FIRE_DMG": 5}), ("Ледяной", {"ICE_DMG": 5}), ("Молниеносный", {"LIGHTNING_DMG": 5})],
        "Epic": [("Великий", {"STR": 5, "INT": 5}), ("Божественный", {"ALL_ATTR": 3})],
        "Legendary": [("Легендарный", {"STR": 10, "AGI": 10}), ("Вечный", {"ALL_DMG": 10})],
    }
    SUFFIXES = {
        "Common": [("Сила", {"ATTACK": 3}), ("Защиты", {"DEFENSE": 3})],
        "Uncommon": [("Мощи", {"ATTACK": 8}), ("Выносливости", {"VIT": 3, "HP": 20})],
        "Rare": [("Убийства", {"CRIT": 5, "ATTACK": 5}), ("Магии", {"INT": 5, "MP": 30})],
        "Epic": [("Победителя", {"ALL_ATTR": 5}), ("Вечности", {"ALL_DMG": 5})],
        "Legendary": [("Бессмертия", {"HP": 200, "ALL_ATTR": 8})],
    }

    @classmethod
    def roll_prefix(cls, rarity):
        pool = cls.PREFIXES.get(rarity, [])
        if not pool:
            return None
        return random.choice(pool)

    @classmethod
    def roll_suffix(cls, rarity):
        pool = cls.SUFFIXES.get(rarity, [])
        if not pool:
            return None
        return random.choice(pool)

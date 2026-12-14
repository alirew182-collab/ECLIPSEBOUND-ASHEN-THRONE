import itertools
import random

from items.item import Item

_ids = itertools.count(1)

NAMES = {
    "sword": [("Short Sword", "Короткий меч"), ("Longsword", "Длинный меч"), ("Ash Blade", "Пепельный клинок"), ("Sunbreaker", "Сокрушитель солнца")],
    "dagger": [("Dagger", "Кинжал"), ("Shadow Fang", "Клык тени"), ("Venom Tooth", "Ядовитый зуб")],
    "staff": [("Mage Staff", "Посох мага"), ("Staff of Embers", "Посох углей"), ("Rod of the Deep", "Жезл Глубины")],
    "bow": [("Hunter's Bow", "Лук охотника"), ("Recurve Bow", "Изогнутый лук"), ("Longbow", "Длинный лук")],
    "shield": [("Guard Shield", "Щит стража"), ("Round Shield", "Круглый щит"), ("Tower Shield", "Башенный щит")],
    "armor": [("Leather Armor", "Кожаная броня"), ("Chainmail", "Кольчуга"), ("Plate Armor", "Латный доспех")],
    "accessory": [("Bone Ring", "Костяное кольцо"), ("Amulet of Ash", "Амулет пепла"), ("Hunter's Charm", "Оберег охотника")],
    "artifact": [("Eclipse Shard", "Осколок затмения"), ("Relic of Dawn", "Реликвия рассвета")],
    "rune": [("Rune of Warding", "Руна защиты"), ("Rune of Fury", "Руна ярости")],
}

PREFIX = {
    "Uncommon": ("Sturdy", "Прочный"), "Rare": ("Tempered", "Закалённый"), "Epic": ("Runic", "Рунический"),
    "Legendary": ("Legendary", "Легендарный"), "Mythic": ("Mythic", "Мифический"),
    "Divine": ("Divine", "Божественный"), "Ancient": ("Ancient", "Древний"),
}

# Weapon types preferred by each class family, so loot is usually usable.
CLASS_WEAPONS = {
    "Mage": "staff", "Necromancer": "staff", "Summoner": "staff", "Arcane Sovereign": "staff",
    "Ranger": "bow", "Shadow Hunter": "bow", "Assassin": "dagger",
}


def make_name(item_type, rarity):
    en, ru = random.choice(NAMES.get(item_type, [("Item", "Предмет")]))
    if rarity in PREFIX:
        pen, pru = PREFIX[rarity]
        return {"en": f"{pen} {en}", "ru": f"{pru} {ru.lower()}"}
    return {"en": en, "ru": ru}


class ItemGenerator:
    @staticmethod
    def generate_random_item(item_id, item_type, rarity, level):
        return Item(item_id=item_id, name=make_name(item_type, rarity), item_type=item_type, rarity=rarity, level=level)

    @staticmethod
    def roll_rarity(luck=0, bonus=0.0, rarity_weights=None):
        weights = dict(rarity_weights or {"Common": 58, "Uncommon": 26, "Rare": 11, "Epic": 4, "Legendary": 0.9, "Mythic": 0.1})
        boost = 1.0 + luck * 0.01 + bonus
        for r in ("Rare", "Epic", "Legendary", "Mythic"):
            if r in weights:
                weights[r] *= boost
        return random.choices(list(weights.keys()), weights=list(weights.values()))[0]

    @staticmethod
    def generate_loot(enemy_level, rarity_weights=None, luck=0, class_name=None, bonus=0.0):
        rarity = ItemGenerator.roll_rarity(luck, bonus, rarity_weights)
        pool = ["sword", "dagger", "staff", "bow", "shield", "armor", "accessory", "artifact", "rune"]
        weights = [2, 1, 1, 1, 2, 3, 2, 1, 1]
        item_type = random.choices(pool, weights=weights)[0]
        if class_name in CLASS_WEAPONS and item_type in ("sword", "dagger", "staff", "bow") and random.random() < 0.7:
            item_type = CLASS_WEAPONS[class_name]
        level = max(1, enemy_level + random.randint(-1, 1))
        return ItemGenerator.generate_random_item(f"it{next(_ids)}_{random.randint(1000, 9999)}", item_type, rarity, level)

import random
from items.item import Item


class ItemGenerator:
    @staticmethod
    def generate_random_item(item_id, item_type, rarity, level):
        names = {
            "sword": ["Короткий меч", "Длинный меч", "Разрушитель", "Разделитель"],
            "dagger": ["Кинжал", "Когти тени", "Ядозубы"],
            "staff": ["Посох магов", "Посох стихий", "Жезл arcanus"],
            "bow": ["Лук охотника", "Изогнутый лук", "Длинный лук"],
            "shield": ["Щит стражи", "Круглый щит", "Кираса плеч"],
            "armor": ["Кожаная броня", "Кольчуга", "Латный доспех"],
        }
        name_pool = names.get(item_type, ["Предмет"])
        name = random.choice(name_pool) + f" [{rarity}]"
        return Item(item_id=item_id, name=name, item_type=item_type, rarity=rarity, level=level)

    @staticmethod
    def generate_loot(enemy_level, rarity_weights=None):
        if rarity_weights is None:
            rarity_weights = {"Common": 60, "Uncommon": 25, "Rare": 10, "Epic": 4, "Legendary": 1}
        rarities = list(rarity_weights.keys())
        weights = list(rarity_weights.values())
        rarity = random.choices(rarities, weights=weights)[0]
        item_type = random.choice(["sword", "dagger", "staff", "bow", "shield", "armor", "accessory"])
        return ItemGenerator.generate_random_item(f"loot_{enemy_level}_{rarity}", item_type, rarity, enemy_level)

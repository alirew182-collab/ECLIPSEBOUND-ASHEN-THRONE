import random
import os
import json
from items.generator import ItemGenerator
from items.crafting import CraftingRecipe, CraftingSystem
from engine.paths import resource_path


class ItemSystem:
    """Unified item system: generation, crafting, dismantling, upgrading, set bonuses, merchant pricing."""

    RARITY_ORDER = ["Common", "Uncommon", "Rare", "Epic", "Legendary", "Mythic", "Divine", "Ancient"]

    def __init__(self, data_path=None):
        self.data_path = data_path or resource_path("data")
        self.generator = ItemGenerator()
        self.crafting = CraftingSystem()
        self.recipes = {}
        self.item_sets = {}
        self._load_sets()
        self._init_recipes()
        self._next_loot_id = 0

    # ---- Generation ----
    def generate_loot(self, enemy_level, rarity_weights=None):
        if rarity_weights is None:
            rarity_weights = {"Common": 55, "Uncommon": 28, "Rare": 12, "Epic": 4, "Legendary": 1, "Mythic": 0.2}
        self._next_loot_id += 1
        return self.generator.generate_loot(enemy_level, rarity_weights)

    def generate_item(self, item_type, rarity, level):
        self._next_loot_id += 1
        return self.generator.generate_random_item(f"gen_{self._next_loot_id}", item_type, rarity, level)

    # ---- Crafting ----
    def _init_recipes(self):
        recipes_data = [
            {
                "id": "craft_iron_sword",
                "name": "Ковка железного меча",
                "ingredients": ["iron_shard", "iron_shard", "leather_strip"],
                "result": {"item_id": "iron_sword", "name": "Железный меч", "item_type": "sword",
                           "rarity": "Uncommon", "level": 5, "base_stats": {"ATTACK": 12, "STR": 2}},
                "req_level": 3,
            },
            {
                "id": "craft_health_potion",
                "name": "Зелье лечения",
                "ingredients": ["herb", "herb", "water_vial"],
                "result": {"item_id": "hp_potion", "name": "Зелье лечения", "item_type": "consumable",
                           "rarity": "Common", "level": 1, "base_stats": {"HEAL": 50}},
                "req_level": 1,
            },
            {
                "id": "craft_fire_staff",
                "name": "Огненный посох",
                "ingredients": ["fire_crystal", "iron_ingot", "wood_staff"],
                "result": {"item_id": "fire_staff", "name": "Огненный посох", "item_type": "staff",
                           "rarity": "Rare", "level": 12, "base_stats": {"INT": 8, "ATTACK": 18, "FIRE_DMG": 5}},
                "req_level": 10,
            },
        ]
        for rd in recipes_data:
            result_item = dict(rd["result"])
            recipe = CraftingRecipe(rd["id"], rd["name"], rd["ingredients"], result_item,
                                    required_level=rd["req_level"])
            self.crafting.add_recipe(recipe)
            self.recipes[rd["id"]] = recipe

    def _load_sets(self):
        try:
            with open(os.path.join(self.data_path, "items.json"), "r", encoding="utf-8") as f:
                data = json.load(f)
            self.item_sets = data.get("item_sets", {})
        except Exception:
            self.item_sets = {}

    def can_craft(self, recipe_id, player):
        recipe = self.crafting.get_recipe(recipe_id)
        return recipe.can_craft(player) if recipe else False

    def craft(self, recipe_id, player):
        recipe = self.crafting.get_recipe(recipe_id)
        return recipe.craft(player) if recipe else None

    def list_craftable(self, player):
        return self.crafting.list_recipes(player)

    # ---- Dismantling (salvage) ----
    def dismantle(self, player, item):
        """Remove item from inventory and return salvage materials."""
        removed = player.inventory.remove(item.item_id)
        if not removed:
            return None
        materials = []
        rarity = removed.rarity
        # Always get some base material
        materials.append(("scrap_metal", random.randint(1, 3)))
        if rarity in ("Rare", "Epic"):
            materials.append(("pure_crystal", random.randint(1, 2)))
        if rarity in ("Legendary", "Mythic", "Divine", "Ancient"):
            materials.append(("arcane_spark", 1))
        # Gold value
        salvage_gold = int((10 + removed.level * 5) *
                           {"Common": 0.5, "Uncommon": 0.8, "Rare": 1.2, "Epic": 2,
                            "Legendary": 4, "Mythic": 8, "Divine": 16, "Ancient": 32}.get(rarity, 0.5))
        player.gold += salvage_gold
        return {"materials": materials, "gold": salvage_gold}

    # ---- Upgrading ----
    def upgrade_item(self, item, player, cost_gold=None):
        """Increase item level and stats by +1. Cost scales with rarity."""
        if cost_gold is None:
            cost_gold = self.upgrade_cost(item)
        if player.gold < cost_gold:
            return False, cost_gold
        player.gold -= cost_gold
        item.level += 1
        affixes = item.affixes
        item.generate_stats()
        item.affixes = affixes  # upgrading keeps the rolled affixes
        return True, cost_gold

    def upgrade_cost(self, item):
        base_cost = 50 + item.level * 25
        mult = {"Common": 1, "Uncommon": 1.5, "Rare": 2.5, "Epic": 4, "Legendary": 7,
                "Mythic": 12, "Divine": 20, "Ancient": 30}.get(item.rarity, 1)
        return int(base_cost * mult)

    # ---- Set bonuses ----
    def get_set_bonus(self, equipped_items):
        """Given a list of equipped items, compute active set bonuses."""
        bonuses = {}
        # Count pieces per set
        set_counts = {}
        for item in equipped_items:
            if item.set_bonus and item.set_bonus in self.item_sets:
                set_counts[item.set_bonus] = set_counts.get(item.set_bonus, 0) + 1
        for set_name, count in set_counts.items():
            set_data = self.item_sets[set_name]
            for threshold, bonus in set_data.items():
                if threshold.startswith(str(count) + "pc"):
                    for stat, val in bonus.items():
                        bonuses[stat] = bonuses.get(stat, 0) + val
        return bonuses

    # ---- Merchant pricing ----
    def sell_price(self, item):
        """Gold the player receives when selling ``item`` to a merchant."""
        return max(1, int(item.value() * 0.4))

    def buy_price(self, item):
        """Gold the player pays a merchant for ``item``."""
        return item.value()


# Global instance
item_system = ItemSystem()

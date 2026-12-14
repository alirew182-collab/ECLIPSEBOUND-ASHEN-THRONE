class CraftingRecipe:
    def __init__(self, recipe_id, name, ingredients, result_item, required_level=1, required_class=None):
        self.recipe_id = recipe_id
        self.name = name
        self.ingredients = ingredients  # list of item_ids
        self.result_item = result_item  # item dict template
        self.required_level = required_level
        self.required_class = required_class

    def can_craft(self, player):
        if player.stats.level < self.required_level:
            return False
        if self.required_class and player.class_name != self.required_class:
            return False
        # Check ingredients in inventory
        inv_ids = [it.item_id for it in player.inventory]
        for ing in self.ingredients:
            if inv_ids.count(ing) < self.ingredients.count(ing):
                return False
        return True

    def craft(self, player):
        if not self.can_craft(player):
            return None
        for ing in self.ingredients:
            item = player.inventory.remove(ing)
            if item is None:
                return None
        from items.item import Item
        result = Item.from_dict(self.result_item)
        player.inventory.add(result)
        return result


class CraftingSystem:
    def __init__(self):
        self.recipes = {}

    def add_recipe(self, recipe):
        self.recipes[recipe.recipe_id] = recipe

    def get_recipe(self, recipe_id):
        return self.recipes.get(recipe_id)

    def list_recipes(self, player):
        return [r for r in self.recipes.values() if r.can_craft(player)]

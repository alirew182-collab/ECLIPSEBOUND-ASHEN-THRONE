class Merchant:
    def __init__(self, merchant_id, name):
        self.merchant_id = merchant_id
        self.name = name
        self.inventory = []
        self.gold = 1000

    def add_item(self, item):
        self.inventory.append(item)

    def sell(self, player, item_id):
        item = next((it for it in self.inventory if it.item_id == item_id), None)
        if not item:
            return None
        price = self._get_price(item)
        if player.gold >= price:
            player.gold -= price
            self.gold += price
            self.inventory.remove(item)
            player.inventory.add(item)
            return item
        return None

    def buy(self, player, item_id):
        item = player.inventory.remove(item_id)
        if not item:
            return None
        price = int(self._get_price(item) * 0.6)
        player.gold += price
        self.gold -= price
        self.inventory.append(item)
        return price

    def _get_price(self, item):
        base = 10 + item.level * 5
        rarity_mult = {"Common": 1, "Uncommon": 2, "Rare": 4, "Epic": 8, "Legendary": 16, "Mythic": 32, "Divine": 64, "Ancient": 128}
        return int(base * rarity_mult.get(item.rarity, 1))

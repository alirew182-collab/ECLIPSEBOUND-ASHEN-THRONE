class Inventory:
    def __init__(self, capacity=60):
        self.capacity = capacity
        self.items = []

    def add(self, item):
        if len(self.items) < self.capacity:
            self.items.append(item)
            return True
        return False

    def remove(self, item_id):
        for i, item in enumerate(self.items):
            if item.item_id == item_id:
                return self.items.pop(i)
        return None

    def get_item(self, item_id):
        for item in self.items:
            if item.item_id == item_id:
                return item
        return None

    def clear(self):
        self.items = []

    def as_dict(self):
        return {"capacity": self.capacity, "items": [it.as_dict() for it in self.items]}

    @classmethod
    def from_dict(cls, data):
        inv = cls(capacity=data.get("capacity", 60))
        from items.item import Item
        inv.items = [Item.from_dict(d) for d in data.get("items", [])]
        return inv

    def __len__(self):
        return len(self.items)

    def __iter__(self):
        return iter(list(self.items))

    def is_full(self):
        return len(self.items) >= self.capacity

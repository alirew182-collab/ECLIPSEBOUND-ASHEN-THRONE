from items.item import EQUIP_SLOTS


class Equipment:
    def __init__(self):
        self.slots = {slot: None for slot in EQUIP_SLOTS}

    def equip(self, item, slot=None):
        if slot is None:
            for s, types in EQUIP_SLOTS.items():
                if item.item_type in types:
                    slot = s
                    break
        if slot and slot in self.slots:
            old = self.slots[slot]
            if old:
                old.is_equipped = False
            self.slots[slot] = item
            item.is_equipped = True
            return old
        return None

    def unequip(self, slot):
        if slot in self.slots and self.slots[slot]:
            item = self.slots[slot]
            self.slots[slot] = None
            item.is_equipped = False
            return item
        return None

    def get_total_stats(self):
        total = {}
        for _slot, item in self.slots.items():
            if item:
                for stat, val in item.base_stats.items():
                    total[stat] = total.get(stat, 0) + val
                for affix in item.affixes:
                    total[affix["stat"]] = total.get(affix["stat"], 0) + affix["value"]
        return total

    def as_dict(self):
        return {
            slot: (item.as_dict() if item else None) for slot, item in self.slots.items()
        }

    @classmethod
    def from_dict(cls, data):
        from items.item import Item
        eq = cls()
        for slot, item_data in data.items():
            if item_data:
                eq.slots[slot] = Item.from_dict(item_data)
                eq.slots[slot].is_equipped = True
        return eq

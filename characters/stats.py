from characters.attributes import Attributes


class Stats:
    def __init__(self, attributes=None, level=1, base_hp=100, base_mp=50, base_stamina=100):
        self.attributes = attributes or Attributes()
        self.level = level
        self.base_hp = base_hp
        self.base_mp = base_mp
        self.base_stamina = base_stamina
        self.hp = self.max_hp()
        self.mp = self.max_mp()
        self.stamina = self.max_stamina()
        self.xp = 0
        self.xp_to_next = self._xp_for_level(level + 1)
        self.skill_points = 0
        self.attribute_points = 0

    def max_hp(self):
        return int(self.base_hp + (self.level - 1) * 15 + self.attributes.VIT * 5)

    def max_mp(self):
        return int(self.base_mp + (self.level - 1) * 10 + self.attributes.INT * 3)

    def max_stamina(self):
        return int(self.base_stamina + (self.level - 1) * 10 + self.attributes.STR * 2)

    def _xp_for_level(self, level):
        base = 100
        multiplier = 1.15
        return int(base * (multiplier ** (level - 1)))

    def add_xp(self, amount):
        self.xp += amount
        leveled = False
        while self.xp >= self.xp_to_next and self.level < 100:
            self.xp -= self.xp_to_next
            self.level += 1
            self.xp_to_next = self._xp_for_level(self.level + 1)
            self.skill_points += 1
            self.attribute_points += 3
            leveled = True
            self.hp = self.max_hp()
            self.mp = self.max_mp()
            self.stamina = self.max_stamina()
        return leveled

    def take_damage(self, amount):
        self.hp = max(0, self.hp - amount)
        return self.hp <= 0

    def heal(self, amount):
        self.hp = min(self.max_hp(), self.hp + amount)

    def as_dict(self):
        return {
            "level": self.level,
            "xp": self.xp,
            "xp_to_next": self.xp_to_next,
            "hp": self.hp,
            "mp": self.mp,
            "stamina": self.stamina,
            "skill_points": self.skill_points,
            "attribute_points": self.attribute_points,
            "attributes": self.attributes.as_dict()
        }

    @classmethod
    def from_dict(cls, data):
        attrs = Attributes.from_dict(data.get("attributes", {}))
        stats = cls(attributes=attrs, level=data.get("level", 1))
        stats.xp = data.get("xp", 0)
        stats.xp_to_next = data.get("xp_to_next", stats._xp_for_level(stats.level + 1))
        stats.hp = data.get("hp", stats.max_hp())
        stats.mp = data.get("mp", stats.max_mp())
        stats.stamina = data.get("stamina", stats.max_stamina())
        stats.skill_points = data.get("skill_points", 0)
        stats.attribute_points = data.get("attribute_points", 0)
        return stats

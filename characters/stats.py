from characters.attributes import Attributes

XP_BASE = 100
XP_GROWTH = 1.12
MAX_LEVEL = 100


def xp_for_level(level):
    """XP needed to go from ``level - 1`` to ``level``."""
    return int(XP_BASE * (XP_GROWTH ** (level - 2))) if level > 1 else 0


class Stats:
    """Level, XP and resource pools (HP/MP/stamina).

    ``bonus`` is an optional callable ``bonus(stat_name) -> number`` supplied by
    the owner (the player) so equipment, passives and titles are reflected in
    the derived maxima.
    """

    def __init__(self, attributes=None, level=1, base_hp=100, base_mp=50, base_stamina=100, bonus=None):
        self.attributes = attributes or Attributes()
        self.level = level
        self.base_hp = base_hp
        self.base_mp = base_mp
        self.base_stamina = base_stamina
        self.bonus = bonus
        self.xp = 0
        self.xp_to_next = self._xp_for_level(level + 1)
        self.skill_points = 0
        self.attribute_points = 0
        self.hp = self.max_hp()
        self.mp = self.max_mp()
        self.stamina = self.max_stamina()

    def _bonus(self, stat):
        return self.bonus(stat) if self.bonus else 0

    def attr(self, name):
        return self.attributes.get(name) + self._bonus(name) + self._bonus("ALL_ATTR")

    def max_hp(self):
        return int(self.base_hp + (self.level - 1) * 15 + self.attr("VIT") * 5 + self._bonus("HP"))

    def max_mp(self):
        return int(self.base_mp + (self.level - 1) * 6 + self.attr("INT") * 3 + self._bonus("MP"))

    def max_stamina(self):
        return int(self.base_stamina + (self.level - 1) * 2 + self.attr("VIT") * 1.5)

    @staticmethod
    def _xp_for_level(level):
        return xp_for_level(level)

    def add_xp(self, amount):
        self.xp += amount
        leveled = 0
        while self.level < MAX_LEVEL and self.xp >= self.xp_to_next:
            self.xp -= self.xp_to_next
            self.level += 1
            self.xp_to_next = self._xp_for_level(self.level + 1)
            self.skill_points += 1
            self.attribute_points += 3
            leveled += 1
        if leveled:
            self.refill()
        if self.level >= MAX_LEVEL:
            self.xp = 0
        return leveled

    def refill(self):
        self.hp = self.max_hp()
        self.mp = self.max_mp()
        self.stamina = self.max_stamina()

    def clamp(self):
        self.hp = max(0, min(self.hp, self.max_hp()))
        self.mp = max(0, min(self.mp, self.max_mp()))
        self.stamina = max(0, min(self.stamina, self.max_stamina()))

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
            "attributes": self.attributes.as_dict(),
        }

    @classmethod
    def from_dict(cls, data, attributes=None, bonus=None):
        attrs = attributes or Attributes.from_dict(data.get("attributes", {}))
        stats = cls(attributes=attrs, level=data.get("level", 1), bonus=bonus)
        stats.xp = data.get("xp", 0)
        stats.xp_to_next = stats._xp_for_level(stats.level + 1)
        stats.hp = data.get("hp", stats.max_hp())
        stats.mp = data.get("mp", stats.max_mp())
        stats.stamina = data.get("stamina", stats.max_stamina())
        stats.skill_points = data.get("skill_points", 0)
        stats.attribute_points = data.get("attribute_points", 0)
        stats.clamp()
        return stats

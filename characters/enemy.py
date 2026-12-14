from characters.entity import Entity


class Enemy(Entity):
    def __init__(self, entity_id, name, level=1, enemy_type="common"):
        super().__init__(entity_id, name, "enemy")
        self.level = level
        self.enemy_type = enemy_type
        from characters.stats import Stats
        from characters.attributes import Attributes
        self.stats = Stats(attributes=Attributes(10, 10, 10, 10, 10, 10), level=level)
        self.stats.hp = int(50 + level * 20)
        self.stats.mp = int(20 + level * 5)

    def is_dead(self):
        return self.stats.hp <= 0

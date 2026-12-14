class Entity:
    def __init__(self, entity_id, name, entity_type="npc"):
        self.entity_id = entity_id
        self.name = name
        self.entity_type = entity_type  # player, enemy, npc, boss
        self.level = 1
        self.stats = None
        self.position = (0, 0)
        self.alive = True

    def take_damage(self, amount):
        if self.stats:
            return self.stats.take_damage(amount)
        return False

    def is_dead(self):
        return not self.alive or (self.stats and self.stats.hp <= 0)

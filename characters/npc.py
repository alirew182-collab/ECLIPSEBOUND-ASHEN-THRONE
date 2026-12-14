from characters.entity import Entity
from localization.localization_manager import loc_text
from story import content


class NPC(Entity):
    """A non-player character placed in a region (data in ``world.json -> npcs``)."""

    def __init__(self, npc_id, name, location, role="villager", pos=(0, 0)):
        super().__init__(npc_id, name, "npc")
        self.location = location
        self.role = role
        self.position = tuple(pos)
        self.dialogue = []
        self.quests = []
        self.schedule = {}

    @property
    def display_name(self):
        return loc_text(self.name, self.entity_id)

    @property
    def display_role(self):
        return loc_text(self.role, "")

    def add_dialogue(self, text):
        self.dialogue.append(text)

    def get_dialogue(self):
        return self.dialogue[0] if self.dialogue else "..."

    @classmethod
    def from_region_entry(cls, entry, region_id):
        data = content.npc_data(entry.get("id")) or {}
        return cls(entry.get("id"), data.get("name", entry.get("id")), region_id,
                   data.get("role", ""), entry.get("pos", (0, 0)))

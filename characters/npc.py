class NPC(Entity):
    def __init__(self, npc_id, name, location, role="villager"):
        super().__init__(npc_id, name, "npc")
        self.location = location
        self.role = role
        self.dialogue = []
        self.quests = []
        self.schedule = {}

    def add_dialogue(self, text):
        self.dialogue.append(text)

    def get_dialogue(self):
        return self.dialogue[0] if self.dialogue else "..."

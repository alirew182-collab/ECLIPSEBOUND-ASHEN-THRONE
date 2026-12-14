class Location:
    def __init__(self, location_id, name, region_id, location_type="wilderness"):
        self.location_id = location_id
        self.name = name
        self.region_id = region_id
        self.location_type = location_type
        self.discovered = False
        self.visited = False
        self.npcs = []
        self.enemies = []
        self.quests = []
        self.exits = {}

    def discover(self):
        self.discovered = True

    def visit(self):
        self.visited = True
        self.discover()

    def add_exit(self, direction, target_location_id):
        self.exits[direction] = target_location_id

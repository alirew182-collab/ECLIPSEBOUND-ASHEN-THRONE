import os


class WorldManager:
    def __init__(self, data_path="data"):
        self.data_path = data_path
        self.world_map = None
        self.locations = {}
        self.scheduler = None

    def initialize(self):
        from world.world_map import WorldMap
        from world.scheduler import Scheduler
        self.world_map = WorldMap(os.path.join(self.data_path, "world.json"))
        self.scheduler = Scheduler()
        self._setup_npc_schedules()

    def _setup_npc_schedules(self):
        # Default schedules for NPCs
        if self.scheduler:
            self.scheduler.add_npc("elder_marcus", {6: "opening", 12: "teaching", 18: "resting", 22: "sleeping"})
            self.scheduler.add_npc("merchant_elena", {8: "selling", 14: "selling", 20: "closing"})

    def get_current_region(self):
        if self.world_map and self.world_map.current_region:
            return self.world_map.current_region
        return None

    def travel_to(self, region_id):
        if self.world_map:
            return self.world_map.set_current(region_id)
        return None

    def as_dict(self):
        return {
            "world_map": self.world_map.as_dict() if self.world_map else {},
            "game_hour": self.scheduler.game_hour if self.scheduler else 8,
            "day": self.scheduler.day if self.scheduler else 1
        }

    def from_dict(self, data):
        if self.world_map and data.get("world_map"):
            self.world_map.from_dict(data["world_map"])
        if self.scheduler and data.get("game_hour") is not None:
            self.scheduler.game_hour = data["game_hour"]
        if self.scheduler and data.get("day") is not None:
            self.scheduler.day = data["day"]

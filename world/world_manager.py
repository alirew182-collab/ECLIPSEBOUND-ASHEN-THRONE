from world.scheduler import Scheduler
from world.world_map import WorldMap

START_REGION = "ashen_capital"


# What each NPC is doing by hour of the day (shown under their name in the field).
NPC_SCHEDULES = {
    "elder_marcus": {6: "opening", 12: "teaching", 18: "resting", 22: "sleeping"},
    "merchant_elena": {8: "selling", 20: "closing", 23: "sleeping"},
    "lira": {5: "training", 13: "studying", 21: "on_watch"},
    "tower_keeper": {0: "on_watch", 9: "guarding"},
    "kain": {0: "praying", 7: "hiding", 19: "praying"},
    "nexus": {0: "dreaming"},
    "oracle": {0: "waiting"},
}


class WorldManager:
    """Owns the world map (regions, travel) and the in-game clock."""

    def __init__(self, data_path=None):
        self.data_path = data_path
        self.world_map = None
        self.scheduler = None
        self.locations = {}

    def initialize(self):
        import os
        path = os.path.join(self.data_path, "world.json") if self.data_path else None
        self.world_map = WorldMap(path)
        self.scheduler = Scheduler()
        for npc_id, schedule in NPC_SCHEDULES.items():
            self.scheduler.add_npc(npc_id, schedule)

    # ------------------------------------------------------------ regions
    def get_current_region(self):
        return self.world_map.current_region if self.world_map else None

    def get_region(self, region_id):
        return self.world_map.get_region(region_id) if self.world_map else None

    def list_regions(self):
        return self.world_map.list_regions() if self.world_map else []

    def get_connections(self, region_id=None):
        if not self.world_map:
            return []
        if region_id is None:
            current = self.get_current_region()
            region_id = current.id if current else None
        return self.world_map.get_connections(region_id)

    def can_travel(self, region_id):
        current = self.get_current_region()
        if current is None:
            return True
        return region_id == current.id or region_id in current.connections

    def travel_to(self, region_id, force=False):
        """Move to ``region_id``. Returns ``(region, first_visit)`` or ``(None, False)``."""
        if not self.world_map or (not force and not self.can_travel(region_id)):
            return None, False
        region = self.world_map.get_region(region_id)
        if region is None:
            return None, False
        first_visit = not region.visited
        self.world_map.set_current(region_id)
        return region, first_visit

    def update(self, dt):
        if self.scheduler:
            self.scheduler.update(dt)

    # ------------------------------------------------------------ persistence
    def as_dict(self):
        return {
            "world_map": self.world_map.as_dict() if self.world_map else {},
            "game_hour": self.scheduler.game_hour if self.scheduler else 8,
            "day": self.scheduler.day if self.scheduler else 1,
        }

    def from_dict(self, data):
        if self.world_map and data.get("world_map"):
            self.world_map.from_dict(data["world_map"])
        if self.scheduler and data.get("game_hour") is not None:
            self.scheduler.game_hour = data["game_hour"]
        if self.scheduler and data.get("day") is not None:
            self.scheduler.day = data["day"]
        if self.world_map and self.world_map.current_region is None:
            self.world_map.set_current(START_REGION)

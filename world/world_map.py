import json
import os


class Region:
    def __init__(self, data):
        self.id = data.get("id", "")
        self.name = data.get("name", "Неизвестный регион")
        self.type = data.get("type", "wilderness")  # city, forest, desert, mountain, dungeon, castle, ruins
        self.level_range = data.get("level_range", [1, 10])
        self.biome = data.get("biome", "plains")
        self.connections = data.get("connections", [])
        self.npcs = data.get("npcs", [])
        self.enemies = data.get("enemies", [])
        self.discovered = False
        self.visited = False

    def discover(self):
        self.discovered = True

    def visit(self):
        self.visited = True
        self.discover()


class WorldMap:
    def __init__(self, data_path="data/world.json"):
        self.data_path = data_path
        self.regions = {}
        self.current_region = None
        self._load()

    def _load(self):
        try:
            with open(self.data_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            for rdata in data.get("world_regions", []):
                region = Region(rdata)
                self.regions[region.id] = region
        except Exception:
            self.regions = {}

    def get_region(self, region_id):
        return self.regions.get(region_id)

    def list_regions(self):
        return list(self.regions.values())

    def get_connections(self, region_id):
        region = self.get_region(region_id)
        if region:
            return [self.get_region(cid) for cid in region.connections if self.get_region(cid)]
        return []

    def set_current(self, region_id):
        region = self.get_region(region_id)
        if region:
            self.current_region = region
            region.visit()
            return region
        return None

    def as_dict(self):
        return {
            "current_region": self.current_region.id if self.current_region else None,
            "discovered": [r.id for r in self.regions.values() if r.discovered],
            "visited": [r.id for r in self.regions.values() if r.visited]
        }

    def from_dict(self, data):
        if data.get("current_region"):
            self.set_current(data["current_region"])
        for rid in data.get("discovered", []):
            r = self.get_region(rid)
            if r:
                r.discover()
        for rid in data.get("visited", []):
            r = self.get_region(rid)
            if r:
                r.visit()

import json
import logging

from engine.paths import resource_path
from localization.localization_manager import loc_text

logger = logging.getLogger(__name__)


class Region:
    def __init__(self, data):
        self.id = data.get("id", "")
        self.name = data.get("name", self.id)
        self.type = data.get("type", "wilderness")  # city, forest, desert, mountain, dungeon, castle
        self.level_range = list(data.get("level_range", [1, 10]))
        self.biome = data.get("biome", "plains")
        self.music = data.get("music", "forest")
        self.safe = bool(data.get("safe", False))
        self.connections = list(data.get("connections", []))
        self.npcs = list(data.get("npcs", []))
        self.enemies = list(data.get("enemies", []))
        self.boss = data.get("boss")
        self.description = data.get("description", "")
        self.map_pos = tuple(data.get("map_pos", (0, 0)))
        self.requires_flag = data.get("requires_flag")  # a story condition (see story.director.check_condition)
        self.unlock_hint = data.get("unlock_hint")
        self.tower_gate = bool(data.get("tower_gate", False))
        self.discovered = False
        self.visited = False

    @property
    def display_name(self):
        return loc_text(self.name, self.id)

    @property
    def display_description(self):
        return loc_text(self.description, "")

    def discover(self):
        self.discovered = True

    def visit(self):
        self.visited = True
        self.discover()


class WorldMap:
    def __init__(self, data_path=None):
        self.data_path = data_path or resource_path("data", "world.json")
        self.regions = {}
        self.current_region = None
        self._load()

    def _load(self):
        try:
            with open(self.data_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, ValueError) as exc:
            logger.error("Cannot load world data %s: %s", self.data_path, exc)
            data = {}
        for rdata in data.get("world_regions", []):
            region = Region(rdata)
            self.regions[region.id] = region
        # make every connection two-way and drop links to unknown regions
        for region in self.regions.values():
            region.connections = [c for c in region.connections if c in self.regions]
        for region in list(self.regions.values()):
            for cid in region.connections:
                other = self.regions[cid]
                if region.id not in other.connections:
                    other.connections.append(region.id)

    def get_region(self, region_id):
        return self.regions.get(region_id)

    def list_regions(self):
        return list(self.regions.values())

    def get_connections(self, region_id):
        region = self.get_region(region_id)
        if region:
            return [self.regions[cid] for cid in region.connections if cid in self.regions]
        return []

    def set_current(self, region_id):
        region = self.get_region(region_id)
        if region:
            self.current_region = region
            region.visit()
            for other in self.get_connections(region_id):
                other.discover()
            return region
        return None

    def as_dict(self):
        return {
            "current_region": self.current_region.id if self.current_region else None,
            "discovered": [r.id for r in self.regions.values() if r.discovered],
            "visited": [r.id for r in self.regions.values() if r.visited],
        }

    def from_dict(self, data):
        for rid in data.get("discovered", []):
            r = self.get_region(rid)
            if r:
                r.discover()
        for rid in data.get("visited", []):
            r = self.get_region(rid)
            if r:
                r.visit()
        if data.get("current_region") and self.get_region(data["current_region"]):
            self.set_current(data["current_region"])

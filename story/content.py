"""Cached access to the JSON game data in ``data/``."""

import json
import logging

from engine.paths import resource_path

logger = logging.getLogger(__name__)

_cache = {}


def load(name):
    """Load ``data/<name>.json`` once and return the parsed object ({} on error)."""
    if name not in _cache:
        path = resource_path("data", f"{name}.json")
        try:
            with open(path, "r", encoding="utf-8") as f:
                _cache[name] = json.load(f)
        except (OSError, ValueError) as exc:
            logger.error("Cannot load game data %s: %s", path, exc)
            _cache[name] = {}
    return _cache[name]


def world():
    return load("world")


def region_data(region_id):
    for r in world().get("world_regions", []):
        if r.get("id") == region_id:
            return r
    return None


def npc_data(npc_id):
    return world().get("npcs", {}).get(npc_id)


def enemy_data(enemy_type):
    return world().get("enemies", {}).get(enemy_type, {})


def boss_data(boss_id):
    return world().get("bosses", {}).get(boss_id)


def dialogues():
    return {d["dialogue_id"]: d for d in load("story_dialogues").get("dialogues", [])}


def quests():
    return load("quests").get("quests", {})


def skills():
    return load("skills").get("skills", {})


def clear_cache():
    _cache.clear()

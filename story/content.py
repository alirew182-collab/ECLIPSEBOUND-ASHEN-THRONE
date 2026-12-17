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
    """data/world.json plus the saga's people and their places (data/saga/world.json)."""
    if "_world" not in _cache:
        base = load("world")
        saga = load("saga/world")
        if saga:
            base = dict(base)
            base["npcs"] = dict(base.get("npcs", {}), **saga.get("npcs", {}))
            regions = []
            for r in base.get("world_regions", []):
                extra = saga.get("placements", {}).get(r.get("id"), [])
                regions.append(dict(r, npcs=list(r.get("npcs", [])) + extra) if extra else r)
            base["world_regions"] = regions
        _cache["_world"] = base
    return _cache["_world"]


def region_data(region_id):
    for r in world().get("world_regions", []):
        if r.get("id") == region_id:
            return r
    return None


def npc_data(npc_id):
    """A field NPC from world.json, or a character from data/characters.json (Tower people)."""
    return world().get("npcs", {}).get(npc_id) or characters().get(npc_id)


def characters():
    if "_characters" not in _cache:
        _cache["_characters"] = dict(load("characters").get("characters", {}),
                                     **load("saga/characters").get("characters", {}))
    return _cache["_characters"]


def enemy_data(enemy_type):
    return world().get("enemies", {}).get(enemy_type, {})


def boss_data(boss_id):
    return world().get("bosses", {}).get(boss_id)


def dialogues():
    """Story dialogues plus Tower scenes (floor events, memories) and character dialogues."""
    if "_dialogues" not in _cache:
        merged = {}
        for name in ("story_dialogues", "tower/events", "tower/character_dialogues", "saga/dialogues"):
            for d in load(name).get("dialogues", []):
                merged[d["dialogue_id"]] = d
        _cache["_dialogues"] = merged
    return _cache["_dialogues"]


def ending_codas():
    """Epilogue paragraphs chosen by the run (see director.ending_codas)."""
    return load("story_endings").get("codas", [])


def quests():
    if "_quests" not in _cache:
        _cache["_quests"] = dict(load("quests").get("quests", {}), **load("saga/quests").get("quests", {}))
    return _cache["_quests"]


def skills():
    return load("skills").get("skills", {})


def clear_cache():
    _cache.clear()

"""Tower structure from data/tower/strata.json and data/tower/floors.json.

A floor record::

    {"floor": 7, "stratum": "threshold", "name": {...}, "intro": {...}, "kind": "rune_order",
     "type": "logic", "params": {...}, "secret": {...} | null, "event": "dialogue id" | null,
     "memory": "memory id" | null, "haven": false, "masters": [], "hidden_until": null}
"""

from localization.localization_manager import loc_text
from story import content

FLOOR_TYPES = ("exploration", "logic", "combat", "mastery", "social", "survival", "hidden")


def strata():
    return content.load("tower/strata").get("strata", [])


def floors():
    return content.load("tower/floors").get("floors", [])


def total_floors():
    return len(floors()) or 30


def floor_data(number):
    for f in floors():
        if f["floor"] == number:
            return f
    return None


def stratum_of(number):
    for s in strata():
        if s["first"] <= number <= s["last"]:
            return s
    return None


def floor_name(number):
    data = floor_data(number)
    return loc_text(data.get("name"), str(number)) if data else str(number)


def known(number, player):
    """Floors of a stratum stay '???' until the player stands on its first floor."""
    s = stratum_of(number)
    if s is None:
        return True
    reached = player.tower.max_floor_reached + 1
    return reached >= s["first"]


def memory(memory_id):
    for m in content.load("tower/events").get("memories", []):
        if m["id"] == memory_id:
            return m
    return None

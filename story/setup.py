"""Attach the story definitions (routes, endings, journal secrets) to a player.

Definitions always come from ``data/*.json``; saved state (unlocked / seen /
revealed) is preserved, so content fixes in new versions reach old saves.
"""

from story import content
from story.endings import Ending
from story.routes import Route
from story.secret_journal import SecretEntry


def attach_story_content(player):
    _attach_routes(player)
    _attach_endings(player)
    _attach_secrets(player)
    # Silent check: opens the starting path in a new game and migrates saves made before paths were tracked.
    player.route_manager.check_unlocks(player.story_flags, player.ngplus.playthrough_count + 1)


def _attach_routes(player):
    manager = player.route_manager
    for rd in content.load("story_routes").get("routes", []):
        old = manager.routes.get(rd["route_id"])
        route = Route(rd["route_id"], rd.get("name", rd["route_id"]), rd.get("description", ""),
                      rd.get("unlock_conditions"), rd.get("consequences"), rd.get("is_main", False))
        route.chapters = rd.get("chapters", [])
        route.branch_point = rd.get("branch_point")
        if old:
            route.unlocked, route.completed = old.unlocked, old.completed
        manager.routes[route.route_id] = route


def _attach_endings(player):
    manager = player.ending_manager
    known = {ed["ending_id"] for ed in content.load("story_endings").get("endings", [])}
    for gone in [eid for eid in manager.endings if eid not in known]:  # endings removed in 0.11
        del manager.endings[gone]
    for ed in content.load("story_endings").get("endings", []):
        old = manager.endings.get(ed["ending_id"])
        ending = Ending(ed["ending_id"], ed.get("name", ed["ending_id"]), ed.get("category", "neutral"),
                        ed.get("description", ""), ed.get("unlock_conditions"), ed.get("epilogue_text"),
                        ed.get("requires_ng_plus", False), ed.get("secret_hint", ""))
        ending.priority = ed.get("priority", 0)
        if old:
            ending.unlocked, ending.seen = old.unlocked, old.seen
        manager.endings[ending.ending_id] = ending


def _attach_secrets(player):
    journal = player.secret_journal
    known = {sd["entry_id"] for sd in content.load("story_secrets").get("secrets", [])}
    for gone in [eid for eid in journal.entries if eid not in known]:
        del journal.entries[gone]
    for sd in content.load("story_secrets").get("secrets", []):
        old = journal.entries.get(sd["entry_id"])
        entry = SecretEntry(sd["entry_id"], sd.get("title", sd["entry_id"]), sd.get("category", "lore"),
                            sd.get("description", ""), sd.get("content", ""), sd.get("discover_condition"),
                            revealed=bool(old.revealed) if old else bool(sd.get("revealed", False)))
        journal.entries[entry.entry_id] = entry
    journal.revealed_order = [eid for eid in journal.revealed_order if eid in journal.entries]

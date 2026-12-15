"""Factions, the world's own clock and where people are.

The world does not wait for the hero. data/tower/timeline.json lists events that happen when the
hero's highest floor passes a mark ("while you climbed, ..."), with or without him. Each event
has outcomes chosen by conditions the hero may or may not have met in time, and effects:
faction standing, character fates, flags. Characters move along their ``schedule`` in
data/characters.json (a location per stretch of the climb).
"""

from localization.localization_manager import loc_text, t
from story import content, director

NEWS = (200, 190, 240)


class Factions:
    def __init__(self):
        self.standing = {}  # faction id -> -100..100
        self.member = None  # the one faction the hero has sworn to
        self.expelled = []

    def get(self, fid):
        return self.standing.get(fid, 0)

    def change(self, fid, delta):
        self.standing[fid] = max(-100, min(100, self.get(fid) + int(delta)))
        info = factions().get(fid, {})
        for enemy in info.get("enemies", []):  # helping one side costs a little with its enemies
            if delta > 0:
                self.standing[enemy] = max(-100, self.get(enemy) - int(delta) // 3)
        if self.member == fid and self.get(fid) < -20:
            self.member = None
            self.expelled.append(fid)
        return self.standing[fid]

    def can_join(self, player, fid):
        info = factions().get(fid)
        if not info or fid in self.expelled or self.member == fid:
            return False
        return director.check_condition(player, info.get("join", "")) and self.get(fid) >= info.get("join_standing", 20)

    def join(self, player, fid):
        if not self.can_join(player, fid):
            return False
        if self.member:
            self.change(self.member, -30)  # leaving is remembered
        self.member = fid
        player.story_flags.set_flag(f"member_{fid}")
        return True

    def as_dict(self):
        return {"standing": self.standing, "member": self.member, "expelled": self.expelled}

    @classmethod
    def from_dict(cls, d):
        f = cls()
        d = d or {}
        f.standing = dict(d.get("standing", {}))
        f.member = d.get("member")
        f.expelled = list(d.get("expelled", []))
        return f


def factions():
    return content.load("tower/factions").get("factions", {})


def timeline():
    return content.load("tower/timeline").get("events", [])


def advance(player, floor):
    """Run every timeline event whose mark the hero has passed. Returns news notes."""
    notes = []
    for ev in timeline():
        flag = f"event_{ev['id']}"
        if floor < ev["at_floor"] or player.story_flags.has_flag(flag):
            continue
        player.story_flags.set_flag(flag)
        outcome = next((o for o in ev["outcomes"] if director.check_condition(player, o.get("if", ""))), None)
        if outcome is None:
            continue
        player.story_flags.set_flag(f"{flag}_{outcome['id']}")
        apply_effects(player, outcome.get("effects", []))
        notes.append((t("world.news", news=loc_text(outcome.get("news"), "")), NEWS))
    return notes


def apply_effects(player, effects):
    """Effects use dialogue result tokens plus ``fate:<char>:<status>``."""
    tokens = []
    for eff in effects:
        if eff.startswith("fate:"):
            _, char_id, status = eff.split(":", 2)
            player.relations.set_status(char_id, status)
        else:
            tokens.append(eff)
    if tokens:
        director.apply_result(player, ", ".join(tokens), player.quest_system)


def location(player, char_id):
    """('floor', n) | ('region', id) | None for where the character is now."""
    info = content.characters().get(char_id) or {}
    if player.relations.status(char_id) in ("dead", "missing", "gone"):
        return None
    progress = player.tower.max_floor_reached
    for step in info.get("schedule", []):
        if progress <= step.get("until_floor", 999) and director.check_condition(player, step.get("if", "")):
            kind, _, where = step["where"].partition(":")
            return (kind, int(where) if kind == "floor" else where)
    return None


def people_on_floor(player, floor):
    return [cid for cid in content.characters() if location(player, cid) == ("floor", floor)]


def news(player):
    """Every event that already happened, newest first, for the codex."""
    out = []
    for ev in timeline():
        for o in ev["outcomes"]:
            if player.story_flags.has_flag(f"event_{ev['id']}_{o['id']}"):
                out.append((ev["at_floor"], loc_text(o.get("news"), "")))
    return sorted(out, reverse=True)

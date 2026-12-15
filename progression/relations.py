"""Relationships with characters: trust, respect, rivalry, debt and affection, a memory of what
the hero did, life status, and romance.

Romance follows the player's choices. Each romanceable character (data/characters.json ->
``romance``) has a stance on sharing the hero:

* ``exclusive``        — leaves if the hero takes another partner (or is caught hiding one);
* ``shared``           — accepts other partners;
* ``shared_if_trust``  — accepts them only while her trust is at or above ``trust_needed``.

So the outcome can be no one, one partner, one wife, two wives or a larger household — whatever
the choices and the characters' own natures make possible. A hidden second partner is found out
on a later floor (see ``check_discovery``); that is a betrayal the characters remember.
"""

from localization.localization_manager import loc_text, t
from story import content

AXES = ("trust", "respect", "rivalry", "debt", "affection")
STAGES = ("none", "interest", "close", "courting", "partner", "betrothed", "married")
COMMITTED = STAGES.index("partner")
LOW, HIGH = -100, 100


def stage_index(stage):
    return STAGES.index(stage) if stage in STAGES else 0


class Relations:
    def __init__(self):
        self.people = {}  # char_id -> {"trust": 0, ..., "memory": [], "status": "alive"}
        self.romance = {}  # char_id -> stage
        self.hidden = {}  # char_id -> floor reached when the hero hid this partner from the others
        self.ended = {}  # char_id -> reason ("left_for_another", "betrayed", "declined")

    # ------------------------------------------------------------ basics
    def person(self, char_id):
        if char_id not in self.people:
            self.people[char_id] = {axis: 0 for axis in AXES}
            self.people[char_id].update({"memory": [], "status": "alive", "met": False})
        return self.people[char_id]

    def get(self, char_id, axis):
        return self.person(char_id).get(axis, 0)

    def change(self, char_id, axis, delta):
        p = self.person(char_id)
        p[axis] = max(LOW, min(HIGH, p.get(axis, 0) + delta))
        return p[axis]

    def remember(self, char_id, event):
        mem = self.person(char_id)["memory"]
        if event not in mem:
            mem.append(event)

    def remembers(self, char_id, event):
        return event in self.person(char_id)["memory"]

    def meet(self, char_id):
        self.person(char_id)["met"] = True

    def set_status(self, char_id, status):
        self.person(char_id)["status"] = status

    def status(self, char_id):
        return self.person(char_id)["status"]

    def attitude(self, char_id):
        """A word for the character's current feeling, for the codex (not the numbers)."""
        p = self.person(char_id)
        if p["status"] != "alive":
            return p["status"]
        if p["rivalry"] >= 40:
            return "rival"
        score = p["trust"] + p["respect"] // 2 + p["affection"] // 2
        if score >= 60:
            return "devoted"
        if score >= 25:
            return "friendly"
        if score <= -40:
            return "hostile"
        if score <= -10:
            return "wary"
        return "neutral"

    # ------------------------------------------------------------ romance
    def stage(self, char_id):
        return self.romance.get(char_id, "none")

    def partners(self):
        return [c for c, s in self.romance.items() if stage_index(s) >= COMMITTED]

    def spouses(self):
        return [c for c, s in self.romance.items() if s == "married"]

    def romance_rule(self, char_id):
        return (content.characters().get(char_id) or {}).get("romance") or {}

    def accepts_others(self, char_id):
        rule = self.romance_rule(char_id)
        stance = rule.get("stance", "exclusive")
        if stance == "shared":
            return True
        if stance == "shared_if_trust":
            return self.get(char_id, "trust") >= int(rule.get("trust_needed", 40))
        return False

    def advance(self, char_id, target, honest=True, floor=0):
        """Move a romance to ``target`` stage. Committing to a second partner asks every current
        partner; honest=False hides the new partner (discovered later). Returns notes."""
        rule = self.romance_rule(char_id)
        if not rule or self.status(char_id) != "alive" or char_id in self.ended:
            return []
        notes = []
        new_index = stage_index(target)
        if new_index >= COMMITTED and stage_index(self.stage(char_id)) < COMMITTED:
            for other in self.partners():
                if other == char_id:
                    continue
                if honest:
                    if self.accepts_others(other):
                        self.remember(other, f"accepted_{char_id}")
                        notes.append(("romance.accepts", other))
                    else:
                        notes.extend(self._leave(other, "left_for_another"))
                else:
                    self.hidden[char_id] = floor
            if honest and not self.accepts_others(char_id) and self.partners():
                # she will not share the hero either: she says no
                self.ended[char_id] = "declined"
                self.remember(char_id, "refused_to_share")
                self.change(char_id, "affection", -20)
                return notes + [("romance.declined", char_id)]
        self.romance[char_id] = STAGES[max(new_index, stage_index(self.stage(char_id)))]
        self.change(char_id, "affection", 10)
        notes.append((f"romance.stage_{self.romance[char_id]}", char_id))
        return notes

    def _leave(self, char_id, reason):
        self.romance[char_id] = "none"
        self.ended[char_id] = reason
        self.remember(char_id, reason)
        self.change(char_id, "trust", -40)
        self.change(char_id, "affection", -50)
        return [("romance.left", char_id)]

    def end(self, char_id):
        """The hero ends it himself."""
        if self.stage(char_id) != "none":
            return self._leave(char_id, "ended_by_hero")
        return []

    def check_discovery(self, floor):
        """Hidden partners are found out after five more floors: every partner who would not share
        leaves, and the hidden one learns she was hidden."""
        notes = []
        for hidden_id, since in list(self.hidden.items()):
            if floor - since < 5:
                continue
            del self.hidden[hidden_id]
            for other in self.partners():
                if other != hidden_id and not self.accepts_others(other):
                    self.remember(other, "betrayed")
                    notes.extend(self._leave(other, "betrayed"))
            self.remember(hidden_id, "was_hidden")
            self.change(hidden_id, "trust", -25)
            if not self.accepts_others(hidden_id) and hidden_id in self.partners():
                notes.extend(self._leave(hidden_id, "betrayed"))
        return notes

    def outcome(self):
        """alone | partner | married | two_wives | household (3+ committed), for epilogues."""
        partners, spouses = self.partners(), self.spouses()
        if len(partners) >= 3:
            return "household"
        if len(spouses) >= 2:
            return "two_wives"
        if spouses:
            return "married"
        if partners:
            return "partner"
        return "alone"

    # ------------------------------------------------------------ text
    @staticmethod
    def name(char_id):
        return loc_text((content.characters().get(char_id) or content.npc_data(char_id) or {}).get("name"), char_id)

    def note_text(self, key, char_id):
        return t(key, name=self.name(char_id))

    # ------------------------------------------------------------ save
    def as_dict(self):
        return {"people": self.people, "romance": self.romance, "hidden": self.hidden, "ended": self.ended}

    @classmethod
    def from_dict(cls, data):
        r = cls()
        data = data or {}
        r.people = {k: dict(v) for k, v in data.get("people", {}).items()}
        r.romance = dict(data.get("romance", {}))
        r.hidden = {k: int(v) for k, v in data.get("hidden", {}).items()}
        r.ended = dict(data.get("ended", {}))
        return r

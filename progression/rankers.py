"""Climber ranks, renown, the public and the hidden ranking, titles and contracts.

A rank is not a level. It needs renown (earned by real deeds: first clears, secrets, flawless
floors, spared guardians, contracts) AND the exam of that rank: the guardian floor named in
data/tower/rankers.json. The public ranking of the Registry lists famous climbers whose scores
move as the Tower moves; the hidden ranking (the Loom's own ledger) opens with the Index.
"""

from localization.localization_manager import loc_text, t
from story import content, director

GOLD, BLUE = (240, 200, 110), (150, 200, 255)


def data():
    return content.load("tower/rankers")


def ranks():
    return data().get("ranks", [])


def rankers():
    return data().get("rankers", {})


def contracts():
    return data().get("contracts", {})


class Ranking:
    def __init__(self):
        self.renown = 0
        self.rank = 0  # index into ranks()
        self.titles = []
        self.floor_records = {}  # floor -> {"mistakes", "time", "secret", "type"}
        self.contracts_active = []
        self.contracts_done = []
        self.daily = {}  # date -> best {"time", "mistakes"} of the daily trial (tower/daily.py)
        self.endless_best = 0  # deepest floor of the Endless Stair (tower/endless.py)

    def rank_name(self, index=None):
        rs = ranks()
        i = self.rank if index is None else index
        return loc_text(rs[i]["name"], str(i)) if 0 <= i < len(rs) else "?"

    def next_rank(self):
        rs = ranks()
        return rs[self.rank + 1] if self.rank + 1 < len(rs) else None

    def check_rank(self, player):
        """Promote while renown and the exam allow. Returns notes."""
        notes = []
        while True:
            nxt = self.next_rank()
            if nxt is None or nxt.get("hidden") and not director.check_condition(player, nxt.get("condition", "")):
                break
            exam = nxt.get("exam_floor")
            if self.renown < nxt["renown"] or (exam and exam not in player.tower.completed_floors):
                break
            self.rank += 1
            notes.append((t("rank.promoted", rank=self.rank_name()), GOLD))
        return notes

    def add_renown(self, amount):
        self.renown = max(0, self.renown + int(amount))

    def give_title(self, title_id):
        if title_id not in self.titles:
            self.titles.append(title_id)
            return True
        return False

    def as_dict(self):
        return {"renown": self.renown, "rank": self.rank, "titles": self.titles,
                "floor_records": {str(k): v for k, v in self.floor_records.items()},
                "contracts_active": self.contracts_active, "contracts_done": self.contracts_done,
                "daily": self.daily, "endless_best": self.endless_best}

    @classmethod
    def from_dict(cls, d):
        r = cls()
        d = d or {}
        r.renown = int(d.get("renown", 0))
        r.rank = int(d.get("rank", 0))
        r.titles = list(d.get("titles", []))
        r.floor_records = {int(k): v for k, v in d.get("floor_records", {}).items()}
        r.contracts_active = list(d.get("contracts_active", []))
        r.contracts_done = list(d.get("contracts_done", []))
        r.daily = dict(d.get("daily", {}))
        r.endless_best = int(d.get("endless_best", 0))
        return r


def floor_renown(floor, challenge, first):
    """Renown for one cleared floor."""
    if not first:
        return 0
    amount = 3 + floor // 2
    if challenge.mistakes == 0 and challenge.kind not in ("waves", "survive"):
        amount += 3
    if challenge.secret and challenge.secret.found:
        amount += 15
    if challenge.kind == "guardian":
        amount += 25 if not getattr(challenge.boss, "spared", False) else 35
    return amount


def _contract_met(contract, floor, challenge, player):
    if contract.get("floor") and contract["floor"] != floor:
        return False
    cond = contract.get("condition", "")
    if cond == "no_mistakes":
        return challenge.mistakes == 0
    if cond == "untouched":
        return challenge.hits_taken == 0
    if cond == "secret":
        return bool(challenge.secret and challenge.secret.found)
    if cond == "spare":
        return bool(getattr(getattr(challenge, "boss", None), "spared", False))
    return director.check_condition(player, cond)


def on_floor_cleared(player, floor, challenge):
    """Renown, contracts, titles, rank exams, the world's own clock. Returns notes."""
    ranking = player.ranking
    first = floor not in ranking.floor_records
    old = ranking.floor_records.get(floor, {})
    ranking.floor_records[floor] = {
        "mistakes": min(challenge.mistakes, old.get("mistakes", challenge.mistakes)),
        "time": round(min(challenge.time, old.get("time", challenge.time)), 1),
        "type": challenge.type, "kind": challenge.kind,
        "secret": bool(old.get("secret") or (challenge.secret and challenge.secret.found)),
    }
    notes = []
    gain = floor_renown(floor, challenge, first)
    for cid in list(ranking.contracts_active):
        c = contracts().get(cid)
        if c and _contract_met(c, floor, challenge, player):
            ranking.contracts_active.remove(cid)
            ranking.contracts_done.append(cid)
            gain += int(c.get("renown", 10))
            player.gold += int(c.get("gold", 0))
            for fac, delta in c.get("factions", {}).items():
                player.factions.change(fac, delta)
            notes.append((t("rank.contract_done", name=loc_text(c.get("name"), cid)), GOLD))
    if gain:
        ranking.add_renown(gain)
        notes.append((t("rank.renown", n=gain), BLUE))
    for title_id, title in data().get("titles", {}).items():
        if title_id not in ranking.titles and director.check_condition(player, title.get("condition", "!flag:x")):
            if title_count_ok(player, title):
                ranking.give_title(title_id)
                notes.append((t("rank.title", name=loc_text(title.get("name"), title_id)), GOLD))
    notes += ranking.check_rank(player)
    from progression import world_state
    notes += world_state.advance(player, floor)
    if player.relations.hidden:
        for key, char_id in player.relations.check_discovery(floor):
            notes.append((player.relations.note_text(key, char_id), (235, 110, 95)))
    return notes


def title_count_ok(player, title):
    """Titles may also ask for a number of flawless floors of a type."""
    need = title.get("flawless")
    if not need:
        return True
    kind, count = need
    done = sum(1 for r in player.ranking.floor_records.values()
               if r.get("mistakes", 1) == 0 and (kind == "any" or r.get("type") == kind))
    return done >= count


def public_ranking(player):
    """[(name, score, rank name, is_hero, status)] sorted by score: the Registry's board."""
    progress = player.tower.max_floor_reached
    rows = []
    for rid, r in rankers().items():
        if r.get("hidden_only"):
            continue
        status = player.relations.status(rid)
        if status == "dead" and not r.get("listed_dead"):
            continue
        score = r["score"] + int(r.get("growth", 0) * min(progress, r.get("stops_at", 100)))
        rows.append((loc_text(r["name"], rid), score, loc_text(r.get("rank"), ""), False, status))
    rows.append((player.name, player.ranking.renown, player.ranking.rank_name(), True, "alive"))
    rows.sort(key=lambda row: -row[1])
    return rows


def hidden_ranking(player):
    """The Loom's ledger: anchors and the cycles they held. Opens with flag ``index_read``."""
    if not player.story_flags.has_flag("index_read"):
        return []
    cycles = player.ngplus.playthrough_count + 1
    rows = [(loc_text(r["name"], rid), r["cycles"]) for rid, r in data().get("ledger", {}).items()]
    rows.append((player.name, 99 + cycles))
    rows.sort(key=lambda row: -row[1])
    return rows


def available_contracts(player):
    ranking = player.ranking
    out = []
    for cid, c in contracts().items():
        if cid in ranking.contracts_done or cid in ranking.contracts_active:
            continue
        if c.get("floor", 0) in player.tower.completed_floors:
            continue
        if director.check_condition(player, c.get("requires", "")):
            out.append((cid, c))
    return out


def accept_contract(player, cid):
    if cid in contracts() and cid not in player.ranking.contracts_active and len(player.ranking.contracts_active) < 3:
        player.ranking.contracts_active.append(cid)
        return True
    return False

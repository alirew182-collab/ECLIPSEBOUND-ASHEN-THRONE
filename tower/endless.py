"""The Endless Stair: after the hundredth floor is cleared, the Tower keeps going. Floors 101 and up
are drawn from a seed (the same depth is always the same floor), mix the challenge kinds, add a
rule, and grow harder. The deepest floor reached is the record kept in the ranking and shown
on the map.

A run starts at floor 101; dying or leaving ends it. Each cleared floor pays gold; every tenth
pays a random boon the hero does not have yet.
"""
import random

from tower import floors

START = 101
RULES = (None, "no_potions", "no_dash", "no_basic", "no_skills", "untouched")
KINDS = ("waves", "waves", "survive", "sigils", "rune_order", "liar", "dark", "duel")
RUNE_RULES = ("ascending", "descending", "odd_even", "echo", "mirror")
DUEL_WARDS = ("skills", "after_dash", "back")
NAMES = [({"en": "The Unwritten Stair", "ru": "Ненаписанная лестница"}),
         ({"en": "A Landing Nobody Built", "ru": "Площадка, которую никто не строил"}),
         ({"en": "The Draft Room", "ru": "Черновая комната"}),
         ({"en": "Blank Steps", "ru": "Пустые ступени"}),
         ({"en": "The Margin", "ru": "Поле листа"})]


def unlocked(player):
    return player.story_flags.has_flag("loom_reached") or 100 in player.tower.completed_floors


def is_endless(floor):
    return floor >= START


def floor_data(n):
    """A generated floor record in the same shape as data/tower/floors.json."""
    rng = random.Random(n * 7451)
    depth = n - START
    kind = KINDS[rng.randrange(len(KINDS))]
    rule = RULES[rng.randrange(len(RULES))]
    if kind == "waves":
        params = {"waves": 3 + min(2, depth // 20)}
        if rule:
            params["rule"] = rule
        if rule == "untouched":
            params["max_hits"] = max(3, 8 - depth // 15)
        ftype = "combat"
    elif kind == "survive":
        params = {"seconds": 60 + min(60, depth), "every": max(1.6, 3.5 - depth * 0.03), "cap": 8 + min(6, depth // 10),
                  "drain": 0.0}
        ftype = "survival"
    elif kind == "sigils":
        params = {"count": 4 + min(4, depth // 15), "guards": True}
        ftype = "exploration"
    elif kind == "rune_order":
        params = {"runes": 5 + min(4, depth // 12), "rule": RUNE_RULES[rng.randrange(len(RUNE_RULES))]}
        ftype = "logic"
    elif kind == "liar":
        params = {}
        ftype = "logic"
    elif kind == "dark":
        params = {"lanterns": 3 + min(3, depth // 20), "radius": max(150, 210 - depth)}
        ftype = "survival"
    else:
        params = {"enemy": rng.choice(("knight", "golem", "drake", "shadow")), "ward": rng.choice(DUEL_WARDS)}
        ftype = "combat"
    base = NAMES[rng.randrange(len(NAMES))]
    name = {"en": f"{base['en']} ({n})", "ru": f"{base['ru']} ({n})"}
    return {"floor": n, "name": name, "intro": None, "kind": kind, "type": ftype, "params": params, "secret": None,
            "event": None, "after": None, "memory": None, "haven": False, "masters": [], "stratum": "unwritten",
            "endless": True}


def data(n):
    return floor_data(n) if is_endless(n) else floors.floor_data(n)


def enemy_level(n):
    return 93 + (n - 100) * 2


def waves(n):
    rng = random.Random(n * 7919)
    stratum = floors.strata()[-1] if floors.strata() else {}
    pool = stratum.get("enemies") or ["shadow", "wraith", "knight", "drake", "golem"]
    count = 4 + min(4, (n - START) // 25)
    return [[rng.choice(pool) for _ in range(4 + min(5, (n - START) // 12) + w)] for w in range(count)]


def record(player, floor):
    """Keep the deepest endless floor cleared. Returns True on a new record."""
    best = player.ranking.endless_best
    if floor > best:
        player.ranking.endless_best = floor
        return True
    return False


def reward(player, floor):
    gold = 400 + (floor - 100) * 40
    player.gold += gold
    return gold

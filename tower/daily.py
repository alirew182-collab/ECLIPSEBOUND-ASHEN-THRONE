"""The daily trial: one floor a day, the same for everyone on that date, with one rule and a time
limit. The best result of each day is kept; days in a row make a streak. The first clear of a day
pays gold and renown.
"""
import datetime
import random

from tower import floors, stars

RULES = ("no_potions", "no_dash", "no_basic", "no_skills")
KINDS = ("waves", "survive", "sigils", "rune_order", "liar", "duel", "traitor", "dark", "guardian")


def today():
    return datetime.date.today().isoformat()


def trial(player, date=None):
    """{"date", "floor", "rule", "limit"} for ``date``: the floor is drawn from those the hero has
    reached (at least the first ten), so a beginner gets an early floor."""
    date = date or today()
    seed = int(date.replace("-", ""))
    rng = random.Random(seed)
    top = max(10, min(floors.total_floors(), player.tower.max_floor_reached + 1))
    choices = [f["floor"] for f in floors.floors() if f["floor"] <= top and f.get("kind") in KINDS]
    floor = rng.choice(choices)
    rule = rng.choice(RULES)
    kind = (floors.floor_data(floor) or {}).get("kind")
    if kind == "duel" and rule == "no_skills":
        rule = "no_potions"  # some duels can only be won with techniques
    return {"date": date, "floor": floor, "rule": rule, "limit": int(stars.par_time(floor) * 2)}


def record(player, date, seconds, mistakes):
    """Keep the best result of the day. Returns True on the first clear of that day."""
    daily = player.ranking.daily
    first = date not in daily
    old = daily.get(date)
    if old is None or (mistakes, seconds) < (old["mistakes"], old["time"]):
        daily[date] = {"time": round(seconds, 1), "mistakes": mistakes}
    return first


def streak(player, date=None):
    day = datetime.date.fromisoformat(date or today())
    n = 0
    while day.isoformat() in player.ranking.daily:
        n += 1
        day -= datetime.timedelta(days=1)
    return n


def reward(player, date=None):
    """Gold and renown for the first clear of a day; a streak raises both."""
    s = min(7, streak(player, date))
    gold = 200 + 100 * s
    renown = 5 + 2 * s
    player.gold += gold
    player.ranking.add_renown(renown)
    return gold, renown

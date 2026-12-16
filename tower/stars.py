"""Stars per floor (0..3), for the Tower map and replays.

* 1 star: the floor is cleared;
* 2 stars: cleared without a mistake (wrong rune, wrong door, wrong accusation, failed trial...);
* 3 stars: the floor's secret found, or, on a floor without a secret, cleared within its par time.

Stars come from ``player.ranking.floor_records`` (best result per floor), so replaying a floor
can only raise them.
"""

from tower import floors

PAR_SECONDS = {"guardian": 150, "haven": 120, "survive": 100}


def par_time(floor):
    kind = (floors.floor_data(floor) or {}).get("kind", "waves")
    return PAR_SECONDS.get(kind, 90) + floor // 2


def of(player, floor):
    rec = player.ranking.floor_records.get(floor)
    if rec is None or floor not in player.tower.completed_floors:
        return 0
    stars = 1
    if rec.get("mistakes", 1) == 0:
        stars += 1
    data = floors.floor_data(floor) or {}
    if data.get("secret"):
        stars += 1 if (rec.get("secret") or player.story_flags.has_flag(f"tower_secret_{floor}")) else 0
    elif rec.get("time", 9999) <= par_time(floor):
        stars += 1
    return stars


def total(player):
    return sum(of(player, f) for f in player.ranking.floor_records)


def maximum():
    return 3 * floors.total_floors()

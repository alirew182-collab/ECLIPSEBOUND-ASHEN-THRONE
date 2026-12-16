"""Tower Boons: after a haven's warden lets the hero up, the settlement offers three boons and the
hero keeps one. Boons last for the current cycle and stack; the choice is the build.

Kept as story flags ``boon_<id>`` (saved with the game, cleared by a new cycle).
"""
import random

from localization.localization_manager import loc_text

BOONS = {
    "iron_skin": ({"en": "Iron Skin", "ru": "Железная кожа"}, {"en": "+12 defence", "ru": "+12 к защите"}, {"DEFENSE": 12}),
    "deep_lungs": ({"en": "Deep Lungs", "ru": "Глубокие лёгкие"}, {"en": "+60 HP", "ru": "+60 ОЗ"}, {"HP": 60}),
    "clear_well": ({"en": "Clear Well", "ru": "Чистый колодец"}, {"en": "+40 MP", "ru": "+40 ОМ"}, {"MP": 40}),
    "keen_eye": ({"en": "Keen Eye", "ru": "Зоркий глаз"}, {"en": "+6% critical chance", "ru": "+6% к шансу крита"}, {"CRIT": 6}),
    "heavy_hand": ({"en": "Heavy Hand", "ru": "Тяжёлая рука"}, {"en": "+8 attack", "ru": "+8 к атаке"}, {"ATTACK": 8}),
    "red_thirst": ({"en": "Red Thirst", "ru": "Красная жажда"}, {"en": "+4% lifesteal", "ru": "+4% вампиризма"}, {"LIFESTEAL": 4}),
    "climbers_luck": ({"en": "Climber's Luck", "ru": "Удача восходящего"}, {"en": "+5 LUCK, +10% XP", "ru": "+5 УДАЧ, +10% опыта"},
                      {"LUCK": 5, "EXP": 10}),
    "old_strength": ({"en": "Old Strength", "ru": "Старая сила"}, {"en": "+5 STR", "ru": "+5 СИЛ"}, {"STR": 5}),
    "light_feet": ({"en": "Light Feet", "ru": "Лёгкие ноги"}, {"en": "+5 AGI", "ru": "+5 ЛОВ"}, {"AGI": 5}),
    "sharp_mind": ({"en": "Sharp Mind", "ru": "Острый ум"}, {"en": "+5 INT", "ru": "+5 ИНТ"}, {"INT": 5}),
    "quiet_heart": ({"en": "Quiet Heart", "ru": "Тихое сердце"}, {"en": "+5 WIS", "ru": "+5 МУД"}, {"WIS": 5}),
    "thick_blood": ({"en": "Thick Blood", "ru": "Густая кровь"}, {"en": "+5 VIT", "ru": "+5 ЖИВ"}, {"VIT": 5}),
    "warded_coat": ({"en": "Warded Coat", "ru": "Заговорённый плащ"}, {"en": "+5 to all resistances", "ru": "+5 ко всем сопротивлениям"},
                    {"RESIST_ALL": 5}),
    "edge_of_ash": ({"en": "Edge of Ash", "ru": "Пепельная кромка"}, {"en": "+6% to all damage", "ru": "+6% ко всему урону"}, {"ALL_DMG": 6}),
    "every_bone": ({"en": "Every Bone", "ru": "Каждая кость"}, {"en": "+2 to all attributes", "ru": "+2 ко всем характеристикам"},
                   {"ALL_ATTR": 2}),
}


def taken(player):
    return [bid for bid in BOONS if player.story_flags.has_flag(f"boon_{bid}")]


def offer(player, floor, count=3):
    """Three boons not taken yet; the same floor always offers the same ones."""
    pool = [bid for bid in BOONS if bid not in taken(player)]
    rng = random.Random(floor * 4049 + player.ngplus.playthrough_count)
    rng.shuffle(pool)
    return pool[:count]


def offered_at(player, floor):
    return player.story_flags.has_flag(f"boon_floor_{floor}")


def take(player, bid, floor):
    player.story_flags.set_flag(f"boon_{bid}")
    player.story_flags.set_flag(f"boon_floor_{floor}")


def name(bid):
    return loc_text(BOONS[bid][0], bid)


def text(bid):
    return f"{name(bid)}: {loc_text(BOONS[bid][1], '')}"


_FLAGS = {f"boon_{bid}": bid for bid in BOONS}
_TOTALS = {}


def bonus(player, stat):
    taken_now = frozenset(player.story_flags.flags.intersection(_FLAGS))
    totals = _TOTALS.get(taken_now)
    if totals is None:
        totals = {}
        for flag in taken_now:
            for key, val in BOONS[_FLAGS[flag]][2].items():
                totals[key] = totals.get(key, 0) + val
        _TOTALS[taken_now] = totals
    return totals.get(stat, 0)

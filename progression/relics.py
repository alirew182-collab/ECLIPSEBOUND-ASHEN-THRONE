"""Secret items (relics): a catalog in data/tower/secret_items.json, tracked per run and across
runs (the NG+ archive). Relics are not cosmetic: their ``effects`` are dialogue result tokens
(flags, variables, ``learn:<technique>``, ``rel:...``) and ``stats`` add to the hero's bonuses.
Some can only be found in a later cycle (``condition`` such as ``cycle >= 2`` or
``endings_seen >= 3``); ``carry`` relics return to the hero's hands at the start of every new
cycle once found.
"""

from localization.localization_manager import loc_text, t
from story import content, director

RARITY_COLORS = {"common": (200, 200, 200), "rare": (120, 170, 255), "epic": (190, 120, 255),
                 "legendary": (255, 190, 80), "mythic": (255, 110, 110), "ancient": (150, 230, 200),
                 "sealed": (170, 170, 190), "unique": (255, 240, 160)}
RARITIES = tuple(RARITY_COLORS)


def catalog():
    return content.load("tower/secret_items").get("items", {})


def owned(player):
    return [rid for rid in catalog() if has(player, rid)]


def has(player, rid):
    return player.story_flags.has_flag(f"relic_{rid}")


def grant(player, rid, game=None):
    """Give relic ``rid``. Returns [(text, color)]; nothing if already owned or unknown."""
    item = catalog().get(rid)
    if item is None or has(player, rid):
        return []
    player.story_flags.set_flag(f"relic_{rid}")
    if item.get("effects"):
        from progression import techniques
        tokens = []
        for eff in item["effects"]:
            if eff.startswith("learn:"):
                techniques.learn(player, eff[6:], source=f"relic:{rid}")
            else:
                tokens.append(eff)
        director.apply_result(player, ", ".join(tokens), player.quest_system)
    new = player.ngplus.remember("relics", rid)
    persist(player, game)
    color = RARITY_COLORS.get(item.get("rarity"), (230, 230, 230))
    notes = [(t("relic.found", name=loc_text(item.get("name"), rid),
                rarity=t(f"relic.rarity_{item.get('rarity', 'common')}")), color)]
    if not new:
        notes.append((t("relic.known_before"), (190, 170, 230)))
    return notes


def grant_secret(player, game, secret, floor):
    """A floor's hidden condition was met."""
    player.story_flags.set_flag(f"tower_secret_{floor}")
    notes = [(t("tower.secret_found"), (255, 230, 150))]
    if secret.get("relic"):
        notes += grant(player, secret["relic"], game)
    if secret.get("lore"):
        player.story_flags.set_flag(f"lore_{secret['lore']}")
        player.ngplus.remember("lore", secret["lore"])
    if secret.get("result"):
        director.apply_result(player, secret["result"], player.quest_system)
    return notes


def check_auto(player, game=None):
    """Relics that appear on their own when their condition holds (cross-cycle rewards)."""
    notes = []
    for rid, item in catalog().items():
        if item.get("auto") and not has(player, rid) and director.check_condition(player, item.get("condition", "")):
            notes += grant(player, rid, game)
    return notes


def carry_over(player):
    """At the start of a new cycle: relics marked ``carry`` that were found before come back, and the
    techniques known in earlier cycles become echoes (fusion method "echo")."""
    archive = player.ngplus.archive
    archive["techniques_past"] = sorted(set(archive.get("techniques_past", [])) | set(archive.get("techniques", [])))
    for rid, item in catalog().items():
        if item.get("carry") and player.ngplus.remembers("relics", rid) and not has(player, rid):
            player.story_flags.set_flag(f"relic_{rid}")
            director.apply_result(player, ", ".join(e for e in item.get("effects", []) if not e.startswith("learn:")),
                                  player.quest_system)


_TOTALS = {}


def bonus(player, stat):
    """Sum of ``stat`` over the relics the hero holds. Called many times per frame, so the totals are
    kept per set of owned relics (a set intersection finds that set without walking the catalog)."""
    cat = catalog()
    flags = _TOTALS.get("_flags")
    if flags is None or _TOTALS.get("_cat") is not cat:
        _TOTALS.clear()
        _TOTALS["_cat"] = cat
        flags = _TOTALS["_flags"] = {f"relic_{rid}": rid for rid in cat}
    owned = frozenset(player.story_flags.flags.intersection(flags))
    totals = _TOTALS.get(owned)
    if totals is None:
        totals = {}
        for flag in owned:
            for key, val in cat[flags[flag]].get("stats", {}).items():
                totals[key] = totals.get(key, 0) + val
        _TOTALS[owned] = totals
    return totals.get(stat, 0)


def persist(player, game):
    """Write the cross-cycle archive into the saved NG+ profile right away (not only at an ending),
    so a relic found in an unfinished run is still remembered."""
    if game is None:
        return
    profile = game.ngplus_profile() or player.ngplus.as_dict()
    archive = profile.setdefault("archive", {})
    for kind, ids in player.ngplus.archive.items():
        merged = list(dict.fromkeys(list(archive.get(kind, [])) + list(ids)))
        archive[kind] = merged
    game.save_manager.set_setting("ngplus_profile", profile)

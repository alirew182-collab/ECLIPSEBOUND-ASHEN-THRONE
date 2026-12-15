"""Skill icons drawn from what the skill does.

The icon is read in two layers:
- the emblem in the middle shows the damage type (blade, flame, snowflake, bolt, drop, crescent, sun);
- the mark around it shows how the skill hits: a streak for projectiles, rings for an area burst,
  an arc for a melee sweep, a dashed rim for passives.
Strong skills (damage multiplier 2.4 or more, the same threshold the field uses for the heavy sound)
get a gold rim. The background is tinted by class. A badge at the lower right names the status the skill applies; a mark at the upper left
names a special effect (stun, execute, critical bonus). Passives show the attribute they raise as the
emblem, a second attribute as a badge, and the size of the bonus as lit segments of the rim.
Icons are cached per skill and size.
"""
import math

import pygame

ELEMENT_COLORS = {
    "physical": (226, 214, 196), "fire": (255, 122, 52), "ice": (128, 208, 255), "lightning": (214, 222, 255),
    "poison": (140, 218, 84), "shadow": (176, 112, 226), "holy": (250, 228, 128),
}
STATUS_COLORS = {"poison": (140, 218, 84), "burn": (255, 122, 52), "chill": (128, 208, 255),
                 "shadow_blight": (176, 112, 226)}
STAT_COLORS = {"STR": (232, 112, 92), "VIT": (226, 178, 96), "AGI": (132, 214, 140), "INT": (120, 170, 255),
               "WIS": (110, 214, 214), "LUCK": (236, 220, 110)}
BG = (22, 19, 28)
# Background tint per class: skills with the same mechanics in one evolution line still look different.
CLASS_TINTS = {
    "Warrior": (120, 60, 40), "Berserker": (150, 30, 30), "Knight": (70, 80, 120), "Paladin": (140, 120, 50),
    "Spellblade": (60, 90, 140), "Assassin": (70, 50, 90), "Shadow Hunter": (40, 70, 60), "Mage": (40, 60, 130),
    "Necromancer": (60, 90, 50), "Summoner": (50, 110, 110), "Ranger": (60, 100, 40), "Arcane Sovereign": (110, 50, 130),
}
GOLD = (222, 180, 92)
_cache = {}


def mechanic(skill):
    """How the skill reaches enemies, mirroring world.field.Battlefield.use_skill."""
    if getattr(skill, "skill_type", getattr(skill, "type", "active")) == "passive":
        return "passive"
    if getattr(skill, "range", 0):
        return "burst_shot" if getattr(skill, "aoe", False) else "shot"
    if getattr(skill, "aoe", False):
        return "nova"
    return "sweep"


def skill_icon(skill, size=48):
    key = (getattr(skill, "skill_id", id(skill)), size)
    icon = _cache.get(key)
    if icon is None:
        icon = _cache[key] = _draw(skill, size)
    return icon


def _draw(skill, size):
    s = pygame.Surface((size, size), pygame.SRCALPHA)
    element = getattr(skill, "damage_type", None) or "physical"
    color = ELEMENT_COLORS.get(element, ELEMENT_COLORS["physical"])
    dim = tuple(c // 3 for c in color)
    c = size / 2
    tint = CLASS_TINTS.get(getattr(skill, "skill_class", ""), BG)
    pygame.draw.circle(s, tuple(int(b * 0.7 + t * 0.3) for b, t in zip(BG, tint, strict=True)), (c, c), size / 2 - 1)
    kind = mechanic(skill)
    w = max(1, size // 24)
    if kind == "shot" or kind == "burst_shot":
        for i in range(3):
            y = c + (i - 1) * size * 0.14
            pygame.draw.line(s, dim, (size * 0.12, y + size * 0.12), (c - size * 0.12, y), w + 1)
        if kind == "burst_shot":
            pygame.draw.circle(s, dim, (size * 0.68, c * 0.92), size * 0.3, w)
    elif kind == "nova":
        for r in (0.44, 0.36):
            pygame.draw.circle(s, dim, (c, c), size * r, w)
    elif kind == "sweep":
        rect = pygame.Rect(size * 0.1, size * 0.1, size * 0.8, size * 0.8)
        pygame.draw.arc(s, dim, rect, math.radians(200), math.radians(340), w + 2)
    if kind == "passive":
        _passive(s, skill, c, size, w)
        return s
    _emblem(s, element, color, c, size * 0.22, w)
    rim = GOLD if getattr(skill, "damage_multiplier", 1.0) >= 2.4 else tuple(min(255, v // 2 + 40) for v in color)
    pygame.draw.circle(s, rim, (c, c), size / 2 - 1, w + 1)
    status = getattr(skill, "status", None)
    if status in STATUS_COLORS:  # lower-right badge: the status left on the target
        bx, by, br = size * 0.8, size * 0.8, size * 0.15
        pygame.draw.circle(s, BG, (bx, by), br + w)
        pygame.draw.circle(s, STATUS_COLORS[status], (bx, by), br)
        pygame.draw.circle(s, BG, (bx - br * 0.3, by - br * 0.3), br * 0.35)
    _effect_mark(s, skill, size, w)
    return s


def _effect_mark(s, skill, size, w):
    """Upper-left mark for an effect beyond damage: stun star, execute chevron, critical diamond."""
    x, y, r = size * 0.2, size * 0.2, size * 0.13
    if getattr(skill, "stagger", 0.0):
        pygame.draw.circle(s, BG, (x, y), r + w)
        pts = [(x + math.cos(math.pi / 4 * i - math.pi / 2) * (r if i % 2 == 0 else r * 0.45),
                y + math.sin(math.pi / 4 * i - math.pi / 2) * (r if i % 2 == 0 else r * 0.45)) for i in range(8)]
        pygame.draw.polygon(s, (255, 236, 150), pts)
    elif getattr(skill, "execute_bonus", 0.0):
        pygame.draw.circle(s, BG, (x, y), r + w)
        pygame.draw.lines(s, (240, 90, 80), False, [(x - r, y - r * 0.5), (x, y + r * 0.6), (x + r, y - r * 0.5)], w + 2)
    elif getattr(skill, "crit_bonus", 0.0):
        pygame.draw.circle(s, BG, (x, y), r + w)
        pygame.draw.polygon(s, (255, 214, 90), [(x, y - r), (x + r * 0.7, y), (x, y + r), (x - r * 0.7, y)])


def _passive(s, skill, c, size, w):
    """Passive: emblem of the main attribute, badge of the second one, rim segments = bonus size."""
    stats = sorted(getattr(skill, "stats", {}).items(), key=lambda kv: -kv[1])
    main = stats[0][0] if stats else "STR"
    color = STAT_COLORS.get(main, (200, 200, 200))
    _stat_emblem(s, main, color, c, size * 0.24, w)
    if len(stats) > 1:
        second = STAT_COLORS.get(stats[1][0], (200, 200, 200))
        bx, by, br = size * 0.8, size * 0.8, size * 0.14
        pygame.draw.circle(s, BG, (bx, by), br + w)
        _stat_emblem(s, stats[1][0], second, bx, br * 0.8, max(1, w - 1))
    lit = sum(v for _, v in stats)  # 5..8 points of bonus -> that many bright segments out of 12
    for i, a in enumerate(range(-90, 270, 30)):
        start, end = math.radians(a), math.radians(a + 18)
        col = color if i < lit else tuple(v // 3 for v in color)
        pygame.draw.arc(s, col, (1, 1, size - 2, size - 2), -end, -start, w + 1)


def _stat_emblem(s, stat, color, c, r, w, cy=None):
    cy = c if cy is None else cy
    if stat == "VIT":  # shield
        pts = [(c - r, cy - r * 0.8), (c + r, cy - r * 0.8), (c + r * 0.85, cy + r * 0.3), (c, cy + r * 1.1),
               (c - r * 0.85, cy + r * 0.3)]
        pygame.draw.polygon(s, color, pts)
    elif stat == "AGI":  # two chevrons: speed
        for dx in (-r * 0.45, r * 0.35):
            pygame.draw.lines(s, color, False, [(c + dx - r * 0.4, cy - r), (c + dx + r * 0.4, cy), (c + dx - r * 0.4, cy + r)],
                              w + 2)
    elif stat == "INT":  # four-point star
        pygame.draw.polygon(s, color, [(c, cy - r * 1.2), (c + r * 0.3, cy - r * 0.3), (c + r * 1.2, cy),
                                       (c + r * 0.3, cy + r * 0.3), (c, cy + r * 1.2), (c - r * 0.3, cy + r * 0.3),
                                       (c - r * 1.2, cy), (c - r * 0.3, cy - r * 0.3)])
    elif stat == "WIS":  # open eye
        pygame.draw.ellipse(s, color, (c - r * 1.2, cy - r * 0.6, r * 2.4, r * 1.2), w + 1)
        pygame.draw.circle(s, color, (c, cy), r * 0.38)
    elif stat == "LUCK":  # diamond
        pygame.draw.polygon(s, color, [(c, cy - r * 1.15), (c + r * 0.8, cy), (c, cy + r * 1.15), (c - r * 0.8, cy)])
    else:  # STR: fist-like block with knuckles
        pygame.draw.rect(s, color, (c - r * 0.85, cy - r * 0.35, r * 1.7, r * 1.2), border_radius=max(1, int(r * 0.3)))
        for i in range(4):
            pygame.draw.circle(s, color, (c - r * 0.62 + i * r * 0.42, cy - r * 0.45), r * 0.26)


def _emblem(s, element, color, c, r, w):
    if element == "fire":
        pts = [(c, c - r * 1.3), (c + r * 0.8, c + r * 0.2), (c + r * 0.4, c + r), (c - r * 0.4, c + r),
               (c - r * 0.8, c + r * 0.2)]
        pygame.draw.polygon(s, color, pts)
        pygame.draw.circle(s, BG, (c, c + r * 0.45), r * 0.35)
    elif element == "ice":
        for i in range(3):
            a = math.pi / 3 * i
            dx, dy = math.cos(a) * r, math.sin(a) * r
            pygame.draw.line(s, color, (c - dx, c - dy), (c + dx, c + dy), w + 1)
    elif element == "lightning":
        pts = [(c + r * 0.3, c - r * 1.2), (c - r * 0.5, c + r * 0.1), (c + r * 0.1, c + r * 0.1),
               (c - r * 0.3, c + r * 1.2), (c + r * 0.6, c - r * 0.2), (c, c - r * 0.2)]
        pygame.draw.polygon(s, color, pts)
    elif element == "poison":
        pygame.draw.circle(s, color, (c, c + r * 0.3), r * 0.75)
        pygame.draw.polygon(s, color, [(c, c - r * 1.1), (c - r * 0.65, c + r * 0.1), (c + r * 0.65, c + r * 0.1)])
        pygame.draw.circle(s, color, (c + r * 0.95, c - r * 0.7), r * 0.22)
    elif element == "shadow":
        pygame.draw.circle(s, color, (c, c), r)
        pygame.draw.circle(s, BG, (c + r * 0.45, c - r * 0.25), r * 0.85)
    elif element == "holy":
        for i in range(8):
            a = math.pi / 4 * i
            ln = r * (1.2 if i % 2 == 0 else 0.8)
            pygame.draw.line(s, color, (c, c), (c + math.cos(a) * ln, c + math.sin(a) * ln), w + 1)
        pygame.draw.circle(s, BG, (c, c), r * 0.4)
        pygame.draw.circle(s, color, (c, c), r * 0.3)
    else:  # physical: a blade
        a = math.radians(-45)
        tip = (c + math.cos(a) * r * 1.3, c + math.sin(a) * r * 1.3)
        base = (c - math.cos(a) * r * 1.1, c - math.sin(a) * r * 1.1)
        pygame.draw.line(s, color, base, tip, w + 3)
        guard = (math.cos(a + math.pi / 2) * r * 0.5, math.sin(a + math.pi / 2) * r * 0.5)
        mid = (c - math.cos(a) * r * 0.6, c - math.sin(a) * r * 0.6)
        pygame.draw.line(s, color, (mid[0] - guard[0], mid[1] - guard[1]), (mid[0] + guard[0], mid[1] + guard[1]), w + 1)

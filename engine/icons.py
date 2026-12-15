"""Skill icons drawn from what the skill does.

The icon is read in two layers:
- the emblem in the middle shows the damage type (blade, flame, snowflake, bolt, drop, crescent, sun);
- the mark around it shows how the skill hits: a streak for projectiles, rings for an area burst,
  an arc for a melee sweep, a dashed rim for passives.
Strong skills (damage multiplier 2.4 or more, the same threshold the field uses for the heavy sound)
get a gold rim. Icons are cached per skill and size.
"""
import math

import pygame

ELEMENT_COLORS = {
    "physical": (226, 214, 196), "fire": (255, 122, 52), "ice": (128, 208, 255), "lightning": (214, 222, 255),
    "poison": (140, 218, 84), "shadow": (176, 112, 226), "holy": (250, 228, 128),
}
BG = (22, 19, 28)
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
    pygame.draw.circle(s, BG, (c, c), size / 2 - 1)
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
    _emblem(s, element, color, c, size * 0.22, w)
    rim = GOLD if getattr(skill, "damage_multiplier", 1.0) >= 2.4 else tuple(min(255, v // 2 + 40) for v in color)
    if kind == "passive":
        for a in range(0, 360, 30):
            start, end = math.radians(a), math.radians(a + 18)
            pygame.draw.arc(s, rim, (1, 1, size - 2, size - 2), start, end, w + 1)
    else:
        pygame.draw.circle(s, rim, (c, c), size / 2 - 1, w + 1)
    return s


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

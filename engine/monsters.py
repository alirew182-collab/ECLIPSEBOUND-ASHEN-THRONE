"""Side-view monsters (wolf, scorpion, golem, drake, wraith, shadow) in the same outlined style as
``engine.avatar``. Human enemies (goblin, bandit, skeleton, cultist, knight) use avatar presets.

``render(kind, height, state, phase, facing_right, boss)`` returns a cached surface with the
monster's feet (or the bottom of a floating body) at the bottom centre.
"""

import math

import pygame

from engine.avatar import OUTLINE, SS, _shade

HUMANOIDS = {"goblin", "bandit", "skeleton", "cultist", "knight"}
COLORS = {
    "wolf": ((96, 90, 96), (230, 80, 60)), "scorpion": ((170, 120, 60), (250, 210, 90)),
    "golem": ((110, 104, 100), (255, 140, 60)), "drake": ((170, 60, 40), (255, 200, 80)),
    "wraith": ((150, 170, 210), (190, 240, 255)), "shadow": ((60, 40, 96), (200, 120, 255)),
}
_cache = {}


def render(kind, height, state="walk", phase=0.0, facing_right=True, boss=False):
    frame = int((phase % 1.0) * 8) % 8
    key = (kind, int(height), state, frame, facing_right, boss)
    surf = _cache.get(key)
    if surf is None:
        if len(_cache) > 1500:
            _cache.clear()
        surf = _draw(kind, int(height), state, frame / 8.0, boss)
        if not facing_right:
            surf = pygame.transform.flip(surf, True, False)
        _cache[key] = surf
    return surf


def _draw(kind, height, state, t, boss):
    unit = height / 100.0 * SS
    w, h = int(height * 1.8 * SS), int(height * 1.15 * SS)
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    ox, oy = w / 2, h - 2 * SS

    def P(x, y):
        return ox + x * unit, oy - (100 - y) * unit

    body, glow = COLORS.get(kind, ((140, 60, 60), (255, 200, 120)))
    if boss:
        body = _shade(body, 0.8)
    s = math.sin(t * math.tau)
    c = math.cos(t * math.tau)
    lunge = 8.0 if state == "attack" else (-6.0 if state == "windup" else 0.0)
    shapes = []
    if kind == "wolf":
        y0 = 62 + abs(s) * 2
        for i, (hx, ph) in enumerate(((-22, 0), (-14, math.pi), (14, math.pi / 2), (22, math.pi * 1.5))):
            a = math.sin(t * math.tau + ph) * (0.6 if state == "walk" else 0.1)
            knee = (hx + lunge * 0.5 + math.sin(a) * 12, y0 + 18)
            shade = 0.75 if i % 2 else 1.0
            shapes += [("cap", (hx + lunge * 0.5, y0 + 4), knee, 4.2, _shade(body, shade)),
                       ("cap", knee, (knee[0] + math.sin(a) * 6, 99), 3.4, _shade(body, shade))]
        shapes += [("poly", [(-34 + lunge, y0 - 2), (-38 + lunge - s * 4, y0 - 16), (-30 + lunge, y0 - 4)], body),  # tail
                   ("ell", (lunge, y0), 30, 12, body),
                   ("ell", (26 + lunge, y0 - 10), 13, 10, body),
                   ("poly", [(32 + lunge, y0 - 12), (48 + lunge, y0 - 6), (34 + lunge, y0 - 2)], body),  # snout
                   ("poly", [(18 + lunge, y0 - 16), (20 + lunge, y0 - 30), (27 + lunge, y0 - 18)], body),  # ear
                   ("dot", (31 + lunge, y0 - 12), 2.2, glow)]
        if state == "attack":
            shapes.append(("poly", [(36 + lunge, y0 - 4), (48 + lunge, y0 - 2), (38 + lunge, y0 + 3)], (240, 240, 240)))
    elif kind == "scorpion":
        y0 = 80
        for i in range(4):
            x = -20 + i * 11
            a = math.sin(t * math.tau + i) * (0.4 if state == "walk" else 0.05)
            shapes.append(("cap", (x, y0), (x - 6 + math.sin(a) * 6, 99), 2.4, _shade(body, 0.7)))
        sting = (-6 + lunge * 2, 30 - (10 if state == "windup" else 0))
        shapes += [("ell", (0, y0), 26, 11, body),
                   ("cap", (-22, y0 - 4), (-34, 56), 6, body), ("cap", (-34, 56), (-22, 36), 5.5, body),
                   ("cap", (-22, 36), sting, 5, body), ("poly", [sting, (sting[0] + 10, sting[1] + 4),
                                                                 (sting[0] + 3, sting[1] + 10)], glow),
                   ("cap", (22, y0 - 2), (36 + lunge, y0 - 10), 4, body),
                   ("ell", (40 + lunge, y0 - 12), 7, 5, _shade(body, 1.15)),
                   ("dot", (20, y0 - 6), 2.0, glow)]
    elif kind == "golem":
        step = s * (6 if state == "walk" else 1)
        shapes += [("rect", (-20 + step, 70, 15, 30), _shade(body, 0.75)),
                   ("rect", (6 - step, 70, 15, 30), body),
                   ("rect", (-26, 26, 52, 48), body),
                   ("rect", (-14, 8, 28, 22), _shade(body, 1.1)),
                   ("dot", (6, 18), 3.4, glow),
                   ("dot", (0, 48), 6, glow),
                   ("rect", (22 + lunge, 32 + (14 if state == "attack" else 0) - (16 if state == "windup" else 0),
                             16, 40), _shade(body, 1.08))]
        for crack in ((-14, 34, -6, 56), (12, 30, 18, 46)):
            shapes.append(("line", crack[:2], crack[2:], 1.4, glow))
    elif kind == "drake":
        y0 = 52 + s * 4
        wing = -0.9 + s * 0.9
        shapes += [("poly", [(-6, y0 - 6), (-34, y0 - 30 + wing * 20), (-46, y0 - 8 + wing * 12), (-14, y0 + 4)],
                    _shade(body, 0.65)),
                   ("ell", (0, y0), 24, 12, body),
                   ("cap", (18, y0 - 4), (30 + lunge, y0 - 22), 6, body),
                   ("ell", (34 + lunge, y0 - 24), 10, 7, body),
                   ("poly", [(40 + lunge, y0 - 26), (54 + lunge, y0 - 22), (42 + lunge, y0 - 18)], body),
                   ("poly", [(-20, y0), (-44, y0 + 10 - s * 6), (-22, y0 + 6)], body),
                   ("dot", (37 + lunge, y0 - 26), 2.2, glow),
                   ("poly", [(6, y0 - 8), (-20, y0 - 40 + wing * 24), (-30, y0 - 12 + wing * 14), (-2, y0 + 2)],
                    _shade(body, 0.9))]
        if state in ("windup", "attack"):
            shapes.append(("dot", (55 + lunge, y0 - 22), 5 if state == "attack" else 3, glow))
    elif kind in ("wraith", "shadow"):
        y0 = 40 + s * 4
        tail = [(-14, y0 + 10), (14, y0 + 10), (8 - c * 6, y0 + 44), (-2 + c * 5, y0 + 56), (-12, y0 + 40)]
        shapes += [("poly", tail, _shade(body, 0.8)),
                   ("ell", (0, y0), 16, 20, body),
                   ("ell", (4, y0 - 18), 11, 12, _shade(body, 1.1)),
                   ("dot", (8, y0 - 18), 2.4, glow), ("dot", (2, y0 - 18), 1.8, glow),
                   ("cap", (8, y0), (24 + lunge, y0 + 6 - (10 if state == "windup" else 0)), 3.4, body),
                   ("cap", (-8, y0), (-20, y0 + 10 + s * 4), 3.2, _shade(body, 0.8))]
        if kind == "shadow":
            shapes.append(("poly", [(-10, y0 - 28), (-4, y0 - 44), (2, y0 - 28)], body))
            shapes.append(("poly", [(6, y0 - 28), (14, y0 - 42), (14, y0 - 26)], body))
    for outline in (True, False):
        for shape in shapes:
            _shape(surf, shape, P, unit, outline)
    if kind in ("wraith", "shadow"):
        surf.set_alpha(225)
    return pygame.transform.smoothscale(surf, (int(height * 1.8), int(height * 1.15)))


def _shape(surf, shape, P, unit, outline):
    kind = shape[0]
    pad = 1.1 * unit if outline else 0
    col = OUTLINE if outline else shape[-1]
    if kind == "cap":
        _, a, b, r, _ = shape
        rr = r * unit + pad
        pygame.draw.line(surf, col, P(*a), P(*b), max(1, int(rr * 2)))
        pygame.draw.circle(surf, col, P(*a), rr)
        pygame.draw.circle(surf, col, P(*b), rr)
    elif kind == "ell":
        _, c, rx, ry, _ = shape
        rect = pygame.Rect(0, 0, (rx * unit + pad) * 2, (ry * unit + pad) * 2)
        rect.center = P(*c)
        pygame.draw.ellipse(surf, col, rect)
    elif kind == "poly":
        pts = [P(*p) for p in shape[1]]
        if outline:
            pygame.draw.polygon(surf, col, pts, width=max(1, int(pad * 2)))
        pygame.draw.polygon(surf, col, pts)
    elif kind == "rect":
        x, y, rw, rh = shape[1]
        a = P(x, y)
        rect = pygame.Rect(a[0] - pad, a[1] - pad, rw * unit + pad * 2, rh * unit + pad * 2)
        pygame.draw.rect(surf, col, rect, border_radius=int(3 * unit))
    elif kind == "dot":
        if outline:
            return
        _, c, r, _ = shape
        pygame.draw.circle(surf, col, P(*c), r * unit)
        pygame.draw.circle(surf, (255, 255, 255), P(*c), r * unit * 0.4)
    elif kind == "line":
        if outline:
            return
        _, a, b, wdt, _ = shape
        pygame.draw.line(surf, col, P(*a), P(*b), max(1, int(wdt * unit)))

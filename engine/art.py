"""Game art loader: AI-painted assets from ``assets/art`` with procedural fallbacks.

Art produced by ``tools/art_pipeline.py`` is preferred. When a file is missing the game
falls back to a procedural image so every screen still works; fallbacks are deliberately
stylised (silhouettes, painted gradients) and are listed as placeholders in VISUAL_AUDIT.md.
"""
import math
import os
import random

import pygame

from engine.paths import resource_path

_cache = {}

# Accent colour per character (rim light of the fallback silhouette, name plate tint)
CHARACTER_COLORS = {
    "elder_marcus": (214, 178, 102),
    "merchant_elena": (120, 190, 120),
    "lira": (210, 70, 80),
    "tower_keeper": (150, 120, 220),
    "kain": (90, 110, 210),
    "nexus": (90, 220, 230),
    "oracle": (230, 200, 120),
}

# Sky / ground palettes for procedural backgrounds, keyed by region biome
BIOME_SKY = {
    "urban": ((40, 22, 40), (120, 60, 60), (52, 44, 58)),
    "forest": ((18, 26, 30), (70, 80, 70), (26, 34, 28)),
    "ruins": ((12, 24, 40), (40, 90, 110), (20, 34, 44)),
    "desert": ((50, 24, 20), (190, 110, 60), (96, 64, 40)),
    "mountain": ((20, 26, 44), (120, 130, 160), (48, 52, 66)),
    "castle": ((30, 8, 20), (140, 30, 40), (30, 20, 30)),
    "tower": ((16, 12, 34), (90, 60, 150), (30, 24, 50)),
}

# Region id -> background art name (assets/art/bg/<name>.jpg)
REGION_BACKGROUNDS = {
    "ashen_capital": "ashen_capital",
    "ashen_forest": "ashen_forest",
    "sunken_ruins": "sunken_ruins",
    "scar_desert": "scar_desert",
    "iron_peak_mountains": "iron_peaks",
    "black_castle": "black_castle",
}


def _load(rel_path):
    key = ("file", rel_path)
    if key not in _cache:
        path = resource_path("assets", "art", *rel_path.split("/"))
        surf = None
        if os.path.exists(path):
            try:
                surf = pygame.image.load(path)
                surf = surf.convert_alpha() if path.endswith(".png") else surf.convert()
            except (pygame.error, OSError):
                surf = None
        _cache[key] = surf
    return _cache[key]


def has_portrait(char_id):
    return _load(f"portrait/{char_id}_neutral.png") is not None


def portrait(char_id, emotion="neutral", height=None):
    """Painted portrait for a character/emotion, falling back to neutral, then a silhouette."""
    emotion = emotion or "neutral"
    from story import content  # Tower characters may reuse a painted portrait (``portrait`` in characters.json)
    char_id = (content.characters().get(char_id) or {}).get("portrait", char_id)
    key = ("portrait", char_id, emotion, height)
    if key in _cache:
        return _cache[key]
    surf = _load(f"portrait/{char_id}_{emotion}.png") or _load(f"portrait/{char_id}_neutral.png")
    if surf is None:
        surf = silhouette(char_id, height or 600)
    elif height and surf.get_height() != height:
        w = round(surf.get_width() * height / surf.get_height())
        surf = pygame.transform.smoothscale(surf, (w, height)).convert_alpha()
    _cache[key] = surf
    return surf


def silhouette(char_id, height=600):
    """Procedural hooded bust with a coloured rim light (placeholder for missing portraits)."""
    key = ("silhouette", char_id, height)
    if key in _cache:
        return _cache[key]
    color = CHARACTER_COLORS.get(char_id, (170, 160, 190))
    w = int(height * 0.7)
    surf = pygame.Surface((w, height), pygame.SRCALPHA)
    cx = w // 2
    body = [(cx - w * 0.48, height), (cx - w * 0.36, height * 0.62), (cx - w * 0.2, height * 0.5),
            (cx + w * 0.2, height * 0.5), (cx + w * 0.36, height * 0.62), (cx + w * 0.48, height)]
    head_r = int(w * 0.17)
    head_c = (cx, int(height * 0.36))
    for grow, alpha in ((8, 60), (4, 120), (0, 255)):
        tint = (*color, alpha) if grow else (14, 12, 20, 255)
        pygame.draw.polygon(surf, tint, [(x + (grow if x > cx else -grow), y - grow) for x, y in body])
        pygame.draw.circle(surf, tint, head_c, head_r + grow)
        hood = [(cx - head_r * 1.35 - grow, head_c[1] + head_r * 1.2), (cx, head_c[1] - head_r * 1.55 - grow),
                (cx + head_r * 1.35 + grow, head_c[1] + head_r * 1.2)]
        pygame.draw.polygon(surf, tint, hood)
    # faint eyes so the silhouette reads as a character
    for dx in (-0.35, 0.35):
        pygame.draw.circle(surf, (*color, 200), (int(cx + head_r * dx), int(head_c[1] + head_r * 0.15)), 3)
    _cache[key] = surf
    return surf


def has_painted_background(region_id):
    name = REGION_BACKGROUNDS.get(region_id or "", region_id or "")
    return bool(name) and _load(f"bg/{name}.jpg") is not None


def background(region_id=None, biome="urban", size=(1280, 720)):
    """Painted region background if available, otherwise a procedural one for the biome."""
    name = REGION_BACKGROUNDS.get(region_id or "", region_id or "")
    key = ("bg", name, biome, size)
    if key in _cache:
        return _cache[key]
    surf = _load(f"bg/{name}.jpg") if name else None
    if surf is not None and surf.get_size() != size:
        surf = pygame.transform.smoothscale(surf, size)
    if surf is None:
        surf = procedural_background(biome, size, seed=hash(name or biome) & 0xFFFF)
    _cache[key] = surf
    return surf


def procedural_background(biome, size=(1280, 720), seed=0):
    """Gradient sky, eclipsed sun and layered silhouettes. Cheap enough for low-end devices."""
    top, glow, ground = BIOME_SKY.get(biome, BIOME_SKY["urban"])
    w, h = size
    rng = random.Random(seed)
    surf = pygame.Surface(size)
    horizon = int(h * 0.62)
    for y in range(h):
        if y < horizon:
            k = y / horizon
            col = [int(top[i] + (glow[i] - top[i]) * k ** 1.6) for i in range(3)]
        else:
            k = (y - horizon) / (h - horizon)
            col = [int(ground[i] * (1 - 0.5 * k)) for i in range(3)]
        pygame.draw.line(surf, col, (0, y), (w, y))
    # eclipsed sun with corona
    sx, sy, r = int(w * (0.3 + rng.random() * 0.4)), int(h * 0.22), int(h * 0.085)
    corona = pygame.Surface(size, pygame.SRCALPHA)
    for i in range(16, 0, -1):
        pygame.draw.circle(corona, (*[min(255, c + 70) for c in glow], 6 + (16 - i)), (sx, sy), r + i * 7)
    for i in range(24):
        ang = i / 24 * math.tau + rng.random() * 0.2
        length = r * (1.5 + rng.random())
        pygame.draw.line(corona, (255, 220, 190, 40), (sx, sy),
                         (sx + math.cos(ang) * length, sy + math.sin(ang) * length), 2)
    pygame.draw.circle(corona, (255, 236, 210, 255), (sx, sy), r + 5)
    pygame.draw.circle(corona, (8, 4, 10, 255), (sx, sy), r)
    surf.blit(corona, (0, 0))
    # three silhouette layers (far -> near)
    windows = []
    for layer in range(3):
        shade = [int(c * (0.55 - layer * 0.15)) for c in ground]
        base = horizon + layer * int(h * 0.07)
        amp = h * (0.13 - layer * 0.03)
        phase = rng.random() * 10
        if biome in ("urban", "castle", "tower"):
            x = -rng.randint(0, 40)
            while x < w:
                bw = rng.randint(34, 90)
                bh = amp * (0.35 + rng.random())
                top_y = base - bh
                pygame.draw.rect(surf, shade, (x, top_y, bw, h - top_y))
                if rng.random() < 0.45:  # gothic spire
                    pygame.draw.polygon(surf, shade, [(x + bw * 0.2, top_y), (x + bw * 0.5, top_y - bh * 0.7),
                                                      (x + bw * 0.8, top_y)])
                for _ in range(rng.randint(0, 4) if layer == 2 else 0):
                    windows.append((x + rng.randint(6, max(7, bw - 10)), int(top_y + rng.randint(8, int(bh) + 8))))
                x += bw + rng.randint(-6, 10)
            continue
        pts = [(0, h)]
        steps = 40
        for i in range(steps + 1):
            x = w * i / steps
            if biome == "forest":
                y = base - amp * (0.5 + 0.5 * abs(math.sin(i * 1.7 + phase))) - (amp * 0.8 if i % 3 == 0 else 0)
            else:
                y = base - amp * (0.5 + 0.5 * math.sin(i * 0.5 + phase) * math.cos(i * 0.23))
            pts.append((x, y))
        pts.append((w, h))
        pygame.draw.polygon(surf, shade, pts)
    for wx, wy in windows:
        pygame.draw.rect(surf, (255, 190, 110), (wx, wy, 4, 6))
    # drifting ash specks
    for _ in range(140):
        x, y = rng.randrange(w), rng.randrange(horizon)
        surf.set_at((x, y), [min(255, c + 60) for c in glow])
    return surf


def clear_cache():
    _cache.clear()

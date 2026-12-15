"""Region atmosphere for the 2D adventure mode: weather particles with parallax and a tinted vignette.

Each biome has its own weather (ash, leaves, motes, sand, snow, embers). Particles live in
screen space but drift against the camera with a per-particle depth, which reads as parallax.
Density follows the graphics-quality setting, so low-end devices stay fast.
"""
import math
import random

import pygame

from config import LOGICAL_HEIGHT, LOGICAL_WIDTH

# kind, base count, color, (vx, vy) speed, size range, sway, vignette tint
BIOME_WEATHER = {
    "urban": ("ash", 70, (190, 185, 190), (8, 26), (1, 3), 18, (30, 18, 30)),
    "forest": ("leaf", 45, (120, 116, 98), (14, 34), (2, 4), 40, (10, 22, 14)),
    "ruins": ("mote", 50, (120, 220, 230), (0, -14), (1, 3), 12, (6, 22, 34)),
    "desert": ("sand", 90, (225, 190, 130), (170, 18), (1, 2), 6, (50, 28, 10)),
    "mountain": ("snow", 110, (235, 240, 255), (-12, 46), (1, 3), 24, (20, 26, 46)),
    "castle": ("ember", 60, (255, 140, 60), (6, -30), (1, 3), 20, (40, 6, 12)),
    "tower": ("mote", 55, (190, 140, 255), (0, -18), (1, 3), 14, (24, 10, 40)),
}


class _Flake:
    __slots__ = ("depth", "phase", "size", "x", "y")

    def __init__(self, rng, size_range):
        self.x = rng.uniform(0, LOGICAL_WIDTH)
        self.y = rng.uniform(0, LOGICAL_HEIGHT)
        self.depth = rng.uniform(0.35, 1.25)  # <1 far (slow, small), >1 near (fast, large)
        self.size = max(1, round(rng.uniform(*size_range) * self.depth))
        self.phase = rng.uniform(0, math.tau)


class Atmosphere:
    def __init__(self):
        self.biome = None
        self.flakes = []
        self.time = 0.0
        self.last_cam = None
        self.vignette = None
        self.rng = random.Random(7)

    def set_biome(self, biome, density=1.0):
        cfg = BIOME_WEATHER.get(biome)
        self.biome = biome
        self.last_cam = None
        if cfg is None:
            self.flakes, self.vignette = [], None
            return
        count = int(cfg[1] * max(0.0, density))
        self.flakes = [_Flake(self.rng, cfg[4]) for _ in range(count)]
        self.vignette = self._make_vignette(cfg[6])

    @staticmethod
    def _make_vignette(tint):
        """Edge darkening in the biome tint (built once per region, cheap to blit)."""
        surf = pygame.Surface((LOGICAL_WIDTH, LOGICAL_HEIGHT), pygame.SRCALPHA)
        steps = 14
        for i in range(steps):
            a = int(110 * (1 - i / steps) ** 2)
            inset = i * 16
            pygame.draw.rect(surf, (*tint, a), (inset, inset, LOGICAL_WIDTH - inset * 2, LOGICAL_HEIGHT - inset * 2),
                             width=16, border_radius=40)
        return surf

    def update(self, dt, cam_x, cam_y):
        cfg = BIOME_WEATHER.get(self.biome)
        if not cfg or not self.flakes:
            return
        self.time += dt
        dcx, dcy = (0.0, 0.0) if self.last_cam is None else (cam_x - self.last_cam[0], cam_y - self.last_cam[1])
        self.last_cam = (cam_x, cam_y)
        vx, vy = cfg[3]
        sway = cfg[5]
        for f in self.flakes:
            f.x += (vx * f.depth + math.sin(self.time * 1.3 + f.phase) * sway * 0.5) * dt - dcx * f.depth
            f.y += vy * f.depth * dt - dcy * f.depth
            if f.x < -10:
                f.x += LOGICAL_WIDTH + 20
            elif f.x > LOGICAL_WIDTH + 10:
                f.x -= LOGICAL_WIDTH + 20
            if f.y < -10:
                f.y += LOGICAL_HEIGHT + 20
            elif f.y > LOGICAL_HEIGHT + 10:
                f.y -= LOGICAL_HEIGHT + 20

    def draw(self, surface):
        cfg = BIOME_WEATHER.get(self.biome)
        if not cfg:
            return
        kind, color = cfg[0], cfg[2]
        for f in self.flakes:
            x, y = int(f.x), int(f.y)
            if kind == "sand":
                pygame.draw.line(surface, color, (x, y), (x - 6 * f.size, y), 1)
            elif kind == "leaf":
                w = 2 + f.size * 2
                h = max(1, int(f.size * (1 + math.sin(self.time * 3 + f.phase))))
                pygame.draw.ellipse(surface, color, (x, y, w, h + 1))
            elif kind in ("mote", "ember"):
                flicker = 0.6 + 0.4 * math.sin(self.time * 4 + f.phase)
                c = tuple(int(v * flicker) for v in color)
                pygame.draw.circle(surface, c, (x, y), f.size)
            else:  # ash, snow
                pygame.draw.circle(surface, color, (x, y), f.size)
        if self.vignette is not None:
            surface.blit(self.vignette, (0, 0))

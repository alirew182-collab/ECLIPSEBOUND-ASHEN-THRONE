"""World map: regions, connections and fast travel to neighbouring regions."""

import math
import random

import pygame

from config import COLOR_GOLD, COLOR_GOLD_DARK, COLOR_TEXT, COLOR_TEXT_DIM
from engine import art, session
from localization.localization_manager import loc_text, t
from story import content
from ui.screens.base_screen import BaseScreen

MAP_RECT = pygame.Rect(30, 90, 820, 560)


def map_point(region):
    x, y = region.map_pos or (400, 300)
    return int(MAP_RECT.x + 20 + x * 0.62), int(MAP_RECT.y + y * 0.85)


_cache = {}


def _chart():
    """The map itself: dark inked vellum with contour lines, a faint grid and a compass rose."""
    surf = _cache.get("chart")
    if surf is not None:
        return surf
    w, h = MAP_RECT.size
    rnd = random.Random(1129)
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    for y in range(h):  # warm centre, darker edges
        k = abs(y / h - 0.5) * 2
        pygame.draw.line(surf, (int(36 - 12 * k), int(29 - 10 * k), int(27 - 8 * k), 238), (0, y), (w, y))
    ink = pygame.Surface((w, h), pygame.SRCALPHA)
    for _ in range(5200):  # grain of the vellum
        x, y = rnd.randrange(w), rnd.randrange(h)
        ink.set_at((x, y), (0, 0, 0, rnd.randrange(20, 60)) if rnd.random() < 0.6 else (90, 74, 56, rnd.randrange(14, 40)))
    for gx in range(0, w, 82):
        pygame.draw.line(ink, (*COLOR_GOLD_DARK, 22), (gx, 0), (gx, h))
    for gy in range(0, h, 82):
        pygame.draw.line(ink, (*COLOR_GOLD_DARK, 22), (0, gy), (w, gy))
    for _ in range(7):  # contour rings of hills
        cx, cy, base = rnd.randrange(60, w - 60), rnd.randrange(60, h - 60), rnd.randrange(30, 70)
        ph = rnd.random() * 6.28
        for ring in range(rnd.randrange(3, 6)):
            r0 = base + ring * 16
            pts = [(cx + math.cos(a / 40 * 6.283) * (r0 + 7 * math.sin(3 * a / 40 * 6.283 + ph) + 4 * math.sin(7 * a / 40 * 6.283)),
                    cy + math.sin(a / 40 * 6.283) * (r0 * 0.7 + 5 * math.sin(5 * a / 40 * 6.283 + ph)))
                   for a in range(40)]
            pygame.draw.lines(ink, (120, 98, 70, 46 - ring * 6), True, pts, 1)
    rx, ry = w - 74, h - 74  # compass rose
    for k in range(8):
        a = k * math.pi / 4
        long = 42 if k % 2 == 0 else 24
        tip = (rx + math.cos(a) * long, ry + math.sin(a) * long)
        side = (math.cos(a + 1.5708) * 6, math.sin(a + 1.5708) * 6)
        pygame.draw.polygon(ink, (*COLOR_GOLD_DARK, 150 if k % 2 == 0 else 90),
                            [(rx + side[0], ry + side[1]), tip, (rx - side[0], ry - side[1])])
    pygame.draw.circle(ink, (*COLOR_GOLD_DARK, 120), (rx, ry), 30, 1)
    pygame.draw.circle(ink, (*COLOR_GOLD, 200), (rx, ry), 3)
    surf.blit(ink, (0, 0))
    _cache["chart"] = surf
    return surf


def _medallion(region, radius=28):
    """The region's painting cut into a coin."""
    key = ("medal", region.id, radius)
    surf = _cache.get(key)
    if surf is None:
        size = radius * 2
        bg = art.background(region.id, region.biome, (int(size * 2.4), int(size * 1.35)))
        crop = pygame.Surface((size, size), pygame.SRCALPHA)
        crop.blit(bg, (-(bg.get_width() - size) // 2, -(bg.get_height() - size) // 2))
        mask = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.circle(mask, (255, 255, 255, 255), (radius, radius), radius)
        crop.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        _cache[key] = surf = crop
    return surf


def _banner(region, size=(340, 120)):
    key = ("banner", region.id, size)
    surf = _cache.get(key)
    if surf is None:
        bg = art.background(region.id, region.biome, (size[0], int(size[0] * 9 / 16)))
        surf = bg.subsurface((0, (bg.get_height() - size[1]) // 3, size[0], size[1])).copy()
        fade = pygame.Surface(size, pygame.SRCALPHA)
        for y in range(size[1]):
            a = max(0, int(255 * (y / size[1] - 0.45) / 0.55))
            pygame.draw.line(fade, (24, 20, 28, a), (0, y), (size[0], y))
        surf.blit(fade, (0, 0))
        _cache[key] = surf
    return surf


def _dashed(surface, color, a, b, dash=9, gap=7, width=2):
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = max(1.0, math.hypot(dx, dy))
    ux, uy = dx / length, dy / length
    pos = 0.0
    while pos < length:
        end = min(length, pos + dash)
        pygame.draw.line(surface, color, (a[0] + ux * pos, a[1] + uy * pos), (a[0] + ux * end, a[1] + uy * end), width)
        pos = end + gap


class WorldMapScreen(BaseScreen):
    def __init__(self, game):
        super().__init__(game)
        self.selected = None
        self.message = ""
        self.travel_rect = pygame.Rect(890, 580, 350, 50)

    def regions(self):
        return self.world_manager.list_regions()

    def on_enter(self):
        current = self.world_manager.get_current_region()
        self.selected = current.id if current else None
        self.message = ""

    def can_travel(self, region):
        current = self.world_manager.get_current_region()
        return region is not None and current is not None and region.id in current.connections

    def travel(self):
        region = self.world_manager.get_region(self.selected)
        if not self.can_travel(region):
            self.message = t("map.not_connected")
            return
        target, notes = session.enter_region(self.player, self.world_manager, self.quest_system, region.id)
        for text, color in notes:
            self.game.toast(text, color)
        if target is not None:
            self.sound.play_sfx("menu_select")
            self.state_machine.pop()
        else:
            self.message = notes[0][0] if notes else ""

    def _cycle(self, step):
        visible = [r for r in self.regions() if r.discovered]
        if not visible:
            return
        ids = [r.id for r in visible]
        idx = ids.index(self.selected) if self.selected in ids else 0
        self.selected = ids[(idx + step) % len(ids)]

    def handle_event(self, event):
        if self.is_back(event) or (event.type == pygame.KEYDOWN and event.key == pygame.K_m):
            self.back()
            return
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RIGHT, pygame.K_DOWN, pygame.K_TAB):
                self._cycle(1)
            elif event.key in (pygame.K_LEFT, pygame.K_UP):
                self._cycle(-1)
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE, pygame.K_t):
                self.travel()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.travel_rect.collidepoint(event.pos):
                self.travel()
                return
            for region in self.regions():
                if not region.discovered:
                    continue
                x, y = map_point(region)
                if (event.pos[0] - x) ** 2 + (event.pos[1] - y) ** 2 <= 30 ** 2:
                    if self.selected == region.id:
                        self.travel()
                    self.selected = region.id
                    return

    def draw(self, surface):
        self.fill(surface)
        self.ui.draw_title(surface, t("map.title"), 40)
        self.ui.draw_panel(surface, MAP_RECT.x - 6, MAP_RECT.y - 6, MAP_RECT.w + 12, MAP_RECT.h + 12)
        surface.blit(_chart(), MAP_RECT.topleft)
        current = self.world_manager.get_current_region()
        regions = self.regions()
        drawn = set()
        for region in regions:
            if not region.discovered:
                continue
            for other_id in region.connections:
                other = self.world_manager.get_region(other_id)
                key = tuple(sorted((region.id, other_id)))
                if other is None or key in drawn:
                    continue
                drawn.add(key)
                color = (196, 160, 98) if other.discovered else (84, 72, 66)
                _dashed(surface, color, map_point(region), map_point(other))
        pulse = 0.5 + 0.5 * math.sin(pygame.time.get_ticks() / 380)
        for region in regions:
            x, y = map_point(region)
            if not region.discovered:
                continue
            is_current = current is not None and region.id == current.id
            sealed = region.requires_flag and not self.player.story_flags.has_flag(region.requires_flag)
            ring = COLOR_GOLD if is_current else ((170, 60, 60) if sealed else
                                                  (COLOR_GOLD_DARK if region.visited else (110, 100, 96)))
            if is_current:
                halo = pygame.Surface((96, 96), pygame.SRCALPHA)
                for i in range(8):
                    pygame.draw.circle(halo, (*COLOR_GOLD, int((18 - i * 2) * (0.6 + 0.4 * pulse))), (48, 48), 32 + i * 2, 2)
                surface.blit(halo, (x - 48, y - 48))
            pygame.draw.circle(surface, (8, 6, 10), (x + 2, y + 3), 30)
            medal = _medallion(region)
            if sealed or not region.visited:
                medal = medal.copy()
                medal.fill((120, 110, 120) if not sealed else (150, 90, 90), special_flags=pygame.BLEND_RGB_MULT)
            surface.blit(medal, (x - 28, y - 28))
            pygame.draw.circle(surface, ring, (x, y), 29, 3)
            pygame.draw.circle(surface, (12, 10, 14), (x, y), 31, 1)
            if region.id == self.selected:
                for k in range(4):  # four lozenges around the selected coin
                    a = k * math.pi / 2 + math.pi / 4
                    cx, cy = x + math.cos(a) * 40, y + math.sin(a) * 40
                    pygame.draw.polygon(surface, COLOR_GOLD, [(cx, cy - 4), (cx + 4, cy), (cx, cy + 4), (cx - 4, cy)])
            if region.boss and region.boss["id"] in self.player.bosses_defeated:
                pygame.draw.line(surface, (200, 60, 60), (x - 12, y - 12), (x + 12, y + 12), 4)
                pygame.draw.line(surface, (200, 60, 60), (x + 12, y - 12), (x - 12, y + 12), 4)
            self.ui.draw_text(surface, region.display_name, x, y + 46, size=17,
                              color=COLOR_GOLD if is_current else COLOR_TEXT, center=True, shadow=True, display=True)
        region = self.world_manager.get_region(self.selected) if self.selected else None
        self.ui.draw_panel(surface, 870, 84, 380, 486)
        if region is not None:
            surface.blit(_banner(region), (890, 100))
            pygame.draw.rect(surface, COLOR_GOLD_DARK, (890, 100, 340, 120), 1)
            self.ui.draw_text(surface, region.display_name, 900, 176, size=26, color=COLOR_GOLD, width=320,
                              shadow=True, display=True, max_lines=1)
            self.ui.draw_text(surface, t("map.level_range", min=region.level_range[0], max=region.level_range[1]),
                              890, 230, size=16, color=COLOR_TEXT_DIM)
            bounds = self.ui.draw_text(surface, region.display_description, 890, 256, size=16, width=340, max_lines=4)
            y = bounds.bottom + 12
            if region.safe:
                self.ui.draw_text(surface, t("map.safe"), 890, y, size=16, color=(140, 230, 150))
                y += 26
            if region.enemies:
                names = ", ".join(loc_text(content.enemy_data(e).get("name"), e) for e in region.enemies)
                self.ui.draw_text(surface, t("map.enemies", names=names), 890, y, size=15, width=340, max_lines=3)
                y += 60
            if region.boss:
                bdata = content.boss_data(region.boss["id"]) or {}
                done = region.boss["id"] in self.player.bosses_defeated
                self.ui.draw_text(surface, t("map.boss", name=loc_text(bdata.get("name"), "")) +
                                  (f" — {t('map.defeated')}" if done else ""), 890, y, size=15,
                                  color=(240, 130, 110), width=340)
                y += 44
            if region.requires_flag and not self.player.story_flags.has_flag(region.requires_flag):
                self.ui.draw_text(surface, t("map.sealed_hint"), 890, y, size=15, color=(240, 110, 100), width=340)
        mouse = self.game.mouse_pos()
        enabled = self.can_travel(region)
        label = t("map.here") if region is not None and current is not None and region.id == current.id else \
            t("map.travel")
        self.ui.draw_button(surface, self.travel_rect, label, hovered=self.travel_rect.collidepoint(mouse) and enabled,
                            size=20, enabled=enabled)
        if self.message:
            self.ui.draw_text(surface, self.message, 1065, 645, size=16, color=(240, 110, 100), center=True)
        self.ui.draw_hint(surface, t("map.hint"))

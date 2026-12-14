"""World map: regions, connections and fast travel to neighbouring regions."""

import pygame

from config import COLOR_GOLD, COLOR_TEXT, COLOR_TEXT_DIM
from engine import session
from localization.localization_manager import loc_text, t
from story import content
from ui.screens.base_screen import BaseScreen

MAP_RECT = pygame.Rect(30, 90, 820, 560)


def map_point(region):
    x, y = region.map_pos or (400, 300)
    return int(MAP_RECT.x + 20 + x * 0.62), int(MAP_RECT.y + y * 0.85)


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
        pygame.draw.rect(surface, (26, 22, 30), MAP_RECT, border_radius=10)
        pygame.draw.rect(surface, (70, 60, 80), MAP_RECT, 2, border_radius=10)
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
                color = (120, 100, 70) if other.discovered else (60, 54, 60)
                pygame.draw.line(surface, color, map_point(region), map_point(other), 3)
        for region in regions:
            x, y = map_point(region)
            if not region.discovered:
                continue
            is_current = current is not None and region.id == current.id
            sealed = region.requires_flag and not self.player.story_flags.has_flag(region.requires_flag)
            color = (230, 200, 90) if is_current else ((150, 70, 70) if sealed else
                                                       ((120, 170, 230) if region.visited else (110, 110, 120)))
            pygame.draw.circle(surface, color, (x, y), 22)
            pygame.draw.circle(surface, (20, 16, 24), (x, y), 22, 3)
            if region.id == self.selected:
                pygame.draw.circle(surface, COLOR_GOLD, (x, y), 30, 2)
            if region.boss and region.boss["id"] in self.player.bosses_defeated:
                self.ui.draw_text(surface, "x", x, y, size=18, color=(30, 20, 20), center=True)
            self.ui.draw_text(surface, region.display_name, x, y + 40, size=16, color=COLOR_TEXT, center=True, shadow=True)
        region = self.world_manager.get_region(self.selected) if self.selected else None
        self.ui.draw_panel(surface, 870, 90, 380, 480)
        if region is not None:
            self.ui.draw_text(surface, region.display_name, 890, 106, size=24, color=COLOR_GOLD, width=340)
            self.ui.draw_text(surface, t("map.level_range", min=region.level_range[0], max=region.level_range[1]),
                              890, 144, size=16, color=COLOR_TEXT_DIM)
            bounds = self.ui.draw_text(surface, region.display_description, 890, 172, size=16, width=340, max_lines=5)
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

import pygame
from ui.screens.base_screen import BaseScreen
from config import (
    COLOR_BG, COLOR_PANEL, COLOR_GOLD, COLOR_TEXT, COLOR_TEXT_DIM,
    COLOR_BORDER, STATE_MENU, STATE_GAME, TILE_SIZE
)
from localization.localization_manager import t


class WorldMapScreen(BaseScreen):
    def __init__(self, game):
        super().__init__(game)
        self.selected_index = 0
        self.font_norm = None
        self.font_small = None
        self.message = ""

    def on_enter(self):
        self.font_norm = self.ui.get_font(18)
        self.font_small = self.ui.get_font(14)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game.pop_state()
            elif event.key == pygame.K_UP:
                regions = self.world_manager.list_regions()
                self.selected_index = max(0, self.selected_index - 1)
            elif event.key == pygame.K_DOWN:
                regions = self.world_manager.list_regions()
                self.selected_index = min(len(regions) - 1, self.selected_index + 1)
            elif event.key == pygame.K_RETURN:
                self._travel_selected()

    def _travel_selected(self):
        regions = self.world_manager.list_regions()
        if not regions or self.selected_index >= len(regions):
            return
        region = regions[self.selected_index]
        current = self.world_manager.get_current_region().id if self.world_manager.get_current_region() else None
        if region.id == current:
            self.message = t("ui.world_map.already_here")
            return
        if current and region.id not in [c.id for c in self.world_manager.get_connections(current)]:
            self.message = t("ui.world_map.cannot_travel")
            return
        self.world_manager.set_current(region.id)
        self.message = t("ui.world_map.travel_success", name=region.name)

    def draw(self, surface):
        surface.fill(COLOR_BG)
        w, h = surface.get_size()
        cx = w // 2

        self.ui.draw_text(surface, t("ui.world_map.title"), cx, 40, size=36, color=COLOR_GOLD, center=True)

        current_id = self.world_manager.get_current_region().id if self.world_manager.get_current_region() else None
        current_region = self.world_manager.get_region(current_id) if current_id else None

        x = 50
        y = 120
        self.ui.draw_panel(surface, x, y, 420, 500)
        self.ui.draw_text(surface, t("ui.world_map.regions"), x + 15, y + 15, size=18, color=COLOR_GOLD)

        regions = self.world_manager.list_regions()
        visible_count = 14
        for i, region in enumerate(regions):
            if i >= visible_count:
                break
            yy = y + 50 + i * 34
            row_rect = pygame.Rect(x + 15, yy - 3, 390, 30)
            if i == self.selected_index:
                pygame.draw.rect(surface, COLOR_PANEL, row_rect, border_radius=3)
            connected = current_id is None or region.id == current_id or region.id in [c.id for c in self.world_manager.get_connections(current_id)]
            color = COLOR_GOLD if connected else COLOR_TEXT_DIM
            tag = f" {t('ui.world_map.current')}" if region.id == current_id else ("" if connected else f" {t('ui.world_map.locked')}")
            self.ui.draw_text(surface, f"{region.name}{tag}", x + 20, yy, size=15, color=color)
            self.ui.draw_text(surface, f"{t('ui.game.level_range', min=region.level_range[0], max=region.level_range[1])}  {region.type}", x + 280, yy, size=13, color=COLOR_TEXT_DIM)

        if not regions:
            self.ui.draw_text(surface, t("ui.world_map.no_regions"), x + 20, y + 50, size=16, color=COLOR_TEXT_DIM)

        x2 = 500
        self.ui.draw_panel(surface, x2, y, w - x2 - 40, 500)
        self.ui.draw_text(surface, t("ui.world_map.details"), x2 + 15, y + 15, size=18, color=COLOR_GOLD)
        if regions and self.selected_index < len(regions):
            region = regions[self.selected_index]
            connected = current_id is None or region.id == current_id or region.id in [c.id for c in self.world_manager.get_connections(current_id)]
            self.ui.draw_text(surface, region.name, x2 + 25, y + 50, size=24, color=COLOR_GOLD if connected else COLOR_TEXT_DIM)
            self.ui.draw_text(surface, t("ui.game.region_info", type=region.type, biome=region.biome, min=region.level_range[0], max=region.level_range[1]), x2 + 25, y + 84, size=15, color=COLOR_TEXT)
            self.ui.draw_text(surface, t("ui.game.discovered", status="Yes" if region.discovered else "No"), x2 + 25, y + 106, size=15, color=COLOR_TEXT)
            self.ui.draw_text(surface, t("ui.game.visited", status="Yes" if region.visited else "No"), x2 + 25, y + 128, size=15, color=COLOR_TEXT)
            if region.npcs:
                self.ui.draw_text(surface, t("ui.world_map.npcs"), x2 + 25, y + 160, size=15, color=COLOR_GOLD)
                oy = y + 182
                for npc in region.npcs:
                    self.ui.draw_text(surface, f"- {npc.get('name', 'NPC')} ({npc.get('role', '')})", x2 + 25, oy, size=14, color=COLOR_TEXT)
                    oy += 20
            if connected and region.id != current_id:
                self.ui.draw_text(surface, t("ui.world_map.travel_prompt"), x2 + 25, y + 300, size=15, color=(120, 220, 120))
        else:
            self.ui.draw_text(surface, t("ui.world_map.select_region"), x2 + 25, y + 50, size=16, color=COLOR_TEXT_DIM)

        self.ui.draw_text(surface, t("ui.world_map.controls"), cx, h - 40, size=16, color=COLOR_TEXT_DIM, center=True)

        if self.message:
            self.ui.draw_text(surface, self.message, cx, h - 70, size=18, color=(120, 220, 120), center=True)

    def update(self, dt):
        pass

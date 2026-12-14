import pygame
from ui.screens.base_screen import BaseScreen
from config import (
    COLOR_BG, COLOR_PANEL, COLOR_GOLD, COLOR_TEXT, STATE_MENU
)
from localization.localization_manager import t


class PauseScreen(BaseScreen):
    def __init__(self, game):
        super().__init__(game)
        self.buttons = []
        self._rebuild_buttons()

    def _rebuild_buttons(self):
        self.buttons = []
        cx = self.game.screen.get_width() // 2
        cy = self.game.screen.get_height() // 2
        labels = [
            (t("ui.pause.resume"), "resume"),
            (t("ui.pause.main_menu"), STATE_MENU),
        ]
        btn_w, btn_h = 300, 50
        gap = 20
        total_h = len(labels) * btn_h + (len(labels) - 1) * gap
        start_y = cy - total_h // 2
        for i, (label, action) in enumerate(labels):
            y = start_y + i * (btn_h + gap)
            rect = pygame.Rect(cx - btn_w // 2, y, btn_w, btn_h)
            self.buttons.append((rect, label, action))

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.game.pop_state()
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            for rect, label, action in self.buttons:
                if rect.collidepoint(mx, my):
                    if action == "resume":
                        self.game.pop_state()
                    else:
                        self.game.change_state(action)

    def update(self, dt):
        pass

    def draw(self, surface):
        overlay = pygame.Surface((surface.get_width(), surface.get_height()), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        surface.blit(overlay, (0, 0))
        cx = surface.get_width() // 2
        self.ui.draw_text(surface, t("ui.pause.title"), cx, 220, size=64, color=COLOR_GOLD, center=True)
        mx, my = pygame.mouse.get_pos()
        for rect, label, action in self.buttons:
            hovered = rect.collidepoint(mx, my)
            self.ui.draw_button(surface, rect, label, hovered=hovered)

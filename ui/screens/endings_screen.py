import pygame
from ui.screens.base_screen import BaseScreen
from config import (
    COLOR_BG, COLOR_PANEL, COLOR_GOLD, COLOR_TEXT, COLOR_TEXT_DIM,
    COLOR_BORDER, STATE_MENU
)
from localization.localization_manager import t


class EndingsScreen(BaseScreen):
    def __init__(self, game):
        super().__init__(game)
        self.selected_index = 0
        self.scroll_offset = 0
        self.font_norm = None
        self.font_small = None

    def on_enter(self):
        self.font_norm = self.ui.get_font(18)
        self.font_small = self.ui.get_font(14)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game.pop_state()
            elif event.key == pygame.K_UP:
                self.selected_index = max(0, self.selected_index - 1)
            elif event.key == pygame.K_DOWN:
                endings = self.player.ending_manager.get_unlocked()
                self.selected_index = min(len(endings) - 1, self.selected_index + 1)
                if self.selected_index >= self.scroll_offset + 10:
                    self.scroll_offset = self.selected_index - 9

    def draw(self, surface):
        surface.fill(COLOR_BG)
        w, h = surface.get_size()
        cx = w // 2

        self.ui.draw_text(surface, t("ui.endings.title"), cx, 40, size=36, color=COLOR_GOLD, center=True)

        endings = self.player.ending_manager.get_unlocked()
        seen = self.player.ending_manager.seen_endings

        self.ui.draw_text(surface, f"{t('ui.endings.stats', unlocked=len(endings), seen=len(seen))}", 50, 90, size=18, color=COLOR_GOLD)
        self.ui.draw_text(surface, t("ui.game.controls2"), cx, h - 35, size=14, color=COLOR_TEXT_DIM, center=True)

        x = 50
        y = 120
        self.ui.draw_panel(surface, x, y, 420, 500)
        self.ui.draw_text(surface, t("ui.endings.unlocked"), x + 15, y + 15, size=18, color=COLOR_GOLD)

        visible_count = 11
        for i, ending in enumerate(endings):
            if i < self.scroll_offset or i >= self.scroll_offset + visible_count:
                continue
            yy = y + 50 + (i - self.scroll_offset) * 40
            row_rect = pygame.Rect(x + 15, yy - 3, 390, 36)
            if i == self.selected_index:
                pygame.draw.rect(surface, COLOR_PANEL, row_rect, border_radius=3)
            color = COLOR_GOLD if ending.ending_id in seen else COLOR_TEXT_DIM
            prefix = "[*] " if ending.ending_id in seen else "[ ] "
            self.ui.draw_text(surface, prefix + ending.name, x + 20, yy, size=15, color=color)
            self.ui.draw_text(surface, ending.category.upper(), x + 300, yy, size=12, color=COLOR_TEXT_DIM)

        if not endings:
            self.ui.draw_text(surface, t("ui.endings.no_endings"), x + 20, y + 50, size=16, color=COLOR_TEXT_DIM)

        x2 = 500
        self.ui.draw_panel(surface, x2, y, w - x2 - 40, 500)
        self.ui.draw_text(surface, t("ui.endings.description"), x2 + 15, y + 15, size=18, color=COLOR_GOLD)
        if endings and self.selected_index < len(endings):
            ending = endings[self.selected_index]
            self.ui.draw_text(surface, ending.name, x2 + 25, y + 50, size=24, color=COLOR_GOLD)
            self.ui.draw_text(surface, f"{t('ui.endings.category', category=ending.category.upper())}", x2 + 25, y + 84, size=15, color=COLOR_TEXT_DIM)
            status = t("ui.endings.status_seen") if ending.ending_id in seen else t("ui.endings.status_unseen")
            self.ui.draw_text(surface, f"{t('ui.endings.status')} {status}", x2 + 25, y + 106, size=15, color=COLOR_TEXT_DIM)
            self.ui.draw_text(surface, ending.description, x2 + 25, y + 134, size=15, color=COLOR_TEXT)
            if ending.secret_hint:
                self.ui.draw_text(surface, f"{t('ui.endings.hint')} {ending.secret_hint}", x2 + 25, y + 170, size=15, color=COLOR_GOLD)
            if ending.epilogue_text and ending.ending_id in seen:
                self.ui.draw_text(surface, f"{t('ui.endings.epilogue')} {ending.epilogue_text}", x2 + 25, y + 194, size=14, color=COLOR_TEXT)
        else:
            self.ui.draw_text(surface, t("ui.endings.select_ending"), x2 + 25, y + 50, size=16, color=COLOR_TEXT_DIM)

    def update(self, dt):
        pass

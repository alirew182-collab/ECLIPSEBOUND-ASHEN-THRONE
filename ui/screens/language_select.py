import pygame
from ui.screens.base_screen import BaseScreen
from config import (
    COLOR_BG, COLOR_PANEL, COLOR_GOLD, COLOR_TEXT, COLOR_TEXT_DIM,
    COLOR_BORDER, COLOR_HEALTH, STATE_MENU, STATE_GAME
)
from localization.localization_manager import get_localization, set_language, get_language, t


class LanguageSelectScreen(BaseScreen):
    def __init__(self, game):
        super().__init__(game)
        self.loc = get_localization()
        self.languages = self.loc.get_supported_languages()
        self.language_items = list(self.languages.items())
        self.selected_index = 0
        self.scroll_offset = 0
        self.font_big = None
        self.font_norm = None
        self.font_small = None
        self.message = ""

    def on_enter(self):
        self.font_big = self.ui.get_font(40)
        self.font_norm = self.ui.get_font(20)
        self.font_small = self.ui.get_font(16)
        # Set current language as selected
        current = get_language()
        for i, (code, info) in enumerate(self.language_items):
            if code == current:
                self.selected_index = i
                break

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game.change_state(STATE_MENU)
            elif event.key == pygame.K_UP:
                self.selected_index = max(0, self.selected_index - 1)
                if self.selected_index < self.scroll_offset:
                    self.scroll_offset = self.selected_index
            elif event.key == pygame.K_DOWN:
                self.selected_index = min(len(self.language_items) - 1, self.selected_index + 1)
                if self.selected_index >= self.scroll_offset + 10:
                    self.scroll_offset = self.selected_index - 9
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self._select_language()

    def _select_language(self):
        code, info = self.language_items[self.selected_index]
        old_lang = get_language()
        set_language(code, self.game.save_manager)
        self.message = self.ui.t("ui.settings.language_changed", language=info["native"])
        # Reload fonts for new language if needed
        self.ui._load_fonts()
        # Rebuild buttons in main menu to reflect language change
        if self.game.state_machine.stack:
            main_menu = self.game.state_machine.states.get(STATE_MENU)
            if main_menu:
                main_menu._rebuild_buttons()

    def draw(self, surface):
        surface.fill(COLOR_BG)
        w, h = surface.get_size()
        cx = w // 2

        # Title
        self.ui.draw_text(surface, self.ui.t("ui.settings.language"), cx, 60, size=40, color=COLOR_GOLD, center=True)
        self.ui.draw_text(surface, self.ui.t("ui.controls.controls_desc2"), cx, 105, size=16, color=COLOR_TEXT_DIM, center=True)

        # Language list
        x = 50
        y = 140
        self.ui.draw_panel(surface, x, y, 400, 400)
        self.ui.draw_text(surface, "SELECT LANGUAGE", x + 15, y + 15, size=18, color=COLOR_GOLD)

        visible_count = 10
        for i, (code, info) in enumerate(self.language_items):
            if i < self.scroll_offset or i >= self.scroll_offset + visible_count:
                continue
            yy = y + 50 + (i - self.scroll_offset) * 35
            row_rect = pygame.Rect(x + 15, yy - 3, 370, 32)
            if i == self.selected_index:
                pygame.draw.rect(surface, COLOR_PANEL, row_rect, border_radius=3)
            
            # Language flag/name
            rtl_marker = " [RTL]" if info.get("rtl") else ""
            font_marker = f" [{info.get('font', 'default')}]" if info.get("font") != "default" else ""
            
            self.ui.draw_text(surface, f"{info['native']} ({info['name']}){rtl_marker}{font_marker}", 
                             x + 20, yy, size=16, 
                             color=COLOR_GOLD if i == self.selected_index else COLOR_TEXT)

        if not self.language_items:
            self.ui.draw_text(surface, "No languages available", x + 20, y + 50, size=16, color=COLOR_TEXT_DIM)

        # Controls
        self.ui.draw_text(surface, "↑↓ - Select   ENTER - Confirm   ESC - Back", cx, h - 50, size=16, color=COLOR_TEXT_DIM, center=True)

        if self.message:
            self.ui.draw_text(surface, self.message, cx, h - 85, size=18, color=(120, 220, 120), center=True)

    def update(self, dt):
        pass

import pygame

from config import COLOR_GOLD, COLOR_PANEL_HOVER, COLOR_TEXT, COLOR_TEXT_DIM, LOGICAL_WIDTH, STATE_MENU
from localization.localization_manager import get_localization, t
from localization.rtl import visual
from ui.screens.base_screen import BaseScreen
from ui.ui_manager import ListView


class LanguageSelectScreen(BaseScreen):
    """Language picker; shown automatically on the very first start."""

    def __init__(self, game):
        super().__init__(game)
        self.loc = get_localization()
        self.items = [(code, info) for code, info in self.loc.get_supported_languages().items()
                      if code in self.loc.translations]
        self.list = ListView(LOGICAL_WIDTH // 2 - 260, 150, 520, 460, row_h=44)

    def on_enter(self):
        codes = [c for c, _ in self.items]
        current = self.loc.get_language()
        self.list.index = codes.index(current) if current in codes else 0
        self.first_run = len(self.state_machine.stack) <= 1

    def _choose(self):
        code, _info = self.items[self.list.index]
        self.loc.set_language(code, self.save_manager)
        self.game.apply_settings()
        self.sound.play_sfx("menu_select")
        if self.first_run:
            self.state_machine.change(STATE_MENU)
        else:
            self.state_machine.pop()

    def handle_event(self, event):
        if self.is_back(event) and not self.first_run:
            self.back()
            return
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            self._choose()
            return
        result = self.list.handle_event(event, len(self.items))
        if result == "activate":
            self._choose()

    def draw(self, surface):
        self.fill(surface)
        self.ui.draw_title(surface, t("lang.title"), 50)
        self.ui.draw_text(surface, t("lang.subtitle"), LOGICAL_WIDTH // 2, 100, size=18,
                          color=COLOR_TEXT_DIM, center=True)
        self.ui.draw_panel(surface, self.list.rect.x - 10, self.list.rect.y - 10,
                           self.list.rect.width + 20, self.list.rect.height + 20)
        current = self.loc.get_language()
        for i, row in self.list.rows(len(self.items)):
            code, info = self.items[i]
            if i == self.list.index:
                pygame.draw.rect(surface, COLOR_PANEL_HOVER, row, border_radius=6)
                pygame.draw.rect(surface, COLOR_GOLD, row, width=1, border_radius=6)
            font = self.loc.get_font(22, lang=code)
            color = COLOR_GOLD if i == self.list.index else COLOR_TEXT
            label = font.render(visual(info["native"]), True, color)
            surface.blit(label, (row.x + 16, row.centery - label.get_height() // 2))
            tag = ("* " if code == current else "") + code.upper()
            self.ui.draw_text(surface, tag, row.right - 16, row.centery - 9, size=16, color=COLOR_TEXT_DIM, align="right")
        self.list.draw_scrollbar(surface, len(self.items))
        self.ui.draw_hint(surface, t("lang.hint"))

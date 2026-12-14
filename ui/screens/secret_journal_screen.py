import pygame
from ui.screens.base_screen import BaseScreen
from config import (
    COLOR_BG, COLOR_PANEL, COLOR_GOLD, COLOR_TEXT, COLOR_TEXT_DIM,
    COLOR_BORDER, STATE_MENU
)
from localization.localization_manager import t


class SecretJournalScreen(BaseScreen):
    def __init__(self, game):
        super().__init__(game)
        self.selected_index = 0
        self.scroll_offset = 0
        self.font_norm = None
        self.font_small = None
        self.tab = "revealed"

    def on_enter(self):
        self.font_norm = self.ui.get_font(18)
        self.font_small = self.ui.get_font(14)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game.pop_state()
            elif event.key == pygame.K_TAB:
                tabs = ["revealed", "unrevealed", "all"]
                idx = tabs.index(self.tab)
                self.tab = tabs[(idx + 1) % len(tabs)]
            elif event.key == pygame.K_UP:
                self.selected_index = max(0, self.selected_index - 1)
            elif event.key == pygame.K_DOWN:
                self._scroll_down()
            elif event.key == pygame.K_r:
                self._reveal_selected()

    def _scroll_down(self):
        entries = self._get_entries()
        if entries:
            self.selected_index = min(len(entries) - 1, self.selected_index + 1)
            if self.selected_index >= self.scroll_offset + 10:
                self.scroll_offset = self.selected_index - 9

    def _get_entries(self):
        journal = self.player.secret_journal
        if self.tab == "revealed":
            return journal.get_revealed()
        elif self.tab == "unrevealed":
            return journal.get_unrevealed()
        else:
            return list(journal.entries.values())

    def _reveal_selected(self):
        entries = self._get_entries()
        if entries and self.selected_index < len(entries):
            entry = entries[self.selected_index]
            if not entry.revealed:
                self.player.secret_journal.reveal(entry.entry_id)
                self.game.sound_manager.play_sfx("item_get")

    def draw(self, surface):
        surface.fill(COLOR_BG)
        w, h = surface.get_size()
        cx = w // 2

        self.ui.draw_text(surface, t("ui.secret_journal.title"), cx, 40, size=36, color=COLOR_GOLD, center=True)

        entries = self._get_entries()
        revealed_count = len(self.player.secret_journal.get_revealed())
        total_count = len(self.player.secret_journal.entries)

        self.ui.draw_text(surface, f"{t('ui.secret_journal.stats', revealed=revealed_count, total=total_count)}", 50, 90, size=18, color=COLOR_GOLD)
        self.ui.draw_text(surface, f"{t('ui.secret_journal.tab_hint', tab=self.tab.upper())}   {t('ui.secret_journal.controls')}", cx, h - 35, size=14, color=COLOR_TEXT_DIM, center=True)

        x = 50
        y = 120
        self.ui.draw_panel(surface, x, y, 420, 500)
        self.ui.draw_text(surface, t("ui.secret_journal.entries"), x + 15, y + 15, size=18, color=COLOR_GOLD)

        visible_count = 11
        for i, entry in enumerate(entries):
            if i < self.scroll_offset or i >= self.scroll_offset + visible_count:
                continue
            yy = y + 50 + (i - self.scroll_offset) * 40
            row_rect = pygame.Rect(x + 15, yy - 3, 390, 36)
            if i == self.selected_index:
                pygame.draw.rect(surface, COLOR_PANEL, row_rect, border_radius=3)
            color = COLOR_GOLD if entry.revealed else COLOR_TEXT_DIM
            prefix = t("ui.secret_journal.revealed_prefix") if entry.revealed else t("ui.secret_journal.hidden_prefix")
            self.ui.draw_text(surface, prefix + entry.title, x + 20, yy, size=15, color=color)
            self.ui.draw_text(surface, entry.category, x + 300, yy, size=12, color=COLOR_TEXT_DIM)

        if not entries:
            self.ui.draw_text(surface, t("ui.secret_journal.no_entries"), x + 20, y + 50, size=16, color=COLOR_TEXT_DIM)

        x2 = 500
        self.ui.draw_panel(surface, x2, y, w - x2 - 40, 500)
        self.ui.draw_text(surface, t("ui.secret_journal.content"), x2 + 15, y + 15, size=18, color=COLOR_GOLD)
        if entries and self.selected_index < len(entries):
            entry = entries[self.selected_index]
            self.ui.draw_text(surface, entry.title, x2 + 25, y + 50, size=22, color=COLOR_GOLD if entry.revealed else COLOR_TEXT_DIM)
            self.ui.draw_text(surface, f"{t('ui.secret_journal.category', category=entry.category)}", x2 + 25, y + 82, size=15, color=COLOR_TEXT_DIM)
            if entry.revealed:
                self.ui.draw_text(surface, entry.description, x2 + 25, y + 110, size=15, color=COLOR_TEXT)
                self.ui.draw_text(surface, t("ui.secret_journal.revealed_text", title=entry.title), x2 + 25, y + 134, size=15, color=COLOR_GOLD)
                self.ui.draw_text(surface, entry.content, x2 + 25, y + 156, size=14, color=COLOR_TEXT)
            else:
                self.ui.draw_text(surface, t("ui.secret_journal.hidden_text"), x2 + 25, y + 110, size=15, color=COLOR_TEXT_DIM)

    def update(self, dt):
        pass

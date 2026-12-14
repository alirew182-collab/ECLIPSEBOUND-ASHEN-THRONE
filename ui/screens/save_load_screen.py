import pygame
from ui.screens.base_screen import BaseScreen
from config import (
    COLOR_BG, COLOR_PANEL, COLOR_GOLD, COLOR_TEXT, COLOR_TEXT_DIM,
    COLOR_BORDER, STATE_MENU, STATE_GAME, MAX_SAVE_SLOTS
)
from localization.localization_manager import t


class SaveLoadScreen(BaseScreen):
    def __init__(self, game):
        super().__init__(game)
        self.mode = "load"
        self.selected_slot = 1
        self.font_norm = None
        self.font_small = None
        self.message = ""

    def on_enter(self):
        self.font_norm = self.ui.get_font(18)
        self.font_small = self.ui.get_font(14)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game.change_state(STATE_MENU)
            elif event.key == pygame.K_UP:
                self.selected_slot = max(1, self.selected_slot - 1)
            elif event.key == pygame.K_DOWN:
                self.selected_slot = min(MAX_SAVE_SLOTS, self.selected_slot + 1)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self._confirm()
            elif event.key == pygame.K_DELETE:
                self._delete()

    def _confirm(self):
        if self.mode == "load":
            ok = self.game.load_slot(self.selected_slot)
            if not ok:
                self.message = t("ui.save_load.load_fail")
        else:
            save_name = f"{t('ui.save_load.slot')} {self.selected_slot}"
            ok = self.game.save_slot(self.selected_slot, save_name)
            if ok:
                self.message = t("ui.save_load.save_success", slot=self.selected_slot)
            else:
                self.message = t("ui.save_load.save_fail")

    def _delete(self):
        self.game.save_manager.delete_save(self.selected_slot)
        self.message = t("ui.save_load.delete_success", slot=self.selected_slot)

    def draw(self, surface):
        surface.fill(COLOR_BG)
        w, h = surface.get_size()
        cx = w // 2

        title = t("ui.save_load.title_load") if self.mode == "load" else t("ui.save_load.title_save")
        self.ui.draw_text(surface, title, cx, 60, size=36, color=COLOR_GOLD, center=True)

        self.ui.draw_text(surface, t("ui.save_load.mode_hint"), cx, 105, size=16, color=COLOR_TEXT_DIM, center=True)

        y = 150
        row_h = 56
        saves = {s["slot"]: s for s in self.game.save_manager.list_saves()}
        for slot in range(1, MAX_SAVE_SLOTS + 1):
            yy = y + (slot - 1) * row_h
            rect = pygame.Rect(cx - 250, yy, 500, 48)
            hovered = slot == self.selected_slot
            if hovered:
                pygame.draw.rect(surface, COLOR_PANEL, rect, border_radius=5)
                pygame.draw.rect(surface, COLOR_GOLD, rect, width=2, border_radius=5)

            save = saves.get(slot)
            if save:
                self.ui.draw_text(surface, f"{t('ui.save_load.slot_info', name=save['save_name'], class_name=save['character_class'], level=save['level'])}", cx - 230, yy + 6, size=17, color=COLOR_GOLD if hovered else COLOR_TEXT)
                self.ui.draw_text(surface, f"{t('ui.save_load.slot_region', region=save.get('current_region') or '—', time=self._fmt_time(save.get('playtime_seconds', 0)))}", cx + 120, yy + 26, size=13, color=COLOR_TEXT_DIM)
            else:
                self.ui.draw_text(surface, f"{t('ui.save_load.slot_empty', slot=slot)}", cx - 230, yy + 16, size=17, color=(90, 80, 90))

        self.ui.draw_text(surface, t("ui.game.controls2"), cx, h - 50, size=16, color=COLOR_TEXT_DIM, center=True)

        if self.message:
            self.ui.draw_text(surface, self.message, cx, h - 90, size=18, color=(120, 220, 120), center=True)

    def _fmt_time(self, seconds):
        m, s = divmod(int(seconds), 60)
        h_, m = divmod(m, 60)
        if h_:
            return f"{h_}h {m}m {s}s"
        return f"{m}m {s}s"

    def update(self, dt):
        pass

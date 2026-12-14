import pygame
import os
from ui.screens.base_screen import BaseScreen
from config import (
    COLOR_BG, COLOR_GOLD, COLOR_TEXT, STATE_GAME, STATE_CHARACTER_CREATION,
    STATE_SETTINGS, STATE_SAVE_LOAD, STATE_NG_PLUS, STATE_LANGUAGE
)
from localization.localization_manager import t


class MainMenuScreen(BaseScreen):
    def __init__(self, game):
        super().__init__(game)
        self.buttons = []
        self.logo = None
        self._load_logo()
        self._rebuild_buttons()
        self.bg = None
        self._load_bg()

    def _load_logo(self):
        try:
            self.logo = pygame.image.load(os.path.join("assets", "gfx", "logo.png")).convert_alpha()
        except Exception:
            self.logo = None

    def _load_bg(self):
        try:
            self.bg = pygame.image.load(os.path.join("assets", "gfx", "menu_bg.png")).convert()
        except Exception:
            self.bg = None

    def _rebuild_buttons(self):
        self.buttons = []
        cx = self.game.screen.get_width() // 2
        cy = self.game.screen.get_height() // 2 + 80
        labels = [
            (t("ui.menu.new_game"), STATE_CHARACTER_CREATION),
            (t("ui.menu.load_game"), STATE_SAVE_LOAD),
            (t("ui.menu.settings"), STATE_SETTINGS),
        ]
        # NG+ button if there are completed playthroughs
        if self.game.player and self.game.player.ngplus.playthrough_count > 0:
            labels.insert(1, (t("ui.menu.new_game_plus"), STATE_NG_PLUS))
        # Language select button
        labels.append((t("ui.menu.language"), STATE_LANGUAGE))
        labels.append((t("ui.menu.exit"), "quit"))
        btn_w, btn_h = 300, 50
        gap = 20
        total_h = len(labels) * btn_h + (len(labels) - 1) * gap
        start_y = cy - total_h // 2
        for i, (label, action) in enumerate(labels):
            y = start_y + i * (btn_h + gap)
            rect = pygame.Rect(cx - btn_w // 2, y, btn_w, btn_h)
            self.buttons.append((rect, label, action))

    def on_enter(self):
        self._rebuild_buttons()
        # Play menu music
        self.game.sound_manager.play_music("menu")

    def handle_event(self, event):
        if event.type == pygame.VIDEORESIZE:
            self._rebuild_buttons()
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            for rect, label, action in self.buttons:
                if rect.collidepoint(mx, my):
                    if action == "quit":
                        self.game.running = False
                    else:
                        self.game.change_state(action)

    def update(self, dt):
        pass

    def draw(self, surface):
        if self.bg:
            surface.blit(self.bg, (0, 0))
        else:
            surface.fill((12, 10, 16))
        w = surface.get_width()
        # Logo
        if self.logo:
            lw, lh = self.logo.get_size()
            scale = min(1.0, (w - 120) / lw)
            nw, nh = int(lw * scale), int(lh * scale)
            logo_scaled = pygame.transform.smoothscale(self.logo, (nw, nh))
            surface.blit(logo_scaled, ((w - nw) // 2, 70))
        else:
            cx = w // 2
            self.ui.draw_text(surface, t("ui.menu.title"), cx, 160, size=72, color=COLOR_GOLD, center=True)
            self.ui.draw_text(surface, t("ui.menu.subtitle"), cx, 230, size=36, color=(200, 170, 100), center=True)
        mx, my = pygame.mouse.get_pos()
        for rect, label, action in self.buttons:
            hovered = rect.collidepoint(mx, my)
            self.ui.draw_button(surface, rect, label, hovered=hovered)

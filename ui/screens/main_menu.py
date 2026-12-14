import math

import pygame

from config import (
    COLOR_GOLD, COLOR_TEXT_DIM, LOGICAL_WIDTH, STATE_CHARACTER_CREATION, STATE_LANGUAGE,
    STATE_NG_PLUS, STATE_SAVE_LOAD, STATE_SETTINGS, VERSION,
)
from engine.paths import resource_path
from localization.localization_manager import t
from ui.screens.base_screen import BaseScreen
from ui.ui_manager import MenuList


class MainMenuScreen(BaseScreen):
    def __init__(self, game):
        super().__init__(game)
        self.logo = self._load("logo.png", alpha=True)
        self.bg = self._load("menu_bg.png")
        if self.logo is not None:
            w, h = self.logo.get_size()
            scale = min(1.0, 760 / w)
            self.logo = pygame.transform.smoothscale(self.logo, (int(w * scale), int(h * scale)))
        self.menu = MenuList(game, [], LOGICAL_WIDTH // 2, 300, width=360, height=50, gap=12)
        self.time = 0.0
        self.message = ""
        self.message_timer = 0.0

    @staticmethod
    def _load(name, alpha=False):
        try:
            img = pygame.image.load(resource_path("assets", "gfx", name))
            return img.convert_alpha() if alpha else img.convert()
        except (pygame.error, FileNotFoundError):
            return None

    def _build(self):
        has_save = bool(self.save_manager.list_saves())
        has_ng = bool(self.game.ngplus_profile())
        items = []
        if has_save:
            items.append((t("menu.continue"), "continue"))
        items.append((t("menu.new_game"), "new"))
        if has_ng:
            items.append((t("menu.new_game_plus"), "ngplus"))
        items += [
            (t("menu.load_game"), "load", has_save),
            (t("menu.settings"), "settings"),
            (t("menu.language"), "language"),
            (t("menu.exit"), "quit"),
        ]
        self.menu.set_items(items)
        self.menu.top_y = 690 - self.menu.total_height() - 40

    def on_enter(self):
        self._build()
        self.sound.play_music("menu")

    def on_resume(self):
        self._build()

    def _select(self, action):
        if action == "continue":
            slot = self.game.latest_save_slot()
            ok, key = self.game.load_slot(slot) if slot is not None else (False, "save.empty")
            if not ok:
                self.message, self.message_timer = t(key), 4.0
        elif action == "new":
            self.game.ngplus_requested = False
            self.state_machine.push(STATE_CHARACTER_CREATION)
        elif action == "ngplus":
            self.state_machine.push(STATE_NG_PLUS)
        elif action == "load":
            self.game.save_mode = "load"
            self.state_machine.push(STATE_SAVE_LOAD)
        elif action == "settings":
            self.state_machine.push(STATE_SETTINGS)
        elif action == "language":
            self.state_machine.push(STATE_LANGUAGE)
        elif action == "quit":
            self.game.running = False

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            return
        self.menu.handle_event(event, self._select)

    def update(self, dt):
        self.time += dt
        self.message_timer = max(0.0, self.message_timer - dt)

    def draw(self, surface):
        if self.bg is not None:
            surface.blit(self.bg, (0, 0))
        else:
            surface.fill((12, 10, 16))
        self.dim(surface, 60)
        cx = LOGICAL_WIDTH // 2
        if self.logo is not None:
            y = 40 + int(math.sin(self.time * 1.2) * 4)
            surface.blit(self.logo, (cx - self.logo.get_width() // 2, y))
        else:
            self.ui.draw_text(surface, t("menu.title"), cx, 110, size=72, color=COLOR_GOLD, center=True, shadow=True)
        self.ui.draw_text(surface, t("menu.tagline"), cx, 250, size=20, color=(210, 190, 150), center=True, shadow=True)
        self.menu.draw(surface, self.ui)
        if self.message_timer > 0:
            self.ui.draw_text(surface, self.message, cx, 282, size=18, color=(240, 110, 100), center=True, shadow=True)
        self.ui.draw_text(surface, f"v{VERSION}", 12, 696, size=14, color=COLOR_TEXT_DIM)
        self.ui.draw_text(surface, t("menu.hint"), 1268, 696, size=14, color=COLOR_TEXT_DIM, align="right")

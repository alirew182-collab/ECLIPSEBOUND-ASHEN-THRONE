import math

import pygame

from config import (
    COLOR_GOLD, COLOR_TEXT_DIM, LOGICAL_HEIGHT, LOGICAL_WIDTH, STATE_CHARACTER_CREATION, STATE_LANGUAGE,
    STATE_NG_PLUS, STATE_SAVE_LOAD, STATE_SETTINGS, VERSION,
)
from engine import art
from engine.atmosphere import Atmosphere
from engine.paths import resource_path
from localization.localization_manager import t
from ui.screens.base_screen import BaseScreen
from ui.ui_manager import MenuList


MENU_X = 96
PANEL_W = 520


class MainMenuScreen(BaseScreen):
    def __init__(self, game):
        super().__init__(game)
        self.logo = self._load("logo.png", alpha=True)
        if self.logo is not None:
            w, h = self.logo.get_size()
            scale = min(1.0, PANEL_W / w)
            self.logo = pygame.transform.smoothscale(self.logo, (int(w * scale), int(h * scale)))
        self.menu = MenuList(game, [], MENU_X + 180, 300, width=360, height=50, gap=12)
        self.art = None
        self.shade = None
        self.atmosphere = Atmosphere()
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

    def _prepare_art(self):
        # The painted Black Castle is the place the story heads to; embers are the castle's own weather.
        self.art = art.background("black_castle", "castle")
        self.shade = pygame.Surface((LOGICAL_WIDTH, LOGICAL_HEIGHT), pygame.SRCALPHA)
        for x in range(0, 760, 4):  # dark band behind the menu column, fading into the art
            a = 225 if x < 470 else int(225 * (1 - (x - 470) / 290))
            pygame.draw.rect(self.shade, (8, 6, 12, a), (x, 0, 4, LOGICAL_HEIGHT))
        # Top and bottom vignettes on their own layer, blended over the band (draw.rect would overwrite its alpha)
        edges = pygame.Surface((LOGICAL_WIDTH, LOGICAL_HEIGHT), pygame.SRCALPHA)
        for y in range(0, 100, 2):
            pygame.draw.rect(edges, (4, 3, 8, int(80 * (1 - y / 100) ** 2)), (0, y, LOGICAL_WIDTH, 2))
        for y in range(LOGICAL_HEIGHT - 60, LOGICAL_HEIGHT, 2):
            a = int(60 * ((y - (LOGICAL_HEIGHT - 60)) / 60) ** 1.5)
            pygame.draw.rect(edges, (4, 3, 8, a), (0, y, LOGICAL_WIDTH, 2))
        self.shade.blit(edges, (0, 0))
        self.atmosphere.set_biome("castle", self.game.quality.get("particles", 0.5)
                                  if self.game.quality.get("ambient", True) else 0.0)

    def on_enter(self):
        if self.art is None:
            self._prepare_art()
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
        # slow drift of the camera through the embers, so they rise past the castle
        self.atmosphere.update(dt, math.sin(self.time * 0.2) * 40, 0)
        self.message_timer = max(0.0, self.message_timer - dt)

    def draw(self, surface):
        if self.art is None:
            self._prepare_art()
        surface.blit(self.art, (0, 0))
        self.atmosphere.draw(surface)
        self.grade(surface, "black_castle")
        surface.blit(self.shade, (0, 0))
        if self.logo is not None:
            surface.blit(self.logo, (MENU_X - 10, 56))
            logo_bottom = 56 + self.logo.get_height()
        else:
            self.ui.draw_text(surface, t("menu.title"), MENU_X, 80, size=64, color=COLOR_GOLD, shadow=True)
            logo_bottom = 160
        tagline_bounds = self.ui.draw_text(
            surface, t("menu.tagline"), MENU_X, logo_bottom + 8, size=19, color=(210, 190, 150),
            shadow=True, width=PANEL_W)
        # Thin horizontal rule under the tagline — creates a natural visual break before the menu
        if not hasattr(self, "_hrule"):
            hrule = pygame.Surface((PANEL_W, 1), pygame.SRCALPHA)
            for x in range(PANEL_W):
                a = int(55 * math.sin(math.pi * x / PANEL_W))
                hrule.set_at((x, 0), (180, 140, 70, a))
            self._hrule = hrule
        surface.blit(self._hrule, (MENU_X, tagline_bounds.bottom + 14))
        self.menu.draw(surface, self.ui)
        if self.message_timer > 0:
            self.ui.draw_text(surface, self.message, MENU_X, self.menu.top_y - 34, size=18, color=(240, 110, 100),
                              shadow=True, width=PANEL_W)
        self.ui.draw_text(surface, f"v{VERSION}", 12, 696, size=14, color=COLOR_TEXT_DIM)
        self.ui.draw_text(surface, t("menu.hint"), 1268, 696, size=14, color=(200, 190, 180), align="right", shadow=True)

import pygame
from ui.screens.base_screen import BaseScreen
from config import (
    COLOR_BG, COLOR_PANEL, COLOR_GOLD, COLOR_TEXT, COLOR_TEXT_DIM,
    COLOR_BORDER, COLOR_HEALTH, STATE_GAME, STATE_MENU,
    BASE_CLASSES, ATTRIBUTES, MAX_LEVEL
)
from localization.localization_manager import t


class CharacterCreationScreen(BaseScreen):
    def __init__(self, game):
        super().__init__(game)
        self.name_input = ""
        self.active_input = True
        self.class_index = 0
        self.attribute_points = 20
        self.attributes = {a: 10 for a in ATTRIBUTES}
        self.cursor_blink = 0.0
        self.message = ""
        self.font_big = None
        self.font_norm = None
        self.font_small = None
        self.max_name_length = 20

    def on_enter(self):
        self.font_big = self.ui.get_font(40)
        self.font_norm = self.ui.get_font(20)
        self.font_small = self.ui.get_font(16)
        self.message = ""

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if self.active_input:
                if event.key == pygame.K_BACKSPACE:
                    self.name_input = self.name_input[:-1]
                elif event.key == pygame.K_RETURN:
                    self.active_input = False
                elif event.key == pygame.K_TAB:
                    self.active_input = False
                else:
                    ch = event.unicode
                    if ch and len(self.name_input) < self.max_name_length:
                        # Allow letters, numbers, spaces, and common punctuation
                        if ch.isprintable():
                            self.name_input += ch
            else:
                if event.key == pygame.K_LEFT:
                    self.class_index = (self.class_index - 1) % len(BASE_CLASSES)
                elif event.key == pygame.K_RIGHT:
                    self.class_index = (self.class_index + 1) % len(BASE_CLASSES)
                elif event.key == pygame.K_UP:
                    self._adjust_attribute(self._focus_attr(), +1)
                elif event.key == pygame.K_DOWN:
                    self._adjust_attribute(self._focus_attr(), -1)
                elif event.key == pygame.K_RETURN:
                    self._create_character()
                elif event.key == pygame.K_ESCAPE:
                    self.game.change_state(STATE_MENU)

    def _focus_attr(self):
        return ATTRIBUTES[min(len(self.attributes) - 1, 0)]

    def _adjust_attribute(self, attr, delta):
        if delta > 0 and self.attribute_points > 0:
            self.attributes[attr] += 1
            self.attribute_points -= 1
        elif delta < 0 and self.attributes[attr] > 10:
            self.attributes[attr] -= 1
            self.attribute_points += 1

    def _validate_name(self):
        """Validate the name input. Returns (is_valid, error_message)."""
        name = self.name_input.strip()
        if not name:
            return False, t("ui.character_creation.error_empty_name")
        if len(name) > self.max_name_length:
            return False, t("ui.character_creation.error_name_too_long", max=self.max_name_length)
        return True, ""

    def _create_character(self):
        is_valid, error_msg = self._validate_name()
        if not is_valid:
            self.message = error_msg
            self.active_input = True
            return
        name = self.name_input.strip()
        class_name = BASE_CLASSES[self.class_index]
        self.message = ""
        self.game.start_new_game(name, class_name)

    def draw(self, surface):
        surface.fill(COLOR_BG)
        w, h = surface.get_size()
        cx = w // 2

        # Title
        self.ui.draw_text(surface, t("ui.character_creation.title"), cx, 60, size=40, color=COLOR_GOLD, center=True)

        # Name input
        nx = cx - 250
        self.ui.draw_text(surface, t("ui.character_creation.name"), nx, 140, size=24, color=COLOR_TEXT)
        input_rect = pygame.Rect(nx, 170, 500, 44)
        color = COLOR_GOLD if self.active_input else COLOR_PANEL
        pygame.draw.rect(surface, COLOR_PANEL, input_rect, border_radius=4)
        pygame.draw.rect(surface, color, input_rect, width=2, border_radius=4)
        show_name = self.name_input
        if self.active_input and int(self.cursor_blink * 2) % 2 == 0:
            show_name += "_"
        self.ui.draw_text(surface, show_name, nx + 15, 180, size=24, color=COLOR_TEXT)
        # Character count
        self.ui.draw_text(surface, f"{len(self.name_input)}/{self.max_name_length}", nx + 360, 148, size=14, color=COLOR_TEXT_DIM)

        # Class selection
        self.ui.draw_text(surface, t("ui.character_creation.class"), nx, 240, size=24, color=COLOR_TEXT)
        class_name = BASE_CLASSES[self.class_index]
        # Get localized class name
        loc_class_name = t(f"classes.{class_name}.name", class_name)
        cls_text = f"< {loc_class_name} >"
        cw = self.font_norm.size(cls_text)[0]
        crect = pygame.Rect(cx - cw // 2 - 20, 270, cw + 40, 44)
        pygame.draw.rect(surface, COLOR_PANEL, crect, border_radius=4)
        pygame.draw.rect(surface, COLOR_BORDER, crect, width=2, border_radius=4)
        self.ui.draw_text(surface, cls_text, cx - cw // 2, 280, size=24, color=COLOR_GOLD, center=True)
        # Class description
        from characters.player import Player
        tmp = Player("x", class_name)
        desc = tmp.class_system.get_class(class_name).get("description", "")
        loc_desc = t(f"classes.{class_name}.description", desc)
        self.ui.draw_text(surface, loc_desc, cx - 300, 330, size=16, color=COLOR_TEXT_DIM)

        # Attributes
        self.ui.draw_text(surface, t("ui.character_creation.attributes", points=self.attribute_points), nx, 380, size=20, color=COLOR_GOLD)
        ay = 415
        for attr in ATTRIBUTES:
            val = self.attributes[attr]
            loc_attr = t(f"attributes.{attr}", attr)
            line = f"{loc_attr}: {val}"
            self.ui.draw_text(surface, line, nx, ay, size=18, color=COLOR_TEXT)
            # +/- buttons
            plus_rect = pygame.Rect(nx + 200, ay - 4, 24, 24)
            minus_rect = pygame.Rect(nx + 230, ay - 4, 24, 24)
            pygame.draw.rect(surface, COLOR_PANEL, plus_rect, border_radius=3)
            pygame.draw.rect(surface, COLOR_GOLD, plus_rect, width=1, border_radius=3)
            self.ui.draw_text(surface, "+", nx + 207, ay - 2, size=16, color=COLOR_GOLD)
            pygame.draw.rect(surface, COLOR_PANEL, minus_rect, border_radius=3)
            pygame.draw.rect(surface, COLOR_GOLD, minus_rect, width=1, border_radius=3)
            self.ui.draw_text(surface, "-", nx + 237, ay - 2, size=16, color=COLOR_GOLD)
            ay += 30

        # Hint
        self.ui.draw_text(surface, t("ui.character_creation.hint"), cx, h - 60, size=16, color=COLOR_TEXT_DIM, center=True)

        if self.message:
            self.ui.draw_text(surface, self.message, cx, h - 100, size=18, color=(255, 80, 80), center=True)

    def update(self, dt):
        self.cursor_blink += dt

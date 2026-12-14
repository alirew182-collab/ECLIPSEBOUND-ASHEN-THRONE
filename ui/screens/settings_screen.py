import pygame
from ui.screens.base_screen import BaseScreen
from config import (
    COLOR_BG, COLOR_PANEL, COLOR_GOLD, COLOR_TEXT, COLOR_TEXT_DIM,
    COLOR_BORDER, STATE_MENU, GRAPHICS_QUALITY, DEFAULT_GRAPHICS_QUALITY
)
from localization.localization_manager import t, set_language, get_language, get_localization


class SettingsScreen(BaseScreen):
    def __init__(self, game):
        super().__init__(game)
        self.selected_index = 0
        self.font_norm = None
        self.font_small = None
        self.options = [
            ("graphics", "ui.settings.graphics"),
            ("sound", "ui.settings.sound"),
            ("controls", "ui.settings.controls"),
            ("language", "ui.settings.language"),
            ("back", "ui.settings.back"),
        ]
        self.volume_music = 0.7
        self.volume_sfx = 0.8
        self.fullscreen = False
        self.graphics_quality = DEFAULT_GRAPHICS_QUALITY
        self.quality_levels = list(GRAPHICS_QUALITY.keys())

    def on_enter(self):
        self.font_norm = self.ui.get_font(18)
        self.font_small = self.ui.get_font(14)
        sm = self.game.save_manager
        self.volume_music = sm.get_setting("volume_music", 0.7)
        self.volume_sfx = sm.get_setting("volume_sfx", 0.8)
        self.fullscreen = sm.get_setting("fullscreen", False)
        self.graphics_quality = sm.get_setting("graphics_quality", DEFAULT_GRAPHICS_QUALITY)
        if self.graphics_quality not in self.quality_levels:
            self.graphics_quality = DEFAULT_GRAPHICS_QUALITY

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.selected_index = max(0, self.selected_index - 1)
            elif event.key == pygame.K_DOWN:
                self.selected_index = min(len(self.options) - 1, self.selected_index + 1)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self._select()
            elif event.key == pygame.K_ESCAPE:
                self.game.change_state(STATE_MENU)
            elif event.key == pygame.K_LEFT:
                self._adjust(-1)
            elif event.key == pygame.K_RIGHT:
                self._adjust(1)

    def _select(self):
        key = self.options[self.selected_index][0]
        if key == "back":
            self.game.change_state(STATE_MENU)
        elif key == "graphics":
            self._toggle_fullscreen()
        elif key == "language":
            self.game.push_state("language_select")

    def _adjust(self, delta):
        key = self.options[self.selected_index][0]
        sm = self.game.save_manager
        if key == "graphics":
            # Cycle through quality levels
            current_idx = self.quality_levels.index(self.graphics_quality)
            new_idx = (current_idx + delta) % len(self.quality_levels)
            self.graphics_quality = self.quality_levels[new_idx]
            sm.set_setting("graphics_quality", self.graphics_quality)
        elif key == "sound":
            # Cycle through music/sfx volume adjustments
            pass

    def _toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen
        flags = pygame.FULLSCREEN if self.fullscreen else pygame.RESIZABLE
        self.game.screen = pygame.display.set_mode(
            (self.game.screen.get_width(), self.game.screen.get_height()), flags
        )
        self.game.save_manager.set_setting("fullscreen", self.fullscreen)

    def draw(self, surface):
        surface.fill(COLOR_BG)
        w, h = surface.get_size()
        cx = w // 2

        self.ui.draw_text(surface, t("ui.settings.title"), cx, 60, size=36, color=COLOR_GOLD, center=True)

        y = 150
        row_h = 50
        for i, (key, label_key) in enumerate(self.options):
            yy = y + i * row_h
            hovered = i == self.selected_index
            rect = pygame.Rect(cx - 200, yy, 400, 40)
            if hovered:
                pygame.draw.rect(surface, COLOR_PANEL, rect, border_radius=5)
                pygame.draw.rect(surface, COLOR_GOLD, rect, width=2, border_radius=5)
            self.ui.draw_text(surface, t(label_key), cx - 180, yy + 8, size=20, color=COLOR_TEXT if not hovered else COLOR_GOLD)

            if key == "graphics":
                val = f"{t('ui.settings.fullscreen', status='ON' if self.fullscreen else 'OFF')}  |  {t('ui.settings.quality', quality=self.graphics_quality.upper())}"
                self.ui.draw_text(surface, val, cx + 20, yy + 8, size=16, color=COLOR_TEXT_DIM)
            elif key == "sound":
                self.ui.draw_text(surface, f"{t('ui.settings.music_volume', volume=int(self.volume_music*100))}  {t('ui.settings.volume_hint')}", cx + 20, yy + 8, size=16, color=COLOR_TEXT_DIM)
            elif key == "controls":
                self.ui.draw_text(surface, t("ui.settings.controls_desc"), cx + 20, yy + 8, size=16, color=COLOR_TEXT_DIM)
            elif key == "language":
                loc = get_localization()
                lang_info = loc.get_supported_languages().get(get_language(), {})
                self.ui.draw_text(surface, f"{t('ui.settings.language', language=lang_info.get('native', get_language()))}", cx + 20, yy + 8, size=16, color=COLOR_TEXT_DIM)

        self.ui.draw_text(surface, t("ui.settings.controls_desc2"), cx, h - 50, size=16, color=COLOR_TEXT_DIM, center=True)

    def update(self, dt):
        pass

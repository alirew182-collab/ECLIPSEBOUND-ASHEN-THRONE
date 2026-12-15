"""Settings: audio, graphics, display, controls and language. Changes apply immediately."""

import pygame

from config import COLOR_GOLD, COLOR_PANEL_HOVER, COLOR_TEXT, COLOR_TEXT_DIM, DEFAULT_GRAPHICS_QUALITY, \
    GRAPHICS_QUALITY, LOGICAL_WIDTH, STATE_LANGUAGE
from engine.paths import is_android
from localization.localization_manager import t
from ui.screens.base_screen import BaseScreen

QUALITIES = list(GRAPHICS_QUALITY.keys())
TOUCH_MODES = ["auto", "on", "off"]
TEXT_SPEEDS = ["slow", "normal", "fast", "instant"]


class SettingsScreen(BaseScreen):
    def __init__(self, game):
        super().__init__(game)
        self.index = 0
        self.show_controls = False

    def rows(self):
        rows = ["volume_music", "volume_sfx", "sound_enabled", "graphics_quality", "text_speed"]
        if not is_android():
            rows.append("fullscreen")
        rows += ["touch_controls", "language", "controls", "back"]
        return rows

    def row_rect(self, i):
        return pygame.Rect(LOGICAL_WIDTH // 2 - 330, 100 + i * 52, 660, 46)

    @property
    def sm(self):
        return self.save_manager

    def value_text(self, key):
        sm = self.sm
        if key == "volume_music":
            return f"{int(round(sm.get_setting('volume_music', 0.5) * 100))}%"
        if key == "volume_sfx":
            return f"{int(round(sm.get_setting('volume_sfx', 0.7) * 100))}%"
        if key == "sound_enabled":
            return t("common.on") if sm.get_setting("sound_enabled", True) else t("common.off")
        if key == "graphics_quality":
            return t(f"settings.quality_{sm.get_setting('graphics_quality', DEFAULT_GRAPHICS_QUALITY)}")
        if key == "text_speed":
            return t(f"settings.speed_{sm.get_setting('text_speed', 'normal')}")
        if key == "fullscreen":
            return t("common.on") if self.game.fullscreen else t("common.off")
        if key == "touch_controls":
            return t(f"settings.touch_{sm.get_setting('touch_controls', 'auto')}")
        if key == "language":
            return self.game.loc.get_supported_languages().get(self.game.loc.get_language(), {}).get("native", "")
        return ""

    def change(self, key, step):
        sm = self.sm
        if key in ("volume_music", "volume_sfx"):
            default = 0.5 if key == "volume_music" else 0.7
            value = round(min(1.0, max(0.0, sm.get_setting(key, default) + 0.1 * step)), 2)
            sm.set_setting(key, value)
        elif key == "sound_enabled":
            sm.set_setting(key, not sm.get_setting(key, True))
        elif key == "graphics_quality":
            cur = sm.get_setting(key, DEFAULT_GRAPHICS_QUALITY)
            idx = QUALITIES.index(cur) if cur in QUALITIES else 1
            sm.set_setting(key, QUALITIES[(idx + step) % len(QUALITIES)])
        elif key == "text_speed":
            cur = sm.get_setting(key, "normal")
            idx = TEXT_SPEEDS.index(cur) if cur in TEXT_SPEEDS else 1
            sm.set_setting(key, TEXT_SPEEDS[(idx + step) % len(TEXT_SPEEDS)])
        elif key == "fullscreen":
            self.game.set_fullscreen(not self.game.fullscreen)
        elif key == "touch_controls":
            cur = sm.get_setting(key, "auto")
            idx = TOUCH_MODES.index(cur) if cur in TOUCH_MODES else 0
            sm.set_setting(key, TOUCH_MODES[(idx + step) % len(TOUCH_MODES)])
        elif key == "language":
            self.state_machine.push(STATE_LANGUAGE)
            return
        elif key == "controls":
            self.show_controls = True
            return
        elif key == "back":
            self.back()
            return
        self.game.apply_settings()
        snd = self.game.sound_manager
        if key == "sound_enabled" and snd.enabled and snd.current_music:
            track, snd.current_music = snd.current_music, None
            snd.play_music(track)
        self.sound.play_sfx("menu_select")

    def handle_event(self, event):
        if self.show_controls:
            if event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                self.show_controls = False
            return
        if self.is_back(event):
            self.back()
            return
        rows = self.rows()
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.index = (self.index - 1) % len(rows)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.index = (self.index + 1) % len(rows)
            elif event.key in (pygame.K_LEFT, pygame.K_a):
                self.change(rows[self.index], -1)
            elif event.key in (pygame.K_RIGHT, pygame.K_d, pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.change(rows[self.index], 1)
        elif event.type == pygame.MOUSEMOTION:
            for i in range(len(rows)):
                if self.row_rect(i).collidepoint(event.pos):
                    self.index = i
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, key in enumerate(rows):
                rect = self.row_rect(i)
                if rect.collidepoint(event.pos):
                    self.index = i
                    step = -1 if event.pos[0] < rect.x + rect.width * 0.62 and key.startswith("volume") else 1
                    self.change(key, step)
                    return

    def draw(self, surface):
        self.fill(surface)
        self.ui.draw_title(surface, t("settings.title"), 40)
        for i, key in enumerate(self.rows()):
            rect = self.row_rect(i)
            selected = i == self.index
            pygame.draw.rect(surface, COLOR_PANEL_HOVER if selected else (30, 26, 38), rect, border_radius=8)
            pygame.draw.rect(surface, COLOR_GOLD if selected else (60, 50, 70), rect, 2, border_radius=8)
            self.ui.draw_text(surface, t(f"settings.{key}"), rect.x + 20, rect.y + 13, size=20,
                              color=COLOR_GOLD if selected else COLOR_TEXT)
            value = self.value_text(key)
            if value:
                arrows = key not in ("language", "controls", "back")
                text = f"<  {value}  >" if arrows else value
                self.ui.draw_text(surface, text, rect.right - 20, rect.y + 13, size=20, color=COLOR_TEXT, align="right")
            if key.startswith("volume"):
                pct = self.sm.get_setting(key, 0.5 if key == "volume_music" else 0.7)
                self.ui.draw_bar(surface, rect.x + 260, rect.y + 20, 150, 8, pct, COLOR_GOLD)
        self.ui.draw_hint(surface, t("settings.hint"))
        if self.show_controls:
            self.dim(surface, 220)
            self.ui.draw_panel(surface, 140, 80, 1000, 560)
            self.ui.draw_text(surface, t("settings.controls"), LOGICAL_WIDTH // 2, 110, size=28, color=COLOR_GOLD,
                              center=True)
            self.ui.draw_text(surface, t("settings.controls_keyboard"), 170, 150, size=17, width=440)
            self.ui.draw_text(surface, t("settings.controls_touch"), 660, 150, size=17, width=450)
            self.ui.draw_text(surface, t("common.press_any_key"), LOGICAL_WIDTH // 2, 610, size=15,
                              color=COLOR_TEXT_DIM, center=True)

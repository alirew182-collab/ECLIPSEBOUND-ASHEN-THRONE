"""Drawing helpers and small reusable widgets shared by every screen."""

from collections import OrderedDict

import pygame

from config import (
    COLOR_PANEL, COLOR_PANEL_HOVER, COLOR_GOLD, COLOR_GOLD_DARK, COLOR_TEXT, COLOR_TEXT_DIM, COLOR_BORDER,
)
from localization.localization_manager import get_localization, t
from localization.rtl import visual

TEXT_CACHE_SIZE = 600


class UIManager:
    def __init__(self, game):
        self.game = game
        self.loc = get_localization()
        self._text_cache = OrderedDict()

    # ------------------------------------------------------------ fonts/text
    def get_font(self, size):
        return self.loc.get_font(size)

    def clear_cache(self):
        self._text_cache.clear()

    def render_text(self, text, size=24, color=COLOR_TEXT):
        key = (text, size, color, self.loc.current_language)
        surf = self._text_cache.get(key)
        if surf is None:
            surf = self.loc.font_for_text(text, size).render(visual(text), True, color)
            self._text_cache[key] = surf
            if len(self._text_cache) > TEXT_CACHE_SIZE:
                self._text_cache.popitem(last=False)
        else:
            self._text_cache.move_to_end(key)
        return surf

    def wrap_text(self, text, size, width):
        font = self.get_font(size)
        lines = []
        for paragraph in str(text).split("\n"):
            words = paragraph.split(" ")
            # CJK text has no spaces: wrap per character when a "word" is too wide.
            current = ""
            for word in words:
                candidate = f"{current} {word}" if current else word
                if font.size(candidate)[0] <= width:
                    current = candidate
                    continue
                if current:
                    lines.append(current)
                if font.size(word)[0] <= width:
                    current = word
                else:
                    current = ""
                    for ch in word:
                        if font.size(current + ch)[0] > width and current:
                            lines.append(current)
                            current = ch
                        else:
                            current += ch
            lines.append(current)
        return lines

    def draw_text(self, surface, text, x, y, size=24, color=COLOR_TEXT, font_name=None, center=False,
                  width=None, align="left", shadow=False, max_lines=None):
        """Draw text. With ``width`` the text is word-wrapped; returns the bounding rect."""
        text = "" if text is None else str(text)
        lines = self.wrap_text(text, size, width) if width else [text]
        if max_lines and len(lines) > max_lines:
            lines = lines[:max_lines]
            lines[-1] = lines[-1].rstrip() + "…"
        line_h = self.get_font(size).get_linesize()
        total_h = line_h * len(lines)
        start_y = y - total_h // 2 if center else y
        bounds = None
        for i, line in enumerate(lines):
            surf = self.render_text(line, size, color)
            rect = surf.get_rect()
            ly = start_y + i * line_h
            if center:
                rect.midtop = (x, ly)
            elif align == "right":
                rect.topright = (x, ly)
            elif width and self.loc.is_rtl():
                rect.topright = (x + width, ly)  # right-to-left languages align to the right edge
            else:
                rect.topleft = (x, ly)
            if shadow:
                surface.blit(self.render_text(line, size, (0, 0, 0)), rect.move(2, 2))
            surface.blit(surf, rect)
            bounds = rect if bounds is None else bounds.union(rect)
        return bounds or pygame.Rect(x, y, 0, 0)

    def text_width(self, text, size):
        text = str(text)
        return self.loc.font_for_text(text, size).size(visual(text))[0]

    # --------------------------------------------------------------- shapes
    def draw_panel(self, surface, x, y, w, h, border=True, alpha=None, color=COLOR_PANEL):
        panel = pygame.Rect(x, y, w, h)
        if alpha is not None:
            s = pygame.Surface((w, h), pygame.SRCALPHA)
            pygame.draw.rect(s, (*color, alpha), s.get_rect(), border_radius=8)
            surface.blit(s, panel.topleft)
        else:
            pygame.draw.rect(surface, color, panel, border_radius=8)
        if border:
            pygame.draw.rect(surface, COLOR_BORDER, panel, width=2, border_radius=8)
        return panel

    def draw_button(self, surface, rect, text, hovered=False, size=24, enabled=True):
        if not enabled:
            bg, fg = (26, 24, 30), (90, 85, 95)
        elif hovered:
            bg, fg = COLOR_PANEL_HOVER, COLOR_GOLD
        else:
            bg, fg = COLOR_PANEL, COLOR_TEXT
        pygame.draw.rect(surface, bg, rect, border_radius=8)
        pygame.draw.rect(surface, COLOR_GOLD if hovered and enabled else COLOR_BORDER, rect, width=2, border_radius=8)
        if hovered and enabled:
            pygame.draw.line(surface, COLOR_GOLD_DARK, (rect.x + 12, rect.bottom - 6), (rect.right - 12, rect.bottom - 6), 2)
        self.draw_text(surface, text, rect.centerx, rect.centery, size=size, color=fg, center=True)
        return rect

    def draw_bar(self, surface, x, y, w, h, pct, color, bg=(40, 32, 40), label=None, label_size=14):
        pct = max(0.0, min(1.0, pct))
        pygame.draw.rect(surface, bg, (x, y, w, h), border_radius=h // 2)
        if pct > 0:
            pygame.draw.rect(surface, color, (x, y, max(h, int(w * pct)), h), border_radius=h // 2)
        pygame.draw.rect(surface, (0, 0, 0), (x, y, w, h), width=1, border_radius=h // 2)
        if label:
            self.draw_text(surface, label, x + w // 2, y + h // 2, size=label_size, color=COLOR_TEXT, center=True, shadow=True)

    def draw_title(self, surface, text, y=40):
        w = surface.get_width()
        self.draw_text(surface, text, w // 2, y, size=36, color=COLOR_GOLD, center=True, shadow=True)
        tw = min(self.text_width(text, 36) + 80, w - 80)
        pygame.draw.line(surface, COLOR_GOLD_DARK, (w // 2 - tw // 2, y + 26), (w // 2 + tw // 2, y + 26), 2)

    def draw_hint(self, surface, text):
        w, h = surface.get_size()
        self.draw_text(surface, text, w // 2, h - 22, size=15, color=COLOR_TEXT_DIM, center=True, width=w - 60, max_lines=2)

    def t(self, key, default=None, **kwargs):
        return t(key, default, **kwargs)


class MenuList:
    """Vertical list of buttons driven by keyboard, mouse and touch.

    ``items`` is a list of ``(label, action)`` or ``(label, action, enabled)``.
    ``on_select(action)`` is called when an item is activated.
    """

    def __init__(self, game, items, center_x, top_y, width=340, height=52, gap=14, size=24):
        self.game = game
        self.items = []
        self.index = 0
        self.width = width
        self.height = height
        self.gap = gap
        self.size = size
        self.center_x = center_x
        self.top_y = top_y
        self.set_items(items)

    def set_items(self, items):
        self.items = [tuple(i) if len(i) == 3 else (i[0], i[1], True) for i in items]
        self.index = min(self.index, max(0, len(self.items) - 1))
        if self.items and not self.items[self.index][2]:
            self._move(1)

    def rect(self, i):
        return pygame.Rect(self.center_x - self.width // 2, self.top_y + i * (self.height + self.gap), self.width, self.height)

    def total_height(self):
        return len(self.items) * (self.height + self.gap) - self.gap

    def _move(self, delta):
        if not self.items:
            return
        for _ in range(len(self.items)):
            self.index = (self.index + delta) % len(self.items)
            if self.items[self.index][2]:
                break

    def handle_event(self, event, on_select):
        """Returns True if the event was consumed."""
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self._move(-1)
                self.game.sound_manager.play_sfx("menu_select")
                return True
            if event.key in (pygame.K_DOWN, pygame.K_s):
                self._move(1)
                self.game.sound_manager.play_sfx("menu_select")
                return True
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                if self.items and self.items[self.index][2]:
                    self.game.sound_manager.play_sfx("menu_select")
                    on_select(self.items[self.index][1])
                return True
        elif event.type == pygame.MOUSEMOTION:
            for i in range(len(self.items)):
                if self.rect(i).collidepoint(event.pos) and self.items[i][2]:
                    self.index = i
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, (_label, action, enabled) in enumerate(self.items):
                if self.rect(i).collidepoint(event.pos) and enabled:
                    self.index = i
                    self.game.sound_manager.play_sfx("menu_select")
                    on_select(action)
                    return True
        return False

    def draw(self, surface, ui):
        for i, (label, _action, enabled) in enumerate(self.items):
            ui.draw_button(surface, self.rect(i), label, hovered=(i == self.index), size=self.size, enabled=enabled)


class ListView:
    """Scrollable selectable list (inventory, quests, skills, regions...)."""

    def __init__(self, x, y, w, h, row_h=34):
        self.rect = pygame.Rect(x, y, w, h)
        self.row_h = row_h
        self.index = 0
        self.scroll = 0

    @property
    def visible_rows(self):
        return max(1, self.rect.height // self.row_h)

    def clamp(self, count):
        if count <= 0:
            self.index = 0
            self.scroll = 0
            return
        self.index = max(0, min(self.index, count - 1))
        if self.index < self.scroll:
            self.scroll = self.index
        if self.index >= self.scroll + self.visible_rows:
            self.scroll = self.index - self.visible_rows + 1
        self.scroll = max(0, min(self.scroll, max(0, count - self.visible_rows)))

    def handle_event(self, event, count):
        """Returns 'activate' on Enter/double-tap, True if consumed, False otherwise."""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.index -= 1
            elif event.key == pygame.K_DOWN:
                self.index += 1
            elif event.key == pygame.K_PAGEUP:
                self.index -= self.visible_rows
            elif event.key == pygame.K_PAGEDOWN:
                self.index += self.visible_rows
            else:
                return False
            self.clamp(count)
            return True
        if event.type == pygame.MOUSEWHEEL:
            self.scroll = max(0, min(self.scroll - event.y, max(0, count - self.visible_rows)))
            return True
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.rect.collidepoint(event.pos):
            row = (event.pos[1] - self.rect.y) // self.row_h + self.scroll
            if 0 <= row < count:
                activate = row == self.index
                self.index = row
                return "activate" if activate else True
        return False

    def rows(self, count):
        """Yield (index, row_rect) for visible rows."""
        self.clamp(count)
        for i in range(self.scroll, min(count, self.scroll + self.visible_rows)):
            yield i, pygame.Rect(self.rect.x, self.rect.y + (i - self.scroll) * self.row_h, self.rect.width, self.row_h - 4)

    def draw_scrollbar(self, surface, count):
        if count <= self.visible_rows:
            return
        track = pygame.Rect(self.rect.right + 4, self.rect.y, 4, self.rect.height)
        pygame.draw.rect(surface, (50, 44, 60), track, border_radius=2)
        h = max(20, int(track.height * self.visible_rows / count))
        y = track.y + int((track.height - h) * self.scroll / max(1, count - self.visible_rows))
        pygame.draw.rect(surface, COLOR_GOLD_DARK, (track.x, y, 4, h), border_radius=2)

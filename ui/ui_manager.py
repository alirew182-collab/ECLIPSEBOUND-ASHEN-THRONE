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
        self._shape_cache = {}

    # ------------------------------------------------------------ fonts/text
    def get_font(self, size):
        return self.loc.get_font(size)

    def clear_cache(self):
        self._text_cache.clear()

    def font_for(self, text, size, display=False):
        if display:
            return self.loc.display_font_for_text(text, size)
        return self.loc.font_for_text(text, size)

    def render_text(self, text, size=24, color=COLOR_TEXT, display=False):
        key = (text, size, color, self.loc.current_language, display)
        surf = self._text_cache.get(key)
        if surf is None:
            surf = self.font_for(text, size, display).render(visual(text), True, color)
            self._text_cache[key] = surf
            if len(self._text_cache) > TEXT_CACHE_SIZE:
                self._text_cache.popitem(last=False)
        else:
            self._text_cache.move_to_end(key)
        return surf

    def wrap_text(self, text, size, width, display=False):
        font = self.font_for(str(text), size, display)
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
                  width=None, align="left", shadow=False, max_lines=None, display=False):
        """Draw text. With ``width`` the text is word-wrapped; returns the bounding rect.

        ``display`` uses the serif title font (Latin and Cyrillic languages)."""
        text = "" if text is None else str(text)
        lines = self.wrap_text(text, size, width, display) if width else [text]
        if max_lines and len(lines) > max_lines:
            lines = lines[:max_lines]
            lines[-1] = lines[-1].rstrip() + "…"
        line_h = self.font_for(text, size, display).get_linesize() if display else self.get_font(size).get_linesize()
        total_h = line_h * len(lines)
        start_y = y - total_h // 2 if center else y
        bounds = None
        for i, line in enumerate(lines):
            surf = self.render_text(line, size, color, display)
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
                surface.blit(self.render_text(line, size, (0, 0, 0), display), rect.move(2, 2))
            surface.blit(surf, rect)
            bounds = rect if bounds is None else bounds.union(rect)
        return bounds or pygame.Rect(x, y, 0, 0)

    def text_width(self, text, size, display=False):
        text = str(text)
        return self.font_for(text, size, display).size(visual(text))[0]

    # --------------------------------------------------------------- shapes
    # The house style: plates with cut corners, a thin gilt inner line and small lozenge studs,
    # like engraved iron fittings. Rendered once per size and colour, then blitted.
    def _plate(self, w, h, color, alpha, border, cut, glow=False):
        key = ("plate", w, h, color, alpha, border, cut, glow)
        surf = self._shape_cache.get(key)
        if surf is not None:
            return surf
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        a = 255 if alpha is None else alpha
        top = tuple(min(255, c + 10) for c in color)
        bottom = tuple(max(0, c - 6) for c in color)
        for y in range(h):  # soft vertical gradient: light falls from above
            k = y / max(1, h - 1)
            pygame.draw.line(surf, (*(int(top[i] + (bottom[i] - top[i]) * k) for i in range(3)), a), (0, y), (w, y))
        mask = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.polygon(mask, (255, 255, 255, 255), _chamfer(pygame.Rect(0, 0, w, h), cut))
        surf.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        if glow:
            for i in range(6):
                pygame.draw.polygon(surf, (*COLOR_GOLD, 26 - i * 4), _chamfer(pygame.Rect(i, i, w - 2 * i, h - 2 * i), max(1, cut - i)), 1)
        if border:
            edge = COLOR_GOLD if glow else COLOR_BORDER
            pygame.draw.polygon(surf, (*edge, 255), _chamfer(pygame.Rect(0, 0, w, h), cut), 1)
            if w > 40 and h > 24:
                inner = pygame.Rect(4, 4, w - 8, h - 8)
                pygame.draw.polygon(surf, (*COLOR_GOLD_DARK, 70 if not glow else 120), _chamfer(inner, max(1, cut - 3)), 1)
                pygame.draw.line(surf, (255, 240, 210, 22), (cut + 4, 5), (w - cut - 5, 5))
            if w > 120 and h > 60:
                for cx, cy in ((cut // 2 + 1, cut // 2 + 1), (w - cut // 2 - 2, cut // 2 + 1),
                               (cut // 2 + 1, h - cut // 2 - 2), (w - cut // 2 - 2, h - cut // 2 - 2)):
                    _lozenge(surf, cx, cy, 3, (*COLOR_GOLD_DARK, 220))
        if len(self._shape_cache) > 160:
            self._shape_cache.pop(next(iter(self._shape_cache)))
        self._shape_cache[key] = surf
        return surf

    def draw_panel(self, surface, x, y, w, h, border=True, alpha=None, color=COLOR_PANEL):
        panel = pygame.Rect(x, y, w, h)
        if w <= 0 or h <= 0:
            return panel
        cut = 10 if min(w, h) >= 60 else 5
        surface.blit(self._plate(w, h, tuple(color[:3]), 232 if alpha is None else alpha, border, cut), panel.topleft)
        return panel

    def draw_button(self, surface, rect, text, hovered=False, size=24, enabled=True, hover_t=1.0):
        """Draw a chamfered button.  ``hover_t`` in [0,1] eases the hover glow in."""
        rect = pygame.Rect(rect)
        if not enabled:
            color, fg = (22, 20, 26), (92, 86, 96)
        elif hovered:
            color, fg = COLOR_PANEL_HOVER, COLOR_GOLD
        else:
            color, fg = COLOR_PANEL, COLOR_TEXT
        surface.blit(self._plate(rect.w, rect.h, color, 236, True, 7, glow=hovered and enabled), rect.topleft)
        if hovered and enabled and rect.w > 90:
            r = max(1, round(4 * min(1.0, hover_t)))
            for cx in (rect.x + 15, rect.right - 16):
                _lozenge(surface, cx, rect.centery, r, COLOR_GOLD)
        self.draw_text(surface, text, rect.centerx, rect.centery, size=size, color=fg, center=True, display=True)
        return rect

    def draw_bar(self, surface, x, y, w, h, pct, color, bg=(22, 16, 22), label=None, label_size=14):
        """Slanted gauge: dark trough, coloured fill with a lighter top band, crisp black edge."""
        pct = max(0.0, min(1.0, pct))
        slant = min(6, h // 2)
        # Dark background trough
        pygame.draw.polygon(surface, bg, _slanted(x, y, w, h, slant))
        # Thin dark inset line for track definition
        if h >= 10:
            pygame.draw.polygon(surface, (12, 8, 12), _slanted(x, y + 1, w, 1, slant), 0)
        if pct > 0:
            fw = max(slant + 2, int(w * pct))
            pygame.draw.polygon(surface, color, _slanted(x, y, fw, h, slant))
            # Lighter top highlight (1px)
            hi = tuple(min(255, c + 55) for c in color)
            pygame.draw.line(surface, hi, (x + slant, y + 1), (x + fw - slant // 2 - 1, y + 1), 1)
        # Outline
        pygame.draw.polygon(surface, (6, 4, 8), _slanted(x, y, w, h, slant), 1)
        if label:
            self.draw_text(surface, label, x + w // 2, y + h // 2, size=label_size, color=COLOR_TEXT, center=True, shadow=True)

    def draw_title(self, surface, text, y=40):
        w = surface.get_width()
        size = 38
        self.draw_text(surface, text, w // 2, y, size=size, color=COLOR_GOLD, center=True, shadow=True, display=True)
        half = min(self.text_width(text, size, display=True) // 2 + 22, w // 2 - 160)
        cy = y + 2
        rule_r = self._shape_cache.get("_title_rule_r")
        if rule_r is None:
            rule_r = pygame.Surface((14 * 10, 1), pygame.SRCALPHA)
            for i in range(14):
                a = int(200 * (1 - i / 14))
                rule_r.fill((*COLOR_GOLD_DARK, a), (i * 10, 0, 10, 1))
            self._shape_cache["_title_rule_r"] = rule_r
            self._shape_cache["_title_rule_l"] = pygame.transform.flip(rule_r, True, False)
        rule_l = self._shape_cache["_title_rule_l"]
        for side in (-1, 1):
            x0 = w // 2 + side * half
            _lozenge(surface, x0, cy, 5, COLOR_GOLD)
            if side == 1:
                surface.blit(rule_r, (x0 + 10, cy))
            else:
                surface.blit(rule_l, (x0 - 10 - rule_l.get_width(), cy))

    def draw_hint(self, surface, text):
        w, h = surface.get_size()
        self.draw_text(surface, text, w // 2, h - 22, size=15, color=COLOR_TEXT_DIM, center=True, width=w - 60, max_lines=2)

    def t(self, key, default=None, **kwargs):
        return t(key, default, **kwargs)


def _chamfer(rect, cut):
    """Rectangle with its four corners cut off at 45 degrees."""
    x, y, r, b = rect.x, rect.y, rect.right - 1, rect.bottom - 1
    return [(x + cut, y), (r - cut, y), (r, y + cut), (r, b - cut), (r - cut, b), (x + cut, b), (x, b - cut), (x, y + cut)]


def _slanted(x, y, w, h, slant):
    return [(x + slant, y), (x + w, y), (x + w - slant, y + h - 1), (x, y + h - 1)]


def _lozenge(surface, cx, cy, r, color):
    pygame.draw.polygon(surface, color, [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)])


class MenuList:
    """Vertical list of buttons driven by keyboard, mouse and touch.

    ``items`` is a list of ``(label, action)`` or ``(label, action, enabled)``.
    ``on_select(action)`` is called when an item is activated.
    """

    _HOVER_MS = 150  # hover ease-in time in milliseconds

    def __init__(self, game, items, center_x, top_y, width=340, height=52, gap=14, size=24):
        self.game = game
        self.items = []
        self.index = 0
        self._prev_index = -1   # tracks when the selection changed
        self._hover_enter_ms = 0  # pygame.time.get_ticks() when current index was entered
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
        self._prev_index = self.index
        self._hover_enter_ms = pygame.time.get_ticks()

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
        if self.index != self._prev_index:
            self._hover_enter_ms = pygame.time.get_ticks()
            self._prev_index = self.index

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
                    if i != self._prev_index:
                        self._hover_enter_ms = pygame.time.get_ticks()
                        self._prev_index = i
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
        now = pygame.time.get_ticks()
        hover_t = min(1.0, (now - self._hover_enter_ms) / self._HOVER_MS)
        for i, (label, _action, enabled) in enumerate(self.items):
            ht = hover_t if i == self.index else 0.0
            ui.draw_button(surface, self.rect(i), label, hovered=(i == self.index),
                           size=self.size, enabled=enabled, hover_t=ht)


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

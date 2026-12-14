import pygame
from config import COLOR_BG, COLOR_PANEL, COLOR_GOLD, COLOR_TEXT, COLOR_TEXT_DIM, COLOR_BORDER
from localization.localization_manager import get_localization, t, get_language


class UIManager:
    def __init__(self, game):
        self.game = game
        self.fonts = {}
        self.loc = get_localization()
        self._load_fonts()

    def _load_fonts(self):
        sizes = [14, 16, 18, 20, 24, 28, 32, 36, 48, 64, 72]
        for size in sizes:
            try:
                self.fonts[size] = self.loc.get_font(size)
            except Exception:
                self.fonts[size] = pygame.font.Font(None, size)

    def get_font(self, size):
        return self.fonts.get(size, self.fonts.get(24))

    def draw_text(self, surface, text, x, y, size=24, color=COLOR_TEXT, font_name=None, center=False, width=None):
        """Draw text with optional width wrapping for localization support."""
        font = self.get_font(size)
        
        # If width is specified, wrap text to fit
        if width:
            words = text.split(' ')
            lines = []
            current_line = ''
            for word in words:
                test_line = current_line + (' ' if current_line else '') + word
                if font.size(test_line)[0] <= width:
                    current_line = test_line
                else:
                    if current_line:
                        lines.append(current_line)
                    current_line = word
            if current_line:
                lines.append(current_line)
            
            # Draw each line
            line_height = font.get_linesize()
            total_height = line_height * len(lines)
            start_y = y - total_height // 2 if center else y
            
            for i, line in enumerate(lines):
                surf = font.render(line, True, color)
                rect = surf.get_rect()
                if center:
                    rect.centerx = x
                    rect.y = start_y + i * line_height
                else:
                    rect.topleft = (x, start_y + i * line_height)
                surface.blit(surf, rect)
                return rect
            return rect
        else:
            surf = font.render(text, True, color)
            rect = surf.get_rect()
            if center:
                rect.center = (x, y)
            else:
                rect.topleft = (x, y)
            surface.blit(surf, rect)
            return rect

    def draw_panel(self, surface, x, y, w, h, border=True):
        panel = pygame.Rect(x, y, w, h)
        pygame.draw.rect(surface, COLOR_PANEL, panel, border_radius=6)
        if border:
            pygame.draw.rect(surface, COLOR_BORDER, panel, width=2, border_radius=6)
        return panel

    def draw_button(self, surface, rect, text, hovered=False, size=24):
        color = COLOR_GOLD if hovered else COLOR_PANEL
        pygame.draw.rect(surface, color, rect, border_radius=6)
        pygame.draw.rect(surface, COLOR_BORDER, rect, width=2, border_radius=6)
        self.draw_text(surface, text, rect.centerx, rect.centery, size=size, color=COLOR_TEXT, center=True)
        return rect

    def t(self, key, **kwargs):
        """Shortcut for localization translation."""
        return t(key, **kwargs)

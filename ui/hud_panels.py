"""Cached HUD panel rendering system for premium UI polish.

Renders gradient backgrounds, gold hairlines, and corner details once per size,
then reuses them every frame. Supports pygame 2.1.0+ with graceful fallbacks.
"""

import pygame
from config import COLOR_GOLD, COLOR_GOLD_DARK

# Module-level cache: key = (w, h, panel_type), value = Surface
_panel_cache = {}


def get_hud_panel(width, height, panel_type="default"):
    """Get or create a cached gradient panel with border and corner details.

    Args:
        width, height: Panel dimensions
        panel_type: "default" (HUD), "notification", "frame" (minimap/hotbar filled),
                   "frame_empty" (empty hotbar slot)

    Returns:
        pygame.Surface with SRCALPHA, ready to blit
    """
    key = (width, height, panel_type)
    cached = _panel_cache.get(key)
    if cached is not None:
        return cached

    surf = pygame.Surface((width, height), pygame.SRCALPHA)

    if panel_type == "default":
        _draw_default_panel(surf, width, height)
    elif panel_type == "notification":
        _draw_notification_panel(surf, width, height)
    elif panel_type == "frame":
        _draw_frame_panel(surf, width, height, is_empty=False)
    elif panel_type == "frame_empty":
        _draw_frame_panel(surf, width, height, is_empty=True)

    # Cache limit
    if len(_panel_cache) > 128:
        _panel_cache.pop(next(iter(_panel_cache)))

    _panel_cache[key] = surf
    return surf


def _draw_default_panel(surf, w, h):
    """HUD panel: dark gradient, gold border with corner diamonds."""
    # Vertical gradient: top (22,18,28,225) to bottom (10,8,14,225)
    top_color = (22, 18, 28)
    bot_color = (10, 8, 14)
    alpha = 225

    for y in range(h):
        t = y / max(1, h - 1)
        r = int(top_color[0] + (bot_color[0] - top_color[0]) * t)
        g = int(top_color[1] + (bot_color[1] - top_color[1]) * t)
        b = int(top_color[2] + (bot_color[2] - top_color[2]) * t)
        pygame.draw.line(surf, (r, g, b, alpha), (0, y), (w, y))

    # Gold hairline border with rounded corners (8px radius approximation)
    _draw_rounded_border(surf, w, h, corner_radius=8, gold_alpha=115)

    # Small gold corner diamonds
    if w > 32 and h > 32:
        diamond_size = 2
        diamond_color = (*COLOR_GOLD, 180)
        # Top-left, top-right, bottom-left, bottom-right
        for cx, cy in [(6, 6), (w - 6, 6), (6, h - 6), (w - 6, h - 6)]:
            _draw_diamond(surf, cx, cy, diamond_size, diamond_color)


def _draw_notification_panel(surf, w, h):
    """Notification panel: same gradient style as default."""
    # Same gradient as HUD
    top_color = (22, 18, 28)
    bot_color = (10, 8, 14)
    alpha = 200

    for y in range(h):
        t = y / max(1, h - 1)
        r = int(top_color[0] + (bot_color[0] - top_color[0]) * t)
        g = int(top_color[1] + (bot_color[1] - top_color[1]) * t)
        b = int(top_color[2] + (bot_color[2] - top_color[2]) * t)
        pygame.draw.line(surf, (r, g, b, alpha), (0, y), (w, y))

    # Subtle gold hairline (rounded)
    _draw_rounded_border(surf, w, h, corner_radius=4, gold_alpha=100)


def _draw_frame_panel(surf, w, h, is_empty=False):
    """Frame panel for minimap/hotbar slots: simple gold hairline.

    Args:
        is_empty: If True, make the background slightly darker for empty slots
    """
    # Dark background (slightly darker if empty)
    bg_color = (12, 10, 16, 180) if is_empty else (16, 14, 20, 200)
    surf.fill(bg_color)

    # Gold hairline border
    _draw_rounded_border(surf, w, h, corner_radius=6, gold_alpha=115)


def _draw_rounded_border(surf, w, h, corner_radius=8, gold_alpha=115):
    """Draw a 1px gold border with rounded corners."""
    # Use pygame's built-in rounded rectangle if available (pygame 2.0.1+)
    # Otherwise fall back to manual corner drawing

    gold_color = (*COLOR_GOLD, gold_alpha)

    # Try to use draw.rect with border_radius
    try:
        pygame.draw.rect(surf, gold_color, (0, 0, w, h), 1,
                        border_radius=corner_radius)
    except TypeError:
        # Fallback for older pygame: draw lines with manual corners
        r = min(corner_radius, w // 2, h // 2)
        # Top and bottom edges
        pygame.draw.line(surf, gold_color, (r, 0), (w - r, 0), 1)
        pygame.draw.line(surf, gold_color, (0, h - 1), (w, h - 1), 1)
        # Left and right edges
        pygame.draw.line(surf, gold_color, (0, r), (0, h - r), 1)
        pygame.draw.line(surf, gold_color, (w - 1, 0), (w - 1, h), 1)
        # Corners (simple approximation)
        for cx, cy in [(r, r), (w - r, r), (r, h - r), (w - r, h - r)]:
            pygame.draw.circle(surf, gold_color, (cx, cy), 1)


def _draw_diamond(surf, cx, cy, size, color):
    """Draw a small diamond (lozenge) at (cx, cy)."""
    points = [
        (cx, cy - size),
        (cx + size, cy),
        (cx, cy + size),
        (cx - size, cy),
    ]
    pygame.draw.polygon(surf, color, points)


def draw_portrait_ring(surface, x, y, radius=25):
    """Draw a gold double ring for the portrait."""
    # Outer ring
    pygame.draw.circle(surface, COLOR_GOLD, (x, y), radius, 2)
    # Inner ring (slightly smaller)
    pygame.draw.circle(surface, COLOR_GOLD_DARK, (x, y), radius - 2, 1)


def clear_cache():
    """Clear the panel cache (call on resolution change or quality setting change)."""
    _panel_cache.clear()

import pygame
import math
import os

pygame.init()

# Colors (Dark Fantasy premium theme)
BG = (18, 16, 22)
GOLD = (212, 175, 55)
GOLD_DARK = (160, 130, 40)
TEXT = (235, 230, 220)
PANEL = (30, 26, 38)

def make_surface(size):
    if isinstance(size, (list, tuple)):
        return pygame.Surface((int(size[0]), int(size[1])), pygame.SRCALPHA)
    return pygame.Surface((int(size), int(size)), pygame.SRCALPHA)

def draw_eclipse(surf, cx, cy, r):
    # Outer dark circle
    pygame.draw.circle(surf, (40, 34, 50), (cx, cy), r)
    # Eclipse shadow (crescent)
    pygame.draw.circle(surf, BG, (cx - int(r * 0.35), cy), int(r * 0.9))
    # Gold ring
    pygame.draw.circle(surf, GOLD, (cx, cy), r, width=4)
    pygame.draw.circle(surf, GOLD_DARK, (cx, cy), r, width=1)
    # Inner glow (separate pass with blended color)
    glow = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
    pygame.draw.circle(glow, (255, 220, 150, 70), (r, r), int(r * 0.55))
    surf.blit(glow, (cx - r, cy - r))

# ---- App Icon (1024x1024) ----
size = 1024
surf = make_surface(size)
surf.fill(BG)
cx = cy = size // 2
r = size // 2 - 20
# Background rounded square
pygame.draw.rect(surf, PANEL, (20, 20, size - 40, size - 40), border_radius=60)
pygame.draw.rect(surf, GOLD_DARK, (20, 20, size - 40, size - 40), width=6, border_radius=60)
draw_eclipse(surf, cx, cy, r)
# Text "E" glyph
font = pygame.font.SysFont("segoeui", size // 2, bold=True)
text = font.render("E", True, GOLD)
tr = text.get_rect(center=(cx + 10, cy + 10))
surf.blit(text, tr)
os.makedirs("assets/gfx", exist_ok=True)
pygame.image.save(surf, "assets/gfx/app_icon.png")

# ---- Logo (wide) ----
w, h = 900, 220
logo = make_surface((w, h))
logo.fill((0, 0, 0, 0))
# Eclipse symbol left
lx = 110
ly = h // 2
lr = 70
pygame.draw.circle(logo, (40, 34, 50), (lx, ly), lr)
pygame.draw.circle(logo, BG, (lx - int(lr * 0.35), ly), int(lr * 0.9))
pygame.draw.circle(logo, GOLD, (lx, ly), lr, width=5)
# Title text
font_big = pygame.font.SysFont("segoeui", 90, bold=True)
font_sub = pygame.font.SysFont("segoeui", 34, bold=True)
title = font_big.render("ECLIPSEBOUND", True, GOLD)
logo.blit(title, (lx + lr + 40, 30))
sub = font_sub.render("Ashen Throne", True, (200, 170, 100))
logo.blit(sub, (lx + lr + 40, title.get_height() + 45))
# Gold underline
pygame.draw.line(logo, GOLD, (lx + lr + 40, title.get_height() + 90), (lx + lr + 40 + title.get_width(), title.get_height() + 90), 4)
pygame.image.save(logo, "assets/gfx/logo.png")

# ---- Main menu background ----
mbg = pygame.Surface((1280, 720))
mbg.fill(BG)
for i in range(40):
    x = (i * 173) % 1280
    y = (i * 97) % 720
    rad = 40 + (i % 5) * 20
    col = (30 + (i % 3) * 10, 24 + (i % 2) * 10, 36 + (i % 4) * 6)
    pygame.draw.circle(mbg, col, (x, y), rad, width=2)
pygame.image.save(mbg, "assets/gfx/menu_bg.png")

pygame.quit()
print("Assets generated: assets/gfx/app_icon.png, logo.png, menu_bg.png")

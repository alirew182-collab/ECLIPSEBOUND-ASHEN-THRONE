import pygame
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
# A black-sun sigil (dark disc, gilt ring, corona and eight thin rays) and the name set in
# Cormorant SC (OFL, assets/fonts/title.ttf) with wide letter spacing.
LOGO_GOLD = (222, 184, 104)
LOGO_PALE = (240, 214, 160)
title_font = pygame.font.Font("assets/fonts/title.ttf", 96)
sub_font = pygame.font.Font("assets/fonts/title.ttf", 34)
lx, lr = 104, 62
title_w = sum(title_font.size(ch)[0] for ch in "ECLIPSEBOUND") + 4 * 11
w, h = lx + lr + 52 + title_w + 12, 220
ly = h // 2
logo = make_surface((w, h))
glow = make_surface((w, h))
for i in range(26):  # corona: warm light leaking around the disc
    pygame.draw.circle(glow, (*LOGO_GOLD, max(0, 30 - i)), (lx, ly), lr + 4 + i * 2, width=3)
for k in range(8):  # rays: long thin lozenges
    import math
    a = math.pi / 8 + k * math.pi / 4
    length = lr + (44 if k % 2 == 0 else 26)
    tip = (lx + math.cos(a) * length, ly + math.sin(a) * length)
    base = (lx + math.cos(a) * (lr + 4), ly + math.sin(a) * (lr + 4))
    side = (math.cos(a + math.pi / 2) * 3, math.sin(a + math.pi / 2) * 3)
    mid = ((tip[0] + base[0]) / 2, (tip[1] + base[1]) / 2)
    pygame.draw.polygon(glow, (*LOGO_GOLD, 150), [base, (mid[0] + side[0], mid[1] + side[1]), tip,
                                                    (mid[0] - side[0], mid[1] - side[1])])
logo.blit(glow, (0, 0))
pygame.draw.circle(logo, (10, 8, 14), (lx, ly), lr)
pygame.draw.circle(logo, LOGO_GOLD, (lx, ly), lr, width=3)
pygame.draw.circle(logo, (*LOGO_GOLD, 120), (lx, ly), lr - 9, width=1)
pygame.draw.arc(logo, LOGO_PALE, (lx - lr - 3, ly - lr - 3, 2 * lr + 6, 2 * lr + 6), 3.3, 4.6, 3)



def spaced(font, text, color, spacing):
    glyphs = [font.render(ch, True, color) for ch in text]
    width = sum(g.get_width() for g in glyphs) + spacing * (len(glyphs) - 1)
    out = make_surface((width, max(g.get_height() for g in glyphs)))
    x = 0
    for g in glyphs:
        out.blit(g, (x, 0))
        x += g.get_width() + spacing
    return out


tx = lx + lr + 52
title = spaced(title_font, "ECLIPSEBOUND", LOGO_GOLD, 4)
shadow = spaced(title_font, "ECLIPSEBOUND", (0, 0, 0), 4)
shadow.set_alpha(150)
logo.blit(shadow, (tx + 3, 18))
logo.blit(title, (tx, 15))
rule_y = 15 + title.get_height() - 6
sub = spaced(sub_font, "ASHEN THRONE", LOGO_PALE, 7)
sx = tx + (title.get_width() - sub.get_width()) // 2
for x0, x1 in ((tx, sx - 18), (sx + sub.get_width() + 18, tx + title.get_width())):
    pygame.draw.line(logo, (*LOGO_GOLD, 170), (x0, rule_y + sub.get_height() // 2), (x1, rule_y + sub.get_height() // 2), 1)
logo.blit(sub, (sx, rule_y))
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

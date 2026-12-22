"""Rendering, HUD and input shared by the exploration screen and the arena.

``FieldView`` draws a :class:`world.field.Battlefield` with a following camera;
``FieldInput`` maps keyboard, mouse and touch onto battlefield actions.
"""

import math
import random

import pygame

from config import (
    COLOR_GOLD, COLOR_GOLD_DARK, COLOR_HEALTH, COLOR_MANA, COLOR_STAMINA, COLOR_TEXT, COLOR_TEXT_DIM, COLOR_XP,
    LOGICAL_HEIGHT, LOGICAL_WIDTH,
)
from engine import avatar
from engine.graphics import DamageNumber, particle_system, sprite_generator
from engine.icons import skill_icon
from localization.localization_manager import t
from ui.hud_panels import get_hud_panel, draw_portrait_ring
from world.field import PLAYER_RADIUS

BIOMES = {
    "urban": {"ground": (56, 52, 58), "accent": (72, 66, 74), "obstacle": "house"},
    "forest": {"ground": (32, 46, 30), "accent": (44, 62, 38), "obstacle": "tree"},
    "ruins": {"ground": (38, 48, 52), "accent": (52, 64, 66), "obstacle": "pillar"},
    "desert": {"ground": (118, 94, 60), "accent": (136, 110, 72), "obstacle": "rock"},
    "mountain": {"ground": (66, 64, 70), "accent": (84, 82, 88), "obstacle": "rock"},
    "castle": {"ground": (36, 28, 34), "accent": (50, 38, 46), "obstacle": "pillar"},
    "tower": {"ground": (40, 34, 50), "accent": (56, 48, 70), "obstacle": "pillar"},
}

_tile_cache = {}


def ground_tile(biome, size=128):
    key = (biome, size)
    if key in _tile_cache:
        return _tile_cache[key]
    info = BIOMES.get(biome, BIOMES["forest"])
    rng = random.Random(hash(biome) & 0xFFFF)
    surf = pygame.Surface((size, size))
    surf.fill(info["ground"])
    acc = info["accent"]
    dark = tuple(max(0, c - 14) for c in info["ground"])
    if biome in ("urban", "castle", "tower"):
        for y in range(0, size, 32):
            off = 16 if (y // 32) % 2 else 0
            for x in range(-16, size, 32):
                pygame.draw.rect(surf, dark, (x + off, y, 32, 32), 1)
    for _ in range(70):
        x, y = rng.randrange(size), rng.randrange(size)
        col = acc if rng.random() < 0.6 else dark
        pygame.draw.circle(surf, col, (x, y), rng.choice((1, 1, 2, 3)))
    if biome == "forest":
        for _ in range(14):
            x, y = rng.randrange(size), rng.randrange(size)
            pygame.draw.line(surf, (58, 84, 46), (x, y), (x + rng.randint(-3, 3), y - rng.randint(3, 7)), 1)
    _tile_cache[key] = surf
    return surf


def generate_obstacles(field, seed, count, safe_points=()):
    rng = random.Random(seed)
    for _ in range(count * 4):
        if count <= 0:
            break
        x = rng.uniform(80, field.width - 80)
        y = rng.uniform(80, field.height - 80)
        r = rng.uniform(26, 46)
        if any(math.hypot(x - sx, y - sy) < 180 for sx, sy in safe_points):
            continue
        if any(math.hypot(x - o.x, y - o.y) < o.r + r + 40 for o in field.obstacles):
            continue
        field.add_obstacle(x, y, r)
        count -= 1


class FieldView:
    def __init__(self, game):
        self.game = game
        self.ui = game.ui_manager
        self.field = None
        self.biome = "forest"
        self.cam_x = self.cam_y = 0.0
        self.shake = 0.0
        self.hitstop = 0.0
        self.fx = []  # [kind, x, y, radius, color, life, max_life]
        self.numbers = []
        self.anim_time = 0.0
        self.labels = []  # (x, y, text, color) world-space labels drawn above objects

    def set_field(self, field, biome):
        self.field = field
        self.biome = biome
        self.fx.clear()
        self.numbers.clear()
        particle_system.clear()
        self.snap_camera()

    def snap_camera(self):
        f = self.field
        self.cam_x = min(max(f.px - LOGICAL_WIDTH / 2, 0), max(0, f.width - LOGICAL_WIDTH))
        self.cam_y = min(max(f.py - LOGICAL_HEIGHT / 2, 0), max(0, f.height - LOGICAL_HEIGHT))

    def world_to_screen(self, x, y):
        return int(x - self.cam_x), int(y - self.cam_y)

    def screen_to_world(self, x, y):
        return x + self.cam_x, y + self.cam_y

    # ------------------------------------------------------------ events
    def consume(self, events):
        """Turn battlefield visual events into effects; returns the remaining gameplay events."""
        rest = []
        sm = self.game.sound_manager
        shake_ok = self.game.quality.get("screen_shake", True)
        for ev in events:
            kind = ev[0]
            if kind == "damage":
                _, x, y, amount, crit, color, on_player = ev
                text = f"{amount}!" if crit else str(amount)
                self.numbers.append(DamageNumber(x, y, text, color, life=1.0 if not crit else 1.3))
                if not on_player:
                    particle_system.emit(x, y + 10, color, count=10 if crit else 5, speed=110, life=0.4, size=3)
                if crit and not on_player:
                    self.hitstop = max(self.hitstop, 0.055)
                if shake_ok and (crit or on_player):
                    self.shake = max(self.shake, 0.18 if on_player else 0.1)
            elif kind == "miss":
                _, x, y, _on_player = ev
                self.numbers.append(DamageNumber(x, y, t("combat.miss"), (200, 200, 220), life=0.8))
            elif kind == "block":
                _, x, y, perfect = ev
                self.numbers.append(DamageNumber(x, y - 30, t("combat.perfect_block") if perfect else t("combat.block"),
                                                 (255, 230, 140) if perfect else (180, 200, 255), life=0.9))
                particle_system.emit(x, y, (255, 230, 140), count=14 if perfect else 6, speed=140, life=0.35)
            elif kind == "fx":
                _, fx_kind, x, y, radius, color = ev
                life = 0.22 if "slash" in fx_kind else 0.4
                self.fx.append([fx_kind, x, y, radius, color, life, life])
                if fx_kind == "nova":
                    particle_system.emit(x, y, color, count=24, speed=radius * 1.6, life=0.45, size=3)
            elif kind == "sfx":
                sm.play_sfx(ev[1])
            else:
                rest.append(ev)
        return rest

    def update(self, dt):
        self.anim_time += dt
        f = self.field
        target_x = min(max(f.px - LOGICAL_WIDTH / 2, 0), max(0, f.width - LOGICAL_WIDTH))
        target_y = min(max(f.py - LOGICAL_HEIGHT / 2, 0), max(0, f.height - LOGICAL_HEIGHT))
        k = min(1.0, dt * 8)
        self.cam_x += (target_x - self.cam_x) * k
        self.cam_y += (target_y - self.cam_y) * k
        self.shake = max(0.0, self.shake - dt)
        for item in self.fx:
            item[5] -= dt
        self.fx = [x for x in self.fx if x[5] > 0]
        self.numbers = [n for n in self.numbers if n.update(dt)]
        particle_system.update(dt)

    # ------------------------------------------------------------ drawing
    def draw(self, surface, npcs=(), gates=(), lair=None):
        f = self.field
        ox, oy = self.cam_x, self.cam_y
        if self.shake > 0:
            ox += random.uniform(-5, 5)
            oy += random.uniform(-5, 5)
        self._draw_ground(surface, ox, oy)
        offset = (ox, oy)
        for gate in gates:
            self._draw_gate(surface, gate, offset)
        if lair:
            self._draw_lair(surface, lair, offset)
        for ob in f.obstacles:
            if -80 < ob.x - ox < LOGICAL_WIDTH + 80 and -80 < ob.y - oy < LOGICAL_HEIGHT + 80:
                self._draw_obstacle(surface, ob, offset)
        for h in f.hazards:
            self._draw_hazard(surface, h, offset)
        for npc in npcs:
            self._draw_npc(surface, npc, offset)
        for fe in f.enemies:
            self._draw_enemy(surface, fe, offset)
        self._draw_player(surface, offset)
        for p in f.projectiles:
            x, y = int(p.x - ox), int(p.y - oy)
            pygame.draw.circle(surface, tuple(min(255, c // 2 + 20) for c in p.color), (x, y), p.radius + 3)
            pygame.draw.circle(surface, p.color, (x, y), p.radius)
        for kind, x, y, radius, color, life, max_life in self.fx:
            self._draw_fx(surface, kind, x - ox, y - oy, radius, color, life / max_life)
        particle_system.draw(surface, offset)
        font = self.ui.get_font(20)
        for n in self.numbers:
            n.draw(surface, font, offset)

    def _draw_ground(self, surface, ox, oy):
        tile = ground_tile(self.biome)
        ts = tile.get_width()
        start_x = -int(ox) % ts - ts
        start_y = -int(oy) % ts - ts
        for y in range(start_y, LOGICAL_HEIGHT, ts):
            for x in range(start_x, LOGICAL_WIDTH, ts):
                surface.blit(tile, (x, y))
        f = self.field
        # darken outside the playable area
        bounds = pygame.Rect(-ox, -oy, f.width, f.height)
        pygame.draw.rect(surface, (14, 12, 18), bounds, width=6)

    def _draw_obstacle(self, surface, ob, offset):
        x, y = int(ob.x - offset[0]), int(ob.y - offset[1])
        r = int(ob.r)
        style = BIOMES.get(self.biome, BIOMES["forest"])["obstacle"]
        pygame.draw.ellipse(surface, (10, 8, 12), (x - r, y + r // 2, r * 2, r // 1.6))
        if style == "tree":
            pygame.draw.rect(surface, (70, 48, 32), (x - 5, y - 4, 10, r // 2 + 8))
            pygame.draw.circle(surface, (26, 64, 34), (x, y - r // 3), r)
            pygame.draw.circle(surface, (40, 86, 44), (x - r // 4, y - r // 2), r // 2)
        elif style == "house":
            body = pygame.Rect(x - r, y - r // 2, r * 2, r + 6)
            pygame.draw.rect(surface, (92, 80, 74), body)
            pygame.draw.polygon(surface, (120, 50, 44), [(x - r - 6, y - r // 2), (x, y - r - 14), (x + r + 6, y - r // 2)])
            pygame.draw.rect(surface, (50, 36, 30), (x - 6, y + 2, 12, r // 2 + 4))
            pygame.draw.rect(surface, (230, 190, 100), (x + r // 2 - 6, y - r // 4, 9, 9))
        elif style == "pillar":
            pygame.draw.rect(surface, (90, 86, 96), (x - r // 2, y - r, r, r * 2 - 4))
            pygame.draw.rect(surface, (120, 116, 128), (x - r // 2 - 4, y - r - 6, r + 8, 8))
            pygame.draw.line(surface, (60, 56, 66), (x - r // 4, y - r + 10), (x - r // 5, y + r - 10), 2)
        else:  # rock
            pts = [(x + math.cos(a) * r * (0.75 + 0.25 * math.sin(a * 3 + ob.x)),
                    y + math.sin(a) * r * 0.8) for a in [i * math.tau / 7 for i in range(7)]]
            pygame.draw.polygon(surface, (96, 88, 84) if self.biome != "desert" else (150, 120, 84), pts)
            pygame.draw.polygon(surface, (60, 54, 52), pts, 2)

    def _draw_gate(self, surface, gate, offset):
        x, y = int(gate["x"] - offset[0]), int(gate["y"] - offset[1])
        pulse = 0.5 + 0.5 * math.sin(self.anim_time * 3)
        color = (120, 160, 255) if not gate.get("locked") else (140, 70, 70)
        pygame.draw.circle(surface, tuple(int(c * (0.5 + 0.3 * pulse)) for c in color), (x, y), 46, 6)
        pygame.draw.circle(surface, color, (x, y), 30, 2)
        self.ui.draw_text(surface, gate["label"], x, y - 74, size=16, color=COLOR_TEXT, center=True, shadow=True)

    def _draw_lair(self, surface, lair, offset):
        x, y = int(lair["x"] - offset[0]), int(lair["y"] - offset[1])
        pulse = 0.5 + 0.5 * math.sin(self.anim_time * 2)
        if lair.get("cleared"):
            pygame.draw.circle(surface, (60, 60, 60), (x, y), 54, 4)
        else:
            pygame.draw.circle(surface, (int(120 + 80 * pulse), 30, 30), (x, y), 60, 8)
            pygame.draw.circle(surface, (20, 6, 8), (x, y), 50)
            sprite = sprite_generator.enemy_sprite(lair["sprite"], 64, boss=True)
            surface.blit(sprite, (x - 32, y - 36))
        self.ui.draw_text(surface, lair["label"], x, y - 96, size=18, color=COLOR_GOLD, center=True, shadow=True)

    def _draw_npc(self, surface, npc, offset):
        x, y = int(npc["x"] - offset[0]), int(npc["y"] - offset[1])
        if not (-60 < x < LOGICAL_WIDTH + 60 and -60 < y < LOGICAL_HEIGHT + 60):
            return
        pygame.draw.ellipse(surface, (10, 8, 12), (x - 18, y + 14, 36, 12))
        pygame.draw.circle(surface, npc["color"], (x, y), 18)
        pygame.draw.circle(surface, (236, 208, 176), (x, y - 20), 11)
        pygame.draw.circle(surface, (30, 24, 34), (x, y), 18, 2)
        self.ui.draw_text(surface, npc["label"], x, y - 52, size=16, color=(170, 220, 255), center=True, shadow=True)
        if npc.get("activity"):
            self.ui.draw_text(surface, npc["activity"], x, y + 26, size=13, color=(190, 180, 170), center=True,
                              shadow=True)
        if npc.get("marker"):
            bob = int(math.sin(self.anim_time * 4) * 3)
            self.ui.draw_text(surface, npc["marker"], x, y - 76 + bob, size=24, color=COLOR_GOLD, center=True, shadow=True)

    def _draw_hazard(self, surface, h, offset):
        x, y = int(h.x - offset[0]), int(h.y - offset[1])
        k = 1.0 - h.delay / h.total
        pygame.draw.circle(surface, (120, 30, 30), (x, y), int(h.radius), 2)
        pygame.draw.circle(surface, (200, 60, 50), (x, y), max(2, int(h.radius * k)), 0)

    def _draw_enemy(self, surface, fe, offset):
        x, y = int(fe.x - offset[0]), int(fe.y - offset[1])
        if not (-100 < x < LOGICAL_WIDTH + 100 and -100 < y < LOGICAL_HEIGHT + 100):
            return
        e = fe.enemy
        size = int(fe.radius * 2.5)
        if not fe.alive:
            alpha = max(0, 255 - int(fe.timer * 170))
            sprite = sprite_generator.enemy_sprite(e.enemy_type, size, boss=e.is_boss).copy()
            sprite.set_alpha(alpha)
            surface.blit(sprite, (x - size // 2, y - size // 2))
            return
        pygame.draw.ellipse(surface, (10, 8, 12), (x - fe.radius, y + fe.radius // 2, fe.radius * 2, fe.radius // 1.5))
        if fe.state == "windup":
            k = 1.0 - fe.timer / max(0.01, fe.windup_total)
            reach = {"slam": 150, "nova": 40, "volley": 60, "summon": 70}.get(fe.action, e.attack_range + 20)
            if fe.action in ("melee", "slam"):
                pygame.draw.circle(surface, (150, 40, 40), (x, y), int(reach + fe.radius * 0.5), 2)
                pygame.draw.circle(surface, (210, 70, 60), (x, y), int((reach + fe.radius * 0.5) * k), 2)
            else:
                pygame.draw.line(surface, (220, 80, 70), (x, y),
                                 (x + math.cos(fe.facing) * 60 * k, y + math.sin(fe.facing) * 60 * k), 3)
        if e.elite or e.is_boss:
            glow = (255, 190, 60) if e.is_boss else (190, 120, 255)
            pygame.draw.circle(surface, glow, (x, y), fe.radius + 6, 2)
        sprite = sprite_generator.enemy_sprite(e.enemy_type, size, boss=e.is_boss)
        if fe.hit_flash > 0:
            sprite = sprite.copy()
            sprite.fill((120, 120, 120), special_flags=pygame.BLEND_RGB_ADD)
        surface.blit(sprite, (x - size // 2, y - size // 2))
        for i, sid in enumerate(fe.statuses):
            col = {"burn": (255, 120, 50), "chill": (130, 210, 255), "poison": (140, 220, 80),
                   "shadow_blight": (175, 110, 225)}.get(sid, (255, 255, 255))
            pygame.draw.circle(surface, col, (x - 10 + i * 9, y - fe.radius - 22), 4)
        if not e.is_boss and (e.stats.hp < e.stats.max_hp() or fe.aggro):
            w = fe.radius * 2 + 10
            pct = e.stats.hp / e.stats.max_hp()
            pygame.draw.rect(surface, (30, 10, 10), (x - w // 2, y - fe.radius - 14, w, 6))
            pygame.draw.rect(surface, COLOR_HEALTH, (x - w // 2, y - fe.radius - 14, int(w * pct), 6))
            self.ui.draw_text(surface, f"{e.level}", x - w // 2 - 4, y - fe.radius - 19, size=13,
                              color=(255, 200, 120) if e.elite else COLOR_TEXT_DIM, align="right")

    def _draw_player(self, surface, offset):
        f = self.field
        player = f.player
        x, y = int(f.px - offset[0]), int(f.py - offset[1])
        pygame.draw.ellipse(surface, (10, 8, 12), (x - 20, y + 14, 40, 12))
        if f.blocking:
            pygame.draw.circle(surface, (150, 190, 255), (x, y), PLAYER_RADIUS + 12, 3)
        if f.iframes > 0:
            pygame.draw.circle(surface, (220, 220, 255), (x, y), PLAYER_RADIUS + 6, 1)
        sprite = sprite_generator.character_sprite(player.class_name, 56)
        if f.hurt_flash > 0:
            sprite = sprite.copy()
            sprite.fill((140, 0, 0), special_flags=pygame.BLEND_RGB_ADD)
        if f.dash_time > 0:
            ghost = sprite.copy()
            ghost.set_alpha(90)
            surface.blit(ghost, (x - 28 - f.dash_dir[0] * 24, y - 30 - f.dash_dir[1] * 24))
        surface.blit(sprite, (x - 28, y - 30))
        # facing indicator / weapon swing
        swing = f.attack_anim > 0
        length = 46 if swing else 30
        ang = f.facing + (math.sin(f.attack_anim * 30) * 0.6 if swing else 0)
        tip = (x + math.cos(ang) * length, y + math.sin(ang) * length)
        pygame.draw.line(surface, COLOR_GOLD if swing else (200, 190, 170), (x, y), tip, 4 if swing else 2)

    def _draw_fx(self, surface, kind, x, y, radius, color, k):
        if kind == "slash":
            f = self.field
            rect = pygame.Rect(0, 0, radius * 2, radius * 2)
            rect.center = (int(x), int(y))
            start = -f.facing - 1.0
            pygame.draw.arc(surface, color, rect, start, start + 2.0, max(2, int(8 * k)))
        elif kind == "enemy_slash":
            pygame.draw.circle(surface, color, (int(x), int(y)), int(radius * (1.1 - 0.3 * k)), max(1, int(4 * k)))
        elif kind == "nova":
            pygame.draw.circle(surface, color, (int(x), int(y)), max(2, int(radius * (1.15 - 0.6 * k))), max(1, int(6 * k)))


# ---------------------------------------------------------------- HUD
def draw_hud(ui, surface, player, field, region_name="", quest_line="", show_keys=True, covered=False):
    stats = player.stats
    # status panel (cached gradient with gold border and corner diamonds)
    panel_w, panel_h = 330, 112
    panel = get_hud_panel(panel_w, panel_h, "default")
    surface.blit(panel, (12, 12))

    # Portrait circle background and ring
    pygame.draw.circle(surface, (34, 30, 44), (44, 44), 25)
    surface.blit(avatar.bust(avatar.hero_look(getattr(player, "appearance", None), player.class_name), 48), (20, 20))
    draw_portrait_ring(surface, 44, 44, radius=25)

    ui.draw_text(surface, player.name, 76, 18, size=18, color=COLOR_GOLD)
    ui.draw_text(surface, t("hud.level", level=stats.level), 334, 20, size=15, color=COLOR_TEXT_DIM, align="right")
    ui.draw_bar(surface, 76, 44, 256, 16, stats.hp / max(1, stats.max_hp()), COLOR_HEALTH,
                label=f"{int(stats.hp)}/{stats.max_hp()}", label_size=13)
    ui.draw_bar(surface, 76, 64, 256, 12, stats.mp / max(1, stats.max_mp()), COLOR_MANA,
                label=f"{int(stats.mp)}/{stats.max_mp()}", label_size=11)
    ui.draw_bar(surface, 76, 80, 256, 10, stats.stamina / max(1, stats.max_stamina()), COLOR_STAMINA)
    ui.draw_text(surface, t("hud.gold_potions", gold=player.gold, potions=player.potions), 20, 98, size=15,
                 color=(230, 200, 120))
    if stats.skill_points or stats.attribute_points:
        ui.draw_text(surface, t("hud.points", skill=stats.skill_points, attr=stats.attribute_points), 20, 128,
                     size=14, color=(120, 230, 140))
    # XP bar along the bottom
    ui.draw_bar(surface, 0, LOGICAL_HEIGHT - 6, LOGICAL_WIDTH, 6, stats.xp / max(1, stats.xp_to_next), COLOR_XP)
    # region + quest tracker
    if region_name:
        ui.draw_text(surface, region_name, LOGICAL_WIDTH - 16, 14, size=20, color=COLOR_GOLD, align="right", shadow=True)
    if quest_line:
        ui.draw_text(surface, quest_line, LOGICAL_WIDTH - 16, 42, size=15, color=COLOR_TEXT, align="right",
                     shadow=True)
    # combo
    if field.combo >= 3 and not covered:  # not under the pause menu
        # top right under the quest line, clear of the notifications in the centre
        ui.draw_text(surface, t("hud.combo", count=field.combo), LOGICAL_WIDTH - 16, 70, size=26,
                     color=(255, 200, 90), align="right", shadow=True)
    draw_hotbar(ui, surface, player, field, show_keys)


def hotbar_rects():
    x0 = LOGICAL_WIDTH // 2 - (4 * 62) // 2
    return [pygame.Rect(x0 + i * 62, LOGICAL_HEIGHT - 76, 56, 56) for i in range(4)]


def draw_hotbar(ui, surface, player, field, show_keys=True):
    for i, rect in enumerate(hotbar_rects()):
        skill = player.hotbar_skill(i)
        # Get cached frame panel (filled or empty)
        panel_type = "frame" if skill is not None else "frame_empty"
        frame = get_hud_panel(rect.width, rect.height, panel_type)
        surface.blit(frame, rect.topleft)

        if skill is None:
            continue

        icon = skill_icon(skill, 46)
        surface.blit(icon, icon.get_rect(center=rect.center))
        cd = field.skill_cd.get(skill.skill_id, 0.0)
        if cd > 0:
            total = max(0.01, skill.effective_cooldown())
            h = int(rect.height * min(1.0, cd / total))
            shade = pygame.Surface((rect.width, h), pygame.SRCALPHA)
            shade.fill((0, 0, 0, 170))
            surface.blit(shade, (rect.x, rect.bottom - h))
            ui.draw_text(surface, f"{cd:.0f}" if cd >= 1 else f"{cd:.1f}", rect.centerx, rect.centery, size=18,
                         color=COLOR_TEXT, center=True, shadow=True)
        elif player.stats.mp < skill.cost:
            shade = pygame.Surface(rect.size, pygame.SRCALPHA)
            shade.fill((20, 30, 90, 140))
            surface.blit(shade, rect.topleft)
        if show_keys:
            ui.draw_text(surface, str(i + 1), rect.x + 5, rect.y + 2, size=13, color=COLOR_GOLD)
        ui.draw_text(surface, str(skill.cost), rect.right - 4, rect.bottom - 16, size=12, color=(140, 180, 255),
                     align="right")


def draw_minimap(surface, field, npcs=(), gates=(), lair=None, rect=None):
    solids = getattr(field, "solids", None)
    if solids is not None:  # side view: a long strip with the level profile
        rect = rect or pygame.Rect(LOGICAL_WIDTH - 296, LOGICAL_HEIGHT - 112, 280, 64)
    rect = rect or pygame.Rect(LOGICAL_WIDTH - 196, LOGICAL_HEIGHT - 150, 180, 120)

    # Get cached frame panel for the minimap
    frame = get_hud_panel(rect.width, rect.height, "frame")
    surface.blit(frame, rect.topleft)

    # Draw minimap content on the main surface with offset, clipped to the frame
    prev_clip = surface.get_clip()
    surface.set_clip(rect.inflate(-4, -4))
    sx, sy = rect.width / field.width, rect.height / field.height
    for sol in solids or ():
        r = pygame.Rect(int(sol.x * sx) + rect.x, int(sol.y * sy) + rect.y, max(1, int(sol.w * sx)),
                        2 if sol.oneway else rect.height)
        pygame.draw.rect(surface, (90, 84, 100) if sol.oneway else (46, 42, 54), r)
    for ob in field.obstacles:
        pygame.draw.circle(surface, (60, 56, 66), (int(ob.x * sx) + rect.x, int(ob.y * sy) + rect.y), max(1, int(ob.r * sx)))
    for g in gates:
        pygame.draw.circle(surface, (120, 160, 255), (int(g["x"] * sx) + rect.x, int(g["y"] * sy) + rect.y), 4)
    if lair and not lair.get("cleared"):
        pygame.draw.circle(surface, (230, 60, 60), (int(lair["x"] * sx) + rect.x, int(lair["y"] * sy) + rect.y), 5)
    for n in npcs:
        pygame.draw.circle(surface, (120, 200, 255), (int(n["x"] * sx) + rect.x, int(n["y"] * sy) + rect.y), 3)
    for fe in field.enemies:
        if fe.alive:
            pygame.draw.circle(surface, (230, 90, 80), (int(fe.x * sx) + rect.x, int(fe.y * sy) + rect.y), 2)
    pygame.draw.circle(surface, (255, 230, 120), (int(field.px * sx) + rect.x, int(field.py * sy) + rect.y), 4)
    surface.set_clip(prev_clip)


# ---------------------------------------------------------------- input
MOVE_KEYS = {
    pygame.K_w: (0, -1), pygame.K_UP: (0, -1), pygame.K_s: (0, 1), pygame.K_DOWN: (0, 1),
    pygame.K_a: (-1, 0), pygame.K_LEFT: (-1, 0), pygame.K_d: (1, 0), pygame.K_RIGHT: (1, 0),
}
SKILL_KEYS = {pygame.K_1: 0, pygame.K_2: 1, pygame.K_3: 2, pygame.K_4: 3}
BLOCK_KEYS = (pygame.K_LCTRL, pygame.K_RCTRL)
DASH_KEYS = (pygame.K_LSHIFT, pygame.K_RSHIFT)


class TouchButton:
    def __init__(self, action, center, radius, label):
        self.action = action
        self.center = center
        self.radius = radius
        self.label = label
        self.pressed = False

    def hit(self, pos):
        return math.hypot(pos[0] - self.center[0], pos[1] - self.center[1]) <= self.radius


class FieldInput:
    """Keyboard + mouse + touch controls for a battlefield.

    ``handle_event`` returns the name of a non-combat action (``interact``,
    ``pause``, ``potion``...) or ``None``; combat actions are applied directly.
    """

    def __init__(self, game):
        self.game = game
        self.held = set()
        self.mouse_block = False
        self.stick_finger = None
        self.stick_origin = (150, LOGICAL_HEIGHT - 150)
        self.stick_vec = (0.0, 0.0)
        self.button_fingers = {}
        self.buttons = [
            TouchButton("attack", (LOGICAL_WIDTH - 110, LOGICAL_HEIGHT - 120), 62, "ATK"),
            TouchButton("skill0", (LOGICAL_WIDTH - 230, LOGICAL_HEIGHT - 70), 36, "1"),
            TouchButton("skill1", (LOGICAL_WIDTH - 250, LOGICAL_HEIGHT - 170), 36, "2"),
            TouchButton("skill2", (LOGICAL_WIDTH - 190, LOGICAL_HEIGHT - 250), 36, "3"),
            TouchButton("skill3", (LOGICAL_WIDTH - 90, LOGICAL_HEIGHT - 260), 36, "4"),
            TouchButton("dash", (LOGICAL_WIDTH - 330, LOGICAL_HEIGHT - 80), 34, "DASH"),
            TouchButton("block", (LOGICAL_WIDTH - 340, LOGICAL_HEIGHT - 180), 34, "BLK"),
            TouchButton("jump", (LOGICAL_WIDTH - 440, LOGICAL_HEIGHT - 100), 40, "JUMP"),
            TouchButton("potion", (LOGICAL_WIDTH - 40, LOGICAL_HEIGHT - 340), 28, "+HP"),
            TouchButton("interact", (LOGICAL_WIDTH - 150, LOGICAL_HEIGHT - 340), 30, "E"),
            TouchButton("pause", (LOGICAL_WIDTH - 40, 90), 26, "II"),
        ]

    @property
    def touch(self):
        return self.game.touch_controls_enabled()

    def reset(self):
        self.held.clear()
        self.mouse_block = False
        self.stick_finger = None
        self.stick_vec = (0.0, 0.0)
        self.button_fingers.clear()
        for b in self.buttons:
            b.pressed = False

    def apply(self, field):
        dx = sum(MOVE_KEYS[k][0] for k in self.held if k in MOVE_KEYS) + self.stick_vec[0]
        dy = sum(MOVE_KEYS[k][1] for k in self.held if k in MOVE_KEYS) + self.stick_vec[1]
        field.set_move(dx, dy)
        block_btn = any(b.pressed for b in self.buttons if b.action == "block")
        field.set_block(any(k in self.held for k in BLOCK_KEYS) or self.mouse_block or block_btn)

    def _do(self, action, field):
        if action == "attack":
            field.set_aim(None)
            field.attack()
        elif action.startswith("skill"):
            field.set_aim(None)
            field.use_skill(int(action[-1]))
        elif action == "dash":
            field.dash()
        elif action == "jump":
            if hasattr(field, "jump"):
                field.jump()
        elif action == "block":
            pass
        else:
            return action
        return None

    def handle_event(self, event, view):
        field = view.field
        etype = event.type
        if etype == pygame.WINDOWFOCUSLOST:
            self.reset()
            return None
        if etype == pygame.KEYDOWN:
            self.held.add(event.key)
            if event.key == pygame.K_SPACE:
                return self._do("attack", field)
            if event.key in SKILL_KEYS:
                return self._do(f"skill{SKILL_KEYS[event.key]}", field)
            if event.key in DASH_KEYS:
                return self._do("dash", field)
            if event.key in (pygame.K_h, pygame.K_r):
                return "potion"
            if event.key in (pygame.K_e, pygame.K_f, pygame.K_RETURN):
                return "interact"
            return None
        if etype == pygame.KEYUP:
            self.held.discard(event.key)
            return None
        is_touch_mouse = getattr(event, "touch", False)
        if etype == pygame.MOUSEBUTTONDOWN and not (is_touch_mouse and self.touch):
            if event.button == 1:
                if self.touch and self._button_at(event.pos):
                    return self._press_button(self._button_at(event.pos), field)
                wx, wy = view.screen_to_world(*event.pos)
                field.set_aim(math.atan2(wy - field.py, wx - field.px))
                field.attack()
                field.set_aim(None)
            elif event.button == 3:
                self.mouse_block = True
            return None
        if etype == pygame.MOUSEBUTTONUP and event.button == 3:
            self.mouse_block = False
            return None
        if etype == pygame.FINGERDOWN:
            pos = event.pos
            button = self._button_at(pos)
            if button:
                self.button_fingers[event.finger_id] = button
                return self._press_button(button, field)
            if pos[0] < LOGICAL_WIDTH * 0.45 and self.stick_finger is None:
                self.stick_finger = event.finger_id
                self.stick_origin = pos
                self.stick_vec = (0.0, 0.0)
            return None
        if etype == pygame.FINGERMOTION and event.finger_id == self.stick_finger:
            dx, dy = event.pos[0] - self.stick_origin[0], event.pos[1] - self.stick_origin[1]
            dist = math.hypot(dx, dy)
            if dist > 12:
                k = min(1.0, dist / 70) / dist
                self.stick_vec = (dx * k, dy * k)
            else:
                self.stick_vec = (0.0, 0.0)
            return None
        if etype == pygame.FINGERUP:
            if event.finger_id == self.stick_finger:
                self.stick_finger = None
                self.stick_vec = (0.0, 0.0)
            button = self.button_fingers.pop(event.finger_id, None)
            if button:
                button.pressed = False
        return None

    def _button_at(self, pos):
        if not self.touch:
            return None
        for b in self.buttons:
            if b.hit(pos):
                return b
        return None

    def _press_button(self, button, field):
        button.pressed = button.action == "block"
        return self._do(button.action, field)

    def draw(self, ui, surface, player, field):
        if not self.touch:
            return
        ox, oy = self.stick_origin if self.stick_finger is not None else (150, LOGICAL_HEIGHT - 150)
        pygame.draw.circle(surface, (255, 255, 255), (int(ox), int(oy)), 70, 2)
        kx, ky = ox + self.stick_vec[0] * 60, oy + self.stick_vec[1] * 60
        pygame.draw.circle(surface, (220, 210, 190), (int(kx), int(ky)), 30)
        for b in self.buttons:
            label = b.label
            if b.action.startswith("skill"):
                skill = player.hotbar_skill(int(b.action[-1]))
                if skill is None:
                    continue
                label = ""
            s = pygame.Surface((b.radius * 2, b.radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (40, 34, 50, 150 if not b.pressed else 230), (b.radius, b.radius), b.radius)
            surface.blit(s, (b.center[0] - b.radius, b.center[1] - b.radius))
            pygame.draw.circle(surface, COLOR_GOLD_DARK, b.center, b.radius, 2)
            if label:
                ui.draw_text(surface, label, b.center[0], b.center[1], size=15 if b.radius < 40 else 20,
                             color=COLOR_TEXT, center=True)
            else:
                icon = skill_icon(skill, int(b.radius * 1.5))
                surface.blit(icon, icon.get_rect(center=b.center))
            if b.action.startswith("skill"):
                cd = field.skill_cd.get(skill.skill_id, 0.0)
                if cd > 0:
                    ui.draw_text(surface, f"{cd:.0f}", b.center[0], b.center[1] + 16, size=13,
                                 color=(255, 200, 120), center=True)

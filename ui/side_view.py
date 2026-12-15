"""Drawing of the side-view field: parallax layers, ground and ledges, animated characters,
monsters, swing trails and impact effects. The rules live in ``world.side_field``."""

import math
import random
import time
import zlib

import pygame

from config import COLOR_GOLD, COLOR_HEALTH, COLOR_TEXT, COLOR_TEXT_DIM, LOGICAL_HEIGHT, LOGICAL_WIDTH
from engine import art, avatar, monsters
from engine.postfx import get_postfx

from engine.graphics import particle_system
from ui.field_view import FieldView
from world.side_field import PLAYER_HALF

HERO_HEIGHT = 118
EDGE = {  # top edge colour, ground body colour, ledge colour per biome
    "urban": ((132, 128, 136), (40, 36, 46), (96, 84, 80)),
    "forest": ((70, 110, 60), (38, 32, 30), (86, 66, 46)),
    "ruins": ((70, 130, 130), (30, 38, 44), (90, 100, 104)),
    "desert": ((206, 160, 104), (92, 60, 40), (150, 110, 70)),
    "mountain": ((220, 226, 236), (48, 50, 60), (110, 112, 124)),
    "castle": ((110, 70, 130), (28, 20, 34), (80, 60, 90)),
    "tower": ((120, 90, 170), (26, 20, 40), (90, 70, 120)),
}
_layer_cache = {}


def _silhouette_layer(biome, depth, seed):
    """A wide transparent strip of far shapes for one parallax depth (0 = far, 1 = near)."""
    key = (biome, depth, seed)
    if key in _layer_cache:
        return _layer_cache[key]
    w, h = 2560, LOGICAL_HEIGHT
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    rng = random.Random(seed + depth * 101)
    base = (18, 14, 26) if depth else (34, 28, 46)
    alpha = 235 if depth else 170
    col = (*base, alpha)
    horizon = int(h * (0.72 if depth else 0.62))
    x = -40
    while x < w + 40:
        if biome in ("urban", "castle", "tower"):
            bw, bh = rng.randint(60, 150), rng.randint(120, 330)
            pygame.draw.rect(surf, col, (x, horizon - bh, bw, h))
            if rng.random() < 0.6:  # spire
                pygame.draw.polygon(surf, col, [(x + bw * 0.2, horizon - bh), (x + bw * 0.5, horizon - bh - rng.randint(40, 120)),
                                                (x + bw * 0.8, horizon - bh)])
            if depth and rng.random() < 0.5:
                for _ in range(rng.randint(1, 3)):
                    wx, wy = x + rng.randint(8, max(9, bw - 14)), horizon - rng.randint(30, max(31, bh - 20))
                    pygame.draw.rect(surf, (230, 170, 90, 160), (wx, wy, 6, 9))
            x += bw + rng.randint(-10, 40)
        elif biome == "forest":
            trunk = rng.randint(10, 24)
            th = rng.randint(260, 520)
            pygame.draw.rect(surf, col, (x, horizon - th, trunk, h))
            for _ in range(rng.randint(2, 4)):  # bare branches
                by = horizon - rng.randint(th // 3, th)
                side = rng.choice((-1, 1))
                pygame.draw.line(surf, col, (x + trunk // 2, by), (x + trunk // 2 + side * rng.randint(40, 90),
                                                                    by - rng.randint(20, 60)), 5)
            x += rng.randint(60, 160)
        elif biome == "ruins":
            pw, ph = rng.randint(30, 60), rng.randint(140, 360)
            pygame.draw.rect(surf, col, (x, horizon - ph, pw, h))
            pygame.draw.rect(surf, col, (x - 8, horizon - ph - 12, pw + 16, 14))
            if rng.random() < 0.4:
                pygame.draw.rect(surf, col, (x, horizon - ph - 26, pw + rng.randint(60, 140), 16))
            x += pw + rng.randint(60, 200)
        elif biome == "desert":
            dw = rng.randint(300, 520)
            pts = [(x + dw * i / 12, horizon - math.sin(math.pi * i / 12) * rng.randint(60, 110)) for i in range(13)]
            pygame.draw.polygon(surf, col, pts + [(x + dw, h), (x, h)])
            if rng.random() < 0.4:  # giant ribs
                for i in range(4):
                    rx = x + dw * 0.3 + i * 26
                    pygame.draw.arc(surf, col, (rx, horizon - 170, 60, 220), 0.3, 2.6, 6)
            x += dw - 60
        else:  # mountain
            mw = rng.randint(260, 460)
            peak = horizon - rng.randint(180, 400)
            pygame.draw.polygon(surf, col, [(x, h), (x + mw / 2, peak), (x + mw, h)])
            if not depth:
                pygame.draw.polygon(surf, (220, 226, 236, 120), [(x + mw / 2 - 30, peak + 50), (x + mw / 2, peak),
                                                                  (x + mw / 2 + 30, peak + 50)])
            x += mw * 0.6
    pygame.draw.rect(surf, col, (0, horizon, w, h - horizon))
    _layer_cache[key] = surf
    return surf


def _ground_texture(biome):
    key = ("tex", biome)
    if key in _layer_cache:
        return _layer_cache[key]
    _, body, _ = EDGE.get(biome, EDGE["urban"])
    tex = pygame.Surface((128, 128))
    tex.fill(body)
    rng = random.Random(zlib.crc32(biome.encode()))
    for _ in range(26):  # stones
        x, y = rng.randint(0, 120), rng.randint(0, 120)
        w, h = rng.randint(14, 36), rng.randint(8, 18)
        shade = rng.uniform(0.75, 1.25)
        pygame.draw.rect(tex, tuple(min(255, int(c * shade)) for c in body), (x, y, w, h), border_radius=4)
        pygame.draw.rect(tex, tuple(int(c * 0.6) for c in body), (x, y, w, h), 1, border_radius=4)
    _layer_cache[key] = tex
    return tex


class SideView(FieldView):
    def __init__(self, game):
        super().__init__(game)
        self.region_id = None
        self.hero_look = None
        self._attack_total = 0.18
        self._last_attack = 0.0
        self.trail = []  # dash afterimages: [x, y, surface, life]
        self.warm = []  # animation frames still to draw ahead of time (a few per frame)

    def set_region(self, region_id, biome):
        self.region_id = region_id
        self.biome = biome
        self._far()  # load, scale and soften now, not in the middle of play
        _ground_texture(biome)

    def prewarm(self, player, npc_ids=(), enemy_kinds=(), boss_kinds=()):
        """Queue every animation frame the region will show, so none is drawn for the first time
        in the middle of a fight (each costs about 0.5 ms; ``update`` spends at most 4 ms per frame)."""
        look = avatar.hero_look(getattr(player, "appearance", None), player.class_name)
        jobs = []
        for state in ("idle", "run", "jump", "fall", "attack", "cast", "dash", "block", "hurt"):
            frames = 6 if state in ("attack", "cast") else 8
            for i in range(frames):
                for right in (True, False):
                    jobs.append((avatar.render, (look, HERO_HEIGHT, state, (i + 0.5) / frames, right)))
        for npc_id in npc_ids:
            for i in range(8):
                for right in (True, False):
                    jobs.append((avatar.render, (avatar.preset(npc_id), HERO_HEIGHT, "idle", (i + 0.5) / 8, right)))
        for kind, boss in [(k, False) for k in enemy_kinds] + [(k, True) for k in boss_kinds]:
            for state in ("walk", "idle", "windup", "attack", "hurt"):
                for i in range(8):
                    for right in (True, False):
                        jobs.append((self._warm_enemy, (kind, state, (i + 0.5) / 8, right, boss)))
        self.warm = jobs

    def _warm_enemy(self, kind, state, phase, right, boss):
        radius = 44 if boss else 21  # the radii FieldEnemy gives bosses and ordinary enemies
        height = int(radius * (4.6 if kind in monsters.HUMANOIDS else 3.2))
        self._enemy_surface(kind, height, state, phase, right, boss)

    def snap_camera(self):
        f = self.field
        self.cam_x, self.cam_y = self._target()
        self.cam_x = min(max(self.cam_x, 0), max(0, f.width - LOGICAL_WIDTH))

    def _target(self):
        f = self.field
        look = 140 if f.facing_right() else -140
        tx = min(max(f.px - LOGICAL_WIDTH / 2 + look, 0), max(0, f.width - LOGICAL_WIDTH))
        ty = min(max(f.py + PLAYER_HALF - 540, 0), max(0, f.height - LOGICAL_HEIGHT))  # feet at 3/4 height
        return tx, ty

    def update(self, dt):
        f = self.field
        if self.warm:
            deadline = time.perf_counter() + 0.004
            while self.warm and time.perf_counter() < deadline:
                func, args = self.warm.pop()
                func(*args)
        tx, ty = self._target()
        self.cam_x += (tx - self.cam_x) * min(1.0, dt * 5)
        self.cam_y += (ty - self.cam_y) * min(1.0, dt * 4)
        if f.attack_anim > self._last_attack + 0.01:
            self._attack_total = f.attack_anim
        self._last_attack = f.attack_anim
        for item in self.trail:
            item[3] -= dt
        self.trail = [t for t in self.trail if t[3] > 0]
        if f.dash_time > 0 and int(self.anim_time * 60) % 2 == 0:
            self.trail.append([f.px, f.py, self._hero_surface(), 0.22])
        # the base update moves the camera top-down style; keep ours
        cam = (self.cam_x, self.cam_y)
        super().update(dt)
        self.cam_x, self.cam_y = cam

    # ------------------------------------------------------------ draw
    def draw(self, surface, npcs=(), gates=(), lair=None):
        f = self.field
        ox, oy = self.cam_x, self.cam_y
        if self.shake > 0:
            ox += random.uniform(-6, 6)
            oy += random.uniform(-4, 4)
        self._draw_backdrop(surface, ox, oy)
        offset = (ox, oy)
        for s in f.solids:
            if s.x + s.w < ox - 40 or s.x > ox + LOGICAL_WIDTH + 40:
                continue
            self._draw_solid(surface, s, ox, oy)
        for gate in gates:
            self._draw_gate(surface, gate, offset)
        if lair:
            self._draw_lair(surface, lair, offset)
        for h in f.hazards:
            self._draw_hazard(surface, h, offset)
        for npc in npcs:
            self._draw_npc(surface, npc, offset)
        for fe in f.enemies:
            self._draw_enemy(surface, fe, offset)
        for x, y, surf, life in self.trail:
            ghost = surf.copy()
            ghost.fill((60, 120, 200), special_flags=pygame.BLEND_RGB_ADD)
            ghost.set_alpha(int(150 * life / 0.22))
            surface.blit(ghost, ghost.get_rect(midbottom=(x - ox, y + PLAYER_HALF - oy)))
        self._draw_player(surface, offset)
        for p in f.projectiles:
            x, y = p.x - ox, p.y - oy
            tail = (x - p.vx * 0.04, y - p.vy * 0.04)
            pygame.draw.line(surface, tuple(c // 2 for c in p.color), (x, y), tail, p.radius)
            pygame.draw.circle(surface, tuple(min(255, c // 2 + 40) for c in p.color), (int(x), int(y)), p.radius + 4)
            pygame.draw.circle(surface, p.color, (int(x), int(y)), p.radius)
            pygame.draw.circle(surface, (255, 255, 255), (int(x), int(y)), max(2, p.radius // 3))
        for kind, x, y, radius, color, life, max_life in self.fx:
            self._draw_fx(surface, kind, x - ox, y - oy, radius, color, life / max_life)
        particle_system.draw(surface, offset)
        font = self.ui.get_font(20)
        for n in self.numbers:
            n.draw(surface, font, offset)

    def _far(self):
        """The painted backdrop slightly out of focus, so the sharp foreground reads as nearer."""
        key = ("far", self.region_id, self.biome)
        far = _layer_cache.get(key)
        if far is None:
            far = art.background(self.region_id, self.biome, (1600, 900))
            if art.has_painted_background(self.region_id):
                far = get_postfx().blurred(far.convert(), scale=2, radius=1)
            for old in [k for k in _layer_cache if k[0] == "far"]:
                del _layer_cache[old]
            _layer_cache[key] = far
        return far

    def _draw_backdrop(self, surface, ox, oy):
        far = self._far()
        fx = -(ox * 0.05) % max(1, far.get_width() - LOGICAL_WIDTH)
        surface.blit(far, (-fx, -60 - oy * 0.05))
        if art.has_painted_background(self.region_id):
            surface.blit(self._shade(), (0, 0))
            return
        seed = zlib.crc32((self.region_id or self.biome).encode()) & 0xFFFF
        for depth, k in ((0, 0.18), (1, 0.4)):
            layer = _silhouette_layer(self.biome, depth, seed)
            lx = -(ox * k) % layer.get_width()
            y = 120 - oy * k * 0.6 + (40 if depth else 0)
            surface.blit(layer, (lx - layer.get_width(), y))
            surface.blit(layer, (lx, y))
        fog = self._fog()
        surface.blit(fog, (0, LOGICAL_HEIGHT - fog.get_height() - oy * 0.2 + 60))

    def _shade(self):
        """Darken the painted backdrop towards the ground so characters stand out."""
        key = ("shade",)
        if key not in _layer_cache:
            shade = pygame.Surface((LOGICAL_WIDTH, LOGICAL_HEIGHT), pygame.SRCALPHA)
            for y in range(LOGICAL_HEIGHT):
                k = max(0.0, (y / LOGICAL_HEIGHT - 0.25) / 0.75)
                pygame.draw.line(shade, (8, 6, 12, int(40 + 150 * k ** 1.4)), (0, y), (LOGICAL_WIDTH, y))
            _layer_cache[key] = shade
        return _layer_cache[key]

    def _fog(self):
        key = ("fog", self.biome)
        if key not in _layer_cache:
            edge = EDGE.get(self.biome, EDGE["urban"])[0]
            fog = pygame.Surface((LOGICAL_WIDTH, 260), pygame.SRCALPHA)
            for y in range(260):
                pygame.draw.line(fog, (*[c // 3 for c in edge], int(110 * y / 260)), (0, y), (LOGICAL_WIDTH, y))
            _layer_cache[key] = fog
        return _layer_cache[key]

    def _draw_solid(self, surface, s, ox, oy):
        edge, body, ledge = EDGE.get(self.biome, EDGE["urban"])
        x, y = int(s.x - ox), int(s.y - oy)
        w = int(s.w)
        if s.oneway:
            pygame.draw.rect(surface, (10, 8, 14), (x + 6, y + 14, w - 12, 10))  # shadow
            pygame.draw.rect(surface, ledge, (x, y, w, 16), border_radius=4)
            pygame.draw.rect(surface, tuple(min(255, c + 40) for c in ledge), (x + 2, y + 1, w - 4, 4), border_radius=2)
            pygame.draw.rect(surface, (20, 16, 22), (x, y, w, 16), 2, border_radius=4)
            for cx in (x + 14, x + w - 18):
                pygame.draw.line(surface, (70, 64, 70), (cx, y + 16), (cx, y + 30), 3)
            return
        h = min(int(s.h), LOGICAL_HEIGHT - y + 10)
        if h <= 0:
            return
        tex = _ground_texture(self.biome)
        clip = surface.get_clip()
        surface.set_clip(pygame.Rect(x, y, w, h).clip(clip))
        start = x - (x + int(ox)) % 128
        for ty in range(y, y + h, 128):
            for tx in range(start, x + w, 128):
                surface.blit(tex, (tx, ty))
        surface.set_clip(clip)
        pygame.draw.rect(surface, edge, (x, y, w, 9))
        pygame.draw.rect(surface, tuple(min(255, c + 30) for c in edge), (x, y, w, 3))
        rng = random.Random(int(s.x))
        grassy = self.biome in ("forest", "mountain", "desert")
        for _ in range(int(w / 40)):  # grass / snow tufts, or loose stones on paved ground
            gx = x + rng.randint(0, max(1, w - 6))
            if grassy:
                pygame.draw.polygon(surface, edge, [(gx, y), (gx + 3, y - rng.randint(4, 10)), (gx + 6, y)])
            else:
                pygame.draw.circle(surface, tuple(int(c * 0.7) for c in edge), (gx, y - 1), rng.randint(1, 3))
        f = self.field
        if f.ground_at(s.x - 2) > s.y + 1:  # exposed wall on the left
            pygame.draw.line(surface, (12, 10, 14), (x, y), (x, y + h), 2)
        if f.ground_at(s.x + s.w + 2) > s.y + 1:
            pygame.draw.line(surface, (12, 10, 14), (x + w - 1, y), (x + w - 1, y + h), 2)

    def _draw_gate(self, surface, gate, offset):
        x, feet = int(gate["x"] - offset[0]), int(gate["y"] + PLAYER_HALF - offset[1])
        if not -120 < x < LOGICAL_WIDTH + 120:
            return
        locked = gate.get("locked")
        pulse = 0.5 + 0.5 * math.sin(self.anim_time * 3)
        glow = (110, 150, 255) if not locked else (150, 60, 60)
        arch = pygame.Rect(x - 48, feet - 150, 96, 150)
        inner = arch.inflate(-22, -16).move(0, 8)
        portal = pygame.Surface(inner.size, pygame.SRCALPHA)
        for i in range(inner.h):
            a = int((90 + 80 * pulse) * (1 - i / inner.h * 0.5))
            pygame.draw.line(portal, (*glow, a), (0, i), (inner.w, i))
        pygame.draw.rect(surface, (40, 34, 48), arch, border_top_left_radius=48, border_top_right_radius=48)
        surface.blit(portal, inner)
        pygame.draw.rect(surface, (120, 110, 130), arch, 5, border_top_left_radius=48, border_top_right_radius=48)
        self.ui.draw_text(surface, gate["label"], x, feet - 176, size=16, color=COLOR_TEXT, center=True, shadow=True)

    def _draw_lair(self, surface, lair, offset):
        x, feet = int(lair["x"] - offset[0]), int(lair["y"] + PLAYER_HALF - offset[1])
        if not -160 < x < LOGICAL_WIDTH + 160:
            return
        pulse = 0.5 + 0.5 * math.sin(self.anim_time * 2)
        gate = pygame.Rect(x - 70, feet - 200, 140, 200)
        pygame.draw.rect(surface, (30, 14, 18), gate, border_top_left_radius=70, border_top_right_radius=70)
        if not lair.get("cleared"):
            inner = gate.inflate(-26, -20).move(0, 10)
            glow = pygame.Surface(inner.size, pygame.SRCALPHA)
            glow.fill((int(140 + 80 * pulse), 30, 30, 120))
            surface.blit(glow, inner)
            sprite = self._enemy_surface(lair["sprite"], 120, "walk", 0.0, False, True)
            sprite = sprite.copy()
            sprite.set_alpha(110)
            surface.blit(sprite, sprite.get_rect(midbottom=(x, feet - 10)))
        pygame.draw.rect(surface, (90, 40, 46), gate, 6, border_top_left_radius=70, border_top_right_radius=70)
        self.ui.draw_text(surface, lair["label"], x, feet - 226, size=18, color=COLOR_GOLD, center=True, shadow=True)

    def _draw_hazard(self, surface, h, offset):
        x, y = int(h.x - offset[0]), int(h.y - offset[1])
        k = 1.0 - h.delay / h.total
        r = int(h.radius)
        glow = pygame.Surface((r * 2, 40), pygame.SRCALPHA)
        pygame.draw.ellipse(glow, (*h.color, int(60 + 140 * k)), (0, 10, r * 2, 20))
        surface.blit(glow, (x - r, y - 20))
        pygame.draw.line(surface, h.color, (x - int(r * k), y - 2), (x + int(r * k), y - 2), 3)

    def _draw_npc(self, surface, npc, offset):
        x, y = int(npc["x"] - offset[0]), int(npc["y"] - offset[1])
        if not -80 < x < LOGICAL_WIDTH + 80:
            return
        feet = y + PLAYER_HALF
        face_right = self.field.px >= npc["x"]
        sprite = avatar.render(avatar.preset(npc["id"]), HERO_HEIGHT, "idle", self.anim_time * 0.45 + x * 0.001,
                               face_right)
        pygame.draw.ellipse(surface, (8, 6, 10), (x - 22, feet - 5, 44, 10))
        surface.blit(sprite, sprite.get_rect(midbottom=(x, feet)))
        self.ui.draw_text(surface, npc["label"], x, feet - HERO_HEIGHT - 32, size=16, color=(170, 220, 255), center=True, shadow=True)
        if npc.get("marker"):
            bob = int(math.sin(self.anim_time * 4) * 3)
            self.ui.draw_text(surface, npc["marker"], x, feet - HERO_HEIGHT - 58 + bob, size=24, color=COLOR_GOLD, center=True,
                              shadow=True)
        if npc.get("activity"):
            self.ui.draw_text(surface, npc["activity"], x, feet + 6, size=13, color=(190, 180, 170), center=True,
                              shadow=True)

    def _enemy_surface(self, kind, height, state, phase, face_right, boss):
        if kind in monsters.HUMANOIDS:
            astate = {"walk": "run", "windup": "attack", "attack": "attack", "hurt": "hurt"}.get(state, "idle")
            aphase = 0.1 if state == "windup" else (0.6 if state == "attack" else phase)
            look = avatar.preset(kind)
            if boss:
                look["scale"] = 1.0
            return avatar.render(look, height, astate, aphase, face_right)
        return monsters.render(kind, height, state, phase, face_right, boss)

    def _draw_enemy(self, surface, fe, offset):
        x, y = int(fe.x - offset[0]), int(fe.y - offset[1])
        if not -160 < x < LOGICAL_WIDTH + 160:
            return
        e = fe.enemy
        kind = getattr(e, "sprite", None) or e.enemy_type
        humanoid = kind in monsters.HUMANOIDS
        height = int(fe.radius * (4.6 if humanoid else 3.2))
        feet = y + fe.radius
        state = {"windup": "windup", "recover": "idle", "dead": "hurt"}.get(fe.state, "walk" if fe.aggro else "idle")
        if fe.hit_flash > 0 and fe.state != "dead":
            state = "hurt"
        if fe.state == "windup" and fe.timer < 0.12:
            state = "attack"
        face_right = math.cos(fe.facing) >= 0
        sprite = self._enemy_surface(kind, height, state, self.anim_time * 1.4 + fe.home[0] * 0.01, face_right,
                                     e.is_boss)
        if not getattr(fe, "flying", False):
            pygame.draw.ellipse(surface, (8, 6, 10), (x - fe.radius, feet - 5, fe.radius * 2, 10))
        if fe.state == "dead":
            sprite = sprite.copy()
            sprite.set_alpha(max(0, int(255 * (1 - fe.timer / 1.5))))
        elif fe.hit_flash > 0:
            sprite = sprite.copy()
            sprite.fill((150, 150, 150), special_flags=pygame.BLEND_RGB_ADD)
        if fe.state == "windup":  # telegraph: red glow behind
            pygame.draw.circle(surface, (160, 30, 30), (x, y), int(fe.radius * 1.6), 3)
        surface.blit(sprite, sprite.get_rect(midbottom=(x, feet)))
        if fe.alive and not e.is_boss:
            w = int(fe.radius * 2.2)
            top = feet - height - 10
            pct = max(0.0, e.stats.hp / e.stats.max_hp())
            pygame.draw.rect(surface, (30, 10, 10), (x - w // 2, top, w, 6))
            pygame.draw.rect(surface, COLOR_HEALTH, (x - w // 2, top, int(w * pct), 6))
            self.ui.draw_text(surface, f"{e.level}", x - w // 2 - 4, top - 5, size=13,
                              color=(255, 200, 120) if e.elite else COLOR_TEXT_DIM, align="right")

    def _hero_state(self):
        f = self.field
        if f.dash_time > 0:
            return "dash", 0.0
        if f.hurt_flash > 0.12:
            return "hurt", 0.0
        if f.attack_anim > 0:
            k = 1.0 - f.attack_anim / max(0.01, self._attack_total)
            return ("cast" if f.player.is_caster() else "attack"), k
        if f.blocking:
            return "block", 0.0
        if not f.on_ground:
            return ("jump" if f.vy < 0 else "fall"), 0.0
        if abs(f.vx) > 40:
            return "run", self.anim_time * 1.6
        return "idle", self.anim_time * 0.5

    def _hero_surface(self):
        f = self.field
        look = avatar.hero_look(getattr(f.player, "appearance", None), f.player.class_name)
        state, phase = self._hero_state()
        return avatar.render(look, HERO_HEIGHT, state, phase, f.facing_right())

    def _draw_player(self, surface, offset):
        f = self.field
        x, y = int(f.px - offset[0]), int(f.py - offset[1])
        feet = y + PLAYER_HALF
        squash = max(0.0, 0.12 - f.landed) * 2.5
        ground = int(f.surface_at(f.px, below_y=f.py + PLAYER_HALF) - offset[1])
        k = max(0.3, 1.0 - (ground - feet) / 300)  # the shadow shrinks while the hero is high in the air
        pygame.draw.ellipse(surface, (8, 6, 10), (x - 20 * k, ground - 5, 40 * k, 10))
        sprite = self._hero_surface()
        if squash > 0:
            sw, sh = sprite.get_size()
            sprite = pygame.transform.smoothscale(sprite, (int(sw * (1 + squash * 0.5)), int(sh * (1 - squash * 0.4))))
        if f.hurt_flash > 0:
            sprite = sprite.copy()
            sprite.fill((150, 0, 0), special_flags=pygame.BLEND_RGB_ADD)
        elif f.iframes > 0 and int(self.anim_time * 30) % 2:
            sprite = sprite.copy()
            sprite.set_alpha(150)
        surface.blit(sprite, sprite.get_rect(midbottom=(x, feet)))
        if f.blocking:
            side = 1 if f.facing_right() else -1
            rect = pygame.Rect(0, 0, 90, 110)
            rect.center = (x + side * 22, y)
            start = -0.9 if side > 0 else math.pi - 0.9
            pygame.draw.arc(surface, (150, 190, 255), rect, start, start + 1.8, 4)

    def _draw_fx(self, surface, kind, x, y, radius, color, k):
        f = self.field
        if kind == "slash":  # a crescent smear in front of the hero
            ang = f.facing
            r = radius * 1.05
            span = 2.2
            pts_out, pts_in = [], []
            for i in range(14):
                a = ang - span / 2 + span * i / 13
                thick = math.sin(math.pi * i / 13)
                pts_out.append((x + math.cos(a) * r, y + math.sin(a) * r * 0.7))
                pts_in.append((x + math.cos(a) * r * (1 - 0.32 * thick), y + math.sin(a) * r * 0.7 * (1 - 0.32 * thick)))
            smear = pygame.Surface((LOGICAL_WIDTH, LOGICAL_HEIGHT), pygame.SRCALPHA)
            pygame.draw.polygon(smear, (*color, int(220 * k)), pts_out + pts_in[::-1])
            pygame.draw.lines(smear, (255, 255, 255, int(255 * k)), False, pts_out, 3)
            surface.blit(smear, (0, 0))
        elif kind == "enemy_slash":
            rect = pygame.Rect(0, 0, radius * 2, radius * 1.4)
            rect.center = (int(x), int(y))
            pygame.draw.arc(surface, (255, 90, 80), rect, 0, math.pi, max(1, int(5 * k)))
        elif kind == "nova":
            pygame.draw.circle(surface, color, (int(x), int(y)), max(2, int(radius * (1.15 - 0.6 * k))), max(1, int(6 * k)))
        elif kind == "ring":
            pygame.draw.ellipse(surface, color, (x - radius * (1.6 - k), y - 6, radius * 2 * (1.6 - k), 12), 2)
        elif kind == "dust":
            for i in range(5):
                dx = (i - 2) * radius * 0.4 * (1.4 - k)
                pygame.draw.circle(surface, (*color[:3],), (int(x + dx), int(y - 6 * (1 - k))), max(1, int(6 * k)))
        elif kind == "pillar":
            col = pygame.Surface((int(radius * 2), 300), pygame.SRCALPHA)
            for i in range(int(radius * 2)):
                a = int(200 * k * math.sin(math.pi * i / (radius * 2)))
                pygame.draw.line(col, (*color, a), (i, 0), (i, 300))
            surface.blit(col, (x - radius, y - 300))

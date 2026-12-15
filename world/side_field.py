"""Side-view battlefield: the same combat rules as :class:`Battlefield`, seen from the side.

Gravity, solid ground blocks you cannot walk through, one-way platforms you can jump onto and drop
through, a double jump, and a dash that rolls through enemies with invulnerability. Damage, crits,
combos, statuses, blocking, boss patterns and events are inherited unchanged from ``world.field``.

Coordinates: x to the right, y down. ``px, py`` is the centre of the hero's body; the feet are
``PLAYER_HALF`` below it. Walking enemies keep their feet on the ground; wraiths, shadows and drakes fly.
"""

import math
import random

from world.field import (
    DASH_COOLDOWN, DASH_COST, DASH_IFRAMES, DASH_TIME, Battlefield, FieldEnemy, Hazard, _dist,
)

GRAVITY = 2600.0
JUMP_SPEED = 960.0
DOUBLE_JUMP_SPEED = 820.0
MAX_FALL = 1500.0
COYOTE = 0.1
JUMP_BUFFER = 0.12
PLAYER_HALF = 40  # centre of the body to the feet
PLAYER_HALF_W = 15
SIDE_DASH_SPEED = 900.0
FLYERS = {"wraith", "shadow", "drake"}


class Solid:
    """Ground or wall block (cannot pass), or a one-way platform (``oneway``: stand on it, jump through)."""

    __slots__ = ("x", "y", "w", "h", "oneway")

    def __init__(self, x, y, w, h, oneway=False):
        self.x, self.y, self.w, self.h, self.oneway = float(x), float(y), float(w), float(h), oneway

    def covers(self, x, margin=0.0):
        return self.x - margin <= x <= self.x + self.w + margin


class SideBattlefield(Battlefield):
    side_view = True

    def __init__(self, player, width=4800, height=900, rng=None):
        super().__init__(player, width, height, rng=rng)
        self.solids = []
        self.vx = self.vy = 0.0
        self.on_ground = False
        self.coyote = 0.0
        self.jump_buffer = 0.0
        self.jumps_left = 1
        self.up_held = False
        self.down_held = False
        self.drop_timer = 0.0
        self.landed = 0.0  # time since landing, for the landing squash in the view

    # ------------------------------------------------------------ level
    def add_solid(self, x, y, w, h, oneway=False):
        self.solids.append(Solid(x, y, w, h, oneway))

    def surface_at(self, x, below_y=-1e9, oneway=True):
        """Top y of the highest walkable surface at ``x`` that is at or below ``below_y``."""
        best = None
        for s in self.solids:
            if (s.oneway and not oneway) or not s.covers(x):
                continue
            if s.y >= below_y - 1 and (best is None or s.y < best):
                best = s.y
        if best is None:  # asked from below everything: stand on the ground at x
            best = min((s.y for s in self.solids if not s.oneway and s.covers(x)), default=self.height)
        return best

    def ground_at(self, x):
        return self.surface_at(x, oneway=False)

    def place_player(self, x, y=None):
        """Stand the hero at ``x``: on the ground, or on the first surface below ``y`` if given."""
        self.px = min(max(float(x), PLAYER_HALF_W), self.width - PLAYER_HALF_W)
        top = self.ground_at(self.px) if y is None else self.surface_at(self.px, below_y=float(y) + PLAYER_HALF)
        self.py = top - PLAYER_HALF
        self.vx = self.vy = 0.0
        self.on_ground = True

    def add_enemy(self, enemy, x, y=None):
        """Walking enemies stand on the ground at ``x`` (or the first surface below ``y``)."""
        fe = FieldEnemy(enemy, x, y if y is not None else self.ground_at(x) - 160)
        fe.vy = 0.0
        fe.flying = enemy.enemy_type in FLYERS and not enemy.is_boss
        fe.on_ground = False
        if not fe.flying:
            top = self.ground_at(fe.x) if y is None else self.surface_at(fe.x, below_y=float(y) + fe.radius)
            fe.y = top - fe.radius
        fe.home = (fe.x, fe.y)
        self.enemies.append(fe)
        return fe

    def spawn_point(self, rng=random, min_dist=520):
        for _ in range(40):
            x = rng.uniform(120, self.width - 120)
            if abs(x - self.px) < min_dist:
                continue
            return x, None
        return self.width - 160, None

    # ------------------------------------------------------------ input
    def set_move(self, dx, dy):
        self.move = (1.0 if dx > 0.3 else -1.0 if dx < -0.3 else 0.0, 0.0)
        up = dy < -0.5
        if up and not self.up_held:
            self.jump()
        self.up_held = up
        self.down_held = dy > 0.5

    def jump(self):
        if self.player_dead:
            return False
        if self.down_held and self.on_ground and self._standing_on_oneway():
            self.drop_timer = 0.25  # drop through the platform
            self.on_ground = False
            return True
        if self.on_ground or self.coyote > 0:
            self.vy = -JUMP_SPEED
            self.on_ground = False
            self.coyote = 0.0
            self.emit("sfx", "dodge")
            self.emit("fx", "dust", self.px, self.py + PLAYER_HALF, 30, (200, 190, 170))
            return True
        if self.jumps_left > 0:
            self.jumps_left -= 1
            self.vy = -DOUBLE_JUMP_SPEED
            self.emit("fx", "ring", self.px, self.py + PLAYER_HALF - 6, 34, (220, 220, 255))
            self.emit("sfx", "dodge")
            return True
        self.jump_buffer = JUMP_BUFFER
        return False

    def _standing_on_oneway(self):
        feet = self.py + PLAYER_HALF
        return any(s.oneway and s.covers(self.px, PLAYER_HALF_W) and abs(s.y - feet) < 3 for s in self.solids)

    def dash(self):
        stats = self.player.stats
        if self.dash_cd > 0 or self.dash_time > 0 or stats.stamina < DASH_COST or self.player_dead:
            return False
        if self.rules.get("no_dash"):
            self.emit("message", "tower.rule_no_dash", {})
            return False
        stats.stamina -= DASH_COST
        sign = self.move[0] or (1.0 if math.cos(self.facing) >= 0 else -1.0)
        self.dash_dir = (sign, 0.0)
        self.facing = 0.0 if sign > 0 else math.pi
        self.dash_time = DASH_TIME * 1.4
        self.dash_cd = DASH_COOLDOWN
        self.iframes = DASH_IFRAMES * 1.3
        self.emit("sfx", "dodge")
        return True

    def facing_right(self):
        return math.cos(self.facing) >= 0

    def _aim(self):
        if self.aim_override is not None:
            self.facing = self.aim_override
            return
        target = self.nearest_enemy(360)
        if target and (self.move[0] == 0 or (target.x - self.px) * self.move[0] > 0):
            self.facing = math.atan2(target.y - self.py, target.x - self.px)
        elif self.move[0]:
            self.facing = 0.0 if self.move[0] > 0 else math.pi

    # ------------------------------------------------------------ update
    def update(self, dt):
        dash_before = self.dash_time
        # the base update moves the hero in a straight line; undo that and do platform physics instead
        x0, y0 = self.px, self.py
        super().update(dt)
        if self.player_dead:
            return
        self.px, self.py = x0, y0
        self._physics(dt, dash_before)

    def _physics(self, dt, dashing):
        self.coyote = max(0.0, self.coyote - dt)
        self.jump_buffer = max(0.0, self.jump_buffer - dt)
        self.drop_timer = max(0.0, self.drop_timer - dt)
        self.landed += dt
        if dashing > 0:
            self.vx = self.dash_dir[0] * SIDE_DASH_SPEED
            self.vy = min(self.vy, 0.0) * 0.2
        else:
            speed = self.player.move_speed() * 1.35 * (0.35 if self.blocking else 1.0)
            target = self.move[0] * speed
            accel = 14.0 if self.on_ground else 7.0
            self.vx += (target - self.vx) * min(1.0, accel * dt)
            self.vy = min(MAX_FALL, self.vy + GRAVITY * dt)
        # horizontal
        self.px += self.vx * dt
        for s in self.solids:
            if s.oneway:
                continue
            if self._overlaps(s, self.px, self.py, PLAYER_HALF_W, PLAYER_HALF):
                if self.vx > 0:
                    self.px = s.x - PLAYER_HALF_W
                elif self.vx < 0:
                    self.px = s.x + s.w + PLAYER_HALF_W
                self.vx = 0.0
        self.px = min(max(self.px, PLAYER_HALF_W), self.width - PLAYER_HALF_W)
        # vertical
        feet_before = self.py + PLAYER_HALF
        head_before = self.py - PLAYER_HALF
        self.py += self.vy * dt
        was_ground = self.on_ground
        self.on_ground = False
        feet = self.py + PLAYER_HALF
        for s in self.solids:
            if not s.covers(self.px, PLAYER_HALF_W - 2):
                continue
            if self.vy >= 0 and feet_before <= s.y + 1 and feet >= s.y:
                if s.oneway and (self.drop_timer > 0):
                    continue
                self.py = s.y - PLAYER_HALF
                feet = s.y
                if self.vy > 700:
                    self.emit("fx", "dust", self.px, s.y, 40, (200, 190, 170))
                    self.landed = 0.0
                self.vy = 0.0
                self.on_ground = True
            elif not s.oneway and self.vy < 0 and head_before >= s.y + s.h - 1 and self.py - PLAYER_HALF < s.y + s.h:
                self.py = s.y + s.h + PLAYER_HALF
                self.vy = 0.0
        if self.on_ground:
            self.jumps_left = 1
            if self.jump_buffer > 0:
                self.jump_buffer = 0.0
                self.jump()
        elif was_ground and self.vy >= 0:
            self.coyote = COYOTE
        if self.py > self.height + 200:  # fell out of the level: back onto the ground
            self.place_player(self.px)

    @staticmethod
    def _overlaps(s, x, y, hw, hh):
        return x + hw > s.x and x - hw < s.x + s.w and y + hh > s.y + 1 and y - hh < s.y + s.h

    def _resolve_collisions_player(self):
        self.px = min(max(self.px, PLAYER_HALF_W), self.width - PLAYER_HALF_W)

    # ------------------------------------------------------------ enemies
    def _update_enemies(self, dt):
        super()._update_enemies(dt)
        for fe in self.enemies:
            if not hasattr(fe, "vy"):
                fe.vy, fe.flying, fe.on_ground = 0.0, False, False
            if fe.flying and fe.alive:
                continue
            fe.vy = min(MAX_FALL, fe.vy + GRAVITY * dt)
            feet_before = fe.y + fe.radius
            fe.y += fe.vy * dt
            fe.on_ground = False
            for s in self.solids:
                if s.covers(fe.x) and fe.vy >= 0 and feet_before <= s.y + 1 and fe.y + fe.radius >= s.y:
                    fe.y = s.y - fe.radius
                    fe.vy = 0.0
                    fe.on_ground = True
                    break
            for s in self.solids:  # walls
                if not s.oneway and self._overlaps(s, fe.x, fe.y, fe.radius * 0.6, fe.radius):
                    fe.x = s.x - fe.radius * 0.6 if fe.x < s.x + s.w / 2 else s.x + s.w + fe.radius * 0.6
                    if fe.on_ground and fe.alive and fe.aggro:
                        fe.vy = -760.0  # hop up the step
            ground = self.ground_at(fe.x)
            if fe.y + fe.radius > ground + 4:  # pushed into the ground (separation, knockback): stand on it
                fe.y = ground - fe.radius
                fe.vy = 0.0
                fe.on_ground = True

    def _think(self, fe, dt):
        if not hasattr(fe, "vy"):
            fe.vy, fe.flying, fe.on_ground = 0.0, False, False
        if not fe.flying:
            fe.wander = (fe.wander[0], 0.0)
        super()._think(fe, dt)

    def _step_towards(self, fe, speed, dt, sign):
        if getattr(fe, "flying", False):
            tx, ty = self.px, self.py - 50
            ang = math.atan2(ty - fe.y, tx - fe.x)
            fe.x += math.cos(ang) * speed * dt * sign
            fe.y += math.sin(ang) * speed * dt * sign
            return
        direction = 1.0 if self.px > fe.x else -1.0
        fe.x += direction * speed * dt * sign
        if sign > 0 and fe.on_ground and self.py < fe.y - 120 and abs(self.px - fe.x) < 160 and fe.vy == 0:
            fe.vy = -900.0  # jump after a hero who stands on a platform above

    def _perform(self, fe):
        if fe.action == "nova":
            e = fe.enemy
            color = (200, 120, 255)
            from combat.combat_engine import ELEMENT_COLORS
            color = ELEMENT_COLORS.get(e.damage_type, color)
            for i in range(3 if e.phase < 3 else 5):
                x = self.px + (i - 1) * 150 + self.rng.uniform(-40, 40)
                self.hazards.append(Hazard(x, self.ground_at(x), 70, 1.0, fe, 1.2, color))
            self.emit("sfx", "boss_hit")
            return
        super()._perform(fe)

    def _update_hazards(self, dt):
        keep = []
        feet = self.py + PLAYER_HALF
        for h in self.hazards:
            h.delay -= dt
            if h.delay <= 0:
                self.emit("fx", "pillar", h.x, h.y, h.radius, h.color)
                if abs(self.px - h.x) <= h.radius + PLAYER_HALF_W * 0.5 and h.y - 260 <= feet <= h.y + 20:
                    self._damage_player(h.owner, h.multiplier)
            else:
                keep.append(h)
        self.hazards = keep

    def _melee_arc(self, skill, reach, arc):
        # hit what is in front of the hero; up and down attacks are covered by the arc around the aim
        return super()._melee_arc(skill, reach + 10, arc)

    def distance_to(self, x, y):
        return _dist(self.px, self.py, x, y)


def build_level(field, seed, safe=False, flat=False):
    """Fill a side field with ground steps and floating platforms; returns ground-level x positions
    that are safe to stand on (for NPCs and gates)."""
    rng = random.Random(seed)
    base = field.height - 250
    x = 0.0
    level = 0
    while x < field.width:
        seg = rng.uniform(420, 760)
        if flat or safe or x < 600 or x + seg > field.width - 600:
            height = 0
        else:
            level = max(-2, min(1, level + rng.choice((-1, 0, 0, 1))))
            height = level * 56
        top = base - height
        field.add_solid(x, top, min(seg, field.width - x), field.height - top + 400)
        x += seg
    if flat:
        for px, py, w in ((field.width * 0.25, base - 190, 260), (field.width * 0.75 - 260, base - 190, 260)):
            field.add_solid(px, py, w, 18, oneway=True)
        return
    def free(x, y, w):  # no overlap with another ledge at a similar height
        return all(not (s.oneway and x < s.x + s.w + 60 and s.x < x + w + 60 and abs(s.y - y) < 110)
                   for s in field.solids)

    count = int(field.width / (900 if safe else 420))
    for _ in range(count):
        px = rng.uniform(300, field.width - 500)
        w = rng.uniform(170, 330)
        top = field.ground_at(px + w / 2)
        y = top - rng.uniform(150, 210)
        if not free(px, y, w):
            continue
        field.add_solid(px, y, w, 18, oneway=True)
        if not safe and rng.random() < 0.45:  # a second, higher ledge
            px2, w2 = px + rng.uniform(-120, 180), rng.uniform(140, 240)
            y2 = y - rng.uniform(140, 180)
            if free(px2, y2, w2):
                field.add_solid(px2, y2, w2, 18, oneway=True)

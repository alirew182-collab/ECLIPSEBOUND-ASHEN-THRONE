"""Real-time battlefield simulation (no drawing).

The screens feed input into :class:`Battlefield` and draw its state; all game
rules (movement, AI, attacks, skills, statuses, boss phases) live here so they
can be unit tested without a window.

Events produced by :meth:`Battlefield.update` and the action methods are
collected in ``self.events`` as tuples; the owning screen drains them each frame:

* ``("damage", x, y, amount, crit, color, on_player)``
* ``("miss", x, y, on_player)``
* ``("block", x, y, perfect)``
* ``("kill", enemy)``
* ``("player_dead",)``
* ``("boss_phase", boss)``
* ``("sfx", name)``
* ``("fx", kind, x, y, radius, color)`` — visual-only effect
* ``("message", text_key, kwargs)``

Tower floors set ``self.rules`` (no_skills, no_potions, no_dash, no_basic) and may give an enemy a
``ward``: then only one kind of hit hurts it (see :meth:`Battlefield._ward_broken`).
"""

import math
import random

from combat import combat_engine as rules
from combat.combat_engine import ELEMENT_COLORS, STATUS_RULES

PLAYER_RADIUS = 20
DASH_SPEED = 820
DASH_TIME = 0.17
DASH_IFRAMES = 0.28
DASH_COST = 25
DASH_COOLDOWN = 0.55
BLOCK_HIT_COST = 12
POTION_COOLDOWN = 1.0
COMBO_WINDOW = 1.6
MELEE_REACH = 105
MELEE_ARC = math.radians(120)
PROJECTILE_SPEED = 600
BASIC_RANGE = 430


def _dist(ax, ay, bx, by):
    return math.hypot(ax - bx, ay - by)


class Obstacle:
    __slots__ = ("x", "y", "r", "kind")

    def __init__(self, x, y, r, kind="rock"):
        self.x, self.y, self.r, self.kind = x, y, r, kind


class FieldEnemy:
    """An enemy placed on the battlefield with a simple state-machine AI."""

    def __init__(self, enemy, x, y):
        self.enemy = enemy
        self.x, self.y = float(x), float(y)
        self.home = (float(x), float(y))
        self.radius = 44 if enemy.is_boss else (26 if enemy.elite else 21)
        self.state = "idle"
        self.timer = 0.0
        self.cooldown = random.uniform(0.6, 1.4)
        self.aggro = enemy.is_boss
        self.facing = 0.0
        self.windup_total = 0.0
        self.action = "melee"
        self.hit_flash = 0.0
        self.statuses = {}  # id -> [time_left, tick_damage, tick_timer]
        self.wander = (0.0, 0.0)
        self.wander_timer = 0.0
        self.stagger = 0.0
        self.pattern = 0

    @property
    def alive(self):
        return not self.enemy.is_dead()

    def slow_factor(self):
        slow = max((STATUS_RULES[s]["slow"] for s in self.statuses if s in STATUS_RULES), default=0.0)
        return 1.0 - slow


class Projectile:
    __slots__ = ("x", "y", "vx", "vy", "life", "radius", "owner", "damage_info", "color", "aoe", "hit_ids")

    def __init__(self, x, y, angle, speed, life, owner, damage_info, color, radius=8, aoe=0):
        self.x, self.y = x, y
        self.vx, self.vy = math.cos(angle) * speed, math.sin(angle) * speed
        self.life = life
        self.owner = owner  # "player" or a FieldEnemy
        self.damage_info = damage_info  # skill node (player) or multiplier (enemy)
        self.color = color
        self.radius = radius
        self.aoe = aoe
        self.hit_ids = set()


class Hazard:
    """Telegraphed area attack (boss slams, novas)."""

    __slots__ = ("x", "y", "radius", "delay", "total", "owner", "multiplier", "color")

    def __init__(self, x, y, radius, delay, owner, multiplier, color):
        self.x, self.y, self.radius = x, y, radius
        self.delay = self.total = delay
        self.owner = owner
        self.multiplier = multiplier
        self.color = color


class Battlefield:
    def __init__(self, player, width=2400, height=1600, rng=None):
        self.player = player
        self.width, self.height = width, height
        self.rng = rng or random.Random()
        self.px, self.py = width / 2, height / 2
        self.facing = 0.0
        self.move = (0.0, 0.0)
        self.blocking = False
        self.block_age = 99.0
        self.attack_timer = 0.0
        self.attack_anim = 0.0
        self.dash_time = 0.0
        self.dash_cd = 0.0
        self.dash_dir = (1.0, 0.0)
        self.iframes = 0.0
        self.potion_cd = 0.0
        self.hurt_flash = 0.0
        self.combo = 0
        self.combo_timer = 0.0
        self.skill_cd = {}
        self.enemies = []
        self.projectiles = []
        self.hazards = []
        self.obstacles = []
        self.events = []
        self.player_dead = False
        self.aim_override = None
        self.time = 0.0
        self.rules = {}  # tower floor rules
        self.warded_hits = 0
        self.since_dash = 99.0
        self.potions_used = 0

    # ------------------------------------------------------------ setup
    def add_enemy(self, enemy, x, y):
        fe = FieldEnemy(enemy, x, y)
        self.enemies.append(fe)
        return fe

    def add_obstacle(self, x, y, r, kind="rock"):
        self.obstacles.append(Obstacle(x, y, r, kind))

    def place_player(self, x, y):
        self.px, self.py = float(x), float(y)
        self._resolve_collisions_player()

    def alive_enemies(self):
        return [e for e in self.enemies if e.alive]

    def emit(self, *event):
        self.events.append(event)

    def drain_events(self):
        events, self.events = self.events, []
        return events

    # ------------------------------------------------------------ input
    def set_move(self, dx, dy):
        length = math.hypot(dx, dy)
        self.move = (dx / length, dy / length) if length > 0 else (0.0, 0.0)

    def set_block(self, on):
        stats = self.player.stats
        if on and not self.blocking and stats.stamina > 0:
            self.blocking = True
            self.block_age = 0.0
        elif not on:
            self.blocking = False

    def set_aim(self, angle):
        """Explicit aim (mouse / touch); ``None`` means auto-aim."""
        self.aim_override = angle

    def nearest_enemy(self, max_dist=520):
        best, best_d = None, max_dist
        for e in self.enemies:
            if not e.alive:
                continue
            d = _dist(self.px, self.py, e.x, e.y) - e.radius
            if d < best_d:
                best, best_d = e, d
        return best

    def _aim(self):
        if self.aim_override is not None:
            self.facing = self.aim_override
            return
        target = self.nearest_enemy()
        if target:
            self.facing = math.atan2(target.y - self.py, target.x - self.px)
        elif self.move != (0.0, 0.0):
            self.facing = math.atan2(self.move[1], self.move[0])

    # ------------------------------------------------------------ player actions
    def attack(self):
        if self.player_dead or self.attack_timer > 0 or self.dash_time > 0:
            return False
        if self.rules.get("no_basic"):
            self.emit("message", "tower.rule_no_basic", {})
            return False
        self._aim()
        self.attack_timer = self.player.attack_cooldown()
        self.attack_anim = 0.18
        self.blocking = False
        if self.player.is_ranged():
            color = (200, 160, 255) if self.player.is_caster() else (230, 210, 160)
            self.projectiles.append(Projectile(self.px, self.py, self.facing, PROJECTILE_SPEED,
                                               BASIC_RANGE / PROJECTILE_SPEED, "player", None, color, radius=7))
            self.emit("sfx", "attack")
        else:
            hit_any = self._melee_arc(None, MELEE_REACH, MELEE_ARC)
            self.emit("fx", "slash", self.px, self.py, MELEE_REACH, (235, 225, 210))
            self.emit("sfx", "attack" if hit_any else "menu_back")
        return True

    def skill_ready(self, skill):
        return self.skill_cd.get(skill.skill_id, 0.0) <= 0

    def use_skill(self, slot):
        skill = self.player.hotbar_skill(slot)
        if skill is None or self.player_dead:
            return "none"
        if self.rules.get("no_skills"):
            self.emit("message", "tower.rule_no_skills", {})
            return "sealed"
        if not self.skill_ready(skill):
            return "cooldown"
        if self.player.stats.mp < skill.cost:
            self.emit("message", "combat.no_mana", {})
            return "mana"
        self._aim()
        self.player.stats.mp -= skill.cost
        self.skill_cd[skill.skill_id] = skill.effective_cooldown()
        self.attack_anim = 0.25
        color = ELEMENT_COLORS.get(skill.damage_type, (255, 255, 255))
        if skill.range:
            self.projectiles.append(Projectile(self.px, self.py, self.facing, PROJECTILE_SPEED * 0.9,
                                               float(skill.range) / (PROJECTILE_SPEED * 0.9), "player",
                                               skill, color, radius=11, aoe=95 if skill.aoe else 0))
        elif skill.aoe:
            self._hit_circle(self.px, self.py, 135, skill)
            self.emit("fx", "nova", self.px, self.py, 135, color)
        else:
            self._melee_arc(skill, MELEE_REACH + 25, math.radians(140))
            self.emit("fx", "slash", self.px, self.py, MELEE_REACH + 25, color)
        self.emit("sfx", "crit" if skill.damage_multiplier >= 2.4 else "attack")
        return "ok"

    def dash(self):
        stats = self.player.stats
        if self.dash_cd > 0 or self.dash_time > 0 or stats.stamina < DASH_COST or self.player_dead:
            return False
        if self.rules.get("no_dash"):
            self.emit("message", "tower.rule_no_dash", {})
            return False
        stats.stamina -= DASH_COST
        if self.move != (0.0, 0.0):
            self.dash_dir = self.move
        else:
            self.dash_dir = (math.cos(self.facing), math.sin(self.facing))
        self.dash_time = DASH_TIME
        self.dash_cd = DASH_COOLDOWN
        self.iframes = DASH_IFRAMES
        self.emit("sfx", "dodge")
        return True

    def drink_potion(self):
        if self.potion_cd > 0 or self.player_dead:
            return 0
        if self.rules.get("no_potions"):
            self.emit("message", "tower.rule_no_potions", {})
            return 0
        healed = self.player.use_potion()
        if healed:
            self.potions_used += 1
        if healed:
            self.potion_cd = POTION_COOLDOWN
            self.emit("sfx", "heal")
            self.emit("damage", self.px, self.py - 30, healed, False, (120, 255, 140), True)
        return healed

    # ------------------------------------------------------------ hit helpers
    def _melee_arc(self, skill, reach, arc):
        hit_any = False
        for e in self.enemies:
            if not e.alive:
                continue
            d = _dist(self.px, self.py, e.x, e.y)
            if d - e.radius > reach:
                continue
            ang = math.atan2(e.y - self.py, e.x - self.px)
            diff = abs((ang - self.facing + math.pi) % math.tau - math.pi)
            if d > e.radius + PLAYER_RADIUS and diff > arc / 2:
                continue
            self._damage_enemy(e, skill)
            hit_any = True
        return hit_any

    def _hit_circle(self, x, y, radius, skill, exclude=None):
        hit = False
        for e in self.enemies:
            if e.alive and e is not exclude and _dist(x, y, e.x, e.y) <= radius + e.radius:
                self._damage_enemy(e, skill)
                hit = True
        return hit

    def _ward_broken(self, ward, fe, skill):
        """True when this hit gets through ``fe.ward``."""
        if ward == "skills":
            return skill is not None
        if ward.startswith("element:"):
            dtype = skill.damage_type if skill is not None else "physical"
            return dtype == ward.split(":", 1)[1]
        if ward == "after_dash":
            return self.since_dash < 0.9
        if ward == "back":  # struck from the side the foe is not facing
            to_player = math.atan2(self.py - fe.y, self.px - fe.x)
            return math.cos(to_player - fe.facing) < 0
        return True

    def _damage_enemy(self, fe, skill):
        ward = getattr(fe, "ward", None)
        if ward and not self._ward_broken(ward, fe, skill):
            self.warded_hits += 1
            self.emit("block", fe.x, fe.y - fe.radius, False)
            self.emit("sfx", "block")
            return
        practice = getattr(self.player, "practice", None)
        if skill is not None and practice is not None:
            practice(skill, self)
        if self.combo_timer > 0:
            self.combo += 1
        else:
            self.combo = 1
        self.combo_timer = COMBO_WINDOW
        result = rules.player_hit(self.player, fe.enemy, skill, self.combo, rng=self.rng)
        fe.enemy.stats.take_damage(result.damage)
        fe.hit_flash = 0.12
        fe.aggro = True
        color = (255, 220, 90) if result.crit else ELEMENT_COLORS.get(result.damage_type, (240, 240, 240))
        self.emit("damage", fe.x, fe.y - fe.radius, result.damage, result.crit, color, False)
        lifesteal = self.player.bonus("LIFESTEAL")
        if lifesteal:
            self.player.stats.heal(result.damage * lifesteal / 100.0)
        if skill is not None and skill.status in STATUS_RULES and fe.alive:
            rule = STATUS_RULES[skill.status]
            fe.statuses[skill.status] = [rule["duration"], rules.status_tick_damage(skill.status, result.damage), 1.0]
        if skill is not None and getattr(skill, "stagger", 0.0) and fe.alive and not fe.enemy.is_boss:
            fe.state = "recover"
            fe.timer = max(fe.timer, skill.stagger)
        if not fe.enemy.is_boss:
            # small knockback
            ang = math.atan2(fe.y - self.py, fe.x - self.px)
            fe.x += math.cos(ang) * 10
            fe.y += math.sin(ang) * 10
        self._after_enemy_damage(fe)

    def _after_enemy_damage(self, fe):
        if fe.state == "dead":
            return
        if fe.enemy.is_dead():
            fe.state = "dead"
            fe.timer = 0.0
            fe.statuses.clear()
            self.emit("kill", fe.enemy)
            self.emit("sfx", "boss_death" if fe.enemy.is_boss else "item_get" if fe.enemy.elite else "attack")
        elif fe.enemy.is_boss and fe.enemy.check_phase_transition():
            self.emit("boss_phase", fe.enemy)
            self.emit("sfx", "boss_hit")

    def _damage_player(self, source, multiplier=1.0):
        if self.player_dead:
            return
        result = rules.enemy_hit(source.enemy, self.player, blocking=self.blocking,
                                 block_age=self.block_age, invulnerable=self.iframes > 0,
                                 rng=self.rng, multiplier=multiplier)
        if result.missed:
            self.emit("miss", self.px, self.py - 34, True)
            return
        if result.blocked:
            self.player.stats.stamina = max(0, self.player.stats.stamina - BLOCK_HIT_COST)
            if self.player.stats.stamina <= 0:
                self.blocking = False
            self.emit("block", self.px, self.py, result.perfect)
            self.emit("sfx", "block")
            if result.perfect and source is not None and not source.enemy.is_boss:
                source.stagger = 1.0
                source.state = "recover"
                source.timer = 1.0
        if result.damage:
            self.player.stats.take_damage(result.damage)
            self.hurt_flash = 0.25
            color = (255, 90, 80)
            self.emit("damage", self.px, self.py - 30, result.damage, result.crit, color, True)
            self.emit("sfx", "damage_taken")
            if self.player.stats.hp <= 0:
                self.player_dead = True
                self.emit("player_dead")
                self.emit("sfx", "death")

    # ------------------------------------------------------------ update
    def update(self, dt):
        self.time += dt
        self.since_dash = 0.0 if self.dash_time > 0 else self.since_dash + dt
        if self.player_dead:
            self._update_projectiles(dt)
            return
        stats = self.player.stats
        self.attack_timer = max(0.0, self.attack_timer - dt)
        self.attack_anim = max(0.0, self.attack_anim - dt)
        self.dash_cd = max(0.0, self.dash_cd - dt)
        self.iframes = max(0.0, self.iframes - dt)
        self.potion_cd = max(0.0, self.potion_cd - dt)
        self.hurt_flash = max(0.0, self.hurt_flash - dt)
        self.block_age += dt
        self.combo_timer = max(0.0, self.combo_timer - dt)
        if self.combo_timer <= 0:
            self.combo = 0
        for sid in list(self.skill_cd):
            self.skill_cd[sid] = max(0.0, self.skill_cd[sid] - dt)
        # regeneration
        stats.mp = min(stats.max_mp(), stats.mp + self.player.mp_regen() * dt)
        stamina_regen = 8 if self.blocking else 28
        stats.stamina = min(stats.max_stamina(), stats.stamina + stamina_regen * dt)
        # movement
        if self.dash_time > 0:
            self.dash_time -= dt
            self.px += self.dash_dir[0] * DASH_SPEED * dt
            self.py += self.dash_dir[1] * DASH_SPEED * dt
        else:
            speed = self.player.move_speed() * (0.4 if self.blocking else 1.0)
            self.px += self.move[0] * speed * dt
            self.py += self.move[1] * speed * dt
        self._resolve_collisions_player()
        if self.aim_override is None and self.attack_anim <= 0:
            self._aim()
        self._update_enemies(dt)
        self._update_projectiles(dt)
        self._update_hazards(dt)

    def _resolve_collisions_player(self):
        self.px = min(max(self.px, PLAYER_RADIUS), self.width - PLAYER_RADIUS)
        self.py = min(max(self.py, PLAYER_RADIUS), self.height - PLAYER_RADIUS)
        for ob in self.obstacles:
            d = _dist(self.px, self.py, ob.x, ob.y)
            min_d = ob.r + PLAYER_RADIUS
            if 0 < d < min_d:
                push = (min_d - d) / d
                self.px += (self.px - ob.x) * push
                self.py += (self.py - ob.y) * push

    def _update_enemies(self, dt):
        alive = [e for e in self.enemies if e.alive]
        for fe in alive:
            fe.hit_flash = max(0.0, fe.hit_flash - dt)
            self._tick_statuses(fe, dt)
            if not fe.alive:
                continue
            self._think(fe, dt)
        # separation so monsters do not stack on one spot
        for i, a in enumerate(alive):
            for b in alive[i + 1:]:
                d = _dist(a.x, a.y, b.x, b.y)
                min_d = a.radius + b.radius
                if 0 < d < min_d:
                    push = (min_d - d) / d * 0.5
                    dx, dy = (a.x - b.x) * push, (a.y - b.y) * push
                    a.x += dx
                    a.y += dy
                    b.x -= dx
                    b.y -= dy
        for fe in alive:
            fe.x = min(max(fe.x, fe.radius), self.width - fe.radius)
            fe.y = min(max(fe.y, fe.radius), self.height - fe.radius)
            for ob in self.obstacles:
                d = _dist(fe.x, fe.y, ob.x, ob.y)
                min_d = ob.r + fe.radius
                if 0 < d < min_d:
                    push = (min_d - d) / d
                    fe.x += (fe.x - ob.x) * push
                    fe.y += (fe.y - ob.y) * push
        # drop corpses after a short time to keep the list small
        self.enemies = [e for e in self.enemies if e.alive or e.timer < 1.5]
        for e in self.enemies:
            if not e.alive:
                e.timer += dt

    def _tick_statuses(self, fe, dt):
        for sid in list(fe.statuses):
            entry = fe.statuses[sid]
            entry[0] -= dt
            entry[2] -= dt
            if entry[1] and entry[2] <= 0:
                entry[2] += 1.0
                fe.enemy.stats.take_damage(entry[1])
                self.emit("damage", fe.x, fe.y - fe.radius, entry[1], False, ELEMENT_COLORS.get(
                    {"burn": "fire", "chill": "ice", "poison": "poison", "shadow_blight": "shadow"}[sid]), False)
                self._after_enemy_damage(fe)
            if entry[0] <= 0:
                del fe.statuses[sid]

    def _think(self, fe, dt):
        e = fe.enemy
        d = _dist(self.px, self.py, fe.x, fe.y)
        fe.cooldown -= dt
        speed = e.speed * fe.slow_factor()
        if not fe.aggro:
            if d < 380:
                fe.aggro = True
            else:
                fe.wander_timer -= dt
                if fe.wander_timer <= 0:
                    fe.wander_timer = self.rng.uniform(1.5, 3.5)
                    ang = self.rng.uniform(0, math.tau)
                    hx, hy = fe.home
                    back = math.atan2(hy - fe.y, hx - fe.x) if _dist(fe.x, fe.y, hx, hy) > 160 else ang
                    fe.wander = (math.cos(back) * 0.35, math.sin(back) * 0.35)
                fe.x += fe.wander[0] * speed * dt
                fe.y += fe.wander[1] * speed * dt
                return
        if d > 950 and not e.is_boss:
            fe.aggro = False
            return
        fe.facing = math.atan2(self.py - fe.y, self.px - fe.x)
        if fe.state in ("idle", "chase"):
            fe.state = "chase"
            reach = e.attack_range + PLAYER_RADIUS + fe.radius * 0.5
            if e.ranged:
                desired_min, desired_max = e.attack_range * 0.55, e.attack_range * 0.95
                if d > desired_max:
                    self._step_towards(fe, speed, dt, 1)
                elif d < desired_min:
                    self._step_towards(fe, speed * 0.7, dt, -1)
                in_range = d <= e.attack_range + 40
            else:
                if d > reach * 0.85:
                    self._step_towards(fe, speed, dt, 1)
                in_range = d <= reach
            if e.is_boss and fe.cooldown <= 0:
                self._boss_choose(fe, d)
            elif in_range and fe.cooldown <= 0:
                fe.state = "windup"
                fe.action = "ranged" if e.ranged else "melee"
                fe.windup_total = fe.timer = 0.65 if e.ranged else 0.5
        elif fe.state == "windup":
            fe.timer -= dt
            if fe.timer <= 0:
                self._perform(fe)
                fe.state = "recover"
                fe.timer = 0.35
                fe.cooldown = e.attack_cooldown * self.rng.uniform(0.85, 1.25)
        elif fe.state == "recover":
            fe.timer -= dt
            if fe.timer <= 0:
                fe.state = "chase"

    def _step_towards(self, fe, speed, dt, sign):
        ang = math.atan2(self.py - fe.y, self.px - fe.x)
        fe.x += math.cos(ang) * speed * dt * sign
        fe.y += math.sin(ang) * speed * dt * sign

    def _perform(self, fe):
        e = fe.enemy
        color = ELEMENT_COLORS.get(e.damage_type, (220, 220, 220))
        if fe.action == "melee":
            reach = e.attack_range + PLAYER_RADIUS + fe.radius * 0.5 + 12
            if _dist(self.px, self.py, fe.x, fe.y) <= reach:
                self._damage_player(fe)
            self.emit("fx", "enemy_slash", fe.x, fe.y, reach, color)
        elif fe.action == "ranged":
            ang = math.atan2(self.py - fe.y, self.px - fe.x)
            self.projectiles.append(Projectile(fe.x, fe.y, ang, 330, 2.2, fe, 1.0, color, radius=9))
        elif fe.action == "slam":
            self.emit("fx", "nova", fe.x, fe.y, 150, color)
            if _dist(self.px, self.py, fe.x, fe.y) <= 150 + PLAYER_RADIUS:
                self._damage_player(fe, 1.4)
        elif fe.action == "volley":
            base = math.atan2(self.py - fe.y, self.px - fe.x)
            count = 5 if e.phase >= 2 else 3
            for i in range(count):
                ang = base + (i - (count - 1) / 2) * 0.22
                self.projectiles.append(Projectile(fe.x, fe.y, ang, 360, 2.5, fe, 0.8, color, radius=11))
        elif fe.action == "nova":
            for _ in range(3 if e.phase < 3 else 5):
                ox, oy = self.rng.uniform(-90, 90), self.rng.uniform(-90, 90)
                self.hazards.append(Hazard(self.px + ox, self.py + oy, 85, 1.0, fe, 1.2, color))
        elif fe.action == "summon":
            self.emit("summon", fe)
        self.emit("sfx", "boss_hit" if e.is_boss else "attack")

    def _boss_choose(self, fe, d):
        e = fe.enemy
        options = ["slam", "volley"] if e.phase == 1 else ["slam", "volley", "nova"]
        if e.phase >= 3:
            options.append("summon" if fe.pattern % 4 == 3 else "nova")
        if d < 170:
            action = "slam" if fe.pattern % 2 == 0 else options[fe.pattern % len(options)]
        else:
            action = options[fe.pattern % len(options)]
            if action == "slam":
                action = "volley"
        fe.pattern += 1
        fe.action = action
        fe.state = "windup"
        fe.windup_total = fe.timer = {"slam": 0.8, "volley": 0.6, "nova": 0.5, "summon": 0.9}[action]
        fe.cooldown = max(0.9, 2.2 - 0.35 * (e.phase - 1))

    def _update_projectiles(self, dt):
        keep = []
        for p in self.projectiles:
            p.x += p.vx * dt
            p.y += p.vy * dt
            p.life -= dt
            alive = p.life > 0 and 0 <= p.x <= self.width and 0 <= p.y <= self.height
            if alive and any(_dist(p.x, p.y, ob.x, ob.y) < ob.r for ob in self.obstacles):
                alive = False
            if alive and p.owner == "player":
                for fe in self.enemies:
                    if fe.alive and id(fe) not in p.hit_ids and _dist(p.x, p.y, fe.x, fe.y) <= fe.radius + p.radius:
                        p.hit_ids.add(id(fe))
                        self._damage_enemy(fe, p.damage_info)
                        if p.aoe:
                            self._hit_circle(p.x, p.y, p.aoe, p.damage_info, exclude=fe)
                            self.emit("fx", "nova", p.x, p.y, p.aoe, p.color)
                        alive = False
                        break
            elif alive and not self.player_dead and _dist(p.x, p.y, self.px, self.py) <= PLAYER_RADIUS + p.radius:
                if isinstance(p.owner, FieldEnemy):
                    self._damage_player(p.owner, p.damage_info)
                alive = False
            if alive:
                keep.append(p)
            elif p.owner == "player" and p.aoe and p.life <= 0:
                # skill projectiles explode at max range too
                self._hit_circle(p.x, p.y, p.aoe, p.damage_info)
                self.emit("fx", "nova", p.x, p.y, p.aoe, p.color)
        self.projectiles = keep

    def _update_hazards(self, dt):
        keep = []
        for h in self.hazards:
            h.delay -= dt
            if h.delay <= 0:
                self.emit("fx", "nova", h.x, h.y, h.radius, h.color)
                if _dist(self.px, self.py, h.x, h.y) <= h.radius + PLAYER_RADIUS * 0.5:
                    self._damage_player(h.owner, h.multiplier)
            else:
                keep.append(h)
        self.hazards = keep

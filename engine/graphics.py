import math
import random
import pygame
from config import COLOR_GOLD


class Particle:
    __slots__ = ("x", "y", "vx", "vy", "color", "life", "max_life", "size", "gravity")

    def __init__(self, x, y, vx, vy, color, life, size=3, gravity=0.0):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.life = life
        self.max_life = life
        self.size = size
        self.gravity = gravity

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += self.gravity * dt
        self.life -= dt
        return self.life > 0

    def draw(self, surface, offset=(0, 0)):
        k = self.life / self.max_life
        size = max(1, int(self.size * k + 0.5))
        # Fade towards the dark background instead of allocating an alpha surface per particle.
        col = (int(self.color[0] * k + 18 * (1 - k)), int(self.color[1] * k + 16 * (1 - k)), int(self.color[2] * k + 22 * (1 - k)))
        pygame.draw.circle(surface, col, (int(self.x - offset[0]), int(self.y - offset[1])), size)


class ParticleSystem:
    """Lightweight particle system; density is scaled by the graphics quality setting."""

    def __init__(self):
        self.particles = []
        self.density = 0.5
        self.max_particles = 300

    def set_quality(self, density, max_particles):
        self.density = density
        self.max_particles = max_particles
        if len(self.particles) > max_particles:
            self.particles = self.particles[-max_particles:]

    def emit(self, x, y, color, count=8, speed=60, life=0.6, size=3, gravity=0.0, spread=math.tau, direction=0.0):
        count = int(round(count * self.density))
        room = self.max_particles - len(self.particles)
        for _ in range(max(0, min(count, room))):
            angle = direction + random.uniform(-spread / 2, spread / 2)
            sp = random.uniform(speed * 0.5, speed * 1.5)
            self.particles.append(Particle(x, y, math.cos(angle) * sp, math.sin(angle) * sp, color, life, size, gravity))

    def emit_line(self, x1, y1, x2, y2, color, count=12, life=0.5, size=2):
        count = int(round(count * self.density))
        room = self.max_particles - len(self.particles)
        for _ in range(max(0, min(count, room))):
            t = random.random()
            self.particles.append(Particle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t,
                                           random.uniform(-30, 30), random.uniform(-30, 30), color, life, size))

    def update(self, dt):
        self.particles = [p for p in self.particles if p.update(dt)]

    def draw(self, surface, offset=(0, 0)):
        for p in self.particles:
            p.draw(surface, offset)

    def clear(self):
        self.particles = []


class DamageNumber:
    def __init__(self, x, y, text, color, life=1.2, float_speed=60):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.life = life
        self.max_life = life
        self.float_speed = float_speed
        self.vx = random.uniform(-15, 15)
        self.vy = -float_speed

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += 20 * dt  # slight gravity
        self.life -= dt
        return self.life > 0

    def draw(self, surface, font, offset=(0, 0)):
        alpha = int(255 * (self.life / self.max_life))
        surf = font.render(self.text, True, self.color)
        surf.set_alpha(alpha)
        rect = surf.get_rect(center=(int(self.x - offset[0]), int(self.y - offset[1])))
        surface.blit(surf, rect)


class FloatingText:
    def __init__(self, x, y, text, color, life=1.5):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.life = life
        self.max_life = life

    def update(self, dt):
        self.y -= 40 * dt
        self.life -= dt
        return self.life > 0

    def draw(self, surface, font):
        alpha = int(255 * (self.life / self.max_life))
        surf = font.render(self.text, True, self.color)
        surf.set_alpha(alpha)
        rect = surf.get_rect(center=(int(self.x), int(self.y)))
        surface.blit(surf, rect)


class SpriteGenerator:
    """Procedural sprite generator for characters, monsters, weapons and icons.

    Sprites are cached because generating them every frame is expensive.
    """

    _cache = {}

    ENEMY_COLORS = {
        "goblin": (90, 150, 70), "skeleton": (210, 205, 190), "wolf": (120, 110, 100),
        "bandit": (150, 100, 70), "shadow": (90, 60, 140), "golem": (130, 120, 110),
        "scorpion": (190, 140, 60), "wraith": (140, 160, 200), "cultist": (140, 30, 40),
        "drake": (200, 70, 40), "knight": (90, 90, 110),
    }

    @classmethod
    def enemy_sprite(cls, enemy_type, size=56, boss=False):
        key = ("enemy", enemy_type, size, boss)
        if key in cls._cache:
            return cls._cache[key]
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        color = cls.ENEMY_COLORS.get(enemy_type, (160, 60, 60))
        dark = tuple(max(0, c - 70) for c in color)
        cx, _cy = size // 2, size // 2
        if enemy_type in ("wolf", "scorpion", "drake"):
            pygame.draw.ellipse(surf, color, (size * 0.12, size * 0.35, size * 0.76, size * 0.42))
            pygame.draw.circle(surf, color, (int(size * 0.78), int(size * 0.38)), size // 6)
            for lx in (0.25, 0.4, 0.6, 0.72):
                pygame.draw.line(surf, dark, (int(size * lx), int(size * 0.7)), (int(size * lx), int(size * 0.9)), 3)
        else:
            pygame.draw.polygon(surf, color, [(cx, int(size * 0.18)), (int(size * 0.82), int(size * 0.88)), (int(size * 0.18), int(size * 0.88))])
            pygame.draw.circle(surf, color, (cx, int(size * 0.3)), size // 6)
        pygame.draw.circle(surf, (255, 60, 40) if not boss else (255, 200, 40), (cx + size // 10, int(size * 0.3)), max(2, size // 18))
        pygame.draw.circle(surf, (255, 60, 40) if not boss else (255, 200, 40), (cx - size // 10, int(size * 0.3)), max(2, size // 18))
        if boss:
            pygame.draw.polygon(surf, COLOR_GOLD, [(cx - size // 5, size // 8), (cx, 0), (cx + size // 5, size // 8)])
        cls._cache[key] = surf
        return surf

    @classmethod
    def character_sprite(cls, class_name, size=64):
        key = ("char", class_name, size)
        if key in cls._cache:
            return cls._cache[key]
        cls._cache[key] = cls._character_sprite(class_name, size)
        return cls._cache[key]

    @staticmethod
    def _character_sprite(class_name, size=64):
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        cx, cy = size // 2, size // 2
        colors = {
            "Warrior": (200, 80, 80),
            "Knight": (100, 120, 180),
            "Assassin": (60, 60, 80),
            "Mage": (160, 80, 220),
            "Necromancer": (80, 40, 100),
            "Summoner": (140, 120, 200),
            "Ranger": (80, 140, 60),
            "Paladin": (220, 200, 100),
            "Berserker": (180, 50, 40),
            "Spellblade": (120, 100, 200),
            "Shadow Hunter": (90, 60, 120),
            "Arcane Sovereign": (200, 100, 255),
        }
        color = colors.get(class_name, (150, 150, 150))
        # Body
        pygame.draw.circle(surf, color, (cx, cy), size // 3)
        # Head
        pygame.draw.circle(surf, (240, 210, 180), (cx, cy - size // 4), size // 5)
        # Weapon hint (a line)
        pygame.draw.line(surf, COLOR_GOLD, (cx + size // 4, cy - size // 6), (cx + size // 2, cy - size // 3), 4)
        # Outline
        pygame.draw.circle(surf, (40, 30, 50), (cx, cy), size // 3, width=2)
        pygame.draw.circle(surf, (40, 30, 50), (cx, cy - size // 4), size // 5, width=2)
        return surf

    @staticmethod
    def icon(item_type, size=32, rarity="Common"):
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        color_map = {
            "sword": COLOR_GOLD,
            "dagger": (200, 200, 200),
            "staff": (160, 80, 220),
            "bow": (120, 90, 50),
            "shield": (100, 120, 180),
            "armor": (140, 130, 120),
            "accessory": (220, 180, 80),
            "artifact": (200, 60, 220),
            "rune": (100, 255, 255),
        }
        color = color_map.get(item_type, (180, 180, 180))
        rarity_color = {
            "Common": (180, 180, 180), "Uncommon": (80, 200, 80), "Rare": (60, 140, 255),
            "Epic": (180, 60, 255), "Legendary": (255, 180, 40), "Mythic": (255, 40, 100),
            "Divine": (255, 240, 60), "Ancient": (100, 255, 255),
        }.get(rarity, (180, 180, 180))
        cx, cy = size // 2, size // 2
        if item_type == "sword":
            pygame.draw.rect(surf, color, (cx - 2, cy - size // 3, 4, size * 2 // 3))
            pygame.draw.polygon(surf, color, [(cx - 4, cy - size // 3), (cx + 8, cy - size // 2 - 2), (cx + 12, cy - size // 3)])
        elif item_type == "staff":
            pygame.draw.line(surf, color, (cx, cy + size // 3), (cx, cy - size // 3), 4)
            pygame.draw.circle(surf, color, (cx, cy - size // 3), size // 4)
        elif item_type == "bow":
            pygame.draw.arc(surf, color, (cx - size // 3, cy - size // 3, size * 2 // 3, size * 2 // 3), -0.6, 0.6, 4)
        elif item_type == "shield":
            pygame.draw.circle(surf, color, (cx, cy), size // 3)
            pygame.draw.line(surf, color, (cx, cy - size // 3), (cx, cy + size // 3), 3)
        elif item_type == "armor":
            pygame.draw.rect(surf, color, (cx - size // 3, cy - size // 4, size * 2 // 3, size // 2), border_radius=4)
        else:
            pygame.draw.circle(surf, color, (cx, cy), size // 3)
        # rarity border
        pygame.draw.circle(surf, rarity_color, (cx, cy), size // 2 - 1, width=2)
        return surf

    @staticmethod
    def skill_icon(skill_type, size=32):
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        cx, cy = size // 2, size // 2
        color = COLOR_GOLD if skill_type == "active" else (120, 200, 120)
        pygame.draw.circle(surf, color, (cx, cy), size // 3)
        pygame.draw.circle(surf, (20, 18, 26), (cx, cy), size // 3, width=2)
        # symbol
        if skill_type == "active":
            pygame.draw.polygon(surf, (20, 18, 26), [(cx, cy - 6), (cx - 6, cy + 6), (cx + 6, cy + 6)])
        else:
            pygame.draw.circle(surf, (20, 18, 26), (cx, cy), 4)
        return surf


# Global instances
particle_system = ParticleSystem()
sprite_generator = SpriteGenerator()

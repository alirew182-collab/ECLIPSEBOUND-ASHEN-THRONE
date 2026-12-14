import pygame
import random
import os
from ui.screens.base_screen import BaseScreen
from config import (
    COLOR_BG, COLOR_PANEL, COLOR_GOLD, COLOR_TEXT, COLOR_TEXT_DIM,
    COLOR_HEALTH, COLOR_MANA, COLOR_STAMINA, COLOR_BORDER, STATE_MENU,
    STATE_PAUSE, STATE_DIALOGUE, STATE_INVENTORY, STATE_CHARACTER_SCREEN,
    STATE_SKILL_TREE, STATE_QUEST_LOG, STATE_WORLD_MAP, STATE_SETTINGS,
    STATE_SAVE_LOAD, STATE_BOSS_SCREEN, TILE_SIZE,
    STATE_SECRET_JOURNAL, STATE_ENDINGS, STATE_NG_PLUS,
    GRAPHICS_QUALITY, DEFAULT_GRAPHICS_QUALITY
)
from combat.combat_engine import CombatEngine
from characters.enemy import Enemy
from characters.boss import Boss
from engine.graphics import particle_system, sprite_generator, DamageNumber, FloatingText
from localization.localization_manager import t


class GameScreen(BaseScreen):
    """Main gameplay screen: real-time exploration + combat."""

    def __init__(self, game):
        super().__init__(game)
        self.camera_x = 0
        self.camera_y = 0
        self.enemy = None
        self.combat_engine = CombatEngine()
        self.combat_active = False
        self.combat_log = []
        self.message_timer = 0
        self.current_message = ""
        self.font_small = None
        self.font_ui = None
        # World / exploration
        self.map_offset_x = 0
        self.map_offset_y = 0
        self.region_surface = None
        self.show_map_overlay = False
        # Auto-save timer
        self.autosave_timer = 0.0
        self.autosave_interval = 300.0  # 5 minutes
        # Visuals
        self.damage_numbers = []
        self.hit_flash = 0.0
        self.player_sprite = None
        self.enemy_sprite = None
        # Graphics quality
        self.graphics_quality = DEFAULT_GRAPHICS_QUALITY

    def _get_particle_count(self, base_count):
        """Get particle count based on graphics quality setting."""
        if not hasattr(self.game, 'save_manager'):
            return base_count
        quality = self.game.save_manager.get_setting("graphics_quality", DEFAULT_GRAPHICS_QUALITY)
        quality_config = GRAPHICS_QUALITY.get(quality, GRAPHICS_QUALITY[DEFAULT_GRAPHICS_QUALITY])
        max_particles = quality_config.get("particles", 100)
        # Scale down particle count based on quality
        scale = max_particles / 400.0  # ultra = 400 is base
        return max(1, int(base_count * scale))

    def on_enter(self):
        self.font_small = self.ui.get_font(18)
        self.font_ui = self.ui.get_font(16)
        if self.game.player is None:
            from characters.player import Player
            self.game.player = Player("Hero", "Warrior")
        # Sprites
        self.player_sprite = sprite_generator.character_sprite(self.player.class_name, size=64)
        self._build_region_view()
        self._autosave_check()
        # Background music
        self.game.sound_manager.play_music("town")

    def _build_region_view(self):
        """Build a visual representation of the current region for exploration."""
        if self.world_manager is None:
            return
        region = self.world_manager.get_current_region()
        if region is None:
            return
        if not region:
            return
        # Create a surface representing the region (procedural, based on biome)
        cols = 40
        rows = 30
        tile = TILE_SIZE
        surf = pygame.Surface((cols * tile, rows * tile))
        biome = region.biome
        base_colors = {
            "urban": (40, 38, 50),
            "forest": (20, 50, 30),
            "desert": (90, 70, 30),
            "mountain": (60, 55, 65),
            "ruins": (50, 45, 45),
            "dungeon": (30, 25, 35),
            "plains": (60, 70, 40),
        }
        base = base_colors.get(biome, (50, 50, 60))
        surf.fill(base)
        # Draw some decorative tiles (trees/rocks/buildings)
        random.seed(region.level_range[0] * 100 + region.level_range[1])
        for _ in range(60):
            rx = random.randint(0, cols - 1) * tile
            ry = random.randint(0, rows - 1) * tile
            rw = random.randint(tile, tile * 2)
            rh = random.randint(tile, tile * 2)
            if biome == "forest":
                col = (30, 70, 40)
            elif biome == "desert":
                col = (110, 90, 40)
            elif biome == "mountain":
                col = (80, 75, 85)
            elif biome == "ruins":
                col = (70, 60, 60)
            elif biome == "dungeon":
                col = (40, 35, 45)
            else:
                col = (70, 90, 60)
            pygame.draw.rect(surf, col, (rx, ry, rw, rh), border_radius=4)
        self.region_surface = surf

    def _spawn_enemy(self, level=None):
        region = self.world_manager.get_current_region() if self.world_manager else None
        if level is None and region:
            lo, hi = region.level_range
            level = random.randint(lo, hi)
        else:
            level = level or 1
        enemy_types = ["goblin", "skeleton", "wolf", "bandit", "shadow"]
        etype = random.choice(enemy_types)
        enemy_names = {
            "goblin": "Goblin Rogue",
            "skeleton": "Skeleton Warrior",
            "wolf": "Forest Wolf",
            "bandit": "Bandit",
            "shadow": "Shadow Wraith",
        }
        self.enemy = Enemy(f"enemy_{random.randint(1000,9999)}", enemy_names[etype], level=level, enemy_type=etype)
        self.enemy.stats.hp = int(40 + level * 18 + random.randint(0, 20))
        self.enemy_sprite = sprite_generator.character_sprite(etype.title(), size=64)
        self.combat_active = False
        self.combat_log = []

    def _start_boss(self):
        from ui.screens.boss_screen import BossScreen
        self.game.state_machine.states[STATE_BOSS_SCREEN] = BossScreen(self.game)
        self.game.change_state(STATE_BOSS_SCREEN)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game.push_state(STATE_PAUSE)
            elif event.key == pygame.K_m:
                self.show_map_overlay = not self.show_map_overlay
            elif event.key == pygame.K_i:
                self.game.push_state(STATE_INVENTORY)
            elif event.key == pygame.K_c:
                self.game.push_state(STATE_CHARACTER_SCREEN)
            elif event.key == pygame.K_k:
                self.game.push_state(STATE_SKILL_TREE)
            elif event.key == pygame.K_q:
                self.game.push_state(STATE_QUEST_LOG)
            elif event.key == pygame.K_w:
                self.game.push_state(STATE_WORLD_MAP)
            elif event.key == pygame.K_o:
                self.game.push_state(STATE_SETTINGS)
            elif event.key == pygame.K_s:
                self.game.save_slot(1, f"{t('ui.game.save_slot')} {int(self.game.playtime)//60}m")
                self._show_message(t("ui.game.save_message"))
            elif event.key == pygame.K_j:
                self.game.push_state(STATE_SECRET_JOURNAL)
            elif event.key == pygame.K_y:
                self.game.push_state(STATE_ENDINGS)
            elif event.key == pygame.K_n:
                if self.player.ngplus.playthrough_count > 0:
                    self.game.push_state(STATE_NG_PLUS)
                else:
                    self._show_message(t("ui.game.ng_plus_unavailable"))
            elif event.key == pygame.K_SPACE:
                self._player_attack()
            elif event.key == pygame.K_LSHIFT:
                self._player_dodge()
            elif event.key == pygame.K_LCTRL:
                self._player_block()
            elif event.key == pygame.K_r:
                self._spawn_enemy()
            elif event.key == pygame.K_b:
                self._start_boss()
            elif event.key == pygame.K_t and self.player and self.player.quest_system:
                # Talk to nearest NPC (mock)
                self._talk_npc()
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            if mx < 400 and my < 100:
                self._player_attack()

    def _talk_npc(self):
        region = self.world_manager.get_current_region() if self.world_manager else None
        npcs = region.npcs if region else []
        if npcs:
            npc = npcs[0]
            self.game.current_npc = npc
            self.game.push_state(STATE_DIALOGUE)

    def _player_attack(self):
        if not self.enemy:
            self._spawn_enemy()
            return
        if self.enemy.is_dead():
            self._show_message(t("ui.game.enemy_dead"))
            return
        if not self.combat_active:
            self.combat_engine.start_combat(self.player, self.enemy)
            self.combat_active = True
        # Dodge check (enemy dodges player)
        if self.combat_engine.player_dodge(self.player):
            self._show_message(t("ui.combat.dodged_enemy", enemy=self.enemy.name))
            self.combat_engine.combo.reset()
            return
        dead, dmg, crit, result = self.combat_engine.player_attack(self.player, self.enemy)
        self.combat_log = self.combat_engine.log
        # Visual feedback
        sw, sh = self.game.screen.get_width(), self.game.screen.get_height()
        ex = sw // 2 + 160
        ey = sh // 2
        if result == "dodged":
            particle_system.emit(ex, ey, (200, 200, 200), count=self._get_particle_count(10), speed=80, life=0.5)
            self.game.sound_manager.play_sfx("dodge")
            self._show_message(t("ui.combat.dodged_enemy", enemy=self.enemy.name))
        elif crit:
            particle_system.emit(ex, ey, COLOR_GOLD, count=self._get_particle_count(18), speed=100, life=0.8)
            self.damage_numbers.append(DamageNumber(ex, ey - 20, f"{dmg}!", COLOR_GOLD))
            self.game.sound_manager.play_sfx("crit")
            self._show_message(t("ui.combat.crit", damage=dmg))
        else:
            particle_system.emit(ex, ey, COLOR_HEALTH, count=self._get_particle_count(12), speed=90, life=0.6)
            self.damage_numbers.append(DamageNumber(ex, ey - 20, str(dmg), COLOR_TEXT))
            self.game.sound_manager.play_sfx("attack")
            self._show_message(t("ui.combat.hit", damage=dmg))
        self.hit_flash = 0.25
        if dead:
            self.player.add_xp(50)
            self.player.gold += 20
            self.combat_active = False
            self.game.sound_manager.play_sfx("quest_complete")
            # Update quest kill objectives
            if self.quest_system and self.quest_system.quest_log:
                for q in self.quest_system.quest_log.get_active():
                    for obj in q.objectives:
                        if obj.obj_type == "kill" and obj.target.lower() in self.enemy.enemy_type.lower():
                            obj.update(1)
                            if obj.completed:
                                self._show_message(t("ui.game.quest_objective_complete", description=obj.description))
            # Check if any active quest fully completed
            if self.quest_system and self.quest_system.quest_log:
                for qid, q in list(self.quest_system.quest_log.active_quests.items()):
                    if q.is_completed() and q.status == "active":
                        self.quest_system.quest_log.complete_quest(qid, self.player)
                        self._show_message(t("ui.game.quest_complete", name=q.name))
            self._check_achievements()
        else:
            self._enemy_turn()

    def _player_dodge(self):
        self._show_message(t("ui.game.player_dodge"))
        self.combat_engine.combo.reset()

    def _player_block(self):
        block = self.combat_engine.player_block(self.player)
        self._show_message(t("ui.combat.block", reduction=int((1-block)*100)))

    def _enemy_turn(self):
        dead, dmg, crit, result = self.combat_engine.enemy_attack(self.enemy, self.player)
        self.combat_log = self.combat_engine.log
        sw, sh = self.game.screen.get_width(), self.game.screen.get_height()
        px = sw // 2
        py = sh // 2
        if result == "dodged":
            particle_system.emit(px, py, (200, 200, 200), count=self._get_particle_count(10), speed=80, life=0.5)
            self.game.sound_manager.play_sfx("dodge")
            self._show_message(t("ui.combat.dodged_player", enemy=self.enemy.name))
        elif result == "blocked":
            particle_system.emit(px, py, COLOR_GOLD, count=self._get_particle_count(12), speed=70, life=0.5)
            self.game.sound_manager.play_sfx("block")
            self.damage_numbers.append(DamageNumber(px, py - 20, t("ui.combat.block_label"), COLOR_GOLD))
            self._show_message(t("ui.combat.blocked", damage=dmg))
        else:
            particle_system.emit(px, py, COLOR_HEALTH, count=self._get_particle_count(14), speed=90, life=0.6)
            self.damage_numbers.append(DamageNumber(px, py - 20, str(dmg), COLOR_HEALTH))
            self.game.sound_manager.play_sfx("damage_taken")
        self.hit_flash = 0.25
        if crit:
            self._show_message(t("ui.combat.enemy_crit", damage=dmg))
        elif dead:
            self._show_message(t("ui.game.player_defeated"))
            self.player.stats.hp = 1
        else:
            self._show_message(t("ui.combat.enemy_attack", damage=dmg))

    def _show_message(self, text):
        self.current_message = text
        self.message_timer = 3.0

    def _check_achievements(self):
        self.player.achievements.unlock("first_blood", self.player)
        self.player.achievements.unlock("veteran", self.player)

    def _autosave_check(self):
        self.autosave_timer += self.game.dt if hasattr(self.game, 'dt') else 0
        if self.autosave_timer >= self.autosave_interval and self.player:
            self.game.save_slot(1, f"{t('ui.game.auto_save_slot')} {int(self.game.playtime)//60}m")
            self.autosave_timer = 0.0

    def update(self, dt):
        self.combat_engine.update(dt)
        particle_system.update(dt)
        self.damage_numbers = [dn for dn in self.damage_numbers if dn.update(dt)]
        if self.hit_flash > 0:
            self.hit_flash -= dt
        if self.message_timer > 0:
            self.message_timer -= dt
        if self.player:
            self._autosave_check()
        keys = pygame.key.get_pressed()
        speed = 160 * dt
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.camera_x -= speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.camera_x += speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.camera_y -= speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.camera_y += speed

    def draw(self, surface):
        surface.fill((20, 18, 26))

        # Region background
        if self.region_surface:
            rw, rh = self.region_surface.get_size()
            sw, sh = surface.get_size()
            # Draw tiled region with camera
            for gy in range(0, sh, rh):
                for gx in range(0, sw, rw):
                    surface.blit(self.region_surface, (gx - int(self.camera_x) % rw, gy - int(self.camera_y) % rh))

        # Hit flash overlay
        if self.hit_flash > 0:
            flash = pygame.Surface((sw, sh), pygame.SRCALPHA)
            flash.fill((255, 80, 80, int(60 * self.hit_flash)))
            surface.blit(flash, (0, 0))

        # Player sprite (center)
        if self.player_sprite:
            rect = self.player_sprite.get_rect(center=(sw // 2, sh // 2))
            surface.blit(self.player_sprite, rect)
        pygame.draw.circle(surface, COLOR_GOLD, (sw // 2, sh // 2), 12, width=2)

        # Enemy sprite if in combat
        if self.enemy and not self.enemy.is_dead():
            ex = sw // 2 + 160
            ey = sh // 2
            if self.enemy_sprite:
                erect = self.enemy_sprite.get_rect(center=(int(ex), int(ey)))
                surface.blit(self.enemy_sprite, erect)
            pygame.draw.circle(surface, COLOR_HEALTH, (int(ex), int(ey)), 16, width=2)
            hp_pct = self.enemy.stats.hp / self.enemy.stats.max_hp() if self.enemy.stats.max_hp() > 0 else 0
            bar_w = 90
            bx = ex - bar_w // 2
            pygame.draw.rect(surface, (50, 30, 30), (bx, ey - 42, bar_w, 8))
            pygame.draw.rect(surface, COLOR_HEALTH, (bx, ey - 42, int(bar_w * hp_pct), 8))
            self.ui.draw_text(surface, self.enemy.name, ex, ey - 52, size=16, color=COLOR_HEALTH, center=True)

        # Particles
        particle_system.draw(surface)

        # Damage numbers
        dmg_font = self.ui.get_font(20)
        for dn in self.damage_numbers:
            dn.draw(surface, dmg_font)

        # UI Panel left - player stats
        self.ui.draw_panel(surface, 20, 20, 340, 340)
        self.ui.draw_text(surface, t("ui.game.player", name=self.player.name), 35, 35, size=22, color=COLOR_GOLD)
        self.ui.draw_text(surface, t("ui.game.class", class_name=self.player.class_name), 35, 62, size=17, color=COLOR_TEXT_DIM)
        self.ui.draw_text(surface, t("ui.game.level", level=self.player.stats.level), 35, 85, size=17, color=COLOR_TEXT)
        # HP bar
        hp_pct = self.player.stats.hp / self.player.stats.max_hp() if self.player.stats.max_hp() > 0 else 0
        self.ui.draw_text(surface, t("ui.game.hp", current=self.player.stats.hp, max=self.player.stats.max_hp()), 35, 148, size=14, color=COLOR_TEXT)
        pygame.draw.rect(surface, (50, 30, 30), (35, 130, 300, 14))
        pygame.draw.rect(surface, COLOR_HEALTH, (35, 130, int(300 * hp_pct), 14))
        self.ui.draw_text(surface, "HP", 35, 112, size=15, color=COLOR_HEALTH)
        # MP bar
        mp_pct = self.player.stats.mp / self.player.stats.max_mp() if self.player.stats.max_mp() > 0 else 0
        self.ui.draw_text(surface, t("ui.game.mp", current=self.player.stats.mp, max=self.player.stats.max_mp()), 35, 206, size=14, color=COLOR_TEXT)
        pygame.draw.rect(surface, (30, 40, 70), (35, 188, 300, 14))
        pygame.draw.rect(surface, COLOR_MANA, (35, 188, int(300 * mp_pct), 14))
        self.ui.draw_text(surface, "MP", 35, 170, size=15, color=(100, 150, 255))
        # Stamina bar
        st_pct = self.player.stats.stamina / self.player.stats.max_stamina() if self.player.stats.max_stamina() > 0 else 0
        self.ui.draw_text(surface, t("ui.game.stamina", current=int(self.player.stats.stamina), max=self.player.stats.max_stamina()), 35, 260, size=14, color=COLOR_TEXT)
        pygame.draw.rect(surface, (40, 60, 30), (35, 242, 300, 14))
        pygame.draw.rect(surface, COLOR_STAMINA, (35, 242, int(300 * st_pct), 14))
        self.ui.draw_text(surface, t("ui.game.stamina_label"), 35, 224, size=15, color=COLOR_STAMINA)
        self.ui.draw_text(surface, f"{t('attributes.STR', 'STR')} {self.player.attributes.STR}  {t('attributes.AGI', 'AGI')} {self.player.attributes.AGI}  {t('attributes.VIT', 'VIT')} {self.player.attributes.VIT}", 35, 284, size=14, color=COLOR_TEXT_DIM)
        self.ui.draw_text(surface, f"{t('attributes.INT', 'INT')} {self.player.attributes.INT}  {t('attributes.WIS', 'WIS')} {self.player.attributes.WIS}  {t('attributes.LUCK', 'LUCK')} {self.player.attributes.LUCK}", 35, 302, size=14, color=COLOR_TEXT_DIM)
        self.ui.draw_text(surface, t("ui.game.skill_points", points=self.player.skill_points) + "  " + t("ui.game.attribute_points", points=self.player.attribute_points), 35, 326, size=15, color=COLOR_GOLD)
        self.ui.draw_text(surface, t("ui.game.gold", gold=self.player.gold), 35, 350, size=15, color=(212, 175, 55))

        # Region info top right
        region = self.world_manager.get_current_region() if self.world_manager else None
        if region:
            self.ui.draw_panel(surface, sw - 320, 20, 300, 100)
            self.ui.draw_text(surface, t("ui.game.region", name=region.name), sw - 305, 35, size=19, color=COLOR_GOLD)
            self.ui.draw_text(surface, t("ui.game.region_info", type=region.type, biome=region.biome, min=region.level_range[0], max=region.level_range[1]), sw - 305, 58, size=14, color=COLOR_TEXT_DIM)
            self.ui.draw_text(surface, t("ui.game.discovered", status="Yes" if region.discovered else "No"), sw - 305, 78, size=14, color=COLOR_TEXT_DIM)
            self.ui.draw_text(surface, t("ui.game.visited", status="Yes" if region.visited else "No"), sw - 305, 96, size=14, color=COLOR_TEXT_DIM)

        # Combat / enemy panel right
        self.ui.draw_panel(surface, sw - 360, 140, 340, 260)
        if self.enemy:
            self.ui.draw_text(surface, t("ui.game.enemy", name=self.enemy.name), sw - 345, 155, size=20, color=COLOR_HEALTH)
            self.ui.draw_text(surface, t("ui.game.enemy_level", level=self.enemy.level), sw - 345, 180, size=16, color=COLOR_TEXT)
            hp_pct = self.enemy.stats.hp / self.enemy.stats.max_hp() if self.enemy.stats.max_hp() > 0 else 0
            bar_w = 300
            pygame.draw.rect(surface, (50, 30, 30), (sw - 345, 202, bar_w, 18))
            pygame.draw.rect(surface, COLOR_HEALTH, (sw - 345, 202, int(bar_w * hp_pct), 18))
            self.ui.draw_text(surface, t("ui.game.enemy_hp", current=self.enemy.stats.hp, max=self.enemy.stats.max_hp()), sw - 345, 224, size=15, color=COLOR_TEXT)
            self.ui.draw_text(surface, t("ui.game.enemy_type", type=self.enemy.enemy_type), sw - 345, 246, size=14, color=COLOR_TEXT_DIM)
        else:
            self.ui.draw_text(surface, t("ui.game.no_enemy"), sw - 345, 155, size=17, color=COLOR_TEXT_DIM)

        # Combat log
        self.ui.draw_text(surface, t("ui.game.combat_log"), 35, 385, size=16, color=COLOR_TEXT_DIM)
        log_y = 408
        for entry in self.combat_engine.log[-7:]:
            self.ui.draw_text(surface, entry, 40, log_y, size=13, color=COLOR_TEXT_DIM)
            log_y += 16

        # Controls hint
        self.ui.draw_text(surface, t("ui.game.controls"), 20, sh - 36, size=14, color=COLOR_TEXT_DIM)
        self.ui.draw_text(surface, t("ui.game.controls2"), 20, sh - 20, size=14, color=COLOR_TEXT_DIM)
        self.ui.draw_text(surface, t("ui.game.controls3"), 20, sh - 4, size=14, color=COLOR_TEXT_DIM)

        # Combat message
        if self.message_timer > 0 and self.current_message:
            msg_surf = self.font_small.render(self.current_message, True, COLOR_GOLD)
            surface.blit(msg_surf, (20, sh - 80))

        # Map overlay
        if self.show_map_overlay:
            self._draw_map_overlay(surface)

    def _draw_map_overlay(self, surface):
        sw, sh = surface.get_size()
        overlay = pygame.Surface((sw, sh), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))
        mw, mh = 420, 320
        mx, my = (sw - mw) // 2, (sh - mh) // 2
        self.ui.draw_panel(surface, mx, my, mw, mh)
        self.ui.draw_text(surface, t("ui.world_map.title"), mx + 15, my + 15, size=20, color=COLOR_GOLD)
        region = self.world_manager.get_current_region() if self.world_manager else None
        if region:
            self.ui.draw_text(surface, region.name, mx + 15, my + 45, size=16, color=COLOR_TEXT)
            self.ui.draw_text(surface, t("ui.game.region_info", type=region.type, biome=region.biome, min=region.level_range[0], max=region.level_range[1]), mx + 15, my + 66, size=14, color=COLOR_TEXT_DIM)
            # Draw mini region
            tile_sz = 10
            cols = 20
            rows = 16
            ox = mx + 15
            oy = my + 100
            random.seed(region.level_range[0] * 100 + region.level_range[1])
            for r in range(rows):
                for c in range(cols):
                    val = random.random()
                    if val < 0.25:
                        col = (60, 90, 60) if region.biome == "forest" else (70, 60, 60)
                        pygame.draw.rect(surface, col, (ox + c * tile_sz, oy + r * tile_sz, tile_sz - 1, tile_sz - 1))
            # player dot
            pygame.draw.circle(surface, COLOR_GOLD, (ox + cols * tile_sz // 2, oy + rows * tile_sz // 2), 4)
        self.ui.draw_text(surface, t("ui.world_map.controls").split("\n")[0], mx + 15, my + mh - 30, size=14, color=COLOR_TEXT_DIM)

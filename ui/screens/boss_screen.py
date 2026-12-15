"""Arena screen: boss fights (with phases) and the Tower of Trials."""

import random

import pygame

from config import (
    COLOR_GOLD, COLOR_HEALTH, COLOR_TEXT, COLOR_TEXT_DIM, LOGICAL_HEIGHT, LOGICAL_WIDTH, STATE_ENDINGS, STATE_PAUSE,
)
from characters.enemy import Enemy
from engine import session
from localization.localization_manager import t
from progression.class_evolution import TOWER_FLOORS
from story import director
from ui.field_view import FieldInput, draw_hud
from ui.screens.base_screen import BaseScreen
from ui.ui_manager import MenuList
from ui.side_view import SideView
from world.side_field import SideBattlefield, build_level

ARENA_W, ARENA_H = 1900, LOGICAL_HEIGHT  # wider than the screen: the camera follows the fight
RESULT_LOCK = 0.8  # seconds before the result screen accepts input, so a held attack key does not skip it


class BossScreen(BaseScreen):
    cinematic = True  # scene change: cross-fade in (see Game.render)
    def __init__(self, game):
        super().__init__(game)
        self.view = SideView(game)
        self.input = FieldInput(game)
        self.field = None
        self.mode = "boss"
        self.boss = None
        self.floor = 1
        self.waves = []
        self.wave_index = 0
        self.state = "fight"  # fight | won | dead | floor_done | tower_done
        self.timer = 0.0
        self.banner = ""
        self.banner_timer = 0.0
        self.menu = MenuList(game, [], LOGICAL_WIDTH // 2, 380, width=320, height=50)
        self.rng = random.Random()

    # ------------------------------------------------------------ setup
    def on_enter(self):
        request = self.game.arena_request or {"mode": "tower"}
        self.mode = request.get("mode", "boss")
        self.input.reset()
        self.game.in_arena = True
        if self.mode == "boss":
            self._setup_boss(request["boss_id"])
        else:
            self._setup_tower(request.get("floor") or self.player.tower.next_floor())

    def on_exit(self):
        self.game.in_arena = False
        self.game.arena_request = None

    def on_resume(self):
        self.input.reset()

    def _new_field(self, biome):
        self.field = SideBattlefield(self.player, ARENA_W, 900, rng=self.rng)
        build_level(self.field, 0, flat=True)  # a flat arena with two ledges
        self.field.place_player(ARENA_W * 0.3)
        region = self.world_manager.get_current_region()
        self.view.set_region(region.id if region and biome != "tower" else None, biome)
        self.view.set_field(self.field, biome)
        self.state = "fight"
        self.timer = 0.0
        self.reward_notes = []
        self.stats = {"time": 0.0, "damage": 0, "combo": 0, "potions": self.player.potions,
                      "gold": self.player.gold, "level": self.player.stats.level}
        self.result = None

    def _setup_boss(self, boss_id):
        region = self.world_manager.get_current_region()
        self._new_field(region.biome if region else "castle")
        self.boss = session.create_boss(self.player, boss_id)
        self.field.add_enemy(self.boss, ARENA_W * 0.72)
        self.view.prewarm(self.player, (), region.enemies if region else (), [self.boss.enemy_type])
        self.banner, self.banner_timer = self.boss.display_name, 2.5
        self.sound.play_music("boss")

    def _setup_tower(self, floor):
        self.floor = max(1, min(TOWER_FLOORS, floor))
        self._new_field("tower")
        self.boss = None
        self.waves = self.player.tower.floor_waves(self.floor)
        self.view.prewarm(self.player, (), sorted({etype for wave in self.waves for etype in wave}))
        self.wave_index = -1
        self._next_wave()
        self.banner, self.banner_timer = t("arena.floor", floor=self.floor, total=TOWER_FLOORS), 2.0
        self.sound.play_music("dungeon")

    def _next_wave(self):
        self.wave_index += 1
        if self.wave_index >= len(self.waves):
            return False
        level = self.player.tower.floor_enemy_level(self.floor)
        diff = session.difficulty_for(self.player)
        wave = self.waves[self.wave_index]
        for i, etype in enumerate(wave):
            elite = self.player.tower.is_boss_floor(self.floor) and i == 0
            enemy = Enemy.create(etype, level, elite=elite, difficulty=diff * (1.6 if elite else 1.0))
            x = ARENA_W * 0.55 + (i % 6) * (ARENA_W * 0.4) / 5
            y = None if i < 6 else 300
            self.field.add_enemy(enemy, x, y)
        if self.wave_index > 0:
            self.banner, self.banner_timer = t("arena.wave", wave=self.wave_index + 1, total=len(self.waves)), 1.5
        return True

    # ------------------------------------------------------------ results
    def _boss_won(self):
        self.state = "won"
        self.timer = RESULT_LOCK
        if self.boss.is_final:
            ending = director.choose_ending(self.player)
            profile = session.finish_playthrough(self.player, ending, self.game.playtime)
            self.game.save_manager.set_setting("ngplus_profile", profile)
            self.game.refresh_seen_endings()
            self.game.reached_ending = ending.ending_id
            self.game.save_slot(0)

    def _floor_cleared(self):
        ok, reward = self.player.tower.complete_floor(self.floor, self.player)
        if ok:
            self.game.toast(t("notify.floor_cleared", floor=self.floor, xp=reward["xp"], gold=reward["gold"]),
                            (120, 230, 140), 4.0)
            if self.floor % 5 == 0:  # the Tower gives back one memory of a past cycle every five floors
                for var in ("knowledge", "ancient_truth", "forgotten_memories"):
                    self.player.story_flags.add(var, 5)
                self.game.toast(t("notify.tower_memory", floor=self.floor), (200, 160, 255), 4.5)
        if self.quest_system:
            self.quest_system.notify(self.player, "tower", str(len(self.player.tower.completed_floors)))
        for text, color in session.progression_notes(self.player):
            self.game.toast(text, color, 3.5)
        self.sound.play_sfx("quest_complete")
        if self.floor >= TOWER_FLOORS:
            self.state = "tower_done"
            self.menu.set_items([(t("arena.leave"), "leave")])
        else:
            self.state = "floor_done"
            self.menu.set_items([(t("arena.next_floor", floor=self.floor + 1), "next"), (t("arena.leave"), "leave")])

    def _build_result(self):
        """Rows of real numbers from this fight, plus one hint after a defeat."""
        st, p = self.stats, self.player
        minutes, seconds = divmod(int(st["time"]), 60)
        rows = [(t("result.time"), f"{minutes}:{seconds:02d}"),
                (t("result.damage_taken"), str(st["damage"])),
                (t("result.best_combo"), str(st["combo"])),
                (t("result.potions_used"), str(max(0, st["potions"] - p.potions)))]
        hint = None
        if self.state != "won":
            if self.boss is not None:
                left = self.boss.stats.hp / max(1, self.boss.stats.max_hp())
                rows.append((t("result.boss_left"), f"{int(left * 100)}%"))
                rows.append((t("result.phase_reached"), str(self.boss.phase)))
            rows.append((t("result.gold_lost"), str(int(p.gold * 0.10))))  # the same 10% on_player_death takes
            if p.skill_points or p.attribute_points:
                hint = t("result.hint_points")
            elif st["potions"] > 0 and st["potions"] == p.potions:
                hint = t("result.hint_potion")
            else:
                hint = t("result.hint_gear")
        return {"rows": rows, "hint": hint, "notes": self.reward_notes[:6] if self.state == "won" else []}

    def _draw_result(self, surface):
        won = self.state == "won"
        self.dim(surface, 150 if won else 175)
        accent = COLOR_GOLD if won else (214, 74, 64)
        notes = self.result["notes"]
        panel = pygame.Rect(0, 0, 520, 140 + 38 * len(self.result["rows"]) + (54 if self.result["hint"] else 0)
                            + (16 + 28 * len(notes) if notes else 0))
        panel.center = (LOGICAL_WIDTH // 2, LOGICAL_HEIGHT // 2 + 10)
        self.ui.draw_panel(surface, panel.x, panel.y, panel.w, panel.h, alpha=235)
        pygame.draw.rect(surface, accent, (panel.x, panel.y, panel.w, 4))
        title = t("arena.victory") if won else t("hud.you_died")
        self.ui.draw_text(surface, title, panel.centerx, panel.y + 46, size=42, color=accent, center=True)
        if self.boss is not None:
            self.ui.draw_text(surface, self.boss.display_name, panel.centerx, panel.y + 84, size=16,
                              color=COLOR_TEXT_DIM, center=True)
        y = panel.y + 112
        for label, value in self.result["rows"]:
            self.ui.draw_text(surface, label, panel.x + 40, y, size=19, color=COLOR_TEXT_DIM)
            self.ui.draw_text(surface, value, panel.right - 40, y, size=19, color=COLOR_TEXT, align="right")
            pygame.draw.line(surface, (60, 50, 70), (panel.x + 40, y + 30), (panel.right - 40, y + 30), 1)
            y += 38
        y += 10 if notes else 0
        for text, color in notes:
            self.ui.draw_text(surface, text, panel.x + 40, y, size=17, color=color, width=panel.w - 80, max_lines=1)
            y += 28
        if self.result["hint"]:
            self.ui.draw_text(surface, self.result["hint"], panel.x + 40, y + 10, size=16, color=(230, 200, 140),
                              width=panel.w - 80, max_lines=2)
        if self.timer <= 0:
            self.ui.draw_text(surface, t("result.continue"), panel.centerx, panel.bottom + 26, size=15,
                              color=COLOR_TEXT_DIM, center=True, shadow=True)

    def leave(self):
        self.state_machine.pop()

    def _menu_select(self, action):
        if action == "next":
            self._setup_tower(self.floor + 1)
        else:
            self.leave()

    # ------------------------------------------------------------ events
    def handle_event(self, event):
        if self.state in ("floor_done", "tower_done"):
            if self.is_back(event):
                self.leave()
                return
            self.menu.handle_event(event, self._menu_select)
            return
        if self.state in ("won", "dead"):
            confirm = (event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE,
                                                                       pygame.K_ESCAPE, pygame.K_KP_ENTER)) or \
                event.type in (pygame.MOUSEBUTTONDOWN, pygame.FINGERDOWN)
            if confirm and self.timer <= 0 and self.result is not None:
                self._finish()
            return
        if self.state != "fight":
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.state_machine.push(STATE_PAUSE)
            return
        action = self.input.handle_event(event, self.view)
        if action == "potion":
            if not self.field.drink_potion():
                self.game.toast(t("notify.no_potion") if self.player.potions <= 0 else t("notify.hp_full"),
                                COLOR_TEXT_DIM, 1.5)
        elif action == "pause":
            self.state_machine.push(STATE_PAUSE)

    def update(self, dt):
        if self.field is None:
            return
        self.banner_timer = max(0.0, self.banner_timer - dt)
        if self.state == "fight":
            self.input.apply(self.field)
        else:
            self.field.set_move(0, 0)
        hp_before = self.player.stats.hp
        self.field.update(dt)
        if self.state == "fight":
            self.stats["time"] += dt
            self.stats["damage"] += max(0, hp_before - self.player.stats.hp)
            self.stats["combo"] = max(self.stats["combo"], self.field.combo)
        for ev in self.view.consume(self.field.drain_events()):
            self._event(ev)
        self.view.update(dt)
        if self.state == "fight" and self.mode == "tower" and not self.field.alive_enemies():
            if not self._next_wave():
                self._floor_cleared()
        if self.state in ("won", "dead"):
            self.timer = max(0.0, self.timer - dt)
            if self.result is None:
                self.result = self._build_result()

    def _event(self, ev):
        kind = ev[0]
        if kind == "kill":
            enemy = ev[1]
            notes = session.grant_kill(self.player, self.quest_system, enemy, self.rng)
            if enemy is self.boss and self.state == "fight":
                # rewards go into the result panel; as notifications they covered it
                defeated = t("notify.boss_defeated", name=enemy.display_name)
                self.reward_notes = [(text, color) for text, color in notes if text != defeated]
                self._boss_won()
            else:
                for text, color in notes:
                    self.game.toast(text, color, 3.0)
        elif kind == "boss_phase":
            boss = ev[1]
            self.banner, self.banner_timer = boss.phase_name() or t("arena.phase", phase=boss.phase), 2.0
        elif kind == "summon" and self.boss is not None:
            region = self.world_manager.get_current_region()
            pool = (region.enemies if region and region.enemies else ["shadow"])
            for dx in (-120, 120):
                add = Enemy.create(self.rng.choice(pool), max(1, self.boss.level - 3),
                                   difficulty=session.difficulty_for(self.player))
                self.field.add_enemy(add, ev[1].x + dx, ev[1].y + 60)
        elif kind == "player_dead" and self.state == "fight":
            self.state = "dead"
            self.timer = RESULT_LOCK
        elif kind == "message":
            self.game.toast(t(ev[1], **ev[2]), COLOR_TEXT_DIM, 1.2)

    def _finish(self):
        if self.state == "dead":
            for text, color in session.on_player_death(self.player, self.world_manager):
                self.game.toast(text, color, 4.0)
            self.leave()
            return
        if self.boss is not None and self.boss.is_final:
            self.game.endings_mode = "reached"
            self.state_machine.replace(STATE_ENDINGS)
            return
        self.leave()

    # ------------------------------------------------------------ draw
    def draw(self, surface):
        if self.field is None:
            return
        self.view.draw(surface)
        self.grade(surface, "tower" if self.boss is None else getattr(self.view, "region_id", None) or "black_castle")
        touch = self.game.touch_controls_enabled()
        title = self.boss.display_name if self.boss else t("arena.floor", floor=self.floor, total=TOWER_FLOORS)
        draw_hud(self.ui, surface, self.player, self.field, title, "", show_keys=not touch)
        if self.boss is not None:
            w = 620
            x = LOGICAL_WIDTH // 2 - w // 2
            pct = self.boss.stats.hp / self.boss.stats.max_hp()
            self.ui.draw_text(surface, f"{self.boss.display_name}  ·  {t('hud.level', level=self.boss.level)}",
                              LOGICAL_WIDTH // 2, 14, size=20, color=COLOR_GOLD, center=True, shadow=True)
            self.ui.draw_bar(surface, x, 42, w, 18, pct, COLOR_HEALTH,
                             label=f"{self.boss.stats.hp}/{self.boss.stats.max_hp()}", label_size=13)
            if self.boss.phase > 1:
                self.ui.draw_text(surface, self.boss.phase_name(), LOGICAL_WIDTH // 2, 66, size=16,
                                  color=(240, 120, 100), center=True, shadow=True)
        elif self.mode == "tower":
            left = len(self.field.alive_enemies())
            self.ui.draw_text(surface, t("arena.wave_status", wave=max(1, min(len(self.waves), self.wave_index + 1)),
                                         total=len(self.waves), left=left),
                              LOGICAL_WIDTH // 2, 18, size=18, color=COLOR_TEXT, center=True, shadow=True)
        self.input.draw(self.ui, surface, self.player, self.field)
        if self.banner_timer > 0 and self.banner and self.state == "fight":
            self.ui.draw_text(surface, self.banner, LOGICAL_WIDTH // 2, 200, size=40, color=(255, 210, 120),
                              center=True, shadow=True)
        if self.state in ("won", "dead") and self.result is not None:
            self._draw_result(surface)
        elif self.state in ("floor_done", "tower_done"):
            self.dim(surface, 150)
            key = "arena.tower_complete" if self.state == "tower_done" else "arena.floor_cleared"
            self.ui.draw_text(surface, t(key, floor=self.floor), LOGICAL_WIDTH // 2, 300, size=40,
                              color=COLOR_GOLD, center=True, shadow=True)
            self.menu.draw(surface, self.ui)

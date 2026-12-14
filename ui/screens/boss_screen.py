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
from ui.field_view import FieldInput, FieldView, draw_hud
from ui.screens.base_screen import BaseScreen
from ui.ui_manager import MenuList
from world.field import Battlefield

ARENA_W, ARENA_H = LOGICAL_WIDTH, LOGICAL_HEIGHT


class BossScreen(BaseScreen):
    def __init__(self, game):
        super().__init__(game)
        self.view = FieldView(game)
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
        self.field = Battlefield(self.player, ARENA_W, ARENA_H, rng=self.rng)
        self.field.place_player(ARENA_W / 2, ARENA_H - 120)
        for x, y in ((180, 160), (ARENA_W - 180, 160), (180, ARENA_H - 200), (ARENA_W - 180, ARENA_H - 200)):
            self.field.add_obstacle(x, y, 30)
        self.view.set_field(self.field, biome)
        self.state = "fight"
        self.timer = 0.0

    def _setup_boss(self, boss_id):
        region = self.world_manager.get_current_region()
        self._new_field(region.biome if region else "castle")
        self.boss = session.create_boss(self.player, boss_id)
        self.field.add_enemy(self.boss, ARENA_W / 2, 200)
        self.banner, self.banner_timer = self.boss.display_name, 2.5
        self.sound.play_music("boss")

    def _setup_tower(self, floor):
        self.floor = max(1, min(TOWER_FLOORS, floor))
        self._new_field("tower")
        self.boss = None
        self.waves = self.player.tower.floor_waves(self.floor)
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
            x = 140 + (i % 6) * (ARENA_W - 280) / 5
            y = 110 + (i // 6) * 80
            self.field.add_enemy(enemy, x, y)
        if self.wave_index > 0:
            self.banner, self.banner_timer = t("arena.wave", wave=self.wave_index + 1, total=len(self.waves)), 1.5
        return True

    # ------------------------------------------------------------ results
    def _boss_won(self):
        self.state = "won"
        self.timer = 3.0
        if self.boss.is_final:
            ending = director.choose_ending(self.player)
            profile = session.finish_playthrough(self.player, ending, self.game.playtime)
            self.game.save_manager.set_setting("ngplus_profile", profile)
            self.game.reached_ending = ending.ending_id
            self.game.save_slot(0)

    def _floor_cleared(self):
        ok, reward = self.player.tower.complete_floor(self.floor, self.player)
        if ok:
            self.game.toast(t("notify.floor_cleared", floor=self.floor, xp=reward["xp"], gold=reward["gold"]),
                            (120, 230, 140), 4.0)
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
        self.field.update(dt)
        for ev in self.view.consume(self.field.drain_events()):
            self._event(ev)
        self.view.update(dt)
        if self.state == "fight" and self.mode == "tower" and not self.field.alive_enemies():
            if not self._next_wave():
                self._floor_cleared()
        if self.state in ("won", "dead"):
            self.timer -= dt
            if self.timer <= 0:
                self._finish()

    def _event(self, ev):
        kind = ev[0]
        if kind == "kill":
            enemy = ev[1]
            for text, color in session.grant_kill(self.player, self.quest_system, enemy, self.rng):
                self.game.toast(text, color, 3.0)
            if enemy is self.boss and self.state == "fight":
                self._boss_won()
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
            self.timer = 2.5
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
            self.ui.draw_text(surface, t("arena.wave_status", wave=max(1, self.wave_index + 1),
                                         total=len(self.waves), left=left),
                              LOGICAL_WIDTH // 2, 18, size=18, color=COLOR_TEXT, center=True, shadow=True)
        self.input.draw(self.ui, surface, self.player, self.field)
        if self.banner_timer > 0 and self.banner:
            self.ui.draw_text(surface, self.banner, LOGICAL_WIDTH // 2, 200, size=40, color=(255, 210, 120),
                              center=True, shadow=True)
        if self.state == "won":
            self.dim(surface, 120)
            self.ui.draw_text(surface, t("arena.victory"), LOGICAL_WIDTH // 2, LOGICAL_HEIGHT // 2 - 30, size=56,
                              color=COLOR_GOLD, center=True, shadow=True)
        elif self.state == "dead":
            self.dim(surface, 160)
            self.ui.draw_text(surface, t("hud.you_died"), LOGICAL_WIDTH // 2, LOGICAL_HEIGHT // 2 - 30, size=56,
                              color=(220, 60, 60), center=True, shadow=True)
        elif self.state in ("floor_done", "tower_done"):
            self.dim(surface, 150)
            key = "arena.tower_complete" if self.state == "tower_done" else "arena.floor_cleared"
            self.ui.draw_text(surface, t(key, floor=self.floor), LOGICAL_WIDTH // 2, 300, size=40,
                              color=COLOR_GOLD, center=True, shadow=True)
            self.menu.draw(surface, self.ui)

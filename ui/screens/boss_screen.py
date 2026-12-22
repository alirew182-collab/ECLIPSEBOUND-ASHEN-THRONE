"""Arena screen: boss fights (with phases) and the Tower of Trials.

In the Tower every floor runs a challenge from tower/challenges.py; this screen is its arena
adapter (spawning, notifications, inscription panels, choice menus, minigames, masters).
"""

import math
import random

import pygame

from config import (
    COLOR_GOLD, COLOR_HEALTH, COLOR_TEXT, COLOR_TEXT_DIM, LOGICAL_HEIGHT, LOGICAL_WIDTH, STATE_DIALOGUE, STATE_ENDINGS, STATE_TOWER_MAP,
    STATE_MASTER, STATE_PAUSE, STATE_TRAINING,
)
from characters.boss import Boss
from characters.enemy import Enemy
from engine import avatar, session
from localization.localization_manager import loc_text, t
from progression.class_evolution import TOWER_FLOORS
from story import content, director
from tower import challenges, floors
from ui.field_view import FieldInput, draw_hud
from ui.screens.base_screen import BaseScreen
from ui.ui_manager import MenuList
from ui.side_view import HERO_HEIGHT, SideView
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
        self.choice_menu = MenuList(game, [], LOGICAL_WIDTH // 2, 330, width=520, height=46, size=20)
        self.rng = random.Random()
        self.challenge = None
        self.guardian = None
        self.reading = None  # (title, text) inscription panel
        self.asking = None  # (prop, title) choice menu
        self.after_scene = None  # dialogue id shown when the floor result is closed

    # ------------------------------------------------------------ setup
    def on_enter(self):
        request = self.game.arena_request or {"mode": "tower"}
        self.mode = request.get("mode", "boss")
        self.daily = request.get("daily")  # tower/daily.py trial: one rule and a time limit
        self.reading = self.asking = None  # an inscription left open on an earlier floor must not pause this fight
        self.game.scene_backdrop = None
        self.input.reset()
        self.game.in_arena = True
        if self.mode == "boss":
            self._setup_boss(request["boss_id"])
        else:
            self._setup_tower(request.get("floor") or self.player.tower.next_floor())

    def on_exit(self):
        self.game.in_arena = False
        self.game.scene_backdrop = None
        self.game.arena_request = None

    def on_resume(self):
        self.input.reset()
        for text in self.player.pending_notes:  # relics, techniques, romance notes from a dialogue or master
            self.game.toast(text, COLOR_TEXT, 3.5)
        self.player.pending_notes.clear()

    def _new_field(self, biome, backdrop=None):
        self.field = SideBattlefield(self.player, ARENA_W, 900, rng=self.rng)
        build_level(self.field, 0, flat=True)  # a flat arena with two ledges
        self.field.place_player(ARENA_W * 0.3)
        region = self.world_manager.get_current_region()
        if self.mode == "tower":
            self.view.set_region(backdrop, biome)
        else:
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
        from tower import endless
        self.floor = max(1, floor if endless.is_endless(floor) else min(TOWER_FLOORS, floor))
        data = endless.data(self.floor)
        stratum = floors.stratum_of(self.floor) or (floors.strata()[-1] if endless.is_endless(self.floor) else {})
        self.stratum = stratum
        # dialogues opened on this floor are drawn over the stratum's painting, not the capital's
        self.game.scene_backdrop = (stratum.get("backdrop"), stratum.get("biome", "tower"))
        self._new_field(stratum.get("biome", "tower"), stratum.get("backdrop"))
        self.boss = None
        self.guardian = None
        self.reading = self.asking = None
        self.after_scene = None
        self.waves = self.player.tower.floor_waves(self.floor)
        self.view.prewarm(self.player, (), sorted({etype for wave in self.waves for etype in wave}))
        self.challenge = challenges.create(self.floor, data, self.player)
        if self.daily:
            self.challenge.rules[self.daily["rule"]] = True
        self.challenge.setup(self)
        self.banner, self.banner_timer = self.floor_title(), 2.4
        if self.daily:
            self.banner = t("tower.daily_banner", rule=t(f"tower.rule_{self.daily['rule']}"), limit=self.daily["limit"])
            self.banner_timer = 3.5
        self.sound.play_music("boss" if self.challenge.kind == "guardian" else "dungeon")
        first_visit = self.floor not in self.player.tower.completed_floors
        if data and first_visit and data.get("intro"):
            self.read(floors.floor_name(self.floor), loc_text(data["intro"], ""))
        event = data.get("event") if data else None
        if event and first_visit and not self.player.story_flags.has_flag(f"scene_{event}"):
            self.player.story_flags.set_flag(f"scene_{event}")
            self.game.pending_dialogue_id = event
            self.game.pending_dialogue = None
            self.state_machine.push(STATE_DIALOGUE)

    # ------------------------------------------------------------ arena adapter (used by tower challenges)
    def level(self):
        return self.player.tower.floor_enemy_level(self.floor)

    def spawn(self, etype, x=None, elite=False):
        diff = session.difficulty_for(self.player)
        enemy = Enemy.create(etype, self.level(), elite=elite, difficulty=diff * (1.6 if elite else 1.0))
        if x is None:
            x = self.field.spawn_point(self.rng)
        return self.field.add_enemy(enemy, min(max(60, x), ARENA_W - 60))

    def spawn_boss(self, boss_id, data):
        level = max(int(data.get("level", 1)), self.level() + 2)
        boss = Boss(boss_id, data.get("name", boss_id), level=level, data=data,
                    difficulty=session.difficulty_for(self.player))
        self.guardian = boss
        self.view.prewarm(self.player, (), (), [boss.enemy_type])
        self.field.add_enemy(boss, ARENA_W * 0.72)
        return boss

    def say(self, text, color=None):
        self.game.toast(text, color or COLOR_TEXT, 2.6)

    def sound_fx(self, sid):
        self.sound.play_sfx(sid)

    sound_play = sound_fx

    def read(self, title, text):
        self.reading = (title, text)

    def ask(self, prop, title, options):
        self.asking = (prop, title)
        self.choice_menu.set_items(options)

    def start_minigame(self, kind, variant, difficulty, threshold, callback):
        self.game.training_request = {"kind": kind, "variant": variant, "difficulty": difficulty,
                                      "threshold": threshold, "callback": callback, "mode": "trial"}
        self.state_machine.push(STATE_TRAINING)

    def open_master(self, master_id):
        self.game.master_request = master_id
        self.state_machine.push(STATE_MASTER)

    def people_here(self):
        """Characters whose schedule puts them on this floor (masters of a haven stand apart)."""
        from progression import world_state
        data = floors.floor_data(self.floor) or {}
        return [cid for cid in world_state.people_on_floor(self.player, self.floor) if cid not in data.get("masters", [])]

    def person_name(self, cid):
        return self.master_name(cid)

    def talk(self, cid):
        self.game.pending_dialogue = cid
        self.game.pending_dialogue_id = None
        self.state_machine.push(STATE_DIALOGUE)

    def master_name(self, master_id):
        return loc_text((content.characters().get(master_id) or {}).get("name"), master_id)

    def secret_found(self, data):
        from progression import relics
        notes = relics.grant_secret(self.player, self.game, data, self.floor)
        for text, color in notes:
            self.game.toast(text, color, 4.5)
        self.challenge.notes.extend(notes)
        self.sound.play_sfx("item_get")

    @property
    def potions_used(self):
        return self.field.potions_used if self.field else 0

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
        ch = self.challenge
        for flag in ch.choice_flags:
            self.player.story_flags.set_flag(flag)
        from tower import endless
        if endless.is_endless(self.floor):
            self._endless_cleared()
            return
        data = floors.floor_data(self.floor) or {}
        if data.get("after") and not self.player.story_flags.has_flag(f"scene_{data['after']}"):
            self.after_scene = data["after"]
        ok, reward = self.player.tower.complete_floor(self.floor, self.player)
        for text, color in ch.notes:
            self.game.toast(text, color, 4.0)
        if ok:
            self.game.toast(t("notify.floor_cleared", floor=self.floor, xp=reward["xp"], gold=reward["gold"]),
                            (120, 230, 140), 4.0)
            if self.floor % 5 == 0:  # the Tower gives back one memory of a past cycle every five floors
                for var in ("knowledge", "ancient_truth", "forgotten_memories"):
                    self.player.story_flags.add(var, 5)
                self.game.toast(t("notify.tower_memory", floor=self.floor), (200, 160, 255), 4.5)
                if data.get("memory"):
                    self.after_scene = self.after_scene or data["memory"]
            from progression import rankers, relics
            for text, color in rankers.on_floor_cleared(self.player, self.floor, ch):
                self.game.toast(text, color, 4.0)
            for text, color in relics.check_auto(self.player, self.game):
                self.game.toast(text, color, 4.5)
        if self.quest_system:
            self.quest_system.notify(self.player, "tower", str(len(self.player.tower.completed_floors)))
        for text, color in session.progression_notes(self.player):
            self.game.toast(text, color, 3.5)
        self.sound.play_sfx("quest_complete")
        if self.daily:
            from tower import daily
            if daily.record(self.player, self.daily["date"], ch.time, ch.mistakes):
                gold, renown = daily.reward(self.player, self.daily["date"])
                self.game.toast(t("tower.daily_done", gold=gold, renown=renown, streak=daily.streak(self.player)),
                                (255, 210, 120), 5.0)
            self.state = "floor_done"
            self.menu.set_items([(t("tower.map"), "map"), (t("arena.leave"), "leave")])
            return
        if self.floor >= TOWER_FLOORS:
            self.state = "tower_done"
            self.menu.set_items([(t("arena.leave"), "leave")])
        else:
            self.state = "floor_done"
            self.menu.set_items([(t("arena.next_floor", floor=self.floor + 1), "next"), (t("tower.map"), "map"),
                                 (t("arena.leave"), "leave")])

    def floor_title(self):
        from tower import endless
        if endless.is_endless(self.floor):
            return t("tower.endless_floor", floor=self.floor, name=loc_text(endless.floor_data(self.floor)["name"], ""))
        return f"{t('arena.floor', floor=self.floor, total=TOWER_FLOORS)} · {floors.floor_name(self.floor)}"

    def _endless_cleared(self):
        """The Endless Stair keeps no stars or story: depth, gold, and a boon every tenth floor."""
        from tower import boons, endless
        gold = endless.reward(self.player, self.floor)
        new = endless.record(self.player, self.floor)
        self.game.toast(t("tower.endless_cleared", floor=self.floor, gold=gold), (120, 230, 140), 4.0)
        if new:
            self.game.toast(t("tower.endless_record", floor=self.floor), (255, 210, 120), 4.0)
        if self.floor % 10 == 0:
            offer = boons.offer(self.player, self.floor)
            if offer:
                boons.take(self.player, offer[0], self.floor)
                self.game.toast(t("tower.boon_taken", name=boons.name(offer[0])), (255, 210, 120), 4.0)
        for text, color in session.progression_notes(self.player):
            self.game.toast(text, color, 3.5)
        self.sound.play_sfx("quest_complete")
        self.state = "floor_done"
        self.menu.set_items([(t("arena.next_floor", floor=self.floor + 1), "next"), (t("tower.map"), "map"),
                             (t("arena.leave"), "leave")])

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
        if self.after_scene and action in ("next", "leave", "map"):
            # the memory / story scene of this floor plays before moving on
            scene, self.after_scene = self.after_scene, None
            self.player.story_flags.set_flag(f"scene_{scene}")
            self.game.pending_dialogue_id = scene
            self.game.pending_dialogue = None
            self.state_machine.push(STATE_DIALOGUE)
            return
        if action == "map":
            self.state_machine.replace(STATE_TOWER_MAP)
        elif action == "next":
            self._setup_tower(self.floor + 1)
        elif action == "retry":
            self._setup_tower(self.floor)
        else:
            self.leave()

    # ------------------------------------------------------------ events
    def _overlay_event(self, event):
        """Inscription panel and choice menu take the input while open."""
        if self.reading:
            close = (event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_e,
                                                                     pygame.K_ESCAPE, pygame.K_KP_ENTER)) or \
                event.type in (pygame.MOUSEBUTTONDOWN, pygame.FINGERDOWN)
            if close:
                self.reading = None
                self.input.reset()
            return True
        if self.asking:
            if self.is_back(event):
                self.asking = None
                return True
            prop, _title = self.asking

            def picked(action):
                self.asking = None
                self.input.reset()
                if action != "leave":
                    self.challenge.choose(prop, action, self)

            self.choice_menu.handle_event(event, picked)
            return True
        return False

    def handle_event(self, event):
        if self.state == "fight" and self.mode == "tower" and self._overlay_event(event):
            return
        if self.state in ("floor_done", "tower_done", "failed"):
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
        elif action == "interact" and self.mode == "tower" and self.challenge is not None:
            prop = self.challenge.prop_at(self.field)
            if prop is not None:
                self.challenge.interact(prop, self)

    def update(self, dt):
        if self.field is None:
            return
        self.banner_timer = max(0.0, self.banner_timer - dt)
        overlay = self.reading is not None or self.asking is not None
        if self.state == "fight" and not overlay:
            self.input.apply(self.field)
        else:
            self.field.set_move(0, 0)
        if overlay:  # reading an inscription or choosing pauses the floor
            self.view.update(dt)
            return
        hp_before = self.player.stats.hp
        self.field.update(dt)
        if self.state == "fight":
            self.stats["time"] += dt
            self.stats["damage"] += max(0, hp_before - self.player.stats.hp)
            self.stats["combo"] = max(self.stats["combo"], self.field.combo)
        for ev in self.view.consume(self.field.drain_events()):
            self._event(ev)
        self.view.update(dt)
        if self.state == "fight" and self.mode == "tower" and self.challenge is not None:
            self.challenge.update(dt, self)
            if self.daily and not self.challenge.done and self.challenge.time > self.daily["limit"]:
                self.challenge.fail("tower.daily_timeout")
            if self.challenge.failed:
                self.state = "failed"
                self.menu.set_items([(t("tower.retry"), "retry"), (t("arena.leave"), "leave")])
            elif self.challenge.done:
                self._floor_cleared()
        if self.state in ("won", "dead"):
            self.timer = max(0.0, self.timer - dt)
            if self.result is None:
                self.result = self._build_result()

    def _event(self, ev):
        kind = ev[0]
        if kind == "damage" and ev[6] and self.challenge is not None and self.state == "fight":
            self.challenge.on_player_hit(self)
        if kind == "kill":
            enemy = ev[1]
            if self.challenge is not None:
                self.challenge.on_kill(enemy, self)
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
        if self.mode == "tower" and self.challenge is not None:
            self._draw_props(surface)
            if self.challenge.kind == "dark" and not self.challenge.done:
                self._draw_darkness(surface, self.challenge.light_radius())
        title = self.boss.display_name if self.boss else t("arena.floor", floor=self.floor, total=TOWER_FLOORS)
        if self.mode == "tower":
            title = self.floor_title()
        draw_hud(self.ui, surface, self.player, self.field, title, "", show_keys=not touch,
                 covered=getattr(self, "covered", False))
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
        elif self.mode == "tower" and self.challenge is not None:
            if self.guardian is not None and self.guardian.alive and not self.challenge.done:
                w = 620
                x = LOGICAL_WIDTH // 2 - w // 2
                pct = self.guardian.stats.hp / self.guardian.stats.max_hp()
                self.ui.draw_text(surface, self.guardian.display_name, LOGICAL_WIDTH // 2, 14, size=20,
                                  color=COLOR_GOLD, center=True, shadow=True)
                self.ui.draw_bar(surface, x, 42, w, 16, pct, COLOR_HEALTH)
                if self.guardian.phase > 1:
                    self.ui.draw_text(surface, self.guardian.phase_name(), LOGICAL_WIDTH // 2, 64, size=15,
                                      color=(240, 120, 100), center=True, shadow=True)
            y = 88 if self.guardian is not None else 18
            self.ui.draw_text(surface, self.challenge.objective(), LOGICAL_WIDTH // 2, y, size=18,
                              color=COLOR_TEXT, center=True, shadow=True)
            enemies = len(self.field.alive_enemies())
            if enemies and self.challenge.kind not in ("waves", "guardian", "duel"):
                self.ui.draw_text(surface, t("tower.enemies_left", n=enemies), LOGICAL_WIDTH // 2, y + 26,
                                  size=15, color=COLOR_TEXT_DIM, center=True, shadow=True)
        self.input.draw(self.ui, surface, self.player, self.field)
        if self.banner_timer > 0 and self.banner and self.state == "fight":
            self.ui.draw_text(surface, self.banner, LOGICAL_WIDTH // 2, 200, size=40, color=(255, 210, 120),
                              center=True, shadow=True)
        if self.reading:
            self._draw_reading(surface)
        elif self.asking:
            self.dim(surface, 160)
            self.ui.draw_text(surface, self.asking[1], LOGICAL_WIDTH // 2, 290, size=26, color=COLOR_GOLD,
                              center=True, shadow=True)
            self.choice_menu.draw(surface, self.ui)
        if self.state in ("won", "dead") and self.result is not None:
            self._draw_result(surface)
        elif self.state == "failed":
            self.dim(surface, 170)
            self.ui.draw_text(surface, t("tower.failed"), LOGICAL_WIDTH // 2, 250, size=40, color=(214, 74, 64),
                              center=True, shadow=True)
            self.ui.draw_text(surface, t(self.challenge.failed), LOGICAL_WIDTH // 2, 305, size=19,
                              color=COLOR_TEXT, center=True, shadow=True)
            self.menu.draw(surface, self.ui)
        elif self.state in ("floor_done", "tower_done"):
            self.dim(surface, 150)
            key = "arena.tower_complete" if self.state == "tower_done" else "arena.floor_cleared"
            self.ui.draw_text(surface, t(key, floor=self.floor), LOGICAL_WIDTH // 2, 300, size=40,
                              color=COLOR_GOLD, center=True, shadow=True)
            self.menu.draw(surface, self.ui)

    # ------------------------------------------------------------ tower drawing
    PROP_COLORS = {"rune": (150, 130, 255), "tablet": (200, 180, 140), "statue": (190, 190, 200),
                   "door": (170, 120, 80), "sigil": (255, 220, 120), "ward": (120, 190, 255),
                   "lantern": (255, 190, 90), "altar": (230, 120, 255), "resident": (210, 200, 170),
                   "master": (255, 210, 120), "warden": (220, 200, 160), "parley": (140, 230, 200),
                   "secret": (255, 255, 255)}

    def _draw_props(self, surface):
        ox, oy = self.view.cam_x, self.view.cam_y
        near = self.challenge.prop_at(self.field)
        clock = self.stats["time"]
        for p in self.challenge.props:
            if p.hidden and not p.near(self.field, 220) and not p.lit:
                continue
            x, y = int(p.x - ox), int(p.y - oy)
            if x < -80 or x > LOGICAL_WIDTH + 80:
                continue
            color = self.PROP_COLORS.get(p.kind, (220, 220, 220))
            glow = 0.5 + 0.5 * math.sin(clock * 3 + p.x * 0.01)
            if p.lit or p.highlight > 0:
                color = tuple(min(255, c + 60) for c in color)
            if not p.active and not p.lit:
                color = tuple(c // 3 for c in color)
            self._prop_shape(surface, p, x, y, color, glow)
            if p.label and (p is near or p.kind in ("rune", "door", "statue")):
                self.ui.draw_text(surface, p.label, x, y - 92, size=16 if p.kind != "rune" else 24,
                                  color=color, center=True, shadow=True)
            if p is near:
                self.ui.draw_text(surface, "E", x, y - 118, size=18, color=COLOR_GOLD, center=True, shadow=True)

    def _draw_door(self, surface, p, x, base, color, glow):
        """An arched wooden door in a stone frame. Lit: the safe one, open and glowing; spent: scorched."""
        frame = pygame.Rect(0, 0, 92, 150)
        frame.midbottom = (x, base)
        stone, stone_dark = (96, 90, 110), (46, 42, 56)
        pygame.draw.rect(surface, stone, frame, border_top_left_radius=46, border_top_right_radius=46)
        for i in range(5):  # voussoir joints
            ang = math.pi * (0.1 + 0.2 * i)
            cx, cy, r = x, frame.y + 46, 46
            pygame.draw.line(surface, stone_dark, (cx - math.cos(ang) * (r - 12), cy - math.sin(ang) * (r - 12)),
                             (cx - math.cos(ang) * r, cy - math.sin(ang) * r), 2)
        leaf = frame.inflate(-22, -12)
        leaf.bottom = base
        if p.lit:  # opened: light spills out
            pygame.draw.rect(surface, (255, 226, 150), leaf, border_top_left_radius=35, border_top_right_radius=35)
            spill = pygame.Surface((leaf.w + 60, 40), pygame.SRCALPHA)
            pygame.draw.ellipse(spill, (255, 220, 140, int(80 + 60 * glow)), spill.get_rect())
            surface.blit(spill, (leaf.x - 30, base - 20))
        else:
            wood = (120, 78, 46) if p.active else (54, 40, 34)
            pygame.draw.rect(surface, wood, leaf, border_top_left_radius=35, border_top_right_radius=35)
            for k in range(1, 4):  # planks
                px = leaf.x + leaf.w * k // 4
                pygame.draw.line(surface, (80, 50, 30), (px, leaf.y + 10), (px, leaf.bottom - 2), 2)
            for by in (leaf.y + 38, leaf.bottom - 30):  # iron bands
                pygame.draw.rect(surface, (58, 56, 64), (leaf.x, by, leaf.w, 7))
            pygame.draw.circle(surface, (190, 160, 90) if p.active else (90, 80, 70), (leaf.right - 14, leaf.centery + 8), 6, 2)
        pygame.draw.rect(surface, stone_dark, frame, 3, border_top_left_radius=46, border_top_right_radius=46)

    def _prop_figure(self, p):
        """Look of a person-like prop: named Tower people use their preset, others are drawn from a seed."""
        who = p.state.get("master") or p.state.get("person")
        if who and who in avatar.PRESETS:
            return avatar.preset(who)
        tint = tuple(self.stratum.get("tint", (120, 100, 150))) if getattr(self, "stratum", None) else (120, 100, 150)
        look = avatar.resident(f"{self.floor}:{p.kind}:{p.label}", tint, stone=p.kind == "statue")
        if p.kind == "warden":
            look.update({"outfit": "armor", "helmet": True, "weapon": "sword"})
        return look

    def _prop_shape(self, surface, p, x, y, color, glow):
        base = y + 60  # props stand on the ground (y is the centre, 60 px above the floor)
        if p.kind in ("rune", "sigil", "secret"):
            r = 16 if p.kind == "rune" else 12
            halo = pygame.Surface((r * 6, r * 6), pygame.SRCALPHA)
            pygame.draw.circle(halo, (*color, int(60 + 80 * glow if p.active or p.lit else 30)), (r * 3, r * 3), r * 3)
            surface.blit(halo, (x - r * 3, y - r * 3 - 10))
            pts = [(x, y - r - 10), (x + r, y - 10), (x, y + r - 10), (x - r, y - 10)]
            pygame.draw.polygon(surface, color, pts)
            pygame.draw.polygon(surface, (30, 24, 40), pts, 2)
            if p.kind == "rune":
                pygame.draw.rect(surface, (60, 54, 70), (x - 22, y + 20, 44, base - y - 20))
        elif p.kind in ("statue", "warden", "resident", "master", "person"):
            fig = self._prop_figure(p)
            facing = self.field.px >= p.x  # people turn to the hero
            phase = 0.0 if p.kind == "statue" else (self.stats["time"] * 0.6 + p.x * 0.001) % 1.0
            surf = avatar.render(fig, HERO_HEIGHT, "idle", phase, facing)
            if p.kind == "statue":  # carved stone on a plinth
                surf = surf.copy()
                surf.fill((150, 148, 160, 255), special_flags=pygame.BLEND_RGBA_MULT)
                plinth = pygame.Rect(0, 0, 64, 18)
                plinth.midbottom = (x, base)
                pygame.draw.rect(surface, (92, 88, 102), plinth, border_radius=3)
                pygame.draw.rect(surface, (52, 48, 60), plinth, 2, border_radius=3)
                base -= 16
            if not p.active and not p.lit:
                surf = surf.copy()
                surf.fill((110, 110, 110, 255), special_flags=pygame.BLEND_RGBA_MULT)
            surface.blit(surf, (x - surf.get_width() // 2, base - surf.get_height()))
            if p.kind == "master":
                pygame.draw.polygon(surface, COLOR_GOLD, [(x, base - HERO_HEIGHT - 26), (x + 6, base - HERO_HEIGHT - 18),
                                                          (x, base - HERO_HEIGHT - 10), (x - 6, base - HERO_HEIGHT - 18)])
            if p.lit or p.highlight > 0:
                halo = pygame.Surface((90, 30), pygame.SRCALPHA)
                pygame.draw.ellipse(halo, (*color, int(70 + 60 * glow)), halo.get_rect())
                surface.blit(halo, (x - 45, base - 15))
        elif p.kind == "door":
            self._draw_door(surface, p, x, base, color, glow)
        else:  # tablet, ward, lantern, altar, parley: a lit pillar
            rect = pygame.Rect(0, 0, 34, 70)
            rect.midbottom = (x, base)
            pygame.draw.rect(surface, (70, 62, 80), rect, border_radius=4)
            if p.lit or p.kind in ("tablet", "altar", "parley"):
                flame = pygame.Surface((80, 80), pygame.SRCALPHA)
                pygame.draw.circle(flame, (*color, int(90 + 90 * glow)), (40, 40), 26)
                surface.blit(flame, (x - 40, rect.y - 60))
            pygame.draw.circle(surface, color, (x, rect.y - 20), 9)

    def _draw_darkness(self, surface, radius):
        dark = pygame.Surface((LOGICAL_WIDTH, LOGICAL_HEIGHT), pygame.SRCALPHA)
        dark.fill((4, 3, 8, 238))
        cx = int(self.field.px - self.view.cam_x)
        cy = int(self.field.py - self.view.cam_y)
        for k in range(8, 0, -1):  # soft edge
            pygame.draw.circle(dark, (4, 3, 8, int(238 * (k - 1) / 8)), (cx, cy), int(radius * (0.6 + 0.05 * k)))
        for p in self.challenge.props:
            if p.kind == "lantern" and p.lit:
                pygame.draw.circle(dark, (0, 0, 0, 0), (int(p.x - self.view.cam_x), int(p.y - self.view.cam_y)), 150)
        surface.blit(dark, (0, 0))

    def _draw_reading(self, surface):
        title, text = self.reading
        self.dim(surface, 150)
        panel = pygame.Rect(0, 0, 760, 300)
        panel.center = (LOGICAL_WIDTH // 2, LOGICAL_HEIGHT // 2 - 20)
        self.ui.draw_panel(surface, panel.x, panel.y, panel.w, panel.h, alpha=240)
        pygame.draw.rect(surface, COLOR_GOLD, (panel.x, panel.y, panel.w, 3))
        self.ui.draw_text(surface, title, panel.centerx, panel.y + 34, size=26, color=COLOR_GOLD, center=True)
        self.ui.draw_text(surface, text, panel.x + 40, panel.y + 74, size=19, width=panel.w - 80, max_lines=8)
        self.ui.draw_text(surface, t("result.continue"), panel.centerx, panel.bottom - 26, size=15,
                          color=COLOR_TEXT_DIM, center=True)

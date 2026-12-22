"""Exploration screen: walk around a region, fight in real time, talk to NPCs,
travel through gates and challenge bosses."""

import math
import random
import zlib

import pygame

from config import (
    CHECKPOINT_SLOT,
    COLOR_GOLD, COLOR_TEXT_DIM, LOGICAL_HEIGHT, LOGICAL_WIDTH, STATE_BOSS_SCREEN, STATE_CHARACTER_SCREEN,
    STATE_DIALOGUE, STATE_INVENTORY, STATE_PAUSE, STATE_QUEST_LOG, STATE_SECRET_JOURNAL, STATE_SKILL_TREE, STATE_ARTS, STATE_CODEX, STATE_TOWER_MAP,
    STATE_WORLD_MAP,
)
from engine import session
from engine.atmosphere import Atmosphere
from engine.graphics import particle_system
from localization.localization_manager import loc_text, t
from story import content
from ui.field_view import FieldInput, draw_hud, draw_minimap
from ui.screens.base_screen import BaseScreen
from ui.side_view import SideView
from world.side_field import PLAYER_HALF, SideBattlefield, build_level

TOWER_GATE = "__tower"  # gate id of the Tower of Trials entrance in the capital

NPC_COLORS = {"elder_marcus": (140, 110, 80), "merchant_elena": (170, 130, 60), "lira": (90, 130, 90),
              "tower_keeper": (110, 90, 150), "kain": (60, 60, 120), "nexus": (40, 40, 40), "oracle": (180, 180, 220)}
SPAWN_INTERVAL = 4.0
INTERACT_RANGE = 95
HOTKEYS = {
    pygame.K_i: STATE_INVENTORY, pygame.K_c: STATE_CHARACTER_SCREEN, pygame.K_k: STATE_SKILL_TREE,
    pygame.K_q: STATE_QUEST_LOG, pygame.K_m: STATE_WORLD_MAP, pygame.K_j: STATE_SECRET_JOURNAL,
    pygame.K_t: STATE_ARTS, pygame.K_b: STATE_CODEX,
}


class GameScreen(BaseScreen):
    cinematic = True  # scene change: cross-fade in (see Game.render)
    def __init__(self, game):
        super().__init__(game)
        self.view = SideView(game)
        self.atmosphere = Atmosphere()
        self.input = FieldInput(game)
        self.field = None
        self.region = None
        self.region_id = None
        self.npcs = []
        self.gates = []
        self.lair = None
        self.spawn_timer = 0.0
        self.dead_timer = 0.0
        self.last_level = 1
        self.came_from = None
        self.prompt = ""
        self.listening_to = None
        self.rng = random.Random()

    # ------------------------------------------------------------ lifecycle
    def on_enter(self):
        self.input.reset()
        self._hook_quests()
        self.last_level = self.player.stats.level
        self._ensure_region()
        self.sound.play_music(self.region.music if self.region else "town")

    def on_resume(self):
        self.input.reset()
        self._hook_quests()
        self._ensure_region()
        self._refresh_labels()
        if self.lair:
            self.lair["cleared"] = self.lair["boss_id"] in self.player.bosses_defeated
        for g in self.gates:
            other = self.world_manager.get_region(g["to"])
            g["locked"] = bool(other and not session.region_open(self.player, other))
        self._refresh_markers()
        self.sound.play_music(self.region.music if self.region else "town")

    def _hook_quests(self):
        qs = self.quest_system
        if qs is not None and self.listening_to is not qs:
            qs.listeners.append(self._on_quest_event)
            self.listening_to = qs

    def _on_quest_event(self, key, **kw):
        texts = {
            "quest_started": (t("notify.quest_started", name=kw.get("name", "")), (230, 200, 120)),
            "quest_available": (t("notify.quest_available", name=kw.get("name", "")), (200, 200, 200)),
            "objective_progress": (t("notify.objective", name=kw.get("name", ""), progress=kw.get("progress", "")),
                                   (200, 200, 220)),
            "quest_complete": (t("notify.quest_complete", name=kw.get("name", ""), xp=kw.get("xp", 0),
                                 gold=kw.get("gold", 0)), (120, 230, 140)),
        }
        if key in texts:
            text, color = texts[key]
            self.game.toast(text, color, 3.5)
            if key == "quest_complete":
                self.sound.play_sfx("quest_complete")

    def _ensure_region(self):
        region = self.world_manager.get_current_region()
        if region is None:
            region, _ = self.world_manager.travel_to("ashen_capital", force=True)
        if self.field is None or region.id != self.region_id or self.field.player is not self.player:
            self.build_region(region)

    # ------------------------------------------------------------ region setup
    def build_region(self, region):
        self.region = region
        prev = self.region_id
        self.region_id = region.id
        # a side-scrolling level: gates to regions west on the map at the left end, east at the right end
        w = 3400 if region.safe else 5600
        field = SideBattlefield(self.player, w, 900, rng=self.rng)
        build_level(field, zlib.crc32(region.id.encode()), safe=region.safe)

        def stand(x):
            return field.ground_at(x) - PLAYER_HALF

        self.npcs = []
        for i, entry in enumerate(region.npcs):
            x = 700 + i * 430
            self.npcs.append({"id": entry["id"], "x": x, "y": stand(x), "label": "",
                              "color": NPC_COLORS.get(entry["id"], (120, 120, 140)), "marker": ""})
        self.gates = []
        cx, cy = region.map_pos or (0, 0)
        left, right = [], []
        for other in self.world_manager.get_connections(region.id):
            ox, oy = other.map_pos or (cx + 1, cy)
            (left if (ox, -oy) < (cx, -cy) else right).append(other)
        for side, others in ((-1, left), (1, right)):
            for i, other in enumerate(others):
                gx = 170 + i * 260 if side < 0 else w - 170 - i * 260
                locked = not session.region_open(self.player, other)
                self.gates.append({"to": other.id, "x": gx, "y": stand(gx), "locked": locked, "label": ""})
        if region.tower_gate:
            tx = 700 + len(self.npcs) * 430 + 120
            self.gates.append({"to": TOWER_GATE, "x": tx, "y": stand(tx), "locked": False, "label": ""})
        self.lair = None
        if region.boss:
            bdata = content.boss_data(region.boss["id"]) or {}
            bx = w - 170 - len(right) * 260 - 260
            self.lair = {"boss_id": region.boss["id"], "x": bx, "y": stand(bx), "sprite": bdata.get("sprite", "knight"),
                         "label": "",
                         "cleared": region.boss["id"] in self.player.bosses_defeated}
        # start position: just inside the gate we came through
        start_x = 420
        for g in self.gates:
            if g["to"] == prev:
                start_x = g["x"] + (160 if g["x"] < w / 2 else -160)
        field.place_player(start_x)
        self.field = field
        self.view.set_region(region.id, region.biome)
        self.view.set_field(field, region.biome)
        bosses = [self.lair["sprite"]] if self.lair and not self.lair["cleared"] else []
        self.view.prewarm(self.player, [n["id"] for n in self.npcs], region.enemies or [], bosses)
        self.atmosphere.set_biome(region.biome, self.game.quality.get("particles", 0.5)
                                  if self.game.quality.get("ambient", True) else 0.0)
        self.spawn_timer = 0.0
        if not region.safe:
            for _ in range(self.target_enemies()):
                self._spawn()
        self._refresh_markers()
        self._refresh_labels()

    def _refresh_labels(self):
        """(Re)build world-space labels in the current language (also after a language change)."""
        self._labels_lang = self.game.loc.get_language()
        for npc in self.npcs:
            npc["label"] = loc_text((content.npc_data(npc["id"]) or {}).get("name"), npc["id"])
        for gate in self.gates:
            other = self.world_manager.get_region(gate["to"])
            if gate["to"] == TOWER_GATE:
                gate["label"] = t("map.tower_gate")
            elif other is not None:
                gate["label"] = t("map.gate", name=other.display_name, min=other.level_range[0],
                                  max=other.level_range[1])
        if self.lair:
            bdata = content.boss_data(self.lair["boss_id"]) or {}
            self.lair["label"] = t("map.lair", name=loc_text(bdata.get("name"), ""), level=bdata.get("level", 1))

    def target_enemies(self):
        return 0 if self.region is None or self.region.safe else 7

    def _spawn(self):
        enemy = session.spawn_enemy(self.player, self.region, self.rng)
        if enemy is None:
            return
        x, y = session.spawn_point(self.field, self.rng)
        if self.lair and not self.lair["cleared"] and abs(x - self.lair["x"]) < 260:
            return
        if any(abs(x - g["x"]) < 200 for g in self.gates):
            return
        self.field.add_enemy(enemy, x, y)

    def _refresh_markers(self):
        qs = self.quest_system
        talk_targets = set()
        if qs and qs.quest_log:
            for quest in qs.quest_log.get_active():
                for obj in quest.objectives:
                    if obj.obj_type == "talk" and not obj.completed:
                        talk_targets.add(obj.target)
        for n in self.npcs:
            if n["id"] in talk_targets:
                n["marker"] = "?"
            elif not self.player.story_flags.has_flag(f"talked_{n['id']}"):
                n["marker"] = "!"
            else:
                n["marker"] = ""

    def travel(self, region_id):
        region, notes = session.enter_region(self.player, self.world_manager, self.quest_system, region_id)
        for text, color in notes:
            self.game.toast(text, color)
        if region is not None:
            self.game.begin_transition()
            self.came_from = self.region_id
            self.build_region(region)
            self.sound.play_music(region.music)
            self.sound.play_sfx("menu_select")
        return region is not None

    # ------------------------------------------------------------ interaction
    def nearest_interactable(self):
        f = self.field
        best, best_d = None, INTERACT_RANGE
        for n in self.npcs:
            d = math.hypot(n["x"] - f.px, n["y"] - f.py)
            if d < best_d:
                best, best_d = ("npc", n), d
        for g in self.gates:
            d = math.hypot(g["x"] - f.px, g["y"] - f.py)
            if d < best_d:
                best, best_d = ("gate", g), d
        if self.lair:
            d = math.hypot(self.lair["x"] - f.px, self.lair["y"] - f.py)
            if d < best_d + 20:
                best = ("lair", self.lair)
        return best

    def interact(self):
        target = self.nearest_interactable()
        if target is None:
            return False
        kind, obj = target
        if kind == "npc":
            self.game.pending_dialogue = obj["id"]
            self.state_machine.push(STATE_DIALOGUE)
        elif kind == "gate":
            if obj["to"] == TOWER_GATE:
                self.state_machine.push(STATE_TOWER_MAP)  # choose a floor (travel), the daily trial, or climb on
            elif obj["locked"]:
                self.game.toast(session.sealed_note(self.world_manager.get_region(obj["to"])), (240, 100, 90), 4.0)
            else:
                self.travel(obj["to"])
        elif kind == "lair":
            if obj["cleared"]:
                self.game.toast(t("notify.lair_cleared"), COLOR_TEXT_DIM)
            else:
                if (content.boss_data(obj["boss_id"]) or {}).get("final"):
                    # lets the ending screen send the player back to the Oracle for another ending
                    self.game.save_slot(CHECKPOINT_SLOT, "checkpoint")
                self.game.arena_request = {"mode": "boss", "boss_id": obj["boss_id"]}
                self.state_machine.push(STATE_BOSS_SCREEN)
        return True

    # ------------------------------------------------------------ events
    def handle_event(self, event):
        if self.dead_timer > 0:
            return
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.state_machine.push(STATE_PAUSE)
                return
            if event.key in HOTKEYS:
                self.state_machine.push(HOTKEYS[event.key])
                return
            if event.key == pygame.K_F5:
                ok = self.game.save_slot(0)
                self.game.toast(t("save.saved") if ok else t("save.failed"), (120, 230, 140) if ok else (240, 100, 90))
                return
        action = self.input.handle_event(event, self.view)
        if action == "interact":
            self.interact()
        elif action == "potion":
            if not self.field.drink_potion():
                self.game.toast(t("notify.no_potion") if self.player.potions <= 0 else t("notify.hp_full"),
                                COLOR_TEXT_DIM, 1.5)
        elif action == "pause":
            self.state_machine.push(STATE_PAUSE)

    # ------------------------------------------------------------ update
    def update(self, dt):
        if self.field is None:
            return
        self.world_manager.update(dt)
        if self.dead_timer > 0:
            self.dead_timer -= dt
            self.field.update(dt)
            self.view.consume(self.field.drain_events())
            self.view.update(dt)
            if self.dead_timer <= 0:
                self._respawn()
            return
        self.atmosphere.update(dt, self.view.cam_x, self.view.cam_y)
        if self.view.hitstop > 0:  # brief freeze on critical hits gives impact
            self.view.hitstop -= dt
            self.view.update(dt)
            return
        self.input.apply(self.field)
        self.field.update(dt)
        for ev in self.view.consume(self.field.drain_events()):
            self._gameplay_event(ev)
        self.view.update(dt)
        # respawn monsters over time
        if len(self.field.alive_enemies()) < self.target_enemies():
            self.spawn_timer += dt
            if self.spawn_timer >= SPAWN_INTERVAL:
                self.spawn_timer = 0.0
                self._spawn()
        if self.player.stats.level > self.last_level:
            self._level_up_fx()
        self.last_level = self.player.stats.level
        target = self.nearest_interactable()
        self.prompt = ""
        if target:
            kind, obj = target
            key = "E"  # same label on the touch button
            if kind == "npc":
                self.prompt = t("prompt.talk", key=key, name=obj["label"])
            elif kind == "gate":
                self.prompt = t("prompt.travel", key=key, name=obj["label"])
            elif kind == "lair":
                self.prompt = t("prompt.lair", key=key) if not obj["cleared"] else t("notify.lair_cleared")

    def _gameplay_event(self, ev):
        kind = ev[0]
        if kind == "kill":
            enemy = ev[1]
            for text, color in session.grant_kill(self.player, self.quest_system, enemy, self.rng):
                self.game.toast(text, color, 2.5)
            self._refresh_markers()
        elif kind == "player_dead":
            self.dead_timer = 2.5
            self.sound.play_sfx("death")
        elif kind == "message":
            self.game.toast(t(ev[1], **ev[2]), COLOR_TEXT_DIM, 1.2)

    def _level_up_fx(self):
        self.sound.play_sfx("levelup")
        particle_system.emit(self.field.px, self.field.py, COLOR_GOLD, count=40, speed=180, life=0.9, size=4)

    def _respawn(self):
        for text, color in session.on_player_death(self.player, self.world_manager):
            self.game.toast(text, color, 4.0)
        self.field = None
        self.region_id = None
        self._ensure_region()
        self.sound.play_music(self.region.music)

    # ------------------------------------------------------------ draw
    def _goal(self):
        """Where the current objective is: ``(hud_text, x_in_this_region_or_None)``.

        Players got lost between regions; the HUD now names the next region on the way
        and an arrow points at the gate, NPC or lair to head for."""
        qs = self.quest_system
        if not qs or not qs.quest_log:
            return "", None
        active = qs.quest_log.get_active()
        if not active:
            return "", None
        main = sorted(active, key=lambda q: q.type != "main")[0]
        obj = next((o for o in main.objectives if not o.completed), None)
        if obj is None:
            return main.title, None
        text = f"{main.title}: {obj.text}" + (f" {obj.current}/{obj.amount}" if obj.amount > 1 else "")
        here = self.region_id
        target_region, target_x = None, None
        regions = list(self.world_manager.world_map.regions.values())
        if obj.obj_type == "talk":
            target_region = next((r.id for r in regions if any(n["id"] == obj.target for n in r.npcs)), None)
            npc = next((n for n in self.npcs if n["id"] == obj.target), None)
            target_x = npc["x"] if npc else None
        elif obj.obj_type == "reach":
            target_region = obj.target
        elif obj.obj_type == "boss":
            target_region = next((r.id for r in regions if r.boss and r.boss.get("id") == obj.target), None)
            target_x = self.lair["x"] if self.lair and self.lair["boss_id"] == obj.target else None
        elif obj.obj_type == "kill":
            if not (self.region and obj.target in (self.region.enemies or [])):
                target_region = next((r.id for r in regions if obj.target in (r.enemies or [])
                                      and session.region_open(self.player, r)), None)
        elif obj.obj_type == "tower":
            target_region = "ashen_capital"
            tower = next((g for g in self.gates if g["to"] == TOWER_GATE), None)
            target_x = tower["x"] if tower else None
        if target_region and target_region != here:
            step = self._next_step(here, target_region)
            gate = next((g for g in self.gates if g["to"] == step), None)
            if gate is not None:
                other = self.world_manager.get_region(step)
                text += "  " + t("hud.goal_via", region=other.display_name if other else step)
                return text, gate["x"]
        return text, target_x if target_region in (None, here) else None

    def _next_step(self, start, goal):
        """First region on the shortest road from ``start`` to ``goal`` (breadth-first)."""
        prev, queue = {start: None}, [start]
        while queue:
            cur = queue.pop(0)
            if cur == goal:
                break
            for nxt in (self.world_manager.get_region(cur).connections if self.world_manager.get_region(cur) else []):
                if nxt not in prev:
                    prev[nxt] = cur
                    queue.append(nxt)
        if goal not in prev:
            return None
        step = goal
        while prev[step] != start and prev[step] is not None:
            step = prev[step]
        return step

    def _draw_goal_arrow(self, surface, target_x):
        """A gold chevron over the goal, or at the screen edge pointing to it."""
        sx = target_x - self.view.cam_x
        pulse = 0.5 + 0.5 * math.sin(pygame.time.get_ticks() / 260)
        gold = (255, 214, 120)
        if 40 < sx < LOGICAL_WIDTH - 40:
            y = 150 + pulse * 8
            pygame.draw.polygon(surface, gold, [(sx - 12, y), (sx + 12, y), (sx, y + 14)])
            return
        x = 26 if sx <= 40 else LOGICAL_WIDTH - 26
        d = -1 if sx <= 40 else 1
        y = LOGICAL_HEIGHT // 2
        off = pulse * 6 * d
        pygame.draw.polygon(surface, gold, [(x + off + 12 * d, y), (x + off - 6 * d, y - 16), (x + off - 6 * d, y + 16)])

    def draw(self, surface):
        if getattr(self, "_labels_lang", None) != self.game.loc.get_language() and self.field is not None:
            self._refresh_labels()
        if self.field is None:
            return
        scheduler = self.world_manager.scheduler
        for npc in self.npcs:
            activity = scheduler.get_npc_activity(npc["id"]) if scheduler else "idle"
            npc["activity"] = "" if activity == "idle" else t(f"npc_activity.{activity}", default="")
        self.view.draw(surface, self.npcs, self.gates, self.lair)
        self.atmosphere.draw(surface)
        if self.game.quality.get("ambient", True):
            daylight = self.world_manager.scheduler.daylight() if self.world_manager.scheduler else 1.0
            alpha = int(120 * (1.0 - daylight))
            if alpha > 8:
                shade = pygame.Surface((LOGICAL_WIDTH, LOGICAL_HEIGHT), pygame.SRCALPHA)
                shade.fill((10, 12, 40, alpha))
                surface.blit(shade, (0, 0))
        self.grade(surface, self.region.id if self.region else "menu")
        touch = self.game.touch_controls_enabled()
        place = self.region.display_name if self.region else ""
        if place and scheduler:
            day, hour, minute = scheduler.clock()
            place = f"{place}  ·  {t('hud.clock', day=day, time=f'{hour:02d}:{minute:02d}')}"
        goal_text, goal_x = self._goal()
        draw_hud(self.ui, surface, self.player, self.field, place, goal_text, show_keys=not touch,
                 covered=getattr(self, "covered", False))
        if goal_x is not None and not self.dead_timer > 0:
            self._draw_goal_arrow(surface, goal_x)
        if not touch:
            draw_minimap(surface, self.field, self.npcs, self.gates, self.lair)
        if self.prompt:
            self.ui.draw_text(surface, self.prompt, LOGICAL_WIDTH // 2, LOGICAL_HEIGHT - 120, size=20,
                              color=(255, 230, 150), center=True, shadow=True)
        self.input.draw(self.ui, surface, self.player, self.field)
        if not touch:
            self.ui.draw_text(surface, t("hud.controls"), 12, LOGICAL_HEIGHT - 26, size=13, color=COLOR_TEXT_DIM)
        if self.dead_timer > 0:
            self.dim(surface, 160)
            self.ui.draw_text(surface, t("hud.you_died"), LOGICAL_WIDTH // 2, LOGICAL_HEIGHT // 2 - 20, size=56,
                              color=(220, 60, 60), center=True, shadow=True)
            self.ui.draw_text(surface, t("hud.respawn"), LOGICAL_WIDTH // 2, LOGICAL_HEIGHT // 2 + 40, size=20,
                              color=COLOR_TEXT_DIM, center=True)

"""Training screen: plays one exercise (training/minigames.py) for a master, a floor trial or a
fusion, then reports the score. Keyboard, mouse and touch:

* arrows / WASD: directions; Space / Enter: confirm; Shift / X: the second channel;
* mouse or finger: tap the play area. Exercises that are held (energy, meditation) read a held
  finger or mouse button on the left / right half of the screen.

``game.training_request``: {"kind", "variant", "difficulty", "threshold", "callback(score, bonus)",
"title", "howto" (optional text replacing the standard instruction)}.
"""

import math

import pygame

from config import COLOR_GOLD, COLOR_TEXT, COLOR_TEXT_DIM, LOGICAL_WIDTH
from localization.localization_manager import t
from training import minigames
from training.minigames import H, W
from ui.screens.base_screen import BaseScreen
from ui.ui_manager import MenuList

AREA = pygame.Rect((LOGICAL_WIDTH - W) // 2, 190, W, H)
KEYS = {pygame.K_UP: "up", pygame.K_w: "up", pygame.K_DOWN: "down", pygame.K_s: "down",
        pygame.K_LEFT: "left", pygame.K_a: "left", pygame.K_RIGHT: "right", pygame.K_d: "right",
        pygame.K_SPACE: "confirm", pygame.K_RETURN: "confirm", pygame.K_KP_ENTER: "confirm",
        pygame.K_LSHIFT: "alt", pygame.K_RSHIFT: "alt", pygame.K_x: "alt"}
HELD_KINDS = ("energy_hold", "meditation")
GOOD, BAD = (130, 220, 150), (235, 110, 95)


class TrainingScreen(BaseScreen):
    cinematic = True

    def __init__(self, game):
        super().__init__(game)
        self.menu = MenuList(game, [], LOGICAL_WIDTH // 2, 470, width=320, height=48)
        self.request = {}
        self.game_obj = None
        self.attempt = 0
        self.reported = False
        self.pointer_holds = {}  # finger/mouse id -> action

    def on_enter(self):
        self.request = self.game.training_request or {"kind": "energy_hold", "threshold": 50}
        self.game.training_request = None
        self.attempt = 0
        self._start()

    def _start(self):
        r = self.request
        self.attempt += 1
        seed = hash((r.get("kind"), r.get("variant"), r.get("title"), self.attempt)) & 0xFFFF
        self.game_obj = minigames.create(r["kind"], r.get("difficulty", 1), r.get("variant"), seed)
        self.reported = False
        self.intro = 2.5  # read the instruction before the clock starts
        self.pointer_holds = {}

    # ------------------------------------------------------------ input
    def _pointer_action(self, pos):
        if self.game_obj.kind == "energy_hold":
            if getattr(self.game_obj, "channels", 1) == 2:
                return "confirm" if pos[0] < LOGICAL_WIDTH / 2 else "alt"
            return "confirm"
        if self.game_obj.kind == "meditation":
            local = (pos[0] - AREA.x, pos[1] - AREA.y)
            if abs(local[0] - W / 2) < 120 and local[1] < 160:
                return None  # the bell: a tap, not a hold
            return "left" if pos[0] < LOGICAL_WIDTH / 2 else "right"
        return None

    def handle_event(self, event):
        g = self.game_obj
        if g.done:
            if self.is_back(event):
                self._leave()
                return
            self.menu.handle_event(event, self._menu)
            return
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self._leave(give_up=True)
                return
            action = KEYS.get(event.key)
            if action:
                self.intro = 0
                g.press(action)
        elif event.type == pygame.KEYUP:
            action = KEYS.get(event.key)
            if action:
                g.release(action)
        elif event.type in (pygame.MOUSEBUTTONDOWN, pygame.FINGERDOWN):
            if event.type == pygame.MOUSEBUTTONDOWN and (getattr(event, "touch", False) or event.button != 1):
                return
            pos = event.pos
            self.intro = 0
            key = getattr(event, "finger_id", "mouse")
            held = self._pointer_action(pos) if g.kind in HELD_KINDS else None
            if held:
                self.pointer_holds[key] = held
                g.press(held)
            if AREA.collidepoint(pos):
                g.tap(pos[0] - AREA.x, pos[1] - AREA.y)
        elif event.type in (pygame.MOUSEBUTTONUP, pygame.FINGERUP):
            key = getattr(event, "finger_id", "mouse")
            held = self.pointer_holds.pop(key, None)
            if held and held not in self.pointer_holds.values():
                g.release(held)

    def _menu(self, action):
        if action == "retry":
            self._start()
        else:
            self._leave()

    def _leave(self, give_up=False):
        g = self.game_obj
        if not self.reported and g.done:
            self._report()
        elif give_up and not g.done:
            cb = self.request.get("callback")
            if cb:
                cb(0, False)
        self.state_machine.pop()

    def _report(self):
        self.reported = True
        cb = self.request.get("callback")
        if cb:
            cb(self.game_obj.score(), self.game_obj.bonus)

    # ------------------------------------------------------------ update
    def update(self, dt):
        g = self.game_obj
        if g.done:
            return
        if self.intro > 0:
            self.intro -= dt
            return
        was = g.done
        g.update(dt)
        if g.done and not was:
            passed = g.score() >= self.request.get("threshold", 0)
            self.sound.play_sfx("quest_complete" if passed else "menu_back")
            items = [(t("train.leave"), "leave")]
            if not passed:
                items.insert(0, (t("train.retry"), "retry"))
            self.menu.set_items(items)

    # ------------------------------------------------------------ draw
    def draw(self, surface):
        self.fill(surface)
        self.dim(surface, 120)
        r, g = self.request, self.game_obj
        self.ui.draw_title(surface, r.get("title") or t(f"train.kind_{g.kind}"), y=40)
        howto = r.get("howto") or t(f"train.howto_{g.kind}" + (f"_{g.variant}" if g.variant else ""),
                                    default=t(f"train.howto_{g.kind}"))
        self.ui.draw_text(surface, howto, LOGICAL_WIDTH // 2, 92, size=17, color=COLOR_TEXT_DIM, center=True,
                          width=980, max_lines=3)
        self.ui.draw_panel(surface, AREA.x - 10, AREA.y - 10, AREA.w + 20, AREA.h + 20, alpha=210)
        canvas = surface.subsurface(AREA)
        getattr(self, f"_draw_{g.kind}")(canvas, g)
        for key, x, y, ttl, good in g.feedback:
            self.ui.draw_text(canvas, t(key), int(x), int(y - (0.8 - ttl) * 30), size=20,
                              color=GOOD if good else BAD, center=True, shadow=True)
        # progress, score, mistakes
        self.ui.draw_bar(surface, AREA.x, AREA.bottom + 18, AREA.w, 8, g.progress, (150, 130, 220))
        self.ui.draw_text(surface, t("train.status", score=g.score(), need=r.get("threshold", 0), mistakes=g.mistakes),
                          LOGICAL_WIDTH // 2, AREA.bottom + 46, size=17, color=COLOR_TEXT, center=True)
        if self.intro > 0 and not g.done:
            self.ui.draw_text(surface, t("train.ready"), LOGICAL_WIDTH // 2, AREA.centery, size=40,
                              color=COLOR_GOLD, center=True, shadow=True)
        if g.done:
            self._draw_result(surface)

    def _draw_result(self, surface):
        g, r = self.game_obj, self.request
        self.dim(surface, 170)
        passed = g.score() >= r.get("threshold", 0)
        self.ui.draw_text(surface, t("train.passed") if passed else t("train.failed"), LOGICAL_WIDTH // 2, 250,
                          size=44, color=GOOD if passed else BAD, center=True, shadow=True)
        self.ui.draw_text(surface, t("train.result", score=g.score(), need=r.get("threshold", 0), mistakes=g.mistakes),
                          LOGICAL_WIDTH // 2, 310, size=21, color=COLOR_TEXT, center=True)
        if g.bonus:
            self.ui.draw_text(surface, t("train.bonus"), LOGICAL_WIDTH // 2, 352, size=19, color=COLOR_GOLD,
                              center=True)
            hint = t(f"train.bonus_{g.kind}" + (f"_{g.variant}" if g.variant else ""), default=t(f"train.bonus_{g.kind}"))
            self.ui.draw_text(surface, hint, LOGICAL_WIDTH // 2, 384, size=16, color=COLOR_TEXT_DIM, center=True,
                              width=900, max_lines=2)
        elif not passed:
            self.ui.draw_text(surface, t(f"train.tip_{g.kind}" + (f"_{g.variant}" if g.variant else ""),
                                         default=t(f"train.tip_{g.kind}")),
                              LOGICAL_WIDTH // 2, 360, size=17, color=(230, 200, 140), center=True, width=900,
                              max_lines=3)
        self.menu.draw(surface, self.ui)

    # one drawer per exercise ------------------------------------------------
    def _draw_energy_hold(self, c, g):
        for ch in range(g.channels):
            x = W // 2 - 60 if g.channels == 1 else (W // 3 if ch == 0 else 2 * W // 3) - 60
            bar = pygame.Rect(x, 30, 120, H - 60)
            pygame.draw.rect(c, (30, 26, 40), bar, border_radius=10)
            lo, hi = g.band(ch)
            band = pygame.Rect(bar.x, bar.bottom - hi * bar.h, bar.w, (hi - lo) * bar.h)
            pygame.draw.rect(c, (70, 120, 90), band, border_radius=6)
            pygame.draw.rect(c, GOOD, band, 2, border_radius=6)
            level_y = bar.bottom - g.level[ch] * bar.h
            inside = lo <= g.level[ch] <= hi
            color = (120, 200, 255) if inside else (235, 140, 100)
            fill = pygame.Rect(bar.x + 10, level_y, bar.w - 20, bar.bottom - level_y)
            pygame.draw.rect(c, color, fill, border_radius=8)
            pygame.draw.line(c, (255, 255, 255), (bar.x - 8, level_y), (bar.right + 8, level_y), 3)
            label = "Space" if ch == 0 else "Shift"
            self.ui.draw_text(c, label if g.channels == 2 else "Space / ↑", bar.centerx, bar.bottom + 8, size=14,
                              color=COLOR_TEXT_DIM, center=True)
        if g.variant == "heat":
            self.ui.draw_bar(c, W - 220, 30, 180, 12, min(1.0, g.heat / 1.5), (240, 120, 60))
            self.ui.draw_text(c, t("train.heat"), W - 130, 50, size=14, color=(240, 160, 100), center=True)

    def _draw_sword_rhythm(self, c, g):
        line_x = 160
        pygame.draw.line(c, COLOR_GOLD, (line_x, 30), (line_x, H - 30), 3)
        rows = {"up": 80, "right": 165, "down": 250, "left": 335}
        arrows = {"up": "↑", "right": "→", "down": "↓", "left": "←"}
        for d, y in rows.items():
            pygame.draw.line(c, (50, 44, 62), (line_x, y), (W - 20, y), 1)
            self.ui.draw_text(c, arrows[d], 60, y - 14, size=26, color=COLOR_TEXT_DIM, center=True)
        speed = (W - 20 - line_x) / g.TRAVEL
        for n in g.notes:
            dt = n["t"] - g.time
            if n["hit"] is not None and n["hit"] not in ("let_pass",) or dt > g.TRAVEL or dt < -0.4:
                continue
            x = line_x + dt * speed
            y = rows[n["dir"]]
            color = (220, 70, 70) if n["feint"] else (230, 220, 200)
            pygame.draw.circle(c, color, (int(x), y), 22)
            self.ui.draw_text(c, arrows[n["dir"]], int(x), y - 14, size=24, color=(30, 20, 30), center=True)
        self.ui.draw_text(c, t("train.combo", n=g.combo), W - 90, 20, size=16, color=COLOR_GOLD, center=True)

    def _draw_reaction_dodge(self, c, g):
        lane_w = W // 3
        for i in range(3):
            rect = pygame.Rect(i * lane_w + 8, 20, lane_w - 16, H - 40)
            pygame.draw.rect(c, (34, 30, 44), rect, border_radius=8)
        for b in g.blows:
            dt = b["t"] - g.time
            if b["done"] or dt > g.warn:
                continue
            k = 1 - dt / g.warn
            rect = pygame.Rect(b["lane"] * lane_w + 8, 20, lane_w - 16, H - 40)
            shade = pygame.Surface(rect.size, pygame.SRCALPHA)
            alpha = int(40 + 150 * k)
            flicker = b["fake"] and int(g.time * 14) % 2
            shade.fill((220, 70, 60, alpha // (2 if flicker else 1)))
            c.blit(shade, rect)
            pygame.draw.rect(c, (255, 120, 100), rect, 2, border_radius=8)
        hx = g.lane * lane_w + lane_w // 2
        pygame.draw.circle(c, (120, 200, 255), (hx, H - 80), 26)
        pygame.draw.circle(c, (255, 255, 255), (hx, H - 80), 26, 2)

    def _draw_rune_circuit(self, c, g):
        lit = g.lit_index()
        for i in range(g.NODES):
            x, y = g.node_pos(i)
            color = (80, 70, 110)
            if lit is not None and g.pattern[lit] == i:
                color = (200, 170, 255)
            if i in g.input[-1:]:
                color = (130, 220, 150)
            pygame.draw.circle(c, color, (int(x), int(y)), 30)
            pygame.draw.circle(c, (230, 220, 255), (int(x), int(y)), 30, 2)
            if g.show <= 0 and i == g.cursor:
                pygame.draw.circle(c, COLOR_GOLD, (int(x), int(y)), 38, 3)
        for a, b in zip(g.input, g.input[1:], strict=False):
            pygame.draw.line(c, (130, 220, 150), g.node_pos(a), g.node_pos(b), 4)
        state = t("train.watch") if g.show > 0 else t("train.trace", done=len(g.input), total=len(g.pattern))
        self.ui.draw_text(c, state, W // 2, H // 2 - 12, size=18, color=COLOR_TEXT, center=True)
        self.ui.draw_text(c, t("train.round", n=g.round + 1, total=g.rounds) + "   " + "♥" * g.lives, W // 2, 14,
                          size=16, color=COLOR_GOLD, center=True)

    def _draw_meditation(self, c, g):
        for b in range(g.balances):
            y = 250 if g.balances == 1 else (220 + b * 110)
            pygame.draw.line(c, (70, 64, 90), (100, y), (W - 100, y), 4)
            zone = pygame.Rect(0, 0, int((W - 200) * 0.28), 30)
            zone.center = (W // 2, y)
            pygame.draw.rect(c, (60, 100, 80), zone, border_radius=8)
            x = W // 2 + g.pos[b] * (W - 200) / 2
            pygame.draw.circle(c, (230, 220, 255), (int(x), y), 18)
        cue = g.active_cue()
        bell = (W // 2, 80)
        if cue:
            looks_true = cue["true"] or g.variant == "kain"
            color = (255, 210, 110) if looks_true else (150, 150, 170)
            k = 1 - (g.time - cue["t"]) / 1.2
            pygame.draw.circle(c, color, bell, int(30 + 12 * math.sin(g.time * 20) * k))
        pygame.draw.circle(c, (120, 110, 140), bell, 34, 2)

    def _draw_tactics(self, c, g):
        icons = {"strike": "⚔", "guard": "▣", "charge": "▲", "feint": "⚔"}
        self.ui.draw_text(c, t("train.foe_intent", intent=t(f"train.intent_{g.shown_intent()}")), W // 2, 30,
                          size=22, color=(240, 160, 120), center=True)
        self.ui.draw_text(c, icons[g.shown_intent()], W // 2, 70, size=48, color=(240, 160, 120), center=True)
        self.ui.draw_bar(c, 60, 150, 320, 16, max(0, g.hp) / 6, (120, 200, 140), label=t("train.you", hp=max(0, g.hp)))
        self.ui.draw_bar(c, W - 380, 150, 320, 16, max(0, g.foe_hp) / (10 + 2 * g.difficulty), (220, 90, 80),
                         label=t("train.foe", hp=max(0, g.foe_hp)))
        self.ui.draw_text(c, t("train.focus", n=g.focus) + "   " + t("train.turn", n=g.turn + 1, total=g.max_turns)
                          + f"   {max(0, g.turn_left):.0f}s", W // 2, 190, size=16, color=COLOR_TEXT_DIM, center=True)
        y = 230
        for intent, move, dealt, taken in g.log[-3:]:
            self.ui.draw_text(c, t("train.log", intent=t(f"train.intent_{intent}"), move=t(f"train.move_{move}"),
                                   dealt=dealt, taken=taken), W // 2, y, size=15, color=COLOR_TEXT_DIM, center=True)
            y += 22
        bw = W // 4
        for i, move in enumerate(g.MOVES):
            rect = pygame.Rect(i * bw + 8, H - 100, bw - 16, 80)
            self.ui.draw_button(c, rect, t(f"train.move_{move}"), hovered=i == g.selected, size=20,
                                enabled=move != "break" or g.focus > 0)

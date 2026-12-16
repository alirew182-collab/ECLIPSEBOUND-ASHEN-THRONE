"""Tower map: travel to any floor the hero has opened, see stars, Seals and records, and start the
daily trial.

Left: the ten strata with their stars. Right: the ten floors of the selected stratum; below them the
selected floor's card. A floor is open when it was cleared or is the next one to climb.

Keyboard: Up/Down stratum, Left/Right floor, Enter go, D daily trial, Esc back.
Mouse / touch: tap a stratum, tap a floor, tap it again (or the button) to go.
"""

import pygame

from config import COLOR_GOLD, COLOR_PANEL_HOVER, COLOR_TEXT, COLOR_TEXT_DIM, LOGICAL_WIDTH, STATE_BOSS_SCREEN
from localization.localization_manager import loc_text, t
from progression import relics
from tower import daily, endless, floors, stars
from ui.screens.base_screen import BaseScreen
from ui.ui_manager import MenuList

STRATA_X, STRATA_Y, STRATA_W, STRATA_H = 40, 110, 330, 50
TILE_X, TILE_Y, TILE_W, TILE_H, TILE_GAP = 400, 110, 160, 92, 10
LOCKED, GOOD, SEAL = (90, 84, 100), (130, 220, 150), (255, 200, 110)


class TowerMapScreen(BaseScreen):
    def __init__(self, game):
        super().__init__(game)
        self.stratum = 0
        self.floor = 1
        self.menu = MenuList(game, [], 1050, 452, width=340, height=46, size=19)

    # ------------------------------------------------------------ state
    def on_enter(self):
        self.floor = self.player.tower.next_floor()
        self.stratum = (self.floor - 1) // 10
        self._refresh()

    def is_open(self, floor):
        return floor in self.player.tower.completed_floors or floor <= self.player.tower.next_floor()

    def _refresh(self):
        items = []
        if self.is_open(self.floor):
            items.append((t("tower.go_floor", floor=self.floor), "go"))
        trial = daily.trial(self.player)
        done = trial["date"] in self.player.ranking.daily
        items.append((t("tower.daily_button") + (" ✓" if done else ""), "daily"))
        if endless.unlocked(self.player):
            items.append((t("tower.endless_button", best=self.player.ranking.endless_best or "—"), "endless"))
        items.append((t("common.back"), "back"))
        self.menu.set_items(items)

    def _act(self, action):
        if action == "back":
            self.back()
        elif action == "go" and self.is_open(self.floor):
            self._start({"mode": "tower", "floor": self.floor})
        elif action == "endless" and endless.unlocked(self.player):
            self._start({"mode": "tower", "floor": endless.START})
        elif action == "daily":
            trial = daily.trial(self.player)
            self._start({"mode": "tower", "floor": trial["floor"], "daily": trial})

    def _start(self, request):
        self.sound.play_sfx("menu_select")
        self.game.arena_request = request
        self.state_machine.replace(STATE_BOSS_SCREEN)

    def _select(self, floor):
        self.floor = max(1, min(floors.total_floors(), floor))
        self.stratum = (self.floor - 1) // 10
        self.sound.play_sfx("menu_move")
        self._refresh()

    # ------------------------------------------------------------ input
    def stratum_rect(self, i):
        return pygame.Rect(STRATA_X, STRATA_Y + i * (STRATA_H + 4), STRATA_W, STRATA_H)

    def tile_rect(self, k):
        col, row = k % 5, k // 5
        return pygame.Rect(TILE_X + col * (TILE_W + TILE_GAP), TILE_Y + row * (TILE_H + TILE_GAP), TILE_W, TILE_H)

    def handle_event(self, event):
        if self.is_back(event):
            self.back()
            return
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self._select(self.floor - 10 if self.floor > 10 else self.floor)
                return
            if event.key == pygame.K_DOWN:
                self._select(self.floor + 10 if self.floor <= floors.total_floors() - 10 else self.floor)
                return
            if event.key == pygame.K_LEFT:
                self._select(self.floor - 1)
                return
            if event.key == pygame.K_RIGHT:
                self._select(self.floor + 1)
                return
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self._act("go")
                return
            if event.key == pygame.K_d:
                self._act("daily")
                return
        if event.type in (pygame.MOUSEBUTTONDOWN, pygame.FINGERDOWN) and getattr(event, "button", 1) == 1:
            pos = event.pos
            for i in range(len(floors.strata())):
                if self.stratum_rect(i).collidepoint(pos):
                    self._select(i * 10 + 1)
                    return
            for k in range(10):
                if self.tile_rect(k).collidepoint(pos):
                    floor = self.stratum * 10 + k + 1
                    if floor == self.floor and self.is_open(floor):
                        self._act("go")
                    else:
                        self._select(floor)
                    return
        self.menu.handle_event(event, self._act)

    # ------------------------------------------------------------ draw
    def fill(self, surface):
        """The selected stratum's painting, softened, behind the map (falls back to the menu backdrop)."""
        from engine import art
        from engine.postfx import get_postfx
        name = f"tower_{floors.strata()[self.stratum]['id']}" if self.stratum < len(floors.strata()) else ""
        if not art.has_painted_background(name):
            super().fill(surface)
            return
        cache = self.__dict__.setdefault("_bg_cache", {})
        if name not in cache:
            cache.clear()
            cache[name] = get_postfx().blurred(art.background(name, "tower").convert(), scale=3, radius=2)
        surface.blit(cache[name], (0, 0))

    def draw(self, surface):
        self.fill(surface)
        self.dim(surface, 150)
        p = self.player
        self.ui.draw_title(surface, t("tower.map_title"), y=40)
        seals = sum(1 for i in range(1, 11) if relics.has(p, f"seal_{i}"))
        self.ui.draw_text(surface, t("tower.map_summary", stars=stars.total(p), max=stars.maximum(), seals=seals,
                                     cleared=len(p.tower.completed_floors)),
                          LOGICAL_WIDTH // 2, 76, size=16, color=COLOR_TEXT_DIM, center=True)
        for i, s in enumerate(floors.strata()):
            rect = self.stratum_rect(i)
            reached = s["first"] <= p.tower.next_floor() or any(f in p.tower.completed_floors for f in range(s["first"], s["last"] + 1))
            if i == self.stratum:
                pygame.draw.rect(surface, COLOR_PANEL_HOVER, rect, border_radius=6)
            name = loc_text(s["name"], s["id"]) if reached or not s.get("hidden_until_reached") else "???"
            got = sum(stars.of(p, f) for f in range(s["first"], s["last"] + 1))
            self.ui.draw_text(surface, f"{s['first']}–{s['last']}  {name}", rect.x + 10, rect.y + 6, size=16,
                              color=COLOR_TEXT if reached else LOCKED)
            self.ui.draw_text(surface, f"★ {got}/30", rect.right - 10, rect.y + 28, size=13, color=COLOR_GOLD if got else LOCKED,
                              align="right")
            if relics.has(p, f"seal_{i + 1}"):
                self.ui.draw_text(surface, t("tower.seal_short"), rect.x + 10, rect.y + 28, size=13, color=SEAL)
        for k in range(10):
            self._tile(surface, self.stratum * 10 + k + 1, self.tile_rect(k))
        self._card(surface)
        self.menu.draw(surface, self.ui)
        self.ui.draw_hint(surface, t("tower.map_hint"))

    def _tile(self, surface, floor, rect):
        data = floors.floor_data(floor) or {}
        open_ = self.is_open(floor)
        done = floor in self.player.tower.completed_floors
        bg = (48, 40, 58) if open_ else (26, 22, 30)
        pygame.draw.rect(surface, bg, rect, border_radius=8)
        border = COLOR_GOLD if floor == self.floor else ((90, 80, 110) if open_ else (40, 36, 46))
        pygame.draw.rect(surface, border, rect, 2, border_radius=8)
        color = COLOR_TEXT if open_ else LOCKED
        self.ui.draw_text(surface, str(floor), rect.x + 10, rect.y + 6, size=22, color=color, display=True)
        kind = data.get("kind", "waves")
        self.ui.draw_text(surface, t(f"tower.kind_{kind}"), rect.x + 10, rect.y + 38, size=12, color=COLOR_TEXT_DIM if open_ else LOCKED,
                          width=rect.width - 16, max_lines=1)
        n = stars.of(self.player, floor)
        self.ui.draw_text(surface, "★" * n + "☆" * (3 - n) if done else "", rect.x + 10, rect.y + 62, size=16, color=COLOR_GOLD)
        if floor % 10 == 0:
            self.ui.draw_text(surface, "◆", rect.right - 22, rect.y + 6, size=18,
                              color=SEAL if relics.has(self.player, f"seal_{floor // 10}") else LOCKED)
        elif floor % 5 == 0:
            self.ui.draw_text(surface, "⌂", rect.right - 22, rect.y + 6, size=18, color=GOOD if open_ else LOCKED)

    def _card(self, surface):
        p, floor = self.player, self.floor
        data = floors.floor_data(floor) or {}
        x, y, w = TILE_X, TILE_Y + 2 * (TILE_H + TILE_GAP) + 16, 600
        open_ = self.is_open(floor)
        self.ui.draw_text(surface, t("tower.floor_card", floor=floor, name=floors.floor_name(floor) if open_ else "???"),
                          x, y, size=22, color=COLOR_GOLD, display=True)
        if not open_:
            self.ui.draw_text(surface, t("tower.floor_locked"), x, y + 36, size=16, color=COLOR_TEXT_DIM, width=w)
        else:
            self.ui.draw_text(surface, loc_text(data.get("intro"), ""), x, y + 36, size=15, width=w, max_lines=3)
            rec = p.ranking.floor_records.get(floor)
            if rec:
                m, s = divmod(int(rec.get("time", 0)), 60)
                self.ui.draw_text(surface, t("tower.floor_record", time=f"{m}:{s:02d}", mistakes=rec.get("mistakes", 0),
                                             par=stars.par_time(floor)), x, y + 104, size=14, color=COLOR_TEXT_DIM)
            if data.get("secret"):
                found = p.story_flags.has_flag(f"tower_secret_{floor}")
                self.ui.draw_text(surface, t("tower.secret_here_found") if found else t("tower.secret_here"),
                                  x, y + 128, size=14, color=SEAL if found else COLOR_TEXT_DIM)
            if floor % 10 == 0 and not relics.has(p, f"seal_{floor // 10}"):
                hint = (relics.catalog().get(f"seal_{floor // 10}") or {}).get("hint")
                if hint and p.ranking.rank >= 1:  # rumours reach ranked climbers
                    self.ui.draw_text(surface, t("tower.seal_rumour", text=loc_text(hint, "")), x, y + 150, size=14,
                                      color=SEAL, width=w, max_lines=2)
        trial = daily.trial(p)
        best = p.ranking.daily.get(trial["date"])
        line = t("tower.daily_line", floor=trial["floor"], rule=t(f"tower.rule_{trial['rule']}"), limit=trial["limit"],
                 streak=daily.streak(p))
        if best:
            line += "  " + t("tower.daily_best", time=best["time"], mistakes=best["mistakes"])
        self.ui.draw_text(surface, line, x, 620, size=14, color=COLOR_TEXT_DIM, width=w, max_lines=2)

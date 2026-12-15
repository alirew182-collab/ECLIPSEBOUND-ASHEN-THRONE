"""Journal of secrets and memory echoes from previous cycles."""

import pygame

from config import COLOR_GOLD, COLOR_PANEL_HOVER, COLOR_TEXT, COLOR_TEXT_DIM, STATE_ENDINGS
from localization.localization_manager import loc_text, t
from ui.screens.base_screen import BaseScreen
from ui.ui_manager import ListView

TABS = ("secrets", "echoes", "paths")


class SecretJournalScreen(BaseScreen):
    def __init__(self, game):
        super().__init__(game)
        self.tab = "secrets"
        self.list = ListView(40, 160, 440, 460, row_h=44)
        self.tab_rects = {name: pygame.Rect(40 + i * 220, 100, 210, 42) for i, name in enumerate(TABS)}
        self.endings_rect = pygame.Rect(1010, 100, 230, 42)

    def on_enter(self):
        self.list.index = 0

    def entries(self):
        if self.tab == "secrets":
            journal = self.player.secret_journal
            revealed = journal.get_revealed()
            hidden = [e for e in journal.entries.values() if not e.revealed]
            return [("secret", e) for e in revealed + hidden]
        if self.tab == "paths":
            routes = sorted(self.player.route_manager.routes.values(), key=lambda r: (r.branch_point or 0, r.route_id))
            return [("path", r) for r in routes]
        return [("echo", e) for e in self.player.ngplus.memory_echoes.values()]

    def handle_event(self, event):
        if self.is_back(event) or (event.type == pygame.KEYDOWN and event.key == pygame.K_j):
            self.back()
            return
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_TAB, pygame.K_LEFT, pygame.K_RIGHT):
            self.tab = TABS[(TABS.index(self.tab) + 1) % len(TABS)]
            self.list.index = 0
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_y:
            self.game.endings_mode = "gallery"
            self.state_machine.push(STATE_ENDINGS)
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for name, rect in self.tab_rects.items():
                if rect.collidepoint(event.pos):
                    self.tab = name
                    self.list.index = 0
                    return
            if self.endings_rect.collidepoint(event.pos):
                self.game.endings_mode = "gallery"
                self.state_machine.push(STATE_ENDINGS)
                return
        self.list.handle_event(event, len(self.entries()))

    def draw(self, surface):
        self.fill(surface)
        self.ui.draw_title(surface, t("journal.title"), 40)
        mouse = self.game.mouse_pos()
        for name, rect in self.tab_rects.items():
            self.ui.draw_button(surface, rect, t(f"journal.tab_{name}"), hovered=self.tab == name or
                                rect.collidepoint(mouse), size=17)
        self.ui.draw_button(surface, self.endings_rect, t("journal.endings"), hovered=self.endings_rect.collidepoint(mouse),
                            size=17)
        entries = self.entries()
        self.ui.draw_panel(surface, 30, 150, 460, 480)
        if not entries:
            self.ui.draw_text(surface, t("journal.empty"), 260, 380, size=17, color=COLOR_TEXT_DIM, center=True,
                              width=400)
        active = self.player.route_manager.active_route
        for i, rect in self.list.rows(len(entries)):
            kind, e = entries[i]
            known = self._known(kind, e)
            if i == self.list.index:
                pygame.draw.rect(surface, COLOR_PANEL_HOVER, rect, border_radius=6)
            if kind == "path" and e.route_id == active:
                x = rect.right - 6 if self.game.loc.is_rtl() else rect.x + 2  # marker on the reading side
                pygame.draw.rect(surface, COLOR_GOLD, (x, rect.y + 8, 4, rect.h - 16), border_radius=2)
            title = (loc_text(e.name if kind == "path" else e.title, "")) if known else "???"
            self.ui.draw_text(surface, title, rect.x + 12, rect.y + 10, size=18,
                              color=COLOR_GOLD if known else COLOR_TEXT_DIM, width=410, max_lines=1)
        self.list.draw_scrollbar(surface, len(entries))
        self.ui.draw_panel(surface, 510, 150, 740, 480)
        if entries:
            kind, e = entries[min(self.list.index, len(entries) - 1)]
            known = self._known(kind, e)
            if kind == "path":
                self._draw_path(surface, e, active)
            elif known:
                self.ui.draw_text(surface, loc_text(e.title, ""), 530, 166, size=24, color=COLOR_GOLD, width=700)
                bounds = self.ui.draw_text(surface, loc_text(e.description, ""), 530, 206, size=16,
                                           color=COLOR_TEXT_DIM, width=700, max_lines=3)
                self.ui.draw_text(surface, loc_text(e.content, ""), 530, bounds.bottom + 14, size=18, width=700,
                                  max_lines=14, color=COLOR_TEXT)
            else:
                self.ui.draw_text(surface, t("journal.unknown"), 530, 166, size=22, color=COLOR_TEXT_DIM)
                self.ui.draw_text(surface, t(f"journal.cat_{e.category}", default=e.category), 530, 206, size=16,
                                  color=COLOR_TEXT_DIM)
                self.ui.draw_text(surface, t("journal.unknown_hint"), 530, 240, size=16, width=700,
                                  color=COLOR_TEXT_DIM)
        stats = self.player.story_flags
        self.ui.draw_text(surface, t("journal.knowledge", value=stats.get("knowledge")), 530, 600, size=15,
                          color=COLOR_TEXT_DIM)
        self.ui.draw_hint(surface, t("journal.hint"))

    @staticmethod
    def _known(kind, e):
        if kind == "secret":
            return e.revealed
        if kind == "path":
            return e.unlocked
        return True

    def _draw_path(self, surface, route, active):
        if not route.unlocked:
            self.ui.draw_text(surface, "???", 530, 166, size=24, color=COLOR_TEXT_DIM)
            cycle = route.unlock_conditions.get("min_playthroughs", 1)
            hint = t("journal.path_cycle", n=cycle) if cycle > 1 else t("journal.path_locked")
            self.ui.draw_text(surface, hint, 530, 206, size=16, width=700, color=COLOR_TEXT_DIM)
            return
        self.ui.draw_text(surface, loc_text(route.name, ""), 530, 166, size=24, color=COLOR_GOLD, width=700)
        status = ("journal.path_current" if route.route_id == active else
                  "journal.path_done" if route.completed else "journal.path_open")
        self.ui.draw_text(surface, t(status), 530, 204, size=16, color=COLOR_TEXT_DIM, width=700)
        self.ui.draw_text(surface, loc_text(route.description, ""), 530, 240, size=18, width=700, max_lines=8,
                          color=COLOR_TEXT)

"""Endings: the epilogue after the final boss, and the gallery of all endings."""

import pygame

from config import CHECKPOINT_SLOT, COLOR_GOLD, COLOR_PANEL_HOVER, COLOR_TEXT, COLOR_TEXT_DIM, LOGICAL_WIDTH, STATE_CHARACTER_CREATION
from localization.localization_manager import loc_text, safe_format, t
from story import content
from ui.screens.base_screen import BaseScreen
from ui.ui_manager import ListView, MenuList


def seen_ending_ids(game):
    profile = game.ngplus_profile() or {}
    return {r.get("ending_id") for r in profile.get("completed_playthroughs", [])}


class EndingsScreen(BaseScreen):
    cinematic = True  # scene change: cross-fade in (see Game.render)
    def __init__(self, game):
        super().__init__(game)
        self.mode = "gallery"
        self.list = ListView(40, 120, 420, 500, row_h=46)
        self.menu = MenuList(game, [], LOGICAL_WIDTH // 2, 560, width=420, height=50)
        self.chars = 0.0
        self.ending = None
        self.pages = []  # the epilogue, then one page per coda this run earned
        self.page = 0

    def on_enter(self):
        self.mode = getattr(self.game, "endings_mode", "gallery")
        self.game.endings_mode = "gallery"
        self.chars = 0.0
        if self.mode == "reached":
            eid = self.game.reached_ending
            self.ending = next((e for e in self.endings() if e["ending_id"] == eid), None)
            self.pages = self._pages(self.ending) if self.ending else []
            self.page = 0
            items = [(t("endings.new_cycle"), "ngplus"), (t("endings.to_menu"), "menu")]
            if self.game.save_manager.save_exists(CHECKPOINT_SLOT):
                items.insert(0, (t("endings.back_to_oracle"), "oracle"))
            self.menu.set_items(items)
            self.sound.play_music("ending")
        self.list.index = 0

    @staticmethod
    def endings():
        return sorted(content.load("story_endings").get("endings", []), key=lambda e: -e.get("priority", 0))

    def _menu(self, action):
        if action == "oracle":
            ok, _msg = self.game.load_slot(CHECKPOINT_SLOT)
            if ok:
                return
            action = "menu"
        if action == "ngplus":
            self.game.ngplus_requested = True
            self.game.player = None
            self.state_machine.change(STATE_CHARACTER_CREATION)
        else:
            self.game.quit_to_menu()

    def epilogue(self, ending):
        name = self.player.name if self.player else ""
        return safe_format(loc_text(ending.get("epilogue_text"), ""), player_name=name)

    def _pages(self, ending):
        pages = [self.epilogue(ending)]
        if self.player is not None:
            from types import SimpleNamespace

            from story import director
            pages += director.ending_codas(SimpleNamespace(ending_id=ending["ending_id"]), self.player)
        return pages

    def current_text(self):
        return self.pages[self.page] if self.pages else ""

    def handle_event(self, event):
        if self.mode == "reached":
            text = self.current_text()
            pressed = event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN)
            if self.chars < len(text):
                if pressed:
                    self.chars = len(text)
                return
            if self.page < len(self.pages) - 1:
                if pressed:
                    self.page += 1
                    self.chars = 0.0
                return
            self.menu.handle_event(event, self._menu)
            return
        if self.is_back(event):
            self.back()
            return
        self.list.handle_event(event, len(self.endings()))

    def update(self, dt):
        self.chars += dt * 45

    def draw(self, surface):
        self.fill(surface)
        if self.mode == "reached":
            self._draw_reached(surface)
        else:
            self._draw_gallery(surface)

    def _draw_reached(self, surface):
        if self.ending is None:
            self.ui.draw_title(surface, t("endings.title"), 60)
            self.menu.draw(surface, self.ui)
            return
        self.ui.draw_text(surface, t("endings.reached"), LOGICAL_WIDTH // 2, 60, size=20, color=COLOR_TEXT_DIM,
                          center=True)
        self.ui.draw_title(surface, loc_text(self.ending.get("name"), ""), 110)
        text = self.current_text()
        self.ui.draw_text(surface, text[:int(self.chars)], 160, 170, size=21, width=LOGICAL_WIDTH - 320,
                          color=COLOR_TEXT)
        if len(self.pages) > 1:
            self.ui.draw_text(surface, f"{self.page + 1} / {len(self.pages)}", LOGICAL_WIDTH - 160, 150, size=15,
                              color=COLOR_TEXT_DIM, align="right")
        if self.chars >= len(text) and self.page >= len(self.pages) - 1:
            self.menu.draw(surface, self.ui)
        else:
            self.ui.draw_hint(surface, t("dialogue.continue"))

    def _draw_gallery(self, surface):
        self.ui.draw_title(surface, t("endings.title"), 40)
        endings = self.endings()
        seen = seen_ending_ids(self.game)
        if self.player is not None:
            seen |= set(self.player.ending_manager.seen_endings)
        from story.endings import normal_ending_ids
        normal = set(normal_ending_ids())
        self.ui.draw_text(surface, t("endings.count", seen=len(seen & {e["ending_id"] for e in endings}),
                                     total=len(endings)) + "   ·   " +
                          t("endings.seen_count", count=len(seen & normal), total=len(normal)),
                          40, 90, size=17, color=COLOR_TEXT_DIM)
        self.ui.draw_panel(surface, 30, 110, 440, 520)
        for i, rect in self.list.rows(len(endings)):
            e = endings[i]
            known = e["ending_id"] in seen
            if i == self.list.index:
                pygame.draw.rect(surface, COLOR_PANEL_HOVER, rect, border_radius=6)
            name = loc_text(e.get("name"), e["ending_id"]) if known else "???"
            self.ui.draw_text(surface, name, rect.x + 12, rect.y + 10, size=19,
                              color=COLOR_GOLD if known else COLOR_TEXT_DIM)
            self.ui.draw_text(surface, t(f"endings.cat_{e.get('category', 'neutral')}", default=e.get("category", "")),
                              rect.right - 10, rect.y + 13, size=14, color=COLOR_TEXT_DIM, align="right")
        self.list.draw_scrollbar(surface, len(endings))
        if endings:
            e = endings[min(self.list.index, len(endings) - 1)]
            known = e["ending_id"] in seen
            self.ui.draw_panel(surface, 490, 110, 760, 520)
            if known:
                self.ui.draw_text(surface, loc_text(e.get("name"), ""), 510, 126, size=26, color=COLOR_GOLD)
                self.ui.draw_text(surface, loc_text(e.get("description"), ""), 510, 170, size=17, width=720,
                                  color=COLOR_TEXT_DIM)
                self.ui.draw_text(surface, self.epilogue(e), 510, 240, size=18, width=720, max_lines=14)
            else:
                self.ui.draw_text(surface, t("endings.locked"), 510, 126, size=24, color=COLOR_TEXT_DIM)
                self.ui.draw_text(surface, t("endings.hint_label"), 510, 176, size=17, color=COLOR_GOLD)
                self.ui.draw_text(surface, loc_text(e.get("secret_hint"), "?"), 510, 204, size=17, width=720)
                if e.get("category") == "true":
                    self.ui.draw_text(surface, t("endings.true_locked"), 510, 262, size=17, color=(240, 110, 100))
        self.ui.draw_hint(surface, t("endings.hint"))

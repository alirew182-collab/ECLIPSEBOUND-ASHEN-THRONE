import pygame

from config import (
    COLOR_TEXT_DIM, LOGICAL_WIDTH,
    STATE_CHARACTER_SCREEN, STATE_INVENTORY, STATE_QUEST_LOG, STATE_SAVE_LOAD,
    STATE_ARTS, STATE_CODEX, STATE_SECRET_JOURNAL, STATE_SETTINGS, STATE_SKILL_TREE, STATE_WORLD_MAP,
)
from localization.localization_manager import t
from ui.screens.base_screen import BaseScreen
from ui.ui_manager import MenuList


class PauseScreen(BaseScreen):
    """Pause overlay; also the touch-friendly hub to every game panel."""

    transparent = True

    def __init__(self, game):
        super().__init__(game)
        self.menu = MenuList(game, [], LOGICAL_WIDTH // 2, 110, width=360, height=40, gap=8, size=20)
        self.confirm_quit = False
        self._overlay = None   # cached gradient overlay surface
        self._column = None    # cached soft column behind the menu

    def on_enter(self):
        self.confirm_quit = False
        self._build()

    def on_resume(self):
        self._build()

    def _build(self):
        arena = getattr(self.game, "in_arena", False)
        if self.confirm_quit:
            items = [(t("pause.quit_confirm_yes"), "quit_yes"), (t("common.cancel"), "quit_no")]
        else:
            items = [
                (t("pause.resume"), "resume"),
                (t("pause.inventory"), STATE_INVENTORY),
                (t("pause.character"), STATE_CHARACTER_SCREEN),
                (t("pause.skills"), STATE_SKILL_TREE),
                (t("pause.arts"), STATE_ARTS),
                (t("pause.codex"), STATE_CODEX),
                (t("pause.quests"), STATE_QUEST_LOG),
                (t("pause.world_map"), STATE_WORLD_MAP, not arena),
                (t("pause.journal"), STATE_SECRET_JOURNAL),
                (t("pause.save"), "save", not arena),
                (t("pause.settings"), STATE_SETTINGS),
            ]
            if arena:
                items.append((t("arena.flee"), "flee"))
            items.append((t("pause.main_menu"), "quit"))
        self.menu.set_items(items)
        self.menu.top_y = 400 - self.menu.total_height() // 2

    def _select(self, action):
        if action == "resume":
            self.back()
        elif action == "save":
            self.game.save_mode = "save"
            self.state_machine.push(STATE_SAVE_LOAD)
        elif action == "flee":
            self.state_machine.pop()  # pause
            self.state_machine.pop()  # arena
            self.game.toast(t("arena.fled"), COLOR_TEXT_DIM)
        elif action == "quit":
            self.confirm_quit = True
            self._build()
        elif action == "quit_yes":
            if not getattr(self.game, "in_arena", False):
                self.game.save_slot(0)
            self.game.quit_to_menu()
        elif action == "quit_no":
            self.confirm_quit = False
            self._build()
        else:
            self.state_machine.push(action)

    def handle_event(self, event):
        if self.is_back(event) and event.type != pygame.MOUSEBUTTONDOWN:
            if self.confirm_quit:
                self.confirm_quit = False
                self._build()
            else:
                self.back()
            return
        self.menu.handle_event(event, self._select)

    def _build_overlay(self, w, h):
        """Dark overlay that is a little lighter at the centre and darker at the edges (smooth, no hard rim)."""
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        surf.fill((8, 6, 12, 238))
        cx, cy = w // 2, h // 2
        rmax = int((cx * cx + cy * cy) ** 0.5)
        for r in range(rmax, 0, -3):  # concentric rings overwrite inward: alpha falls smoothly from 238 to 200
            k = r / rmax
            pygame.draw.ellipse(surf, (8, 6, 12, int(200 + 38 * k * k)),
                                (cx - int(r * 1.25), cy - r, int(r * 2.5), r * 2))
        return surf

    def draw(self, surface):
        w, h = surface.get_size()
        if self._overlay is None or self._overlay.get_size() != (w, h):
            self._overlay = self._build_overlay(w, h)
        surface.blit(self._overlay, (0, 0))
        if self._column is None:  # a darker column behind the buttons, so nothing of the field reads through
            self._column = pygame.Surface((420, 600), pygame.SRCALPHA)
            for x in range(420):
                edge = min(x, 419 - x)
                self._column.fill((6, 4, 10, min(70, edge * 2)), (x, 0, 1, 600))
        surface.blit(self._column, (LOGICAL_WIDTH // 2 - 210, 108))
        self.ui.draw_title(surface, t("pause.title"), 50)
        if self.confirm_quit:
            self.ui.draw_text(surface, t("pause.quit_confirm"), LOGICAL_WIDTH // 2, 300, size=20,
                              center=True, width=700)
        self.menu.draw(surface, self.ui)
        if self.player is not None:
            hours, rem = divmod(int(self.game.playtime), 3600)
            self.ui.draw_text(surface, t("pause.playtime", time=f"{hours}:{rem // 60:02d}:{rem % 60:02d}"),
                              LOGICAL_WIDTH // 2, 690, size=15, color=COLOR_TEXT_DIM, center=True)

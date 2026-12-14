import pygame
from ui.screens.base_screen import BaseScreen
from config import (
    COLOR_BG, COLOR_PANEL, COLOR_GOLD, COLOR_TEXT, COLOR_TEXT_DIM,
    COLOR_BORDER, STATE_MENU, STATE_GAME
)
from localization.localization_manager import t


class NGPlusScreen(BaseScreen):
    def __init__(self, game):
        super().__init__(game)
        self.selected_index = 0
        self.font_norm = None
        self.font_small = None

    def on_enter(self):
        self.font_norm = self.ui.get_font(18)
        self.font_small = self.ui.get_font(14)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game.change_state(STATE_MENU)
            elif event.key == pygame.K_UP:
                self.selected_index = max(0, self.selected_index - 1)
            elif event.key == pygame.K_DOWN:
                self.selected_index = min(2, self.selected_index + 1)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self._select()

    def _select(self):
        if self.selected_index == 0:
            self._start_new_cycle()
        elif self.selected_index == 1:
            self.game.push_state("secret_journal")
        elif self.selected_index == 2:
            self.game.push_state("endings")

    def _start_new_cycle(self):
        ng = self.player.ngplus
        ng.new_game_plus_active = True
        self.player.level = 1
        self.player.xp = 0
        self.player.skill_points = 0
        self.player.attribute_points = 0
        self.player.stats = None
        self.player.gold = 100
        self.player.inventory.clear()
        self.player.equipment.slots = {s: None for s in self.player.equipment.slots}
        from characters.player import Player
        tmp = Player("x", self.player.class_name)
        self.player.attributes = tmp.attributes
        self.player.stats = tmp.stats
        self.player.stats.hp = self.player.stats.max_hp()
        self.player.stats.mp = self.player.stats.max_mp()
        self.player.stats.stamina = self.player.stats.max_stamina()
        self.player.skill_tree.build_for_class(self.player.class_name)
        self.player.route_manager.set_route_flag(f"ng_plus_{ng.playthrough_count + 1}", True)
        self.game.change_state(STATE_GAME)

    def draw(self, surface):
        surface.fill(COLOR_BG)
        w, h = surface.get_size()
        cx = w // 2

        ng = self.player.ngplus
        self.ui.draw_text(surface, t("ui.ng_plus.title"), cx, 60, size=36, color=COLOR_GOLD, center=True)

        y = 120
        self.ui.draw_panel(surface, 50, y, 400, 200)
        self.ui.draw_text(surface, t("ui.ng_plus.stats"), 65, y + 15, size=18, color=COLOR_GOLD)
        self.ui.draw_text(surface, t("ui.ng_plus.cycles_completed", count=ng.playthrough_count), 65, y + 45, size=16, color=COLOR_TEXT)
        self.ui.draw_text(surface, t("ui.ng_plus.echoes", revealed=len(ng.get_revealed_echoes()), total=len(ng.memory_echoes)), 65, y + 68, size=16, color=COLOR_TEXT)
        self.ui.draw_text(surface, f"{t('ui.ng_plus.stability')} {self.player.story_flags.get('timeline_stability')}", 65, y + 91, size=16, color=COLOR_TEXT)
        self.ui.draw_text(surface, f"{t('ui.ng_plus.ancient_truth', truth=self.player.story_flags.get('ancient_truth'))}", 65, y + 114, size=16, color=COLOR_TEXT)
        self.ui.draw_text(surface, f"{t('ui.ng_plus.knowledge', knowledge=self.player.story_flags.get('knowledge'))}", 65, y + 137, size=16, color=COLOR_TEXT)

        y2 = 350
        options = [
            (t("ui.ng_plus.start_new_cycle"), t("ui.ng_plus.start_new_cycle_desc")),
            (t("ui.ng_plus.secret_journal"), t("ui.ng_plus.secret_journal_desc")),
            (t("ui.ng_plus.endings"), t("ui.ng_plus.endings_desc")),
        ]
        self.ui.draw_text(surface, t("ui.settings.graphics"), 50, y2, size=18, color=COLOR_GOLD)
        for i, (label, desc) in enumerate(options):
            yy = y2 + 30 + i * 50
            hovered = i == self.selected_index
            rect = pygame.Rect(50, yy, 500, 40)
            if hovered:
                pygame.draw.rect(surface, COLOR_PANEL, rect, border_radius=5)
                pygame.draw.rect(surface, COLOR_GOLD, rect, width=2, border_radius=5)
            self.ui.draw_text(surface, label, 65, yy + 8, size=18, color=COLOR_GOLD if hovered else COLOR_TEXT)
            self.ui.draw_text(surface, desc, 65, yy + 24, size=14, color=COLOR_TEXT_DIM)

        self.ui.draw_text(surface, t("ui.game.controls2"), cx, h - 35, size=14, color=COLOR_TEXT_DIM, center=True)

    def update(self, dt):
        pass

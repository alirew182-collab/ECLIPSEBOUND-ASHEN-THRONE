import pygame
from ui.screens.base_screen import BaseScreen
from config import (
    COLOR_BG, COLOR_PANEL, COLOR_GOLD, COLOR_TEXT, COLOR_TEXT_DIM,
    COLOR_BORDER, STATE_MENU, ATTRIBUTES
)
from localization.localization_manager import t


class SkillTreeScreen(BaseScreen):
    def __init__(self, game):
        super().__init__(game)
        self.selected_index = 0
        self.font_norm = None
        self.font_small = None
        self.message = ""

    def on_enter(self):
        self.font_norm = self.ui.get_font(18)
        self.font_small = self.ui.get_font(14)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game.pop_state()
            elif event.key == pygame.K_UP:
                unlocked = self.player.skill_tree.get_unlocked()
                self.selected_index = max(0, self.selected_index - 1)
                if self.selected_index >= len(unlocked):
                    self.selected_index = len(unlocked) - 1
            elif event.key == pygame.K_DOWN:
                unlocked = self.player.skill_tree.get_unlocked()
                self.selected_index = min(len(unlocked) - 1, self.selected_index + 1)
            elif event.key == pygame.K_u:
                self._upgrade_selected()

    def _upgrade_selected(self):
        unlocked = self.player.skill_tree.get_unlocked()
        if not unlocked or self.selected_index >= len(unlocked):
            return
        node = unlocked[self.selected_index]
        if self.player.skill_tree.upgrade_skill(node.skill_id, self.player):
            self.message = t("ui.skill_tree.upgrade_success", name=node.name, level=node.level)
        else:
            self.message = t("ui.skill_tree.upgrade_fail")

    def draw(self, surface):
        surface.fill(COLOR_BG)
        w, h = surface.get_size()
        cx = w // 2

        self.ui.draw_text(surface, t("ui.skill_tree.title"), cx, 40, size=36, color=COLOR_GOLD, center=True)
        self.ui.draw_text(surface, t("ui.skill_tree.class", class_name=self.player.class_name), cx, 80, size=18, color=COLOR_TEXT_DIM, center=True)

        x = 50
        y = 120
        self.ui.draw_panel(surface, x, y, 420, 500)
        self.ui.draw_text(surface, t("ui.skill_tree.unlocked_skills"), x + 15, y + 15, size=18, color=COLOR_GOLD)

        unlocked = self.player.skill_tree.get_unlocked()
        visible_start = 0
        visible_count = 13
        for i, node in enumerate(unlocked):
            if i < visible_start or i >= visible_start + visible_count:
                continue
            yy = y + 50 + (i - visible_start) * 36
            row_rect = pygame.Rect(x + 15, yy - 3, 390, 32)
            if i == self.selected_index:
                pygame.draw.rect(surface, COLOR_PANEL, row_rect, border_radius=3)
            lvl_color = COLOR_GOLD if node.level > 0 else COLOR_TEXT
            loc_type = t(f"ui.skill_tree.type", type=node.skill_type, level=node.level, max=node.max_level)
            self.ui.draw_text(surface, f"{node.name} ({node.level}/{node.max_level})", x + 20, yy, size=15, color=lvl_color)
            self.ui.draw_text(surface, f"[{node.skill_type}]", x + 300, yy, size=13, color=COLOR_TEXT_DIM)

        if not unlocked:
            self.ui.draw_text(surface, t("ui.skill_tree.no_skills"), x + 20, y + 50, size=16, color=COLOR_TEXT_DIM)

        x2 = 500
        self.ui.draw_panel(surface, x2, y, w - x2 - 40, 500)
        self.ui.draw_text(surface, t("ui.skill_tree.description"), x2 + 15, y + 15, size=18, color=COLOR_GOLD)
        if unlocked and self.selected_index < len(unlocked):
            node = unlocked[self.selected_index]
            self.ui.draw_text(surface, node.name, x2 + 25, y + 50, size=20, color=COLOR_GOLD)
            self.ui.draw_text(surface, loc_type, x2 + 25, y + 80, size=15, color=COLOR_TEXT_DIM)
            self.ui.draw_text(surface, f"{t('ui.skill_tree.damage_type', type=node.damage_type)}", x2 + 25, y + 102, size=15, color=COLOR_TEXT_DIM)
            self.ui.draw_text(surface, f"{t('ui.skill_tree.damage_multiplier', multiplier=node.damage_multiplier)}", x2 + 25, y + 124, size=15, color=COLOR_TEXT_DIM)
            self.ui.draw_text(surface, f"{t('ui.skill_tree.cooldown', cooldown=node.cooldown, cost=node.cost)}", x2 + 25, y + 146, size=15, color=COLOR_TEXT_DIM)
            self.ui.draw_text(surface, t("ui.skill_tree.description_label"), x2 + 25, y + 174, size=15, color=COLOR_TEXT_DIM)
            self.ui.draw_text(surface, node.description, x2 + 25, y + 194, size=14, color=COLOR_TEXT)
            if hasattr(node, 'stats') and node.stats:
                self.ui.draw_text(surface, t("ui.skill_tree.passive_bonuses"), x2 + 25, y + 230, size=15, color=COLOR_GOLD)
                oy = y + 254
                for stat, val in node.stats.items():
                    self.ui.draw_text(surface, f"+{val} {stat}", x2 + 25, oy, size=15, color=(120, 220, 120))
                    oy += 22
        else:
            self.ui.draw_text(surface, t("ui.game.controls2"), x2 + 25, y + 50, size=16, color=COLOR_TEXT_DIM)

        self.ui.draw_text(surface, t("ui.skill_tree.controls"), cx, h - 40, size=16, color=COLOR_TEXT_DIM, center=True)
        self.ui.draw_text(surface, t("ui.game.skill_points", points=self.player.skill_points), cx, h - 70, size=18, color=COLOR_GOLD, center=True)

        if self.message:
            self.ui.draw_text(surface, self.message, cx, h - 105, size=18, color=(120, 220, 120), center=True)

    def update(self, dt):
        pass

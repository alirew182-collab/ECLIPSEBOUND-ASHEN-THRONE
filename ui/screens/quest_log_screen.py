import pygame
from ui.screens.base_screen import BaseScreen
from config import (
    COLOR_BG, COLOR_PANEL, COLOR_GOLD, COLOR_TEXT, COLOR_TEXT_DIM,
    COLOR_BORDER, STATE_MENU
)
from localization.localization_manager import t


class QuestLogScreen(BaseScreen):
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
                self.selected_index = max(0, self.selected_index - 1)
            elif event.key == pygame.K_DOWN:
                available = list(self.player.quest_system.quest_log.available_quests.items()) if self.player.quest_system.quest_log else []
                active = list(self.player.quest_system.quest_log.active_quests.items()) if self.player.quest_system.quest_log else []
                total = len(available) + len(active)
                self.selected_index = min(total - 1, self.selected_index + 1)
            elif event.key == pygame.K_a:
                self._accept_selected()

    def _accept_selected(self):
        qlog = self.player.quest_system.quest_log
        if not qlog:
            return
        available = list(qlog.available_quests.items())
        if not available or self.selected_index >= len(available):
            return
        qid, quest = available[self.selected_index]
        if qlog.accept_quest(qid, self.player):
            self.message = t("ui.quest_log.accept_success", name=quest.name)
            self.game.sound_manager.play_sfx("item_get")
        else:
            self.message = t("ui.quest_log.accept_fail")

    def draw(self, surface):
        surface.fill(COLOR_BG)
        w, h = surface.get_size()
        cx = w // 2

        self.ui.draw_text(surface, t("ui.quest_log.title"), cx, 40, size=36, color=COLOR_GOLD, center=True)

        x = 50
        y = 120
        self.ui.draw_panel(surface, x, y, 420, 500)
        self.ui.draw_text(surface, t("ui.quest_log.available_active"), x + 15, y + 15, size=18, color=COLOR_GOLD)

        qlog = self.player.quest_system.quest_log
        available = list(qlog.available_quests.items()) if qlog else []
        active = list(qlog.active_quests.items()) if qlog else []
        combined = [("available", k, v) for k, v in available] + [("active", k, v) for k, v in active]

        visible_count = 13
        for i, (kind, qid, quest) in enumerate(combined):
            if i >= visible_count:
                break
            yy = y + 50 + i * 36
            row_rect = pygame.Rect(x + 15, yy - 3, 390, 32)
            if i == self.selected_index:
                pygame.draw.rect(surface, COLOR_PANEL, row_rect, border_radius=3)
            kind_color = COLOR_GOLD if kind == "available" else (120, 200, 120)
            loc_type = t(f"ui.quest_log.type_{kind}", kind.upper())
            self.ui.draw_text(surface, f"[{loc_type}] {quest.name}", x + 20, yy, size=14, color=kind_color)
            self.ui.draw_text(surface, f"{t('ui.game.level', level=quest.level_req)}", x + 330, yy, size=13, color=COLOR_TEXT_DIM)

        if not combined:
            self.ui.draw_text(surface, t("ui.quest_log.no_quests"), x + 20, y + 50, size=16, color=COLOR_TEXT_DIM)

        x2 = 500
        self.ui.draw_panel(surface, x2, y, w - x2 - 40, 500)
        self.ui.draw_text(surface, t("ui.quest_log.details"), x2 + 15, y + 15, size=18, color=COLOR_GOLD)
        if combined and self.selected_index < len(combined):
            kind, qid, quest = combined[self.selected_index]
            self.ui.draw_text(surface, quest.name, x2 + 25, y + 50, size=22, color=COLOR_GOLD)
            self.ui.draw_text(surface, f"{t('ui.game.level', level=quest.level_req)}  {t('ui.game.type', type=quest.type)}", x2 + 25, y + 82, size=15, color=COLOR_TEXT_DIM)
            self.ui.draw_text(surface, quest.description, x2 + 25, y + 108, size=15, color=COLOR_TEXT)
            self.ui.draw_text(surface, t("ui.quest_log.objectives"), x2 + 25, y + 146, size=15, color=COLOR_GOLD)
            oy = y + 168
            for obj in quest.objectives:
                self.ui.draw_text(surface, f"- {obj.description}", x2 + 25, oy, size=14, color=COLOR_TEXT)
                oy += 22
            self.ui.draw_text(surface, t("ui.quest_log.rewards"), x2 + 25, oy + 6, size=15, color=COLOR_GOLD)
            oy += 28
            rewards = quest.rewards
            self.ui.draw_text(surface, f"{t('ui.game.xp_gained', xp=rewards.get('xp', 0))}  {t('ui.game.gold_gained', gold=rewards.get('gold', 0))}", x2 + 25, oy, size=14, color=COLOR_TEXT)
        else:
            self.ui.draw_text(surface, t("ui.quest_log.select_quest"), x2 + 25, y + 50, size=16, color=COLOR_TEXT_DIM)

        self.ui.draw_text(surface, t("ui.quest_log.controls"), cx, h - 40, size=16, color=COLOR_TEXT_DIM, center=True)

        if self.message:
            self.ui.draw_text(surface, self.message, cx, h - 70, size=18, color=(120, 220, 120), center=True)

    def update(self, dt):
        pass

"""Quest log: active / available / completed quests with objectives and rewards."""

import pygame

from config import COLOR_GOLD, COLOR_PANEL_HOVER, COLOR_TEXT, COLOR_TEXT_DIM, LOGICAL_WIDTH
from localization.localization_manager import t
from ui.screens.base_screen import BaseScreen
from ui.ui_manager import ListView

TABS = ("active", "available", "completed")


class QuestLogScreen(BaseScreen):
    def __init__(self, game):
        super().__init__(game)
        self.tab = "active"
        self.list = ListView(40, 160, 520, 450, row_h=48)
        self.message = ""
        self.tab_rects = {name: pygame.Rect(40 + i * 180, 100, 170, 42) for i, name in enumerate(TABS)}
        self.accept_rect = pygame.Rect(640, 570, 260, 48)

    def on_enter(self):
        self.message = ""
        self.tab = "active" if self.quests_for("active") else "available"
        self.list.index = 0

    def quests_for(self, tab):
        log = self.quest_system.quest_log if self.quest_system else None
        if log is None:
            return []
        quests = {"active": log.get_active, "available": log.get_available, "completed": log.get_completed}[tab]()
        return sorted(quests, key=lambda q: (q.type != "main", q.level_req))

    def selected(self):
        quests = self.quests_for(self.tab)
        return quests[self.list.index] if 0 <= self.list.index < len(quests) else None

    def accept(self):
        quest = self.selected()
        if quest is None or self.tab != "available":
            return
        if self.quest_system.accept(quest.quest_id, self.player):
            self.message = t("quests.accepted", name=quest.title)
            self.sound.play_sfx("menu_select")
            self.list.clamp(len(self.quests_for(self.tab)))
        else:
            self.message = t("quests.level_required", level=quest.level_req)

    def handle_event(self, event):
        if self.is_back(event) or (event.type == pygame.KEYDOWN and event.key == pygame.K_q):
            self.back()
            return
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_TAB, pygame.K_RIGHT, pygame.K_LEFT):
                step = -1 if event.key == pygame.K_LEFT else 1
                self.tab = TABS[(TABS.index(self.tab) + step) % len(TABS)]
                self.list.index = 0
                return
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE, pygame.K_a):
                self.accept()
                return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for name, rect in self.tab_rects.items():
                if rect.collidepoint(event.pos):
                    self.tab = name
                    self.list.index = 0
                    return
            if self.accept_rect.collidepoint(event.pos):
                self.accept()
                return
        if self.list.handle_event(event, len(self.quests_for(self.tab))) == "activate":
            self.accept()

    def draw(self, surface):
        self.fill(surface)
        self.ui.draw_title(surface, t("quests.title"), 40)
        mouse = self.game.mouse_pos()
        for name, rect in self.tab_rects.items():
            label = f"{t(f'quests.tab_{name}')} ({len(self.quests_for(name))})"
            self.ui.draw_button(surface, rect, label, hovered=self.tab == name or rect.collidepoint(mouse), size=17)
        quests = self.quests_for(self.tab)
        self.ui.draw_panel(surface, 30, 150, 540, 470)
        if not quests:
            self.ui.draw_text(surface, t("quests.none"), 300, 370, size=18, color=COLOR_TEXT_DIM, center=True)
        for i, rect in self.list.rows(len(quests)):
            quest = quests[i]
            if i == self.list.index:
                pygame.draw.rect(surface, COLOR_PANEL_HOVER, rect, border_radius=6)
            color = COLOR_GOLD if quest.type == "main" else COLOR_TEXT
            self.ui.draw_text(surface, quest.title, rect.x + 12, rect.y + 6, size=18, color=color, width=420,
                              max_lines=1)
            sub = t("quests.main") if quest.type == "main" else t("quests.side")
            self.ui.draw_text(surface, f"{sub} · {t('hud.level', level=quest.level_req)}", rect.x + 12, rect.y + 27,
                              size=13, color=COLOR_TEXT_DIM)
        self.list.draw_scrollbar(surface, len(quests))
        quest = self.selected()
        self.ui.draw_panel(surface, 600, 150, 650, 400)
        if quest is not None:
            self.ui.draw_text(surface, quest.title, 620, 166, size=24, color=COLOR_GOLD, width=610, max_lines=2)
            bounds = self.ui.draw_text(surface, quest.text, 620, 206, size=17, width=610, max_lines=5)
            y = bounds.bottom + 16
            self.ui.draw_text(surface, t("quests.objectives"), 620, y, size=18, color=COLOR_GOLD)
            y += 28
            for obj in quest.objectives:
                done = obj.completed
                mark = "[x]" if done else "[ ]"
                self.ui.draw_text(surface, f"{mark} {obj.text}  {obj.current}/{obj.amount}", 630, y, size=16,
                                  color=(140, 230, 150) if done else COLOR_TEXT, width=590, max_lines=1)
                y += 26
            rewards = quest.rewards
            self.ui.draw_text(surface, t("quests.rewards", xp=rewards.get("xp", 0), gold=rewards.get("gold", 0)),
                              620, y + 10, size=16, color=(230, 200, 120))
        if self.tab == "available":
            self.ui.draw_button(surface, self.accept_rect, t("quests.accept"),
                                hovered=self.accept_rect.collidepoint(mouse), size=18, enabled=quest is not None)
        if self.message:
            self.ui.draw_text(surface, self.message, LOGICAL_WIDTH // 2 + 300, 640, size=17, color=(140, 230, 150),
                              center=True)
        self.ui.draw_hint(surface, t("quests.hint"))

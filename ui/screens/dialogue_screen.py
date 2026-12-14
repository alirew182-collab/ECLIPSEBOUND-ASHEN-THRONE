"""Branching NPC dialogue driven by ``data/story_dialogues.json`` and the story director."""

import pygame

from config import COLOR_GOLD, COLOR_PANEL_HOVER, COLOR_TEXT, COLOR_TEXT_DIM, LOGICAL_WIDTH, STATE_BOSS_SCREEN, STATE_SHOP
from engine import session
from localization.localization_manager import loc_text, safe_format, t
from story import content, director
from ui.screens.base_screen import BaseScreen

PANEL = pygame.Rect(80, 380, LOGICAL_WIDTH - 160, 300)


class DialogueScreen(BaseScreen):
    transparent = True

    def __init__(self, game):
        super().__init__(game)
        self.npc_id = None
        self.dialogue = None
        self.lines = []
        self.choices = []
        self.line_index = 0
        self.choice_index = 0
        self.actions = []
        self.chars = 0.0

    def on_enter(self):
        self.npc_id = self.game.pending_dialogue
        self.actions = []
        start = director.dialogue_for_npc(self.player, self.npc_id)
        self._open(start)

    def _open(self, dialogue_id):
        self.dialogue = content.dialogues().get(dialogue_id) if dialogue_id else None
        if self.dialogue is None:
            self._finish()
            return
        self.lines = director.visible_lines(self.player, self.dialogue)
        self.choices = director.visible_choices(self.player, self.dialogue)
        self.line_index = 0
        self.choice_index = 0
        self.chars = 0.0

    def _text(self, value):
        return safe_format(loc_text(value, ""), player_name=self.player.name)

    @property
    def showing_choices(self):
        return self.line_index >= len(self.lines) - 1 and bool(self.choices)

    def current_line(self):
        if not self.lines:
            return ""
        return self._text(self.lines[min(self.line_index, len(self.lines) - 1)].get("text"))

    def _advance(self):
        full = len(self.current_line())
        if self.chars < full:
            self.chars = full
            return
        if self.line_index < len(self.lines) - 1:
            self.line_index += 1
            self.chars = 0.0
            self.sound.play_sfx("menu_select")
        elif not self.choices:
            self._finish()

    def _choose(self, index):
        if not (0 <= index < len(self.choices)):
            return
        choice = self.choices[index]
        self.sound.play_sfx("menu_select")
        self.actions += director.apply_result(self.player, choice.get("result"), self.quest_system)
        nxt = choice.get("next")
        if nxt:
            self._open(nxt)
        else:
            self._finish()

    def _finish(self):
        if self.npc_id:
            self.player.story_flags.set_flag(f"talked_{self.npc_id}")
            if self.quest_system:
                self.quest_system.notify(self.player, "talk", self.npc_id)
        for entry in director.refresh_secrets(self.player):
            self.game.toast(t("notify.secret", name=loc_text(entry.title)), (200, 140, 255), 3.5)
        for text, color in session.progression_notes(self.player):
            self.game.toast(text, color, 3.0)
        if "open_shop" in self.actions:
            self.state_machine.replace(STATE_SHOP)
        elif "open_tower" in self.actions:
            self.game.arena_request = {"mode": "tower"}
            self.state_machine.replace(STATE_BOSS_SCREEN)
        else:
            self.state_machine.pop()

    # ------------------------------------------------------------ input
    def choice_rect(self, i):
        return pygame.Rect(PANEL.x + 30, PANEL.y + 120 + i * 40, PANEL.width - 60, 36)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self._finish() if not self.choices else self.state_machine.pop()
                return
            if self.showing_choices and self.chars >= len(self.current_line()):
                if event.key in (pygame.K_UP, pygame.K_w):
                    self.choice_index = (self.choice_index - 1) % len(self.choices)
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    self.choice_index = (self.choice_index + 1) % len(self.choices)
                elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE, pygame.K_e):
                    self._choose(self.choice_index)
                elif pygame.K_1 <= event.key <= pygame.K_9:
                    self._choose(event.key - pygame.K_1)
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE, pygame.K_e):
                self._advance()
        elif event.type == pygame.MOUSEMOTION and self.showing_choices:
            for i in range(len(self.choices)):
                if self.choice_rect(i).collidepoint(event.pos):
                    self.choice_index = i
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.showing_choices and self.chars >= len(self.current_line()):
                for i in range(len(self.choices)):
                    if self.choice_rect(i).collidepoint(event.pos):
                        self._choose(i)
                        return
            else:
                self._advance()

    def update(self, dt):
        self.chars = min(len(self.current_line()), self.chars + dt * 60)

    # ------------------------------------------------------------ draw
    def draw(self, surface):
        self.dim(surface, 120)
        npc = content.npc_data(self.npc_id) or {}
        self.ui.draw_panel(surface, *PANEL, alpha=235)
        name = loc_text(npc.get("name"), self.npc_id or "")
        role = loc_text(npc.get("role"), "")
        self.ui.draw_text(surface, name, PANEL.x + 30, PANEL.y + 16, size=24, color=COLOR_GOLD)
        if role:
            self.ui.draw_text(surface, role, PANEL.x + 40 + self.ui.text_width(name, 24), PANEL.y + 22, size=16,
                              color=COLOR_TEXT_DIM)
        line = self.current_line()[:int(self.chars)]
        self.ui.draw_text(surface, line, PANEL.x + 30, PANEL.y + 56, size=20, color=COLOR_TEXT,
                          width=PANEL.width - 60, max_lines=3)
        if self.showing_choices and self.chars >= len(self.current_line()):
            for i, choice in enumerate(self.choices):
                rect = self.choice_rect(i)
                selected = i == self.choice_index
                if selected:
                    pygame.draw.rect(surface, COLOR_PANEL_HOVER, rect, border_radius=6)
                self.ui.draw_text(surface, f"{i + 1}. {self._text(choice.get('text'))}", rect.x + 12, rect.y + 7,
                                  size=18, color=COLOR_GOLD if selected else COLOR_TEXT, width=rect.width - 24,
                                  max_lines=1)
        else:
            self.ui.draw_text(surface, t("dialogue.continue"), PANEL.right - 24, PANEL.bottom - 30, size=14,
                              color=COLOR_TEXT_DIM, align="right")

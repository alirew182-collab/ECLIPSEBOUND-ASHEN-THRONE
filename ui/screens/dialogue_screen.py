import pygame
from ui.screens.base_screen import BaseScreen
from config import (
    COLOR_BG, COLOR_PANEL, COLOR_GOLD, COLOR_TEXT, COLOR_TEXT_DIM,
    COLOR_BORDER, STATE_MENU, STATE_GAME
)
from localization.localization_manager import t


class DialogueScreen(BaseScreen):
    def __init__(self, game):
        super().__init__(game)
        self.npc = None
        self.dialogue_index = 0
        self.font_norm = None
        self.font_small = None
        self.choices = []
        self.showing_choices = False

    def on_enter(self):
        self.font_norm = self.ui.get_font(18)
        self.font_small = self.ui.get_font(14)
        self.npc = getattr(self.game, 'current_npc', None)
        self.dialogue_index = 0
        self.showing_choices = False
        self.choices = []

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game.pop_state()
                return
            if self.showing_choices:
                if event.key == pygame.K_UP:
                    self.dialogue_index = max(0, self.dialogue_index - 1)
                elif event.key == pygame.K_DOWN:
                    self.dialogue_index = min(len(self.choices) - 1, self.dialogue_index + 1)
                elif event.key == pygame.K_RETURN:
                    self._select_choice()
                return
            if event.key in (pygame.K_SPACE, pygame.K_RETURN):
                self._advance_dialogue()

    def _advance_dialogue(self):
        if not self.npc:
            self.game.pop_state()
            return
        dialogues = self.npc.get("dialogue", [])
        self.dialogue_index += 1
        if self.dialogue_index >= len(dialogues):
            self.choices = self.npc.get("choices", [])
            if self.choices:
                self.showing_choices = True
                self.dialogue_index = 0
            else:
                self.game.pop_state()

    def _select_choice(self):
        if not self.choices or self.dialogue_index >= len(self.choices):
            self.showing_choices = False
            self.game.pop_state()
            return
        choice = self.choices[self.dialogue_index]
        result = choice.get("result", "")
        if result == "quest":
            qid = choice.get("quest_id")
            if qid and self.player.quest_system.quest_log:
                qdata = choice.get("quest_data", {})
                self.player.quest_system.quest_log.add_available(qid, qdata)
                self.message = t("ui.dialogue.quest_received", name=qdata.get("name", qid))
        elif result == "trade":
            self.game.push_state("inventory")
        self.showing_choices = False
        self.game.pop_state()

    def draw(self, surface):
        surface.fill(COLOR_BG)
        w, h = surface.get_size()
        cx = w // 2

        self.ui.draw_text(surface, t("ui.dialogue.title"), cx, 60, size=36, color=COLOR_GOLD, center=True)

        self.ui.draw_panel(surface, 60, 120, w - 120, 220)
        npc_name = self.npc.get("name", "NPC") if self.npc else "NPC"
        npc_role = self.npc.get("role", "") if self.npc else ""
        self.ui.draw_text(surface, npc_name, 80, 140, size=24, color=COLOR_GOLD)
        self.ui.draw_text(surface, npc_role, 80, 168, size=16, color=COLOR_TEXT_DIM)

        dialogue_text = ""
        if self.npc:
            dialogues = self.npc.get("dialogue", [])
            if self.dialogue_index < len(dialogues):
                dialogue_text = dialogues[self.dialogue_index]
            elif self.showing_choices:
                dialogue_text = t("ui.dialogue.continue_prompt")
            else:
                dialogue_text = "..."
        self.ui.draw_text(surface, dialogue_text, 80, 200, size=18, color=COLOR_TEXT)

        if self.showing_choices and self.choices:
            cy = 380
            for i, choice in enumerate(self.choices):
                label = choice.get("text", t("ui.dialogue.continue_prompt"))
                color = COLOR_GOLD if i == self.dialogue_index else COLOR_TEXT
                prefix = "> " if i == self.dialogue_index else "  "
                self.ui.draw_text(surface, prefix + label, 80, cy, size=18, color=color)
                cy += 34

        if self.showing_choices:
            self.ui.draw_text(surface, t("ui.dialogue.controls_choices"), cx, h - 50, size=16, color=COLOR_TEXT_DIM, center=True)
        else:
            self.ui.draw_text(surface, t("ui.dialogue.controls"), cx, h - 50, size=16, color=COLOR_TEXT_DIM, center=True)

        if hasattr(self, 'message') and self.message:
            self.ui.draw_text(surface, self.message, cx, h - 90, size=18, color=(120, 220, 120), center=True)

    def update(self, dt):
        pass

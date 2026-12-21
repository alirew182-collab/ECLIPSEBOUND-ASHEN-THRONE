"""Visual-novel dialogue scene driven by ``data/story_dialogues.json`` and the story director.

Region background, painted character portrait (per-line ``emotion``), typewriter text with a
configurable speed, skip (hold Ctrl), auto-advance, dialogue history and choice cards.
Works with keyboard, mouse and touch (the Auto / Skip / Log buttons are tappable).
"""

import math

import pygame

from config import COLOR_GOLD, COLOR_TEXT, COLOR_TEXT_DIM, LOGICAL_HEIGHT, LOGICAL_WIDTH, \
    STATE_BOSS_SCREEN, STATE_MASTER, STATE_SHOP
from engine import art, session
from localization.localization_manager import loc_text, safe_format, t
from story import content, director
from ui.screens.base_screen import BaseScreen

TEXT_BOX = pygame.Rect(60, 500, LOGICAL_WIDTH - 120, 200)
NAME_PLATE = pygame.Rect(TEXT_BOX.x + 30, TEXT_BOX.y - 26, 300, 44)
PORTRAIT_H = 600
TEXT_SPEEDS = {"slow": 28, "normal": 55, "fast": 110, "instant": 100000}
SKIP_INTERVAL = 0.06
AUTO_DELAY = 1.4
CONSEQUENCE_TIME = 3.2


def _consequence_color(var, delta):
    """Gold when the hero gains standing or insight, red when the world gets darker."""
    darker = (delta > 0) == (var in director.DARK_VARS)
    return (232, 110, 96) if darker else (236, 200, 120)
LOG_LIMIT = 80


def _ease_out(k):
    k = max(0.0, min(1.0, k))
    return 1 - (1 - k) ** 3


NARRATOR = "narrator"  # second-person narration: no portrait, no name plate

class DialogueScreen(BaseScreen):
    cinematic = True  # scene change: cross-fade in (see Game.render)
    def __init__(self, game):
        super().__init__(game)
        self.npc_id = None
        self.dialogue = None
        self.lines = []
        self.choices = []
        self.line_index = 0
        self.choice_index = 0
        self.actions = []
        self.consequences = []
        self.chars = 0.0
        self.auto = False
        self.skip_held = False
        self.skip_timer = 0.0
        self.wait = 0.0
        self.show_log = False
        self.log = []
        self.log_scroll = 0
        self.time = 0.0
        self.portrait_t = 0.0  # entrance tween of the current speaker
        self.speaker = None
        self._vignette_surf = None   # cached bottom-gradient overlay

    # ------------------------------------------------------------ flow
    def on_enter(self):
        self.npc_id = self.game.pending_dialogue
        scene = getattr(self.game, "pending_dialogue_id", None)  # a scripted scene (Tower events, memories)
        self.game.pending_dialogue_id = None
        self.actions = []
        self.consequences = []
        self.log = []
        self.auto = False
        self.show_log = False
        self.speaker = None
        self.time = 0.0
        self._open(scene or director.dialogue_for_npc(self.player, self.npc_id))

    def _open(self, dialogue_id):
        self.dialogue = content.dialogues().get(dialogue_id) if dialogue_id else None
        if self.dialogue is None:
            self._finish()
            return
        self.lines = director.visible_lines(self.player, self.dialogue)
        self.choices = director.visible_choices(self.player, self.dialogue)
        self.line_index = 0
        self.choice_index = 0
        self._start_line()

    def _start_line(self):
        self.chars = 0.0
        self.wait = 0.0
        speaker = self.line_speaker()
        if speaker != self.speaker:
            self.speaker = speaker
            self.portrait_t = 0.0

    def _text(self, value):
        return safe_format(loc_text(value, ""), player_name=self.player.name)

    def _line(self):
        if not self.lines:
            return {}
        return self.lines[min(self.line_index, len(self.lines) - 1)]

    def line_speaker(self):
        return self._line().get("speaker") or self.npc_id

    def line_emotion(self):
        return self._line().get("emotion") or "neutral"

    def speaker_name(self, speaker=None):
        speaker = speaker or self.line_speaker()
        return loc_text((content.npc_data(speaker) or {}).get("name"), speaker or "")

    def current_line(self):
        return self._text(self._line().get("text")) if self.lines else ""

    @property
    def line_done(self):
        return self.chars >= len(self.current_line())

    @property
    def showing_choices(self):
        return self.line_index >= len(self.lines) - 1 and bool(self.choices) and self.line_done

    def text_speed(self):
        return TEXT_SPEEDS.get(self.save_manager.get_setting("text_speed", "normal"), TEXT_SPEEDS["normal"])

    def _remember(self, name, text):
        if text:
            self.log.append((name, text))
            del self.log[:-LOG_LIMIT]

    def _advance(self):
        if not self.line_done:
            self.chars = len(self.current_line())
            return
        self._remember(self.speaker_name(), self.current_line())
        if self.line_index < len(self.lines) - 1:
            self.line_index += 1
            self._start_line()
            self.sound.play_sfx("menu_select")
        elif not self.choices:
            self._finish()

    def _choose(self, index):
        if not (0 <= index < len(self.choices)):
            return
        choice = self.choices[index]
        if choice.get("_locked"):
            self.sound.play_sfx("error")
            return
        self.sound.play_sfx("menu_select")
        self._remember(self.speaker_name(), self.current_line())
        self._remember(self.player.name, self._text(choice.get("text")))
        self.actions += director.apply_result(self.player, choice.get("result"), self.quest_system)
        deltas = director.result_deltas(choice.get("result"))
        nxt = choice.get("next")
        if nxt:
            self.consequences = [[var, d, CONSEQUENCE_TIME] for var, d in deltas]
            self._open(nxt)
        else:
            self._finish()
            for var, d in deltas:  # the scene is over: carry the consequence to the field as a notification
                self.game.toast(f"{t('consequence.' + var)} {'↑' if d > 0 else '↓'}", _consequence_color(var, d), 3.5)

    def _finish(self):
        if self.npc_id:
            self.player.story_flags.set_flag(f"talked_{self.npc_id}")
            if self.quest_system:
                self.quest_system.notify(self.player, "talk", self.npc_id)
        for text, color in director.story_notes(self.player):
            self.game.toast(text, color, 3.5)
        for text, color in session.progression_notes(self.player):
            self.game.toast(text, color, 3.0)
        if "open_shop" in self.actions:
            self.state_machine.replace(STATE_SHOP)
        elif "open_tower" in self.actions:
            self.game.arena_request = {"mode": "tower"}
            self.state_machine.replace(STATE_BOSS_SCREEN)
        elif any(a.startswith("open_master:") for a in self.actions):
            self.game.master_request = next(a for a in self.actions if a.startswith("open_master:"))[12:]
            self.state_machine.replace(STATE_MASTER)
        else:
            self.state_machine.pop()

    # ------------------------------------------------------------ layout
    def choice_rect(self, i):
        n = len(self.choices)
        h, gap = 52, 12
        top = TEXT_BOX.y - 40 - n * (h + gap)
        return pygame.Rect(LOGICAL_WIDTH // 2 - 60, top + i * (h + gap), 560, h)

    def button_rects(self):
        names = ("auto", "skip", "log")
        return {name: pygame.Rect(TEXT_BOX.right - 3 * 96 + i * 96, TEXT_BOX.y + 10, 88, 30)
                for i, name in enumerate(names)}

    # ------------------------------------------------------------ input
    def handle_event(self, event):
        if self.show_log:
            self._log_event(event)
            return
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self._finish() if not self.choices else self.state_machine.pop()
            elif event.key in (pygame.K_LCTRL, pygame.K_RCTRL):
                self.skip_held = True
            elif event.key == pygame.K_a and not self.showing_choices:
                self.auto = not self.auto
            elif event.key == pygame.K_l:
                self.show_log, self.log_scroll = True, 0
            elif self.showing_choices:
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
        elif event.type == pygame.KEYUP and event.key in (pygame.K_LCTRL, pygame.K_RCTRL):
            self.skip_held = False
        elif event.type == pygame.MOUSEMOTION and self.showing_choices:
            for i in range(len(self.choices)):
                if self.choice_rect(i).collidepoint(event.pos):
                    self.choice_index = i
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for name, rect in self.button_rects().items():
                if rect.collidepoint(event.pos):
                    if name == "auto":
                        self.auto = not self.auto
                    elif name == "skip":
                        self.skip_held = not self.skip_held  # tap toggles skip on touch screens
                    else:
                        self.show_log, self.log_scroll = True, 0
                    return
            if self.showing_choices:
                for i in range(len(self.choices)):
                    if self.choice_rect(i).collidepoint(event.pos):
                        self._choose(i)
                        return
            else:
                self._advance()
        elif event.type == pygame.MOUSEWHEEL and event.y > 0:
            self.show_log, self.log_scroll = True, 0

    def _log_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.log_scroll = min(max(0, len(self.log) - 1), self.log_scroll + 1)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.log_scroll = max(0, self.log_scroll - 1)
            else:
                self.show_log = False
        elif event.type == pygame.MOUSEWHEEL:
            self.log_scroll = max(0, min(max(0, len(self.log) - 1), self.log_scroll + event.y))
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button in (1, 3):
            self.show_log = False

    # ------------------------------------------------------------ update
    def update(self, dt):
        self.time += dt
        for item in self.consequences:
            item[2] -= dt
        self.consequences = [c for c in self.consequences if c[2] > 0]
        self.portrait_t = min(1.0, self.portrait_t + dt * 3.5)
        if self.show_log or self.dialogue is None:
            return
        full = len(self.current_line())
        self.chars = min(full, self.chars + dt * self.text_speed())
        if self.showing_choices:
            self.skip_held = False
            return
        if self.skip_held:
            self.skip_timer += dt
            if self.skip_timer >= SKIP_INTERVAL:
                self.skip_timer = 0.0
                self.chars = full
                self._advance()
        elif self.auto and self.line_done:
            self.wait += dt
            if self.wait >= AUTO_DELAY + full * 0.015:
                self._advance()

    # ------------------------------------------------------------ draw
    def _region(self):
        return self.world_manager.get_current_region() if self.world_manager else None

    def draw(self, surface):
        scene = getattr(self.game, "scene_backdrop", None)  # set by a Tower floor
        if scene:
            surface.blit(art.background(scene[0], scene[1], surface.get_size()), (0, 0))
        else:
            region = self._region()
            surface.blit(art.background(region.id if region else None, region.biome if region else "urban",
                                        surface.get_size()), (0, 0))
        self._vignette(surface)
        self._draw_portrait(surface)
        self.grade(surface, "dialogue")
        self._draw_text_box(surface)
        if self.showing_choices:
            self._draw_choices(surface)
        self._draw_consequences(surface)
        if self.show_log:
            self._draw_log(surface)

    def _draw_consequences(self, surface):
        """Top-right ribbons: which hidden variable moved and which way, fading out."""
        y = 36
        for var, delta, left in self.consequences:
            label = t("consequence." + var)
            alpha = 255 if left > 0.6 else int(255 * left / 0.6)
            color = _consequence_color(var, delta)
            w = self.ui.text_width(label, 18) + 58
            ribbon = pygame.Surface((w, 34), pygame.SRCALPHA)
            pygame.draw.rect(ribbon, (14, 10, 22, min(220, alpha)), ribbon.get_rect(), border_radius=8)
            pygame.draw.rect(ribbon, (*color, alpha), (0, 6, 4, 22), border_radius=2)
            cx, cy = w - 22, 17
            tri = [(cx - 7, cy + 4), (cx + 7, cy + 4), (cx, cy - 6)] if delta > 0 else \
                [(cx - 7, cy - 4), (cx + 7, cy - 4), (cx, cy + 6)]
            pygame.draw.polygon(ribbon, (*color, alpha), tri)
            x = LOGICAL_WIDTH - 40 - w
            text = self.ui.render_text(label, 18, color)
            text.set_alpha(alpha)
            ribbon.blit(text, (16, 17 - text.get_height() // 2))
            surface.blit(ribbon, (x, y))
            y += 42

    def _vignette(self, surface):
        if self._vignette_surf is None:
            shade = pygame.Surface((LOGICAL_WIDTH, LOGICAL_HEIGHT), pygame.SRCALPHA)
            for i in range(10):
                a = 14 + i * 9
                pygame.draw.rect(shade, (6, 4, 10, a), (0, LOGICAL_HEIGHT - 260 + i * 26, LOGICAL_WIDTH, 26))
            self._vignette_surf = shade
        surface.blit(self._vignette_surf, (0, 0))

    def _draw_portrait(self, surface):
        speaker = self.line_speaker()
        if not speaker or speaker == NARRATOR:
            return
        img = art.portrait(speaker, self.line_emotion(), PORTRAIT_H)
        k = _ease_out(self.portrait_t)
        bob = 3 * math.sin(self.time * 1.6)
        x = int(TEXT_BOX.x + 40 - (1 - k) * 80)
        y = int(LOGICAL_HEIGHT - img.get_height() + 20 + bob)
        if k < 1:
            img = img.copy()
            img.set_alpha(int(255 * k))
        surface.blit(img, (x, y))

    def _draw_text_box(self, surface):
        self.ui.draw_panel(surface, *TEXT_BOX, alpha=226, color=(16, 12, 22))
        # Subtle glow line above the text box — anchors the panel to the scene
        if not hasattr(self, "_topline_surf"):
            tl = pygame.Surface((TEXT_BOX.width, 1), pygame.SRCALPHA)
            for i in range(TEXT_BOX.width):
                a = int(60 * math.sin(math.pi * i / TEXT_BOX.width))
                tl.set_at((i, 0), (*COLOR_GOLD[:3], a))
            self._topline_surf = tl
        surface.blit(self._topline_surf, (TEXT_BOX.x, TEXT_BOX.y - 1))
        if self.line_speaker() == NARRATOR:  # the narrator has no face and no name: only what you see and hear
            self._draw_line_text(surface)
            return
        # name plate
        name = self.speaker_name()
        role = loc_text((content.npc_data(self.line_speaker()) or {}).get("role"), "")
        plate = NAME_PLATE.copy()
        name_w = self.ui.text_width(name, 24, display=True)
        role_w = self.ui.text_width(role, 16) + 18 if role else 0
        plate.width = max(220, name_w + role_w + 60)
        color = art.CHARACTER_COLORS.get(self.line_speaker(), COLOR_GOLD)
        self.ui.draw_panel(surface, *plate, alpha=245, color=(26, 19, 32))
        pygame.draw.polygon(surface, color, [(plate.x + 8, plate.y + 6), (plate.x + 13, plate.y + 6),
                                             (plate.x + 13, plate.bottom - 7), (plate.x + 8, plate.bottom - 7)])
        name_h = self.ui.font_for(name, 24, display=True).get_linesize()
        self.ui.draw_text(surface, name, plate.x + 22, plate.centery - name_h // 2, size=24, color=COLOR_GOLD,
                          display=True)
        if role:  # inside the plate: outside it the text landed on the portrait and was hard to read
            self.ui.draw_text(surface, role, plate.x + 22 + name_w + 18, plate.y + 14, size=16, color=COLOR_TEXT_DIM)
        self._draw_line_text(surface)

    def _draw_line_text(self, surface):
        """The line, the Auto/Skip/Log buttons and the continue mark (also used for the narrator)."""
        # text
        line = self.current_line()[:int(self.chars)]
        italic_tone = (214, 206, 228) if self.line_speaker() == NARRATOR else COLOR_TEXT
        self.ui.draw_text(surface, line, TEXT_BOX.x + 36, TEXT_BOX.y + 46, size=22, color=italic_tone,
                          width=TEXT_BOX.width - 72, max_lines=4)
        # buttons
        for name_key, rect in self.button_rects().items():
            active = (name_key == "auto" and self.auto) or (name_key == "skip" and self.skip_held)
            self.ui.draw_panel(surface, *rect, alpha=235, color=(58, 40, 52) if active else (24, 19, 28))
            self.ui.draw_text(surface, t(f"dialogue.{name_key}"), rect.centerx, rect.centery, size=15,
                              color=COLOR_GOLD if active else COLOR_TEXT_DIM, center=True)
        # continue indicator
        if self.line_done and not self.showing_choices:
            bounce = int(4 * abs(math.sin(self.time * 4)))
            tip = (TEXT_BOX.right - 34, TEXT_BOX.bottom - 22 + bounce)
            pygame.draw.polygon(surface, COLOR_GOLD, [(tip[0] - 9, tip[1] - 9), (tip[0] + 9, tip[1] - 9), tip])
        self.ui.draw_text(surface, t("dialogue.hint"), TEXT_BOX.x + 36, TEXT_BOX.bottom - 26, size=13,
                          color=(120, 110, 130))

    def _draw_choices(self, surface):
        for i, choice in enumerate(self.choices):
            rect = self.choice_rect(i)
            selected = i == self.choice_index
            surface.blit(self.ui._plate(rect.w, rect.h, (52, 36, 48) if selected else (20, 16, 26),
                                        236, True, 8, glow=selected), rect.topleft)
            if selected:
                pygame.draw.polygon(surface, COLOR_GOLD, [(rect.x - 18, rect.centery - 8), (rect.x - 6, rect.centery),
                                                          (rect.x - 18, rect.centery + 8)])
            if choice.get("_locked"):
                ending = next((e for e in content.load("story_endings").get("endings", [])
                               if e["ending_id"] == choice.get("locked_ending")), {})
                hint = choice.get("lock_hint") or ending.get("secret_hint")
                self.ui.draw_text(surface, t("dialogue.locked", hint=self._text(hint)),
                                  rect.x + 18, rect.y + 16, size=15, color=(150, 140, 135), width=rect.width - 36,
                                  max_lines=1)
                continue
            self.ui.draw_text(surface, f"{i + 1}. {self._text(choice.get('text'))}", rect.x + 18, rect.y + 14,
                              size=19, color=COLOR_GOLD if selected else COLOR_TEXT, width=rect.width - 36,
                              max_lines=1)

    def _draw_log(self, surface):
        self.dim(surface, 215)
        self.ui.draw_title(surface, t("dialogue.log_title"), 40)
        y = LOGICAL_HEIGHT - 80
        entries = self.log[:len(self.log) - self.log_scroll] if self.log_scroll else self.log
        for name, text in reversed(entries):
            lines = self.ui.wrap_text(text, 19, LOGICAL_WIDTH - 420)
            h = 26 + len(lines) * self.ui.get_font(19).get_linesize()
            y -= h + 10
            if y < 80:
                break
            self.ui.draw_text(surface, name, 120, y, size=19, color=COLOR_GOLD)
            self.ui.draw_text(surface, text, 300, y, size=19, color=COLOR_TEXT, width=LOGICAL_WIDTH - 420)
        self.ui.draw_hint(surface, t("common.press_any_key"))

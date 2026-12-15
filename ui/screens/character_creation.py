import pygame

from config import (
    ATTRIBUTES, COLOR_GOLD, COLOR_PANEL_HOVER, COLOR_TEXT, COLOR_TEXT_DIM, LOGICAL_WIDTH,
)
from engine.graphics import sprite_generator
from engine.names import MAX_NAME, accept_char, name_error, normalize_name
from localization.localization_manager import t
from progression.class_tree import ClassSystem
from ui.screens.base_screen import BaseScreen

START_CLASSES = ["Warrior", "Knight", "Assassin", "Mage", "Necromancer", "Summoner", "Ranger"]
BONUS_POINTS = 5


class CharacterCreationScreen(BaseScreen):
    """Name, starting class and 5 bonus attribute points."""

    def __init__(self, game):
        super().__init__(game)
        self.classes = ClassSystem()
        self.reset()

    def reset(self):
        self.name = ""
        self.class_index = 0
        self.focus = "name"  # name | class | attr
        self.attr_index = 0
        self.bonus = {a: 0 for a in ATTRIBUTES}
        self.error = ""
        self.ngplus = False

    def on_enter(self):
        self.reset()
        self.ngplus = bool(getattr(self.game, "ngplus_requested", False))
        pygame.key.start_text_input()

    def on_exit(self):
        pygame.key.stop_text_input()

    # ------------------------------------------------------------ layout
    def class_rect(self, i):
        return pygame.Rect(60, 200 + i * 52, 300, 46)

    def attr_rects(self, i):
        y = 300 + i * 46
        return pygame.Rect(860, y, 36, 36), pygame.Rect(1150, y, 36, 36)

    name_rect = pygame.Rect(60, 112, 300, 46)
    start_rect = pygame.Rect(LOGICAL_WIDTH - 360, 630, 300, 52)
    back_rect = pygame.Rect(60, 630, 220, 52)

    @property
    def class_name(self):
        return START_CLASSES[self.class_index]

    def points_left(self):
        return BONUS_POINTS - sum(self.bonus.values())

    def _change_attr(self, attr, delta):
        if delta > 0 and self.points_left() > 0:
            self.bonus[attr] += 1
        elif delta < 0 and self.bonus[attr] > 0:
            self.bonus[attr] -= 1
        else:
            return
        self.sound.play_sfx("menu_select")

    def _start(self):
        problem = name_error(self.name)
        if problem:
            key, fmt = problem
            self.error = t(key, **fmt)
            self.focus = "name"
            return
        name = normalize_name(self.name)
        self.sound.play_sfx("levelup")
        self.game.start_new_game(name, self.class_name, {k: v for k, v in self.bonus.items() if v},
                                 ngplus=self.ngplus)

    # ------------------------------------------------------------ input
    def handle_event(self, event):
        if event.type == pygame.TEXTINPUT and self.focus == "name":
            typed = "".join(ch for ch in event.text if accept_char(ch))
            if typed and len(self.name) < MAX_NAME:
                self.name = (self.name + typed)[:MAX_NAME]
                self.error = ""
            elif event.text and not typed:
                self.error = t("create.error_chars")
            return
        if event.type == pygame.KEYDOWN:
            self._key(event)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._click(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
            self.back()

    def _key(self, event):
        key = event.key
        if key == pygame.K_ESCAPE:
            self.back()
        elif key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self._start()
        elif key == pygame.K_TAB:
            order = ["name", "class", "attr"]
            self.focus = order[(order.index(self.focus) + 1) % len(order)]
        elif self.focus == "name":
            if key == pygame.K_BACKSPACE:
                self.name = self.name[:-1]
            elif key == pygame.K_DOWN:
                self.focus = "class"
        elif self.focus == "class":
            if key in (pygame.K_UP, pygame.K_w):
                if self.class_index == 0:
                    self.focus = "name"
                else:
                    self.class_index -= 1
            elif key in (pygame.K_DOWN, pygame.K_s):
                self.class_index = min(len(START_CLASSES) - 1, self.class_index + 1)
            elif key in (pygame.K_RIGHT, pygame.K_d):
                self.focus = "attr"
        elif self.focus == "attr":
            attr = ATTRIBUTES[self.attr_index]
            if key in (pygame.K_UP, pygame.K_w):
                self.attr_index = (self.attr_index - 1) % len(ATTRIBUTES)
            elif key in (pygame.K_DOWN, pygame.K_s):
                self.attr_index = (self.attr_index + 1) % len(ATTRIBUTES)
            elif key in (pygame.K_RIGHT, pygame.K_d, pygame.K_PLUS, pygame.K_EQUALS, pygame.K_KP_PLUS):
                self._change_attr(attr, 1)
            elif key in (pygame.K_LEFT, pygame.K_a, pygame.K_MINUS, pygame.K_KP_MINUS):
                if self.bonus[attr] == 0 and key in (pygame.K_LEFT, pygame.K_a):
                    self.focus = "class"
                else:
                    self._change_attr(attr, -1)

    def _click(self, pos):
        if self.name_rect.collidepoint(pos):
            self.focus = "name"
            pygame.key.start_text_input()
            return
        for i in range(len(START_CLASSES)):
            if self.class_rect(i).collidepoint(pos):
                self.class_index = i
                self.focus = "class"
                self.sound.play_sfx("menu_select")
                return
        for i, attr in enumerate(ATTRIBUTES):
            minus, plus = self.attr_rects(i)
            if minus.collidepoint(pos):
                self.attr_index, self.focus = i, "attr"
                self._change_attr(attr, -1)
                return
            if plus.collidepoint(pos):
                self.attr_index, self.focus = i, "attr"
                self._change_attr(attr, 1)
                return
        if self.start_rect.collidepoint(pos):
            self._start()
        elif self.back_rect.collidepoint(pos):
            self.back()

    # ------------------------------------------------------------ draw
    def draw(self, surface):
        self.fill(surface)
        self.ui.draw_title(surface, t("create.title_ngplus") if self.ngplus else t("create.title"), 40)
        mouse = self.game.mouse_pos()
        # name
        self.ui.draw_text(surface, t("create.name"), 60, 86, size=18, color=COLOR_TEXT_DIM)
        focused = self.focus == "name"
        self.ui.draw_panel(surface, *self.name_rect, color=COLOR_PANEL_HOVER if focused else (30, 26, 38))
        caret = "|" if focused and (pygame.time.get_ticks() // 500) % 2 == 0 else ""
        shown = self.name + caret if (self.name or focused) else t("create.name_placeholder")
        self.ui.draw_text(surface, shown, self.name_rect.x + 12, self.name_rect.y + 11, size=22,
                          color=COLOR_TEXT if self.name else COLOR_TEXT_DIM)
        # classes
        self.ui.draw_text(surface, t("create.class"), 60, 172, size=18, color=COLOR_TEXT_DIM)
        for i, cls in enumerate(START_CLASSES):
            rect = self.class_rect(i)
            selected = i == self.class_index
            self.ui.draw_button(surface, rect, t(f"classes.{cls}.name", default=cls),
                                hovered=selected or rect.collidepoint(mouse), size=20)
            if selected and self.focus == "class":
                pygame.draw.rect(surface, COLOR_GOLD, rect.inflate(6, 6), width=2, border_radius=10)
        # class card
        cls = self.class_name
        self.ui.draw_panel(surface, 390, 112, 420, 500)
        sprite = sprite_generator.character_sprite(cls, size=128)
        surface.blit(sprite, (600 - 64, 130))
        self.ui.draw_text(surface, t(f"classes.{cls}.name", default=cls), 600, 270, size=28, color=COLOR_GOLD, center=True)
        self.ui.draw_text(surface, t(f"classes.{cls}.description"), 410, 300, size=17, width=380)
        self.ui.draw_text(surface, t(f"classes.{cls}.playstyle"), 410, 380, size=16, color=COLOR_TEXT_DIM, width=380)
        role_key = "create.role_caster" if cls in ("Mage", "Necromancer", "Summoner") else (
            "create.role_ranged" if cls == "Ranger" else "create.role_melee")
        self.ui.draw_text(surface, t(role_key), 410, 450, size=16, color=(170, 200, 255), width=380)
        self.ui.draw_text(surface, t("create.evolves"), 410, 500, size=15, color=COLOR_TEXT_DIM, width=380)
        evo = {"Warrior": "Berserker / Paladin / Spellblade", "Knight": "Paladin", "Assassin": "Shadow Hunter",
               "Mage": "Arcane Sovereign", "Necromancer": "Arcane Sovereign", "Summoner": "Arcane Sovereign",
               "Ranger": "Shadow Hunter"}[cls]
        names = " / ".join(t(f"classes.{c}.name", default=c) for c in evo.split(" / "))
        self.ui.draw_text(surface, names, 410, 524, size=16, color=(210, 180, 120), width=380)
        # attributes
        base = (self.classes.get_class(cls) or {}).get("base_attributes", {})
        self.ui.draw_panel(surface, 840, 112, 380, 500)
        self.ui.draw_text(surface, t("create.attributes"), 860, 130, size=22, color=COLOR_GOLD)
        self.ui.draw_text(surface, t("create.points_left", points=self.points_left()), 860, 166, size=18,
                          color=(120, 230, 140) if self.points_left() else COLOR_TEXT_DIM)
        self.ui.draw_text(surface, t("create.attr_hint"), 860, 196, size=14, color=COLOR_TEXT_DIM, width=340)
        for i, attr in enumerate(ATTRIBUTES):
            minus, plus = self.attr_rects(i)
            active = self.focus == "attr" and i == self.attr_index
            if active:
                pygame.draw.rect(surface, COLOR_PANEL_HOVER, (852, minus.y - 4, 344, 44), border_radius=6)
            self.ui.draw_button(surface, minus, "-", hovered=minus.collidepoint(mouse), size=22,
                                enabled=self.bonus[attr] > 0)
            self.ui.draw_button(surface, plus, "+", hovered=plus.collidepoint(mouse), size=22,
                                enabled=self.points_left() > 0)
            value = base.get(attr, 10) + self.bonus[attr]
            label = f"{t('attributes.' + attr, default=attr)}: {value}"
            if self.bonus[attr]:
                label += f"  (+{self.bonus[attr]})"
            self.ui.draw_text(surface, label, 910, minus.y + 7, size=19,
                              color=COLOR_GOLD if active else COLOR_TEXT)
        if self.error:
            self.ui.draw_text(surface, self.error, LOGICAL_WIDTH // 2, 640, size=18, color=(240, 100, 90), center=True)
        self.ui.draw_button(surface, self.back_rect, t("common.back"), hovered=self.back_rect.collidepoint(mouse), size=20)
        self.ui.draw_button(surface, self.start_rect, t("create.start"), hovered=self.start_rect.collidepoint(mouse))
        self.ui.draw_hint(surface, t("create.hint"))

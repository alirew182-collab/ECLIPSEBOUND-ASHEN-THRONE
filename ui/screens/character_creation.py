import random

import pygame

from config import (
    ATTRIBUTES, COLOR_GOLD, COLOR_PANEL_HOVER, COLOR_TEXT, COLOR_TEXT_DIM, LOGICAL_WIDTH,
)
from engine import avatar
from engine.names import MAX_NAME, accept_char, name_error, normalize_name
from localization.localization_manager import t
from progression.class_tree import ClassSystem
from ui.screens.base_screen import BaseScreen

START_CLASSES = ["Warrior", "Knight", "Assassin", "Mage", "Necromancer", "Summoner", "Ranger"]
BONUS_POINTS = 5


class CharacterCreationScreen(BaseScreen):
    """Name, starting class, 5 bonus attribute points and the hero's appearance."""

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
        self.panel = "attr"  # attr | look  (right-hand panel)
        self.look = dict(avatar.DEFAULT)
        self.look_index = 0  # -1 = the tab row, 0..5 = fields, 6 = random button
        self.anim = 0.0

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

    tab_rects = {"attr": pygame.Rect(852, 122, 174, 38), "look": pygame.Rect(1034, 122, 174, 38)}
    random_rect = pygame.Rect(860, 548, 340, 42)

    def look_rects(self, i):
        y = 186 + i * 56
        return pygame.Rect(1010, y, 36, 36), pygame.Rect(1050, y, 96, 36), pygame.Rect(1150, y, 36, 36)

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

    def _change_look(self, field, delta):
        count = dict(avatar.FIELDS)[field]
        self.look[field] = (self.look[field] + delta) % count
        self.sound.play_sfx("menu_select")

    def _random_look(self):
        rng = random.Random()
        self.look = {key: rng.randrange(count) for key, count in avatar.FIELDS}
        self.sound.play_sfx("menu_select")

    def update(self, dt):
        self.anim += dt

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
                                 ngplus=self.ngplus, appearance=dict(self.look))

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
        elif self.focus == "attr" and self.panel == "look":
            self._key_look(key)
        elif self.focus == "attr":
            attr = ATTRIBUTES[self.attr_index]
            if key in (pygame.K_UP, pygame.K_w) and self.attr_index == 0:
                self.panel, self.look_index = "look", -1  # up from the first row reaches the tabs
                self.sound.play_sfx("menu_select")
            elif key in (pygame.K_UP, pygame.K_w):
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

    def _key_look(self, key):
        rows = len(avatar.FIELDS)
        if key in (pygame.K_UP, pygame.K_w):
            self.look_index = max(-1, self.look_index - 1)
        elif key in (pygame.K_DOWN, pygame.K_s):
            self.look_index = min(rows, self.look_index + 1)
        elif self.look_index == -1 and key in (pygame.K_LEFT, pygame.K_a):
            self.panel, self.attr_index = "attr", 0
            self.sound.play_sfx("menu_select")
        elif self.look_index == -1 and key in (pygame.K_RIGHT, pygame.K_d):
            self.look_index = 0
        elif self.look_index == rows and key in (pygame.K_RIGHT, pygame.K_d, pygame.K_SPACE):
            self._random_look()
        elif 0 <= self.look_index < rows and key in (pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d):
            self._change_look(avatar.FIELDS[self.look_index][0], 1 if key in (pygame.K_RIGHT, pygame.K_d) else -1)

    def _click(self, pos):
        for panel, rect in self.tab_rects.items():
            if rect.collidepoint(pos):
                self.panel, self.focus = panel, "attr"
                self.look_index, self.attr_index = 0, 0
                self.sound.play_sfx("menu_select")
                return
        if self.panel == "look":
            for i, (field, _count) in enumerate(avatar.FIELDS):
                prev, _value, nxt = self.look_rects(i)
                if prev.collidepoint(pos) or nxt.collidepoint(pos):
                    self.focus, self.look_index = "attr", i
                    self._change_look(field, -1 if prev.collidepoint(pos) else 1)
                    return
            if self.random_rect.collidepoint(pos):
                self.focus, self.look_index = "attr", len(avatar.FIELDS)
                self._random_look()
                return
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
        for i, attr in enumerate(ATTRIBUTES if self.panel == "attr" else ()):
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
        hero = avatar.render(avatar.hero_look(self.look, cls), 132, "idle", self.anim * 0.5)
        pygame.draw.ellipse(surface, (12, 10, 16), (560, 256, 80, 12))
        surface.blit(hero, hero.get_rect(midbottom=(600, 264)))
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
        # right panel: attributes | appearance
        self.ui.draw_panel(surface, 840, 112, 380, 500)
        for panel, rect in self.tab_rects.items():
            label = t("create.attributes") if panel == "attr" else t("create.tab_look")
            on = self.panel == panel
            self.ui.draw_button(surface, rect, label, hovered=on or rect.collidepoint(mouse), size=17)
            if on:
                pygame.draw.line(surface, COLOR_GOLD, (rect.x + 10, rect.bottom - 3), (rect.right - 10, rect.bottom - 3), 2)
            if on and self.focus == "attr" and self.panel == "look" and self.look_index == -1:
                pygame.draw.rect(surface, COLOR_GOLD, rect.inflate(6, 6), width=2, border_radius=10)
        if self.panel == "look":
            self._draw_look(surface, mouse)
        else:
            self._draw_attributes(surface, mouse, cls)
        if self.error:
            self.ui.draw_text(surface, self.error, LOGICAL_WIDTH // 2, 640, size=18, color=(240, 100, 90), center=True)
        self.ui.draw_button(surface, self.back_rect, t("common.back"), hovered=self.back_rect.collidepoint(mouse), size=20)
        self.ui.draw_button(surface, self.start_rect, t("create.start"), hovered=self.start_rect.collidepoint(mouse))
        self.ui.draw_hint(surface, t("create.hint"))

    def _draw_look(self, surface, mouse):
        names = {"body": [t(f"create.body_{b}") for b in avatar.BODIES],
                 "hair_style": [t(f"create.hair_{h}") for h in avatar.HAIR_STYLES]}
        colors = {"skin": avatar.SKIN_TONES, "hair_color": avatar.HAIR_COLORS, "eye_color": avatar.EYE_COLORS,
                  "outfit_color": avatar.OUTFIT_COLORS}
        active_panel = self.focus == "attr"
        for i, (field, _count) in enumerate(avatar.FIELDS):
            prev, value, nxt = self.look_rects(i)
            active = active_panel and i == self.look_index
            if active:
                pygame.draw.rect(surface, COLOR_PANEL_HOVER, (852, prev.y - 4, 344, 44), border_radius=6)
            self.ui.draw_text(surface, t(f"create.look_{field}"), 860, prev.y + 8, size=17,
                              color=COLOR_GOLD if active else COLOR_TEXT)
            self.ui.draw_button(surface, prev, "<", hovered=prev.collidepoint(mouse), size=20)
            self.ui.draw_button(surface, nxt, ">", hovered=nxt.collidepoint(mouse), size=20)
            choice = self.look[field]
            if field in names:
                self.ui.draw_text(surface, names[field][choice], value.centerx, value.centery, size=15, center=True)
                continue
            color = colors[field][choice]
            if color is None:  # outfit in the class colour
                color = avatar.CLASS_LOOK.get(self.class_name, avatar.CLASS_LOOK["Warrior"])[0]
                self.ui.draw_text(surface, t("create.look_class_color"), value.centerx, value.centery - 3, size=13,
                                  color=COLOR_TEXT_DIM, center=True)
                pygame.draw.rect(surface, color, (value.x + 8, value.bottom - 9, value.w - 16, 5), border_radius=2)
            else:
                swatch = value.inflate(-30, -12)
                pygame.draw.rect(surface, color, swatch, border_radius=6)
                pygame.draw.rect(surface, (14, 12, 18), swatch, 2, border_radius=6)
        on_random = active_panel and self.look_index == len(avatar.FIELDS)
        self.ui.draw_button(surface, self.random_rect, t("create.look_random"),
                            hovered=on_random or self.random_rect.collidepoint(mouse), size=17)
        self.ui.draw_text(surface, t("create.look_hint"), 1030, 524, size=13, color=COLOR_TEXT_DIM, center=True)

    def _draw_attributes(self, surface, mouse, cls):
        base = (self.classes.get_class(cls) or {}).get("base_attributes", {})
        self.ui.draw_text(surface, t("create.points_left", points=self.points_left()), 860, 178, size=18,
                          color=(120, 230, 140) if self.points_left() else COLOR_TEXT_DIM)
        self.ui.draw_text(surface, t("create.attr_hint"), 860, 208, size=14, color=COLOR_TEXT_DIM, width=340)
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

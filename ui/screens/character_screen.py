"""Character sheet: spend attribute points, titles, class evolution, achievements."""

import pygame

from config import ATTRIBUTES, COLOR_GOLD, COLOR_PANEL_HOVER, COLOR_TEXT, COLOR_TEXT_DIM, LOGICAL_WIDTH
from engine.graphics import sprite_generator
from localization.localization_manager import t
from progression.class_evolution import EVOLUTION_LEVEL
from ui.screens.base_screen import BaseScreen


class CharacterScreen(BaseScreen):
    def __init__(self, game):
        super().__init__(game)
        self.tab = "stats"
        self.attr_index = 0
        self.message = ""
        self.tab_rects = {"stats": pygame.Rect(40, 96, 200, 40), "progress": pygame.Rect(250, 96, 200, 40)}

    def on_enter(self):
        self.tab = "stats"
        self.message = ""

    def plus_rect(self, i):
        return pygame.Rect(370, 260 + i * 44, 34, 34)

    def evo_rects(self):
        paths = self.player.class_evolution.available_evolutions(self.player.base_class, self.player)
        return [(pygame.Rect(860, 220 + i * 92, 370, 84), p) for i, p in enumerate(paths)]

    title_rect = pygame.Rect(470, 560, 360, 40)
    aspect_rect = pygame.Rect(860, 560, 370, 40)

    # ------------------------------------------------------------ actions
    def add_point(self, i):
        attr = ATTRIBUTES[i]
        if self.player.add_attribute_point(attr):
            self.sound.play_sfx("menu_select")
            self.message = t("char.point_added", attr=t(f"attributes.{attr}", default=attr))
            for _kind, name in self.player.check_progression():
                self.game.toast(name, (200, 140, 255))
        else:
            self.message = t("char.no_points")

    def cycle_title(self):
        titles = [None] + self.player.titles.unlocked_ids()
        current = self.player.titles.equipped_title
        nxt = titles[(titles.index(current) + 1) % len(titles)] if current in titles else titles[0]
        self.player.titles.equip(nxt)
        self.player.stats.clamp()

    def cycle_aspect(self):
        evo = self.player.class_evolution
        options = [None] + list(evo.hidden_class_unlocked)
        current = evo.active_hidden
        nxt = options[(options.index(current) + 1) % len(options)] if current in options else None
        evo.set_hidden_aspect(nxt)
        self.player.stats.clamp()

    def evolve(self, path):
        ok, key = self.player.evolve(path["to"])
        self.message = t(key, cls=t(f"classes.{path['to']}.name", default=path["to"]))
        if ok:
            self.sound.play_sfx("levelup")
            self.player.auto_fill_hotbar()

    # ------------------------------------------------------------ input
    def handle_event(self, event):
        if self.is_back(event) or (event.type == pygame.KEYDOWN and event.key == pygame.K_c):
            self.back()
            return
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_TAB:
                self.tab = "progress" if self.tab == "stats" else "stats"
            elif self.tab == "stats":
                if event.key in (pygame.K_UP, pygame.K_w):
                    self.attr_index = (self.attr_index - 1) % len(ATTRIBUTES)
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    self.attr_index = (self.attr_index + 1) % len(ATTRIBUTES)
                elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE, pygame.K_RIGHT, pygame.K_PLUS,
                                   pygame.K_EQUALS):
                    self.add_point(self.attr_index)
                elif event.key == pygame.K_t:
                    self.cycle_title()
                elif event.key == pygame.K_h:
                    self.cycle_aspect()
                elif pygame.K_1 <= event.key <= pygame.K_3:
                    rects = self.evo_rects()
                    idx = event.key - pygame.K_1
                    if idx < len(rects):
                        self.evolve(rects[idx][1])
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for name, rect in self.tab_rects.items():
                if rect.collidepoint(event.pos):
                    self.tab = name
                    return
            if self.tab != "stats":
                return
            for i in range(len(ATTRIBUTES)):
                if self.plus_rect(i).collidepoint(event.pos):
                    self.attr_index = i
                    self.add_point(i)
                    return
            if self.title_rect.collidepoint(event.pos):
                self.cycle_title()
            elif self.aspect_rect.collidepoint(event.pos):
                self.cycle_aspect()
            for rect, path in self.evo_rects():
                if rect.collidepoint(event.pos):
                    self.evolve(path)

    # ------------------------------------------------------------ draw
    def draw(self, surface):
        self.fill(surface)
        p = self.player
        self.ui.draw_title(surface, t("char.title"), 36)
        mouse = self.game.mouse_pos()
        for name, rect in self.tab_rects.items():
            self.ui.draw_button(surface, rect, t(f"char.tab_{name}"), hovered=self.tab == name or rect.collidepoint(mouse),
                                size=18)
        if self.tab == "stats":
            self._draw_stats(surface, p, mouse)
        else:
            self._draw_progress(surface, p)
        if self.message:
            self.ui.draw_text(surface, self.message, LOGICAL_WIDTH // 2, 640, size=17, color=(140, 230, 150),
                              center=True)
        self.ui.draw_hint(surface, t("char.hint"))

    def _draw_stats(self, surface, p, mouse):
        self.ui.draw_panel(surface, 30, 150, 400, 470)
        surface.blit(sprite_generator.character_sprite(p.class_name, 64), (44, 160))
        self.ui.draw_text(surface, p.name, 120, 162, size=24, color=COLOR_GOLD)
        cls = t(f"classes.{p.class_name}.name", default=p.class_name)
        self.ui.draw_text(surface, f"{cls} · {t('hud.level', level=p.stats.level)}", 120, 192, size=16,
                          color=COLOR_TEXT_DIM)
        self.ui.draw_text(surface, t("char.points", points=p.attribute_points), 44, 232, size=16,
                          color=(140, 230, 150) if p.attribute_points else COLOR_TEXT_DIM)
        for i, attr in enumerate(ATTRIBUTES):
            rect = self.plus_rect(i)
            y = rect.y
            if i == self.attr_index:
                pygame.draw.rect(surface, COLOR_PANEL_HOVER, (40, y - 4, 380, 42), border_radius=6)
            base = p.attributes.get(attr)
            total = p.attr(attr)
            label = f"{t(f'attributes.{attr}', default=attr)}: {total}"
            if total != base:
                label += f"  ({base} + {total - base})"
            self.ui.draw_text(surface, label, 50, y + 6, size=19, color=COLOR_GOLD if i == self.attr_index else COLOR_TEXT)
            self.ui.draw_button(surface, rect, "+", hovered=rect.collidepoint(mouse), size=20,
                                enabled=p.attribute_points > 0)
        # derived
        self.ui.draw_panel(surface, 450, 150, 390, 400)
        lines = [
            ("char.hp", f"{int(p.stats.hp)}/{p.stats.max_hp()}"), ("char.mp", f"{int(p.stats.mp)}/{p.stats.max_mp()}"),
            ("char.stamina", f"{int(p.stats.stamina)}/{p.stats.max_stamina()}"),
            ("char.attack", f"{p.attack_power():.0f}"), ("char.defense", f"{p.defense():.0f}"),
            ("char.crit", f"{p.crit_chance() * 100:.1f}%"), ("char.evade", f"{p.evade_chance() * 100:.1f}%"),
            ("char.attack_speed", f"{p.attack_cooldown():.2f}s"), ("char.mp_regen", f"{p.mp_regen():.1f}/s"),
            ("char.xp", f"{p.stats.xp}/{p.stats.xp_to_next}"), ("char.kills", f"{p.kills}"),
            ("char.deaths", f"{p.deaths}"),
        ]
        for i, (key, value) in enumerate(lines):
            self.ui.draw_text(surface, t(key), 470, 166 + i * 30, size=17, color=COLOR_TEXT_DIM)
            self.ui.draw_text(surface, value, 820, 166 + i * 30, size=17, color=COLOR_TEXT, align="right")
        title = p.titles.equipped_title
        title_name = p.titles.display_name(title) if title else t("char.no_title")
        self.ui.draw_button(surface, self.title_rect, t("char.title_button", name=title_name),
                            hovered=self.title_rect.collidepoint(mouse), size=16,
                            enabled=bool(p.titles.unlocked_ids()))
        # evolution
        self.ui.draw_panel(surface, 850, 150, 400, 400)
        evo = p.class_evolution
        self.ui.draw_text(surface, t("char.evolution"), 866, 164, size=20, color=COLOR_GOLD)
        if evo.evolved_class:
            self.ui.draw_text(surface, t("char.evolved", cls=t(f"classes.{evo.evolved_class}.name",
                                                               default=evo.evolved_class)),
                              866, 196, size=16, color=(140, 230, 150), width=370)
        else:
            rects = self.evo_rects()
            if not rects:
                self.ui.draw_text(surface, t("char.no_evolution"), 866, 196, size=16, color=COLOR_TEXT_DIM, width=370)
            else:
                self.ui.draw_text(surface, t("char.evolution_req", level=EVOLUTION_LEVEL), 866, 192, size=14,
                                  color=COLOR_TEXT_DIM, width=370)
            for i, (rect, path) in enumerate(rects):
                ready = path["level_ok"] and path["stats_ok"]
                hovered = rect.collidepoint(mouse)
                pygame.draw.rect(surface, COLOR_PANEL_HOVER if hovered else (34, 30, 44), rect, border_radius=6)
                pygame.draw.rect(surface, COLOR_GOLD if ready else (60, 50, 70), rect, 1, border_radius=6)
                name = t(f"classes.{path['to']}.name", default=path["to"])
                self.ui.draw_text(surface, f"{i + 1}. {name}", rect.x + 10, rect.y + 6, size=18,
                                  color=COLOR_GOLD if ready else COLOR_TEXT)
                req = ", ".join(f"{t(f'attributes.{k}', default=k)} {v}" for k, v in path["req_stats"].items())
                self.ui.draw_text(surface, req, rect.x + 10, rect.y + 32, size=14,
                                  color=(140, 230, 150) if path["stats_ok"] else (240, 110, 100))
                self.ui.draw_text(surface, path["text"], rect.x + 10, rect.y + 54, size=13, color=COLOR_TEXT_DIM,
                                  width=rect.width - 20, max_lines=1)
        aspect = evo.active_hidden
        aspect_name = evo.hidden_name(aspect) if aspect else t("char.no_aspect")
        self.ui.draw_button(surface, self.aspect_rect, t("char.aspect_button", name=aspect_name),
                            hovered=self.aspect_rect.collidepoint(mouse), size=16,
                            enabled=bool(evo.hidden_class_unlocked))

    def _draw_progress(self, surface, p):
        self.ui.draw_panel(surface, 30, 150, 600, 470)
        self.ui.draw_text(surface, t("char.achievements"), 50, 164, size=20, color=COLOR_GOLD)
        y = 200
        for ach in p.achievements.achievements.values():
            if ach.hidden and not ach.unlocked:
                name, text = "???", t("char.hidden_achievement")
            else:
                name, text = ach.display_name, ach.text
            color = (140, 230, 150) if ach.unlocked else COLOR_TEXT_DIM
            self.ui.draw_text(surface, ("[x] " if ach.unlocked else "[ ] ") + name, 50, y, size=17, color=color)
            self.ui.draw_text(surface, text, 330, y + 2, size=14, color=COLOR_TEXT_DIM, width=290, max_lines=1)
            y += 40
        self.ui.draw_panel(surface, 650, 150, 600, 470)
        self.ui.draw_text(surface, t("char.progress"), 670, 164, size=20, color=COLOR_GOLD)
        aw = p.awakening
        nxt = aw.next_requirement()
        lines = [
            t("char.awakening", level=aw.awakening_level,
              next=nxt["level_req"] if nxt else "-"),
            t("char.tower", floors=len(p.tower.completed_floors)),
            t("char.bosses", count=len(p.bosses_defeated)),
            t("char.cycle", count=p.ngplus.playthrough_count + 1),
            t("char.titles", count=len(p.titles.unlocked_ids()), total=len(p.titles.title_definitions)),
        ]
        for i, line in enumerate(lines):
            self.ui.draw_text(surface, line, 670, 204 + i * 32, size=17, color=COLOR_TEXT)
        self.ui.draw_text(surface, t("char.synergies"), 670, 380, size=18, color=COLOR_GOLD)
        active = p.synergies.get_active()
        if not active:
            self.ui.draw_text(surface, t("char.no_synergies"), 670, 410, size=15, color=COLOR_TEXT_DIM, width=560)
        for i, syn in enumerate(active[:6]):
            self.ui.draw_text(surface, f"{syn.display_name}: {syn.bonus_description}", 670, 410 + i * 28, size=16,
                              color=(140, 230, 150))

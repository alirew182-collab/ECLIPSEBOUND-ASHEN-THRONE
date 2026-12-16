"""Arts: every technique the hero knows, its mastery stage, hidden property and evolution, and
fusion. Pick a technique, mark it, pick a second one and fuse: a known recipe opens its exercise,
an incompatible pair backfires, anything else simply does nothing.

Keyboard: arrows choose, Enter marks / fuses, Tab switches to the recipe list, Esc leaves.
Mouse and touch: tap a row, tap again (or the button) to act.
"""

import pygame

from config import COLOR_GOLD, COLOR_PANEL_HOVER, COLOR_TEXT, COLOR_TEXT_DIM, STATE_TRAINING
from localization.localization_manager import loc_text, t
from progression import techniques
from ui.screens.base_screen import BaseScreen
from ui.screens.master_screen import describe
from ui.ui_manager import ListView, MenuList

GOOD, BAD = (130, 220, 150), (235, 120, 100)


class ArtsScreen(BaseScreen):
    def __init__(self, game):
        super().__init__(game)
        self.list = ListView(40, 130, 520, 500, row_h=50)
        self.menu = MenuList(game, [], 1000, 470, width=360, height=46, size=19)
        self.mode = "arts"  # or "recipes"
        self.marked = []  # up to three techniques chosen for a fusion

    def on_enter(self):
        self.mode = "arts"
        self.marked = []
        self.list.index = 0
        self._refresh()

    def on_resume(self):
        self._refresh()

    def rows(self):
        if self.mode == "recipes":
            return techniques.visible_fusions(self.player)
        nodes = techniques.known(self.player)
        return sorted(nodes, key=lambda n: (n.skill_type != "active", -n.mastery))

    def current(self):
        rows = self.rows()
        return rows[min(self.list.index, len(rows) - 1)] if rows else None

    def _refresh(self):
        items = []
        cur = self.current()
        if self.mode == "arts" and cur is not None:
            if cur.skill_id in self.marked:
                items.append((t("arts.unmark"), "unmark"))
            elif len(self.marked) < 3:
                items.append((t("arts.mark"), "mark"))
            if len(self.marked) >= 2 or (self.marked and cur.skill_id not in self.marked):
                parts = self.marked + ([cur.skill_id] if cur.skill_id not in self.marked and len(self.marked) < 3 else [])
                if len(parts) >= 2:
                    items.insert(0, (t("arts.fuse_n", names=" + ".join(techniques.name(x) for x in parts)), "fuse"))
        items.append((t("arts.recipes") if self.mode == "arts" else t("arts.back_to_arts"), "toggle"))
        items.append((t("common.back"), "back"))
        self.menu.set_items(items)

    def _act(self, action):
        cur = self.current()
        if action == "back":
            self.back()
        elif action == "toggle":
            self.mode = "recipes" if self.mode == "arts" else "arts"
            self.list.index = 0
        elif action == "mark" and cur is not None and len(self.marked) < 3:
            self.marked.append(cur.skill_id)
        elif action == "unmark" and cur is not None:
            self.marked = [x for x in self.marked if x != cur.skill_id]
        elif action == "fuse" and cur is not None:
            parts = self.marked + ([cur.skill_id] if cur.skill_id not in self.marked and len(self.marked) < 3 else [])
            self._fuse(parts)
        self._refresh()

    def _fuse(self, parts):
        verdict, fid, recipe = techniques.attempt(self.player, parts)
        self.marked = []
        if verdict == "backlash":
            self.sound.play_sfx("error")
            for text, color in techniques.backlash(self.player, *parts[:2]):
                self.game.toast(text, color, 4.0)
            return
        if verdict != "ready":
            self.sound.play_sfx("error")
            need = t(f"arts.fusion_{verdict}")
            if verdict == "low_stage" and recipe:
                need = t("arts.fusion_low_stage_n", stage=recipe.get("min_stage", 4))
            if verdict == "need_catalyst" and recipe:
                need = t("arts.fusion_need_catalyst_n", floor=10 * int(recipe["catalyst"].split("_")[1]))
            self.game.toast(need, BAD, 4.0)
            return
        ex = recipe.get("minigame") or {}

        def done(score, bonus):
            if score >= ex.get("threshold", 70):
                for text, color in techniques.complete_fusion(self.player, fid):
                    self.game.toast(text, color, 4.5)
                if bonus:
                    techniques.train(self.player, recipe["result"], score, 3, True)
            else:
                self.game.toast(t("arts.fusion_failed"), BAD, 3.5)

        self.game.training_request = {"kind": ex.get("minigame", "energy_hold"), "variant": ex.get("variant"),
                                      "difficulty": 3, "threshold": ex.get("threshold", 70), "callback": done,
                                      "title": t("arts.fusion_title_n", names=" + ".join(techniques.name(x) for x in parts))}
        self.state_machine.push(STATE_TRAINING)

    def handle_event(self, event):
        if self.is_back(event):
            self.back()
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_TAB:
            self._act("toggle")
            return
        res = self.list.handle_event(event, len(self.rows()))
        if res:
            if res == "activate" and self.menu.items:
                self._act(self.menu.items[0][1])
            else:
                self._refresh()
            return
        self.menu.handle_event(event, self._act)

    # ------------------------------------------------------------ draw
    def draw(self, surface):
        self.fill(surface)
        self.dim(surface, 140)
        self.ui.draw_title(surface, t("arts.title") if self.mode == "arts" else t("arts.recipes_title"), y=40)
        rows = self.rows()
        if not rows:
            empty = t("arts.none") if self.mode == "arts" else t("arts.no_recipes")
            self.ui.draw_text(surface, empty, 60, 150, size=18, color=COLOR_TEXT_DIM, width=500)
        for i, rect in self.list.rows(len(rows)):
            if i == self.list.index:
                pygame.draw.rect(surface, COLOR_PANEL_HOVER, rect, border_radius=6)
            if self.mode == "recipes":
                fid, recipe, found = rows[i]
                name = techniques.name(recipe["result"]) if found else "???"
                self.ui.draw_text(surface, name, rect.x + 12, rect.y + 6, size=18, color=COLOR_GOLD if found else COLOR_TEXT)
                parts = " + ".join(techniques.name(p) for p in recipe["parts"])
                self.ui.draw_text(surface, parts, rect.x + 12, rect.y + 28, size=13, color=COLOR_TEXT_DIM)
            else:
                node = rows[i]
                color = COLOR_GOLD if node.skill_id in self.marked else COLOR_TEXT
                self.ui.draw_text(surface, node.display_name, rect.x + 12, rect.y + 6, size=18, color=color)
                self.ui.draw_text(surface, techniques.stage_name(node.stage), rect.x + 12, rect.y + 28, size=13,
                                  color=COLOR_TEXT_DIM)
                self._stage_bar(surface, node, rect.right - 170, rect.y + 20, 150)
        self.list.draw_scrollbar(surface, len(rows))
        cur = self.current()
        if cur is not None:
            self._detail(surface, cur)
        self.menu.draw(surface, self.ui)
        self.ui.draw_hint(surface, t("arts.hint"))

    def _stage_bar(self, surface, node, x, y, w):
        stage = node.stage
        lo = techniques.THRESHOLDS[stage - 1]
        hi = techniques.THRESHOLDS[stage] if stage < len(techniques.THRESHOLDS) else lo
        pct = 1.0 if hi == lo else (node.mastery - lo) / (hi - lo)
        self.ui.draw_bar(surface, x, y, w, 8, max(0.0, min(1.0, pct)), (150, 130, 230))

    def _detail(self, surface, cur):
        x, y, width = 600, 130, 640
        if self.mode == "recipes":
            fid, recipe, found = cur
            hint = loc_text(recipe.get("hint"), "") if recipe.get("hidden") else ""
            self.ui.draw_text(surface, t("arts.recipe_found") if found else t("arts.recipe_unknown"), x, y, size=18,
                              color=COLOR_GOLD if found else COLOR_TEXT)
            method = recipe.get("method", "pair")
            self.ui.draw_text(surface, t(f"arts.method_{method}") + " · " + t("arts.min_stage", stage=recipe.get("min_stage", 4)),
                              x + 220, y + 2, size=15, color=(200, 160, 255))
            if hint:
                self.ui.draw_text(surface, hint, x, y + 34, size=16, color=COLOR_TEXT_DIM, width=width, max_lines=4)
            if data_classes := (techniques.technique(recipe["result"]) or {}).get("grants_classes"):
                names = ", ".join(t(f"classes.{c}.name", default=c) for c in data_classes)
                self.ui.draw_text(surface, t("arts.opens_classes", classes=names), x, y + 210, size=15, color=COLOR_GOLD,
                                  width=width, max_lines=2)
            data = techniques.technique(recipe["result"]) or {}
            if found:
                self.ui.draw_text(surface, loc_text(data.get("description"), ""), x, y + 110, size=16, width=width, max_lines=5)
            return
        data = techniques.technique(cur.skill_id) or {}
        disc = (techniques.disciplines().get(data.get("discipline") or cur.discipline) or {}).get("name")
        self.ui.draw_text(surface, cur.display_name, x, y, size=26, color=COLOR_GOLD, display=True)
        parts = [loc_text(disc, "")] + ([t("arts.rank", rank=data["rank"])] if data.get("rank") else [])
        self.ui.draw_text(surface, " · ".join([x for x in parts if x] + [f"{techniques.stage_name(cur.stage)} ({cur.mastery})"]),
                          x, y + 38, size=15, color=COLOR_TEXT_DIM)
        self.ui.draw_text(surface, loc_text(data.get("description") or cur.description, ""), x, y + 66, size=16,
                          width=width, max_lines=4)
        yy = y + 160
        hidden = techniques.hidden_property(cur)
        self.ui.draw_text(surface, t("arts.hidden") + ": " + (hidden or t("arts.hidden_locked")), x, yy, size=15,
                          color=GOOD if hidden else COLOR_TEXT_DIM, width=width, max_lines=3)
        yy += 64
        evolve = data.get("evolve") or {}
        if evolve:
            state = t("arts.evolved") if "evolved" in cur.gates else describe(evolve.get("condition", ""))
            self.ui.draw_text(surface, t("arts.evolution", name=loc_text(evolve.get("name"), cur.display_name), cond=state), x, yy,
                              size=15, color=COLOR_TEXT, width=width, max_lines=2)
            yy += 48
        self.ui.draw_text(surface, t("arts.how_to_grow"), x, yy, size=14, color=COLOR_TEXT_DIM, width=width, max_lines=4)
        if self.marked:
            self.ui.draw_text(surface, t("arts.marked", name=" + ".join(techniques.name(m) for m in self.marked)), x, 470,
                              size=15, color=COLOR_GOLD, width=200, max_lines=6)

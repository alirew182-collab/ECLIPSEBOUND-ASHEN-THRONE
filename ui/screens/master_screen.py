"""A master: who they are, whether they will teach, what they teach, and training.

Masters are characters (data/characters.json) with a ``master`` block:
``{"access": condition, "refuses_if": condition, "refusal": text, "need": text,
"minigame": kind, "variant": v, "teaches": [technique ids], "howto": text}``.
Learning a technique means passing its exercise; training a known one turns the exercise
score into mastery points. Masters remember: passing raises respect, a refusal can be final.
"""

import pygame

from config import COLOR_GOLD, COLOR_PANEL_HOVER, COLOR_TEXT, COLOR_TEXT_DIM, STATE_DIALOGUE, \
    STATE_TRAINING
from engine import art
from localization.localization_manager import loc_text, t
from progression import relics, techniques
from story import content, director
from ui.screens.base_screen import BaseScreen
from ui.ui_manager import ListView, MenuList

RANK_DIFFICULTY = {"E": 1, "D": 1, "C": 2, "B": 3, "A": 4, "S": 5}


class MasterScreen(BaseScreen):
    cinematic = True

    def __init__(self, game):
        super().__init__(game)
        self.list = ListView(470, 250, 420, 330, row_h=44)
        self.menu = MenuList(game, [], 1080, 470, width=300, height=46, size=20)
        self.master_id = None
        self.focus = "list"

    @property
    def data(self):
        return content.characters().get(self.master_id) or {}

    @property
    def master(self):
        return self.data.get("master") or {}

    def on_enter(self):
        self.master_id = self.game.master_request
        self.game.master_request = None
        self.player.relations.meet(self.master_id)
        self.player.ngplus.remember("characters", self.master_id)
        self.list.index = 0
        self._refresh()

    def on_resume(self):
        self._refresh()
        for text in self.player.pending_notes:
            self.game.toast(text, COLOR_TEXT, 3.5)
        self.player.pending_notes.clear()

    def refused(self):
        cond = self.master.get("refuses_if")
        return bool(cond) and director.check_condition(self.player, cond)

    def open(self):
        return not self.refused() and director.check_condition(self.player, self.master.get("access", ""))

    def teaches(self):
        return [tid for tid in self.master.get("teaches", []) if techniques.technique(tid)]

    def _refresh(self):
        items = []
        if self.open() and self.teaches():
            tid = self.teaches()[min(self.list.index, len(self.teaches()) - 1)]
            node = self.player.skill_tree.nodes.get(tid)
            if node is not None and node.unlocked:
                items.append((t("master.train"), "train"))
            else:
                items.append((t("master.learn"), "learn", techniques.can_learn(self.player, tid)))
        if self.data.get("dialogue"):
            items.append((t("master.talk"), "talk"))
        items.append((t("master.leave"), "leave"))
        self.menu.set_items(items)

    # ------------------------------------------------------------ actions
    def _exercise(self, tid, learning):
        tech = techniques.technique(tid) or {}
        node = self.player.skill_tree.nodes.get(tid)
        stage = node.stage if node is not None and node.unlocked else 0
        learn = tech.get("learn", {})
        difficulty = RANK_DIFFICULTY.get(tech.get("rank", "D"), 1) + (0 if learning else stage // 3)
        threshold = learn.get("threshold", 55) if learning else 40
        kind = learn.get("minigame") or self.master.get("minigame", "energy_hold")
        variant = learn.get("variant", self.master.get("variant"))
        title = f"{loc_text(self.data.get('name'), self.master_id)} — {techniques.name(tid)}"

        def done(score, bonus):
            rel = self.player.relations
            if learning:
                if score >= threshold:
                    notes = techniques.learn(self.player, tid, source=f"master:{self.master_id}")
                    rel.change(self.master_id, "respect", 6)
                    rel.change(self.master_id, "trust", 3)
                    rel.remember(self.master_id, f"learned_{tid}")
                    if self.player.ngplus.remember("masters", self.master_id):
                        relics.persist(self.player, self.game)
                    if bonus:
                        techniques.train(self.player, tid, score, difficulty, True)
                else:
                    notes = [(t("master.not_yet", need=threshold), (235, 150, 120))]
                    rel.change(self.master_id, "respect", -1)
            else:
                notes = techniques.train(self.player, tid, score, difficulty, bonus)
                rel.change(self.master_id, "trust", 1)
                if bonus:
                    rel.change(self.master_id, "respect", 3)
            for text, color in notes:
                self.game.toast(text, color, 4.0)

        self.game.training_request = {"kind": kind, "variant": variant, "difficulty": difficulty,
                                      "threshold": threshold, "callback": done, "title": title,
                                      "howto": loc_text(learn.get("howto") or self.master.get("howto"), "") or None}
        self.state_machine.push(STATE_TRAINING)

    def _menu(self, action):
        teaches = self.teaches()
        tid = teaches[min(self.list.index, len(teaches) - 1)] if teaches else None
        if action == "leave":
            self.back()
        elif action == "talk":
            self.game.pending_dialogue = self.master_id
            self.game.pending_dialogue_id = None
            self.state_machine.push(STATE_DIALOGUE)
        elif action == "learn" and tid:
            self._exercise(tid, learning=True)
        elif action == "train" and tid:
            self._exercise(tid, learning=False)

    def handle_event(self, event):
        if self.is_back(event):
            self.back()
            return
        count = len(self.teaches()) if self.open() else 0
        res = self.list.handle_event(event, count)
        if res:
            self._refresh()
            if res == "activate":
                self._menu(self.menu.items[0][1] if self.menu.items else "leave")
            return
        self.menu.handle_event(event, self._menu)

    # ------------------------------------------------------------ draw
    def draw(self, surface):
        self.fill(surface)
        self.dim(surface, 120)
        d, m = self.data, self.master
        img = art.portrait(self.master_id, "neutral", 560)
        surface.blit(img, img.get_rect(midbottom=(230, 720)))
        self.ui.draw_text(surface, loc_text(d.get("name"), self.master_id), 470, 40, size=34, color=COLOR_GOLD,
                          display=True)
        self.ui.draw_text(surface, loc_text(d.get("role"), ""), 470, 88, size=18, color=COLOR_TEXT_DIM)
        attitude = self.player.relations.attitude(self.master_id)
        self.ui.draw_text(surface, t("master.attitude", attitude=t(f"codex.attitude_{attitude}")), 1240, 48,
                          size=16, color=COLOR_TEXT_DIM, align="right")
        quote = loc_text(m.get("philosophy") or d.get("philosophy"), "")
        if quote:
            self.ui.draw_text(surface, f"«{quote}»", 470, 120, size=18, color=COLOR_TEXT, width=780, max_lines=3)
        if self.refused():
            self.ui.draw_text(surface, loc_text(m.get("refusal"), t("master.refuses")), 470, 260, size=20,
                              color=(235, 120, 100), width=760, max_lines=5)
        elif not self.open():
            self.ui.draw_text(surface, t("master.not_open"), 470, 250, size=20, color=(230, 200, 140))
            self.ui.draw_text(surface, loc_text(m.get("need"), ""), 470, 284, size=18, color=COLOR_TEXT, width=760,
                              max_lines=5)
        else:
            self._draw_techniques(surface)
        self.menu.draw(surface, self.ui)
        self.ui.draw_hint(surface, t("master.hint"))

    def _draw_techniques(self, surface):
        teaches = self.teaches()
        self.ui.draw_text(surface, t("master.teaches"), 470, 220, size=18, color=COLOR_GOLD)
        for i, rect in self.list.rows(len(teaches)):
            tid = teaches[i]
            node = self.player.skill_tree.nodes.get(tid)
            known = node is not None and node.unlocked
            if i == self.list.index:
                pygame.draw.rect(surface, COLOR_PANEL_HOVER, rect, border_radius=6)
            color = COLOR_GOLD if known else (COLOR_TEXT if techniques.can_learn(self.player, tid) else COLOR_TEXT_DIM)
            self.ui.draw_text(surface, techniques.name(tid), rect.x + 10, rect.y + 10, size=18, color=color)
            right = techniques.stage_name(node.stage) if known else t("master.not_learned")
            self.ui.draw_text(surface, right, rect.right - 10, rect.y + 12, size=14, color=COLOR_TEXT_DIM, align="right")
        if not teaches:
            return
        tid = teaches[min(self.list.index, len(teaches) - 1)]
        tech = techniques.technique(tid) or {}
        x, y = 920, 250
        disc = (techniques.disciplines().get(tech.get("discipline")) or {}).get("name")
        self.ui.draw_text(surface, f"{loc_text(disc, '')} · {t('arts.rank', rank=tech.get('rank', '?'))}", x, y,
                          size=16, color=COLOR_TEXT_DIM)
        self.ui.draw_text(surface, loc_text(tech.get("description"), ""), x, y + 26, size=16, width=330, max_lines=5)
        yy = y + 140
        for cond, met in techniques.requirements(self.player, tid):
            self.ui.draw_text(surface, ("✓ " if met else "✗ ") + describe(cond), x, yy, size=14,
                              color=(130, 220, 150) if met else (235, 130, 110), width=330, max_lines=2)
            yy += 22


def describe(cond):
    """A readable requirement line for a condition string."""
    import re
    m = re.match(r"^mastery:(\w+)\s*>=\s*(\d+)$", cond)
    if m:
        return t("req.mastery", name=techniques.name(m.group(1)), stage=techniques.stage_name(int(m.group(2))))
    m = re.match(r"^knows:(\w+)$", cond)
    if m:
        return t("req.knows", name=techniques.name(m.group(1)))
    m = re.match(r"^floor\s*>=\s*(\d+)$", cond)
    if m:
        return t("req.floor", n=m.group(1))
    m = re.match(r"^rank\s*>=\s*(\d+)$", cond)
    if m:
        from progression import rankers
        rs = rankers.ranks()
        i = int(m.group(1))
        return t("req.rank", rank=loc_text(rs[i]["name"], str(i)) if i < len(rs) else i)
    m = re.match(r"^relic:(\w+)$", cond)
    if m:
        return t("req.relic", name=loc_text((relics.catalog().get(m.group(1)) or {}).get("name"), "?"))
    m = re.match(r"^rel:(\w+)\.(\w+)\s*>=\s*(-?\d+)$", cond)
    if m:
        from progression.relations import Relations
        return t(f"req.rel_{m.group(2)}", name=Relations.name(m.group(1)))
    m = re.match(r"^(\w+)\s*>=\s*(\d+)$", cond)
    if m:
        return t("req.var", var=t(f"consequence.{m.group(1)}", default=m.group(1)), n=m.group(2))
    return t("req.secret")

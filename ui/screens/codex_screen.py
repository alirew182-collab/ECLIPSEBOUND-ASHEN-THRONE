"""Codex: what the hero knows about the world of the Tower.

Tabs: people (relationships and romance), factions, ranking (public and, after the Index, the
hidden ledger), contracts, relics (this run and every run before), world news. Only what the hero
has met or found is shown; the rest stays '???'.

Keyboard: Left/Right switch tabs, Up/Down choose, Enter acts (accepts a contract), Esc leaves.
Mouse / touch: tap a tab, tap a row.
"""

import pygame

from config import COLOR_GOLD, COLOR_PANEL_HOVER, COLOR_TEXT, COLOR_TEXT_DIM
from localization.localization_manager import loc_text, t
from progression import rankers, relics, world_state
from story import content
from ui.screens.base_screen import BaseScreen
from ui.ui_manager import ListView

TABS = ("people", "factions", "ranking", "contracts", "relics", "news")
TAB_W, TAB_Y = 190, 96


class CodexScreen(BaseScreen):
    def __init__(self, game):
        super().__init__(game)
        self.tab = 0
        self.list = ListView(40, 160, 520, 470, row_h=44)

    def on_enter(self):
        self.list.index = 0

    def tab_rect(self, i):
        return pygame.Rect(40 + i * (TAB_W + 8), TAB_Y, TAB_W, 40)

    # ------------------------------------------------------------ rows per tab
    def rows(self):
        p = self.player
        name = TABS[self.tab]
        if name == "people":
            met = [cid for cid, rec in p.relations.people.items() if rec.get("met") and cid != "memory"]
            return sorted(met, key=lambda c: p.relations.name(c))
        if name == "factions":
            return list(world_state.factions())
        if name == "ranking":
            return rankers.public_ranking(p) + ([("—", None, "", False, "")] + rankers.hidden_ranking(p)
                                                 if p.story_flags.has_flag("index_read") else [])
        if name == "contracts":
            active = [(cid, rankers.contracts()[cid], "active") for cid in p.ranking.contracts_active if cid in rankers.contracts()]
            return active + [(cid, c, "open") for cid, c in rankers.available_contracts(p)]
        if name == "relics":
            return list(relics.catalog())
        return world_state.news(p)

    def handle_event(self, event):
        if self.is_back(event):
            self.back()
            return
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_LEFT, pygame.K_RIGHT):
            self.tab = (self.tab + (1 if event.key == pygame.K_RIGHT else -1)) % len(TABS)
            self.list.index = 0
            self.sound.play_sfx("menu_move")
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i in range(len(TABS)):
                if self.tab_rect(i).collidepoint(event.pos):
                    self.tab, self.list.index = i, 0
                    return
        rows = self.rows()
        res = self.list.handle_event(event, len(rows))
        activate = res == "activate" or (event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN)
        if activate and TABS[self.tab] == "contracts" and rows:
            cid, _c, state = rows[min(self.list.index, len(rows) - 1)]
            if state == "open":
                if rankers.accept_contract(self.player, cid):
                    self.sound.play_sfx("quest_complete")
                    self.game.toast(t("codex.contract_taken"), COLOR_GOLD, 3.0)
                else:
                    self.sound.play_sfx("error")
                    self.game.toast(t("codex.contract_limit"), (235, 120, 100), 3.0)

    # ------------------------------------------------------------ draw
    def draw(self, surface):
        self.fill(surface)
        self.dim(surface, 150)
        self.ui.draw_title(surface, t("codex.title"), y=40)
        for i, tab in enumerate(TABS):
            rect = self.tab_rect(i)
            self.ui.draw_button(surface, rect, t(f"codex.tab_{tab}"), hovered=i == self.tab, size=17)
        rows = self.rows()
        if not rows:
            self.ui.draw_text(surface, t("codex.empty"), 60, 180, size=18, color=COLOR_TEXT_DIM)
        draw_row = getattr(self, f"_row_{TABS[self.tab]}")
        for i, rect in self.list.rows(len(rows)):
            if i == self.list.index:
                pygame.draw.rect(surface, COLOR_PANEL_HOVER, rect, border_radius=6)
            draw_row(surface, rows[i], rect)
        self.list.draw_scrollbar(surface, len(rows))
        if rows:
            getattr(self, f"_detail_{TABS[self.tab]}")(surface, rows[min(self.list.index, len(rows) - 1)], 600, 160, 640)
        self.ui.draw_hint(surface, t("codex.hint"))

    # people
    def _row_people(self, s, cid, r):
        rel = self.player.relations
        self.ui.draw_text(s, rel.name(cid), r.x + 10, r.y + 10, size=18)
        self.ui.draw_text(s, t(f"codex.attitude_{rel.attitude(cid)}"), r.right - 10, r.y + 12, size=14,
                          color=COLOR_TEXT_DIM, align="right")

    def _detail_people(self, s, cid, x, y, w):
        rel = self.player.relations
        info = content.characters().get(cid) or {}
        self.ui.draw_text(s, rel.name(cid), x, y, size=26, color=COLOR_GOLD, display=True)
        self.ui.draw_text(s, loc_text(info.get("role"), ""), x, y + 36, size=15, color=COLOR_TEXT_DIM, width=w)
        yy = y + 70
        for axis in ("trust", "respect", "rivalry", "debt", "affection"):
            val = rel.get(cid, axis)
            self.ui.draw_text(s, t(f"codex.axis_{axis}"), x, yy, size=14, color=COLOR_TEXT_DIM)
            self.ui.draw_bar(s, x + 140, yy + 4, 260, 8, (val + 100) / 200, (150, 130, 230))
            yy += 24
        stage = rel.stage(cid)
        if info.get("romance"):
            text = t(f"romance.label_{stage}") if cid not in rel.ended else t(f"romance.ended_{rel.ended[cid]}")
            self.ui.draw_text(s, t("codex.romance", state=text), x, yy + 6, size=15, color=(240, 170, 200))
            yy += 30
        for key in ("personality", "goal", "philosophy"):
            text = loc_text(info.get(key), "")
            if text and text != "—":
                self.ui.draw_text(s, f"{t('codex.' + key)}: {text}", x, yy + 6, size=14, width=w, max_lines=2)
                yy += 42
        if rel.status(cid) != "alive":
            self.ui.draw_text(s, t(f"codex.status_{rel.status(cid)}"), x, yy + 10, size=16, color=(235, 120, 100))

    # factions
    def _row_factions(self, s, fid, r):
        info = world_state.factions()[fid]
        self.ui.draw_text(s, loc_text(info.get("name"), fid), r.x + 10, r.y + 10, size=17)
        self.ui.draw_text(s, str(self.player.factions.get(fid)), r.right - 10, r.y + 12, size=14, color=COLOR_TEXT_DIM,
                          align="right")

    def _detail_factions(self, s, fid, x, y, w):
        info = world_state.factions()[fid]
        f = self.player.factions
        self.ui.draw_text(s, loc_text(info.get("name"), fid), x, y, size=26, color=COLOR_GOLD, display=True)
        if f.member == fid:
            self.ui.draw_text(s, t("codex.member"), x, y + 38, size=15, color=(130, 220, 150))
        yy = y + 64
        for key in ("description", "history", "goal"):
            self.ui.draw_text(s, loc_text(info.get(key), ""), x, yy, size=15, width=w, max_lines=3)
            yy += 70
        self.ui.draw_text(s, t("codex.standing", n=f.get(fid)), x, yy, size=15, color=COLOR_TEXT_DIM)

    # ranking
    def _row_ranking(self, s, row, r):
        if row[1] is None:
            self.ui.draw_text(s, t("codex.hidden_ledger"), r.x + 10, r.y + 10, size=16, color=(200, 160, 255))
            return
        if len(row) == 2:  # hidden ledger: (name, cycles)
            self.ui.draw_text(s, row[0], r.x + 10, r.y + 10, size=16, color=(200, 160, 255))
            self.ui.draw_text(s, t("codex.cycles", n=row[1]), r.right - 10, r.y + 12, size=14, color=COLOR_TEXT_DIM, align="right")
            return
        name, score, rank, hero, status = row
        color = COLOR_GOLD if hero else (COLOR_TEXT_DIM if status != "alive" else COLOR_TEXT)
        self.ui.draw_text(s, name + ("" if status == "alive" else " †"), r.x + 10, r.y + 10, size=16, color=color)
        self.ui.draw_text(s, f"{rank} · {score}", r.right - 10, r.y + 12, size=14, color=COLOR_TEXT_DIM, align="right")

    def _detail_ranking(self, s, row, x, y, w):
        rk = self.player.ranking
        self.ui.draw_text(s, t("codex.your_rank", rank=rk.rank_name(), renown=rk.renown), x, y, size=20, color=COLOR_GOLD)
        nxt = rk.next_rank()
        if nxt and not nxt.get("hidden"):
            self.ui.draw_text(s, t("codex.next_rank", rank=loc_text(nxt["name"], ""), renown=nxt["renown"],
                                   floor=nxt.get("exam_floor") or "—"), x, y + 34, size=15, width=w, max_lines=2)
        yy = y + 90
        self.ui.draw_text(s, t("codex.titles"), x, yy, size=16, color=COLOR_GOLD)
        for tid in rk.titles[-8:]:
            yy += 24
            title = rankers.data().get("titles", {}).get(tid, {})
            self.ui.draw_text(s, loc_text(title.get("name"), tid), x + 10, yy, size=15)

    # contracts
    def _row_contracts(self, s, row, r):
        cid, c, state = row
        self.ui.draw_text(s, loc_text(c.get("name"), cid), r.x + 10, r.y + 10, size=16,
                          color=COLOR_GOLD if state == "active" else COLOR_TEXT)
        self.ui.draw_text(s, t(f"codex.contract_{state}"), r.right - 10, r.y + 12, size=13, color=COLOR_TEXT_DIM, align="right")

    def _detail_contracts(self, s, row, x, y, w):
        cid, c, state = row
        self.ui.draw_text(s, loc_text(c.get("name"), cid), x, y, size=24, color=COLOR_GOLD, display=True)
        self.ui.draw_text(s, loc_text(c.get("description"), ""), x, y + 40, size=16, width=w, max_lines=3)
        self.ui.draw_text(s, t("codex.contract_terms", floor=c.get("floor"), renown=c.get("renown", 0), gold=c.get("gold", 0)),
                          x, y + 120, size=15, color=COLOR_TEXT_DIM)
        if state == "open":
            self.ui.draw_text(s, t("codex.contract_accept"), x, y + 160, size=15, color=(130, 220, 150))

    # relics
    def _row_relics(self, s, rid, r):
        item = relics.catalog()[rid]
        owned = relics.has(self.player, rid)
        before = self.player.ngplus.remembers("relics", rid)
        name = loc_text(item.get("name"), rid) if owned or before else "???"
        color = relics.RARITY_COLORS.get(item.get("rarity"), COLOR_TEXT) if owned else COLOR_TEXT_DIM
        self.ui.draw_text(s, name, r.x + 10, r.y + 10, size=16, color=color)
        self.ui.draw_text(s, t(f"relic.rarity_{item.get('rarity', 'common')}"), r.right - 10, r.y + 12, size=13,
                          color=COLOR_TEXT_DIM, align="right")

    def _detail_relics(self, s, rid, x, y, w):
        item = relics.catalog()[rid]
        owned = relics.has(self.player, rid)
        before = self.player.ngplus.remembers("relics", rid)
        if not (owned or before):
            self.ui.draw_text(s, t("codex.relic_unknown"), x, y, size=18, color=COLOR_TEXT_DIM, width=w, max_lines=3)
            return
        self.ui.draw_text(s, loc_text(item.get("name"), rid), x, y, size=24, color=COLOR_GOLD, display=True)
        self.ui.draw_text(s, loc_text(item.get("description"), ""), x, y + 40, size=16, width=w, max_lines=5)
        state = t("codex.relic_owned") if owned else t("codex.relic_past_cycle")
        self.ui.draw_text(s, state, x, y + 150, size=15, color=(200, 160, 255))
        if item.get("carry"):
            self.ui.draw_text(s, t("codex.relic_carry"), x, y + 176, size=14, color=COLOR_TEXT_DIM)

    # news
    def _row_news(self, s, row, r):
        floor, text = row
        self.ui.draw_text(s, t("codex.news_floor", floor=floor), r.x + 10, r.y + 4, size=13, color=COLOR_TEXT_DIM)
        self.ui.draw_text(s, text, r.x + 10, r.y + 20, size=14, width=r.width - 20, max_lines=1)

    def _detail_news(self, s, row, x, y, w):
        floor, text = row
        self.ui.draw_text(s, t("codex.news_floor", floor=floor), x, y, size=16, color=COLOR_GOLD)
        self.ui.draw_text(s, text, x, y + 30, size=17, width=w, max_lines=8)

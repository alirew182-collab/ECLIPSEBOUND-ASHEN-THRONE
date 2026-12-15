"""Skills: learn / upgrade with skill points and assign actives to the hotbar."""

import pygame

from config import COLOR_GOLD, COLOR_PANEL_HOVER, COLOR_TEXT, COLOR_TEXT_DIM, LOGICAL_WIDTH
from engine.icons import skill_icon
from localization.localization_manager import t
from ui.screens.base_screen import BaseScreen
from ui.ui_manager import ListView


class SkillTreeScreen(BaseScreen):
    def __init__(self, game):
        super().__init__(game)
        self.list = ListView(40, 140, 560, 470, row_h=58)
        self.message = ""
        self.learn_rect = pygame.Rect(660, 560, 260, 48)
        self.slot_rects = [pygame.Rect(940 + i * 72, 560, 64, 48) for i in range(4)]

    def nodes(self):
        tree = self.player.skill_tree
        order = {cls: i for i, cls in enumerate([self.player.base_class, self.player.class_name])}
        return sorted(tree.nodes.values(), key=lambda n: (order.get(n.skill_class, 2), n.tier, n.skill_type != "active"))

    def selected(self):
        nodes = self.nodes()
        return nodes[self.list.index] if 0 <= self.list.index < len(nodes) else None

    def on_enter(self):
        self.message = ""
        self.list.index = 0

    def learn(self):
        node = self.selected()
        if node is None:
            return
        tree = self.player.skill_tree
        was_unlocked = node.unlocked
        if tree.learn(node.skill_id, self.player):
            self.sound.play_sfx("levelup")
            key = "skills.upgraded" if was_unlocked else "skills.learned"
            self.message = t(key, name=node.display_name, level=node.level)
            self.player.auto_fill_hotbar()
            for _kind, name in self.player.check_progression():
                self.game.toast(name, (200, 140, 255))
            self.player.stats.clamp()
        elif node.unlocked and node.level >= node.max_level:
            self.message = t("skills.max_level")
        elif not node.unlocked and not node.can_unlock(tree.unlocked_ids()):
            self.message = t("skills.need_prereq")
        else:
            self.message = t("skills.no_points")

    def assign(self, slot):
        node = self.selected()
        if node is None or not node.unlocked or node.skill_type != "active":
            self.message = t("skills.cannot_assign")
            return
        bar = list(self.player.hotbar)
        if node.skill_id in bar:
            bar.remove(node.skill_id)
        while len(bar) < slot:
            bar.append(None)
        bar.insert(slot, node.skill_id)
        self.player.hotbar = [sid for sid in bar if sid][:4]
        self.message = t("skills.assigned", name=node.display_name, slot=slot + 1)
        self.sound.play_sfx("menu_select")

    def handle_event(self, event):
        if self.is_back(event) or (event.type == pygame.KEYDOWN and event.key == pygame.K_k):
            self.back()
            return
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE, pygame.K_l, pygame.K_u):
                self.learn()
                return
            if pygame.K_1 <= event.key <= pygame.K_4:
                self.assign(event.key - pygame.K_1)
                return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.learn_rect.collidepoint(event.pos):
                self.learn()
                return
            for i, rect in enumerate(self.slot_rects):
                if rect.collidepoint(event.pos):
                    self.assign(i)
                    return
        if self.list.handle_event(event, len(self.nodes())) == "activate":
            self.learn()

    def draw(self, surface):
        self.fill(surface)
        p = self.player
        self.ui.draw_title(surface, t("skills.title"), 40)
        self.ui.draw_text(surface, t("skills.points", points=p.skill_points), 40, 106, size=18,
                          color=(140, 230, 150) if p.skill_points else COLOR_TEXT_DIM)
        nodes = self.nodes()
        unlocked_ids = p.skill_tree.unlocked_ids()
        self.ui.draw_panel(surface, 30, 130, 590, 490)
        for i, rect in self.list.rows(len(nodes)):
            node = nodes[i]
            if i == self.list.index:
                pygame.draw.rect(surface, COLOR_PANEL_HOVER, rect, border_radius=6)
            available = node.unlocked or node.can_unlock(unlocked_ids)
            color = COLOR_GOLD if node.unlocked else (COLOR_TEXT if available else (100, 95, 105))
            kind = t("skills.active") if node.skill_type == "active" else t("skills.passive")
            icon = skill_icon(node, 40)
            if not available:
                icon = icon.copy()
                icon.set_alpha(90)
            surface.blit(icon, (rect.x + 8, rect.y + 7))
            self.ui.draw_text(surface, node.display_name, rect.x + 58, rect.y + 6, size=19, color=color)
            sub = f"{kind} · {t('skills.tier', tier=node.tier)}"
            if node.unlocked:
                sub += f" · {t('skills.level', level=node.level, max=node.max_level)}"
            elif not available:
                sub += f" · {t('skills.locked')}"
            self.ui.draw_text(surface, sub, rect.x + 58, rect.y + 32, size=14, color=COLOR_TEXT_DIM)
            if node.skill_id in p.hotbar:
                self.ui.draw_text(surface, f"[{p.hotbar.index(node.skill_id) + 1}]", rect.right - 12, rect.y + 16,
                                  size=18, color=COLOR_GOLD, align="right")
        self.list.draw_scrollbar(surface, len(nodes))
        node = self.selected()
        self.ui.draw_panel(surface, 640, 130, 610, 410)
        if node is not None:
            x = 660
            surface.blit(skill_icon(node, 64), (x, 144))
            x += 80
            self.ui.draw_text(surface, node.display_name, x, 146, size=26, color=COLOR_GOLD)
            self.ui.draw_text(surface, t(f"classes.{node.skill_class}.name", default=node.skill_class), x, 182, size=15,
                              color=COLOR_TEXT_DIM)
            x = 660
            self.ui.draw_text(surface, node.text, x, 220, size=17, width=570, max_lines=4)
            y = 312
            if node.skill_type == "active":
                rows = [
                    t("skills.damage", mult=f"{node.effective_multiplier():.2f}",
                      type=t(f"element.{node.damage_type}", default=node.damage_type)),
                    t("skills.cooldown", cd=f"{node.effective_cooldown():.1f}", cost=node.cost),
                    t("skills.area") if node.aoe else t("skills.single"),
                ]
                if node.range:
                    rows.append(t("skills.range", range=node.range))
                if node.status:
                    rows.append(t("skills.status", status=t(f"status.{node.status}", default=node.status)))
                if node.crit_bonus:
                    rows.append(t("skills.crit_bonus", pct=int(node.crit_bonus * 100)))
                if node.execute_bonus:
                    rows.append(t("skills.execute", pct=int(node.execute_bonus * 100)))
                if node.stagger:
                    rows.append(t("skills.stagger", s=f"{node.stagger:.1f}"))
            else:
                rows = [t("skills.passive_bonus", bonus=", ".join(
                    f"{t(f'attributes.{k}', default=k)} +{v}" for k, v in node.stats.items()))]
            for row in rows:
                self.ui.draw_text(surface, row, x, y, size=17, color=COLOR_TEXT)
                y += 28
            if node.prereqs and not node.unlocked:
                names = ", ".join(p.skill_tree.nodes[s].display_name for s in node.prereqs if s in p.skill_tree.nodes)
                self.ui.draw_text(surface, t("skills.requires", names=names), x, y + 6, size=15,
                                  color=(240, 110, 100), width=570)
        mouse = self.game.mouse_pos()
        label = t("skills.upgrade") if node is not None and node.unlocked else t("skills.learn")
        self.ui.draw_button(surface, self.learn_rect, label, hovered=self.learn_rect.collidepoint(mouse), size=18,
                            enabled=p.skill_points > 0)
        for i, rect in enumerate(self.slot_rects):
            sid = p.hotbar[i] if i < len(p.hotbar) else None
            self.ui.draw_button(surface, rect, str(i + 1), hovered=rect.collidepoint(mouse), size=18)
            if sid and sid in p.skill_tree.nodes:
                icon = skill_icon(p.skill_tree.nodes[sid], 26)
                surface.blit(icon, icon.get_rect(midtop=(rect.centerx, rect.bottom + 4)))
        if self.message:
            self.ui.draw_text(surface, self.message, LOGICAL_WIDTH // 2, 636, size=17, color=(140, 230, 150),
                              center=True)
        self.ui.draw_hint(surface, t("skills.hint"))

import pygame
from ui.screens.base_screen import BaseScreen
from config import (
    COLOR_BG, COLOR_PANEL, COLOR_GOLD, COLOR_TEXT, COLOR_TEXT_DIM,
    COLOR_HEALTH, STATE_MENU, STATE_GAME
)
from localization.localization_manager import t


class BossScreen(BaseScreen):
    def __init__(self, game):
        super().__init__(game)
        self.boss = None
        self.combat_engine = None
        self.combat_log = []
        self.current_message = ""
        self.message_timer = 0
        self.font_small = None
        self.phase_message = ""
        self.phase_timer = 0

    def on_enter(self):
        self.font_small = self.ui.get_font(18)
        if self.game.player is None:
            from characters.player import Player
            self.game.player = Player("Hero", "Warrior")
            self.game.player.stats.level = 50
            self.game.player.stats.hp = self.game.player.stats.max_hp()
            self.game.player.stats.mp = self.game.player.stats.max_mp()
        self._setup_boss()

    def _setup_boss(self):
        from characters.boss import Boss
        self.boss = Boss("boss_ashron", t("ui.boss.title", name="Ashron Destroyer"), level=50)
        self.boss.stats.hp = 5000
        self.boss.stats.mp = 500
        from combat.boss_combat import BossCombatManager
        self.boss_combat = BossCombatManager(self.boss)
        self.boss_combat.setup_phases([
            {"id": 1, "name": t("ui.boss.phase1", name="Ashron's Fury"), "hp_threshold": 0.6, "abilities": ["Fire Strike", "Wing Beat"]},
            {"id": 2, "name": t("ui.boss.phase2", name="Abyss Flame"), "hp_threshold": 0.3, "abilities": ["Meteor Rain", "Shadow Summon"]},
            {"id": 3, "name": t("ui.boss.phase3", name="Final Apocalypse"), "hp_threshold": 0.0, "abilities": ["Apocalypse"]},
        ])
        self.combat_engine = __import__('combat.combat_engine', fromlist=['CombatEngine']).CombatEngine()
        self.combat_engine.start_combat(self.game.player, self.boss)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game.change_state(STATE_MENU)
            elif event.key == pygame.K_SPACE:
                self._player_attack()
            elif event.key == pygame.K_LSHIFT:
                self._player_dodge()
            elif event.key == pygame.K_LCTRL:
                self._player_block()
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            if mx < 400 and my < 100:
                self._player_attack()

    def _player_attack(self):
        if self.boss.is_dead():
            self._show_message(t("ui.boss.boss_defeated", name=self.boss.name))
            return
        dead, dmg, crit, result = self.combat_engine.player_attack(self.game.player, self.boss)
        self.combat_log = self.combat_engine.log
        if crit:
            self._show_message(t("ui.boss.crit", damage=dmg))
        elif result == "dodged":
            self._show_message(t("ui.boss.dodged"))
        if dead:
            self._show_message(t("ui.boss.boss_defeated", name=self.boss.name))
        else:
            self._check_phase_transition()
            self._boss_turn()

    def _check_phase_transition(self):
        if self.boss_combat.check_phase_transition():
            phase = self.boss_combat.get_current_phase()
            self.phase_message = f"{t('ui.boss.phase_message', phase=self.boss.phase, name=phase.name if phase else 'Unknown')}"
            self.phase_timer = 5.0
            self._show_message(t("ui.boss.phase_transition", phase=self.boss.phase))

    def _boss_turn(self):
        dead, dmg, crit, result = self.combat_engine.enemy_attack(self.boss, self.game.player)
        self.combat_log = self.combat_engine.log
        if crit:
            self._show_message(t("ui.boss.boss_crit", damage=dmg))
        elif result == "dodged":
            self._show_message(t("ui.boss.dodged"))
        elif result == "blocked":
            self._show_message(t("ui.boss.blocked"))
        elif dead:
            self._show_message(t("ui.boss.player_defeated"))
            self.game.player.stats.hp = 1
        else:
            self._show_message(t("ui.boss.enemy_attack", damage=dmg))

    def _player_dodge(self):
        self._show_message(t("ui.boss.dodge_ready"))
        self.combat_engine.combo.reset()

    def _player_block(self):
        block = self.combat_engine.player_block(self.game.player)
        self._show_message(t("ui.boss.block", reduction=int((1-block)*100)))

    def _show_message(self, text):
        self.current_message = text
        self.message_timer = 3.0

    def update(self, dt):
        self.combat_engine.update(dt)
        if self.message_timer > 0:
            self.message_timer -= dt
        if self.phase_timer > 0:
            self.phase_timer -= dt

    def draw(self, surface):
        surface.fill((15, 10, 20))
        cx = surface.get_width() // 2
        self.ui.draw_panel(surface, cx - 250, 30, 500, 120)
        self.ui.draw_text(surface, t("ui.boss.title", name=self.boss.name), cx, 50, size=32, color=COLOR_HEALTH, center=True)
        self.ui.draw_text(surface, f"{t('ui.game.level', level=self.boss.level)}  {t('ui.boss.phase', phase=self.boss.phase, max=self.boss.max_phases)}", cx, 85, size=18, color=COLOR_TEXT_DIM, center=True)
        hp_pct = self.boss.stats.hp / self.boss.stats.max_hp() if self.boss.stats.max_hp() > 0 else 0
        bar_w = 450
        bx = cx - bar_w // 2
        pygame.draw.rect(surface, (50, 30, 30), (bx, 105, bar_w, 24))
        pygame.draw.rect(surface, COLOR_HEALTH, (bx, 105, int(bar_w * hp_pct), 24))
        self.ui.draw_text(surface, f"{t('ui.game.enemy_hp', current=self.boss.stats.hp, max=self.boss.stats.max_hp())}", cx, 135, size=16, color=COLOR_TEXT, center=True)

        self.ui.draw_panel(surface, 20, 160, 300, 300)
        self.ui.draw_text(surface, f"{t('ui.game.player', name=self.game.player.name)}", 35, 175, size=24, color=COLOR_GOLD)
        self.ui.draw_text(surface, f"{t('ui.game.level', level=self.game.player.stats.level)}", 35, 200, size=18, color=COLOR_TEXT)
        self.ui.draw_text(surface, f"{t('ui.game.hp', current=self.game.player.stats.hp, max=self.game.player.stats.max_hp())}", 35, 225, size=18, color=COLOR_HEALTH)
        self.ui.draw_text(surface, f"{t('ui.game.mp', current=self.game.player.stats.mp, max=self.game.player.stats.max_mp())}", 35, 250, size=18, color=(100, 150, 255))

        self.ui.draw_text(surface, t("ui.boss.controls"), 20, surface.get_height() - 40, size=16, color=COLOR_TEXT_DIM)

        if self.message_timer > 0 and self.current_message:
            msg_surf = self.font_small.render(self.current_message, True, COLOR_GOLD)
            surface.blit(msg_surf, (20, surface.get_height() - 80))

        if self.phase_timer > 0 and self.phase_message:
            phase_surf = self.font_small.render(self.phase_message, True, (255, 100, 100))
            surface.blit(phase_surf, (cx - phase_surf.get_width() // 2, 170))

        self.ui.draw_text(surface, t("ui.game.combat_log"), 35, 480, size=18, color=COLOR_TEXT_DIM)
        log_y = 505
        for entry in self.combat_engine.log[-8:]:
            self.ui.draw_text(surface, entry, 40, log_y, size=14, color=COLOR_TEXT_DIM)
            log_y += 18

import pygame
from ui.screens.base_screen import BaseScreen
from config import (
    COLOR_BG, COLOR_PANEL, COLOR_GOLD, COLOR_TEXT, COLOR_TEXT_DIM,
    COLOR_BORDER, COLOR_HEALTH, COLOR_MANA, COLOR_STAMINA, STATE_MENU
)
from localization.localization_manager import t


class InventoryScreen(BaseScreen):
    def __init__(self, game):
        super().__init__(game)
        self.selected_index = 0
        self.scroll_offset = 0
        self.message = ""
        self.font_norm = None
        self.font_small = None

    def on_enter(self):
        self.font_norm = self.ui.get_font(18)
        self.font_small = self.ui.get_font(14)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game.pop_state()
            elif event.key == pygame.K_UP:
                self.selected_index = max(0, self.selected_index - 1)
                if self.selected_index < self.scroll_offset:
                    self.scroll_offset = self.selected_index
            elif event.key == pygame.K_DOWN:
                items = self.player.inventory.items
                self.selected_index = min(len(items) - 1, self.selected_index + 1)
                if self.selected_index >= self.scroll_offset + 14:
                    self.scroll_offset = self.selected_index - 13
            elif event.key == pygame.K_e:
                self._equip_selected()
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            if mx > self.game.screen.get_width() - 60 and my < 60:
                self.game.pop_state()

    def _equip_selected(self):
        items = self.player.inventory.items
        if not items or self.selected_index >= len(items):
            return
        item = items[self.selected_index]
        from items.item import EQUIP_SLOTS
        slot = None
        for s, types in EQUIP_SLOTS.items():
            if item.item_type in types:
                slot = s
                break
        if slot:
            old = self.player.equip_item(item)
            self.message = t("ui.inventory.equip_message", name=item.name) + (f" ({t('ui.inventory.unequip_message', name=old.name)})" if old else "")
        else:
            self.message = t("ui.inventory.cannot_equip")

    def draw(self, surface):
        surface.fill(COLOR_BG)
        w, h = surface.get_size()
        cx = w // 2

        self.ui.draw_text(surface, t("ui.inventory.title"), cx, 40, size=36, color=COLOR_GOLD, center=True)

        # Player stats panel left
        self.ui.draw_panel(surface, 30, 90, 330, 330)
        self.ui.draw_text(surface, self.player.name, 45, 105, size=20, color=COLOR_GOLD)
        self.ui.draw_text(surface, f"{t('ui.game.level', level=self.player.stats.level)}", 45, 130, size=16, color=COLOR_TEXT)
        self.ui.draw_text(surface, f"{t('ui.game.hp', current=self.player.stats.hp, max=self.player.stats.max_hp())}", 45, 152, size=16, color=COLOR_HEALTH)
        self.ui.draw_text(surface, f"{t('ui.game.mp', current=self.player.stats.mp, max=self.player.stats.max_mp())}", 45, 174, size=16, color=COLOR_MANA)
        self.ui.draw_text(surface, f"{t('attributes.AGI', 'AGI')} {self.player.attributes.AGI}", 45, 196, size=16, color=COLOR_TEXT_DIM)
        self.ui.draw_text(surface, f"{t('ui.game.gold', gold=self.player.gold)}", 45, 218, size=16, color=(212, 175, 55))
        self.ui.draw_text(surface, f"{t('ui.inventory.slot_count', current=len(self.player.inventory), max=self.player.inventory.capacity)}", 45, 240, size=16, color=COLOR_TEXT_DIM)
        self.ui.draw_text(surface, t("ui.inventory.equip"), 45, 390, size=14, color=COLOR_TEXT_DIM)

        # Inventory list right
        items = self.player.inventory.items
        list_x = 380
        list_w = w - list_x - 40
        self.ui.draw_panel(surface, list_x, 90, list_w, 500)
        self.ui.draw_text(surface, t("ui.inventory.items"), list_x + 15, 105, size=18, color=COLOR_GOLD)

        visible = items[self.scroll_offset:self.scroll_offset + 14]
        for i, item in enumerate(visible):
            abs_i = self.scroll_offset + i
            y = 140 + i * 34
            row_rect = pygame.Rect(list_x + 15, y - 4, list_w - 30, 30)
            if abs_i == self.selected_index:
                pygame.draw.rect(surface, COLOR_PANEL, row_rect, border_radius=3)
            color = item.get_color()
            loc_type = t(f"item_types.{item.item_type}", item.item_type)
            loc_rarity = t(f"ui.inventory.rarity_{item.rarity}", item.rarity)
            self.ui.draw_text(surface, f"{item.name} [{loc_rarity}]", list_x + 20, y, size=15, color=color)
            self.ui.draw_text(surface, f"{t('ui.inventory.item_level', level=item.level)}  {loc_type}", list_x + list_w - 120, y, size=13, color=COLOR_TEXT_DIM)

        if not items:
            self.ui.draw_text(surface, t("ui.inventory.empty"), list_x + 20, 140, size=16, color=COLOR_TEXT_DIM)

        # Controls
        self.ui.draw_text(surface, t("ui.game.controls2"), cx, h - 40, size=16, color=COLOR_TEXT_DIM, center=True)

        if self.message:
            self.ui.draw_text(surface, self.message, cx, h - 75, size=18, color=(120, 220, 120), center=True)

    def update(self, dt):
        pass

"""Merchant: buy potions and gear, sell items from the bag."""

import pygame

from config import COLOR_GOLD, COLOR_PANEL_HOVER, COLOR_TEXT, COLOR_TEXT_DIM, LOGICAL_WIDTH
from engine.graphics import sprite_generator
from items.generator import ItemGenerator
from items.item_system import item_system
from localization.localization_manager import t
from ui.screens.base_screen import BaseScreen
from ui.screens.inventory_screen import draw_item_details
from ui.ui_manager import ListView

STOCK_SIZE = 6


def potion_price(player):
    return 30 + 5 * player.stats.level


class ShopScreen(BaseScreen):
    def __init__(self, game):
        super().__init__(game)
        self.tab = "buy"
        self.list = ListView(60, 170, 560, 440, row_h=44)
        self.stock = []
        self.stock_key = None
        self.message = ""
        self.tabs = {"buy": pygame.Rect(60, 110, 180, 44), "sell": pygame.Rect(250, 110, 180, 44)}
        self.action_rect = pygame.Rect(700, 600, 260, 50)
        self.back_rect = pygame.Rect(980, 600, 220, 50)

    def on_enter(self):
        key = (id(self.player), self.player.stats.level)
        if key != self.stock_key:
            self.stock_key = key
            self.stock = [ItemGenerator.generate_loot(self.player.stats.level + 1, luck=self.player.attr("LUCK"),
                                                      class_name=self.player.class_name, bonus=0.3)
                          for _ in range(STOCK_SIZE)]
        self.tab = "buy"
        self.list.index = 0
        self.message = ""
        self.sound.play_sfx("coin")

    def rows(self):
        if self.tab == "buy":
            return [("potion", None)] + [("item", it) for it in self.stock]
        return [("item", it) for it in self.player.inventory.items]

    def selected(self):
        rows = self.rows()
        return rows[self.list.index] if 0 <= self.list.index < len(rows) else None

    def price(self, row):
        kind, item = row
        if kind == "potion":
            return potion_price(self.player)
        return item_system.buy_price(item) if self.tab == "buy" else item_system.sell_price(item)

    def act(self):
        row = self.selected()
        if row is None:
            return
        kind, item = row
        price = self.price(row)
        if self.tab == "buy":
            if self.player.gold < price:
                self.message = t("shop.no_gold")
                self.sound.play_sfx("menu_back")
                return
            if kind == "potion":
                self.player.potions += 1
            else:
                if self.player.inventory.is_full():
                    self.message = t("shop.bag_full")
                    return
                self.stock.remove(item)
                self.player.inventory.add(item)
            self.player.gold -= price
            self.message = t("shop.bought", name=t("shop.potion") if kind == "potion" else item.display_name,
                             gold=price)
        else:
            self.player.inventory.remove(item.item_id)
            self.player.gold += price
            self.message = t("shop.sold", name=item.display_name, gold=price)
        self.sound.play_sfx("coin")
        self.list.clamp(len(self.rows()))

    def handle_event(self, event):
        if self.is_back(event):
            self.back()
            return
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_TAB, pygame.K_LEFT, pygame.K_RIGHT):
                self.tab = "sell" if self.tab == "buy" else "buy"
                self.list.index = 0
                return
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE, pygame.K_e):
                self.act()
                return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for name, rect in self.tabs.items():
                if rect.collidepoint(event.pos):
                    self.tab = name
                    self.list.index = 0
                    return
            if self.action_rect.collidepoint(event.pos):
                self.act()
                return
            if self.back_rect.collidepoint(event.pos):
                self.back()
                return
        if self.list.handle_event(event, len(self.rows())) == "activate":
            self.act()

    def draw(self, surface):
        self.fill(surface)
        self.ui.draw_title(surface, t("shop.title"), 40)
        mouse = self.game.mouse_pos()
        for name, rect in self.tabs.items():
            self.ui.draw_button(surface, rect, t(f"shop.tab_{name}"), hovered=self.tab == name or rect.collidepoint(mouse),
                                size=20)
        self.ui.draw_text(surface, t("hud.gold_potions", gold=self.player.gold, potions=self.player.potions),
                          LOGICAL_WIDTH - 60, 120, size=20, color=(230, 200, 120), align="right")
        rows = self.rows()
        self.ui.draw_panel(surface, 50, 160, 590, 460)
        if not rows:
            self.ui.draw_text(surface, t("inventory.empty"), 345, 360, size=18, color=COLOR_TEXT_DIM, center=True)
        for i, rect in self.list.rows(len(rows)):
            kind, item = rows[i]
            if i == self.list.index:
                pygame.draw.rect(surface, COLOR_PANEL_HOVER, rect, border_radius=6)
            if kind == "potion":
                pygame.draw.circle(surface, (200, 50, 60), (rect.x + 20, rect.centery), 12)
                name, color = t("shop.potion"), COLOR_TEXT
            else:
                surface.blit(sprite_generator.icon(item.item_type, 32, item.rarity), (rect.x + 4, rect.y + 4))
                name, color = item.display_name, item.get_color()
            self.ui.draw_text(surface, name, rect.x + 46, rect.y + 10, size=18, color=color, width=380, max_lines=1)
            self.ui.draw_text(surface, f"{self.price(rows[i])} g", rect.right - 12, rect.y + 10, size=18,
                              color=COLOR_GOLD, align="right")
        self.list.draw_scrollbar(surface, len(rows))
        row = self.selected()
        self.ui.draw_panel(surface, 670, 160, 560, 420)
        if row:
            kind, item = row
            if kind == "potion":
                self.ui.draw_text(surface, t("shop.potion"), 690, 180, size=24, color=COLOR_GOLD)
                self.ui.draw_text(surface, t("shop.potion_desc"), 690, 220, size=18, width=520)
            else:
                draw_item_details(self.ui, surface, item, self.player, 690, 180, 520)
        label = t("shop.buy") if self.tab == "buy" else t("shop.sell")
        self.ui.draw_button(surface, self.action_rect, f"{label} ({self.price(row)} g)" if row else label,
                            hovered=self.action_rect.collidepoint(mouse), size=20, enabled=row is not None)
        self.ui.draw_button(surface, self.back_rect, t("common.back"), hovered=self.back_rect.collidepoint(mouse),
                            size=20)
        if self.message:
            self.ui.draw_text(surface, self.message, 670, 560, size=17, color=(140, 230, 150))
        self.ui.draw_hint(surface, t("shop.hint"))

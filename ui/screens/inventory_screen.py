"""Bag + equipment: equip, unequip, upgrade and salvage items."""

import pygame

from config import COLOR_GOLD, COLOR_PANEL_HOVER, COLOR_TEXT, COLOR_TEXT_DIM, LOGICAL_WIDTH
from engine.graphics import sprite_generator
from items.item import EQUIP_SLOTS
from items.item_system import item_system
from localization.localization_manager import t
from ui.screens.base_screen import BaseScreen
from ui.ui_manager import ListView

SLOTS = list(EQUIP_SLOTS.keys())


def stat_label(stat):
    return t(f"stat.{stat}", default=stat)


def slot_for(item):
    for slot, types in EQUIP_SLOTS.items():
        if item.item_type in types:
            return slot
    return None


def draw_item_details(ui, surface, item, player, x, y, width):
    """Name, rarity, requirements and stats (compared with the equipped item)."""
    ui.draw_text(surface, item.display_name, x, y, size=24, color=item.get_color(), width=width, max_lines=2)
    y += 36
    ui.draw_text(surface, f"{item.rarity_name} · {item.type_name} · {t('hud.level', level=item.level)}", x, y,
                 size=16, color=COLOR_TEXT_DIM)
    y += 26
    ok = player.stats.level >= item.required_level()
    ui.draw_text(surface, t("inventory.requires", level=item.required_level()), x, y, size=16,
                 color=(140, 230, 150) if ok else (240, 110, 100))
    y += 32
    slot = slot_for(item)
    current = player.equipment.slots.get(slot) if slot else None
    other = current.all_stats() if current is not None and current is not item else {}
    for stat, value in sorted(item.all_stats().items()):
        diff = value - other.get(stat, 0) if current is not None and current is not item else 0
        suffix = ""
        color = COLOR_TEXT
        if diff > 0:
            suffix, color = f"  (+{diff})", (140, 230, 150)
        elif diff < 0:
            suffix, color = f"  ({diff})", (240, 110, 100)
        ui.draw_text(surface, f"{stat_label(stat)}: +{value}{suffix}", x, y, size=18, color=color)
        y += 26
    if current is not None and current is not item:
        lost = [s for s in other if s not in item.all_stats()]
        for stat in lost:
            ui.draw_text(surface, f"{stat_label(stat)}: -{other[stat]}", x, y, size=16, color=(240, 110, 100))
            y += 22
    y += 8
    ui.draw_text(surface, t("inventory.value", gold=item_system.sell_price(item)), x, y, size=16, color=COLOR_GOLD)
    return y + 24


class InventoryScreen(BaseScreen):
    def __init__(self, game):
        super().__init__(game)
        self.list = ListView(40, 140, 520, 470, row_h=44)
        self.focus = "bag"  # bag | slots
        self.slot_index = 0
        self.message = ""
        self.buttons = {}

    def on_enter(self):
        self.focus = "bag"
        self.message = ""
        self.list.index = 0

    # ------------------------------------------------------------ helpers
    def selected_item(self):
        if self.focus == "slots":
            return self.player.equipment.slots.get(SLOTS[self.slot_index])
        items = self.player.inventory.items
        return items[self.list.index] if 0 <= self.list.index < len(items) else None

    def slot_rect(self, i):
        return pygame.Rect(600, 140 + i * 56, 300, 50)

    def _action_buttons(self):
        item = self.selected_item()
        x, y = 940, 520
        buttons = {}
        if item is not None:
            label = t("inventory.unequip") if self.focus == "slots" else t("inventory.equip")
            buttons["equip"] = (pygame.Rect(x, y, 140, 44), label)
            buttons["upgrade"] = (pygame.Rect(x + 150, y, 160, 44),
                                  t("inventory.upgrade", gold=item_system.upgrade_cost(item)))
            if self.focus == "bag":
                buttons["salvage"] = (pygame.Rect(x, y + 52, 140, 44), t("inventory.salvage"))
        buttons["potion"] = (pygame.Rect(x + 150, y + 52, 160, 44), t("inventory.drink", count=self.player.potions))
        return buttons

    # ------------------------------------------------------------ actions
    def do(self, action):
        item = self.selected_item()
        player = self.player
        if action == "equip" and item is not None:
            if self.focus == "slots":
                if player.unequip_item(SLOTS[self.slot_index]) is None:
                    self.message = t("inventory.bag_full")
                else:
                    self.message = t("inventory.unequipped", name=item.display_name)
            elif not player.can_equip(item):
                self.message = t("inventory.cannot_equip", level=item.required_level())
            else:
                player.equip_item(item)
                self.message = t("inventory.equipped", name=item.display_name)
                self.sound.play_sfx("item_get")
        elif action == "upgrade" and item is not None:
            ok, cost = item_system.upgrade_item(item, player)
            self.message = t("inventory.upgraded", name=item.display_name, level=item.level) if ok \
                else t("shop.no_gold")
            if ok:
                player.stats.clamp()
                self.sound.play_sfx("craft")
        elif action == "salvage" and item is not None and self.focus == "bag":
            result = item_system.dismantle(player, item)
            if result:
                self.message = t("inventory.salvaged", name=item.display_name, gold=result["gold"])
                self.sound.play_sfx("coin")
        elif action == "potion":
            healed = player.use_potion()
            self.message = t("inventory.healed", hp=healed) if healed else (
                t("notify.no_potion") if player.potions <= 0 else t("notify.hp_full"))
            if healed:
                self.sound.play_sfx("heal")
        self.list.clamp(len(player.inventory.items))

    # ------------------------------------------------------------ input
    def handle_event(self, event):
        if self.is_back(event) or (event.type == pygame.KEYDOWN and event.key == pygame.K_i):
            self.back()
            return
        if event.type == pygame.KEYDOWN:
            key = event.key
            if key == pygame.K_TAB or (key == pygame.K_RIGHT and self.focus == "bag") or \
                    (key == pygame.K_LEFT and self.focus == "slots"):
                self.focus = "slots" if self.focus == "bag" else "bag"
                return
            if self.focus == "slots" and key in (pygame.K_UP, pygame.K_DOWN):
                self.slot_index = (self.slot_index + (1 if key == pygame.K_DOWN else -1)) % len(SLOTS)
                return
            if key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_e, pygame.K_SPACE):
                self.do("equip")
                return
            if key == pygame.K_u:
                self.do("upgrade")
                return
            if key in (pygame.K_x, pygame.K_DELETE):
                self.do("salvage")
                return
            if key in (pygame.K_h, pygame.K_p):
                self.do("potion")
                return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i in range(len(SLOTS)):
                if self.slot_rect(i).collidepoint(event.pos):
                    if self.focus == "slots" and self.slot_index == i:
                        self.do("equip")
                    self.focus, self.slot_index = "slots", i
                    return
            for action, (rect, _label) in self._action_buttons().items():
                if rect.collidepoint(event.pos):
                    self.do(action)
                    return
            if self.list.rect.collidepoint(event.pos):
                self.focus = "bag"
        if self.focus == "bag":
            if self.list.handle_event(event, len(self.player.inventory.items)) == "activate":
                self.do("equip")

    # ------------------------------------------------------------ draw
    def draw(self, surface):
        self.fill(surface)
        player = self.player
        self.ui.draw_title(surface, t("inventory.title"), 40)
        self.ui.draw_text(surface, t("inventory.slots", current=len(player.inventory), max=player.inventory.capacity),
                          40, 108, size=18, color=COLOR_TEXT_DIM)
        self.ui.draw_text(surface, t("hud.gold_potions", gold=player.gold, potions=player.potions),
                          LOGICAL_WIDTH - 40, 108, size=18, color=(230, 200, 120), align="right")
        items = player.inventory.items
        self.ui.draw_panel(surface, 30, 130, 540, 490, color=(34, 30, 44) if self.focus == "bag" else (30, 26, 38))
        if not items:
            self.ui.draw_text(surface, t("inventory.empty"), 300, 360, size=18, color=COLOR_TEXT_DIM, center=True)
        for i, rect in self.list.rows(len(items)):
            item = items[i]
            if i == self.list.index and self.focus == "bag":
                pygame.draw.rect(surface, COLOR_PANEL_HOVER, rect, border_radius=6)
            surface.blit(sprite_generator.icon(item.item_type, 32, item.rarity), (rect.x + 4, rect.y + 4))
            self.ui.draw_text(surface, item.display_name, rect.x + 46, rect.y + 10, size=18, color=item.get_color(),
                              width=360, max_lines=1)
            color = COLOR_TEXT_DIM if player.stats.level >= item.required_level() else (240, 110, 100)
            self.ui.draw_text(surface, t("hud.level", level=item.level), rect.right - 10, rect.y + 12, size=15,
                              color=color, align="right")
        self.list.draw_scrollbar(surface, len(items))
        # equipment slots
        for i, slot in enumerate(SLOTS):
            rect = self.slot_rect(i)
            item = player.equipment.slots.get(slot)
            selected = self.focus == "slots" and i == self.slot_index
            pygame.draw.rect(surface, COLOR_PANEL_HOVER if selected else (30, 26, 38), rect, border_radius=6)
            pygame.draw.rect(surface, COLOR_GOLD if selected else (60, 50, 70), rect, 1, border_radius=6)
            self.ui.draw_text(surface, t(f"slot.{slot}"), rect.x + 10, rect.y + 4, size=13, color=COLOR_TEXT_DIM)
            if item:
                self.ui.draw_text(surface, item.display_name, rect.x + 10, rect.y + 22, size=17, color=item.get_color(),
                                  width=280, max_lines=1)
            else:
                self.ui.draw_text(surface, t("slot.empty"), rect.x + 10, rect.y + 22, size=17, color=(90, 85, 95))
        # details
        self.ui.draw_panel(surface, 930, 130, 320, 380)
        item = self.selected_item()
        if item is not None:
            draw_item_details(self.ui, surface, item, player, 945, 145, 290)
        else:
            self.ui.draw_text(surface, t("inventory.select"), 1090, 300, size=16, color=COLOR_TEXT_DIM, center=True,
                              width=280)
        mouse = self.game.mouse_pos()
        for _action, (rect, label) in self._action_buttons().items():
            self.ui.draw_button(surface, rect, label, hovered=rect.collidepoint(mouse), size=16)
        # derived stats summary
        self.ui.draw_text(surface, t("inventory.summary", atk=int(player.attack_power()), dfn=int(player.defense()),
                                     crit=int(player.crit_chance() * 100)), 600, 490, size=16, color=COLOR_TEXT)
        if self.message:
            self.ui.draw_text(surface, self.message, 600, 640, size=17, color=(140, 230, 150), width=640, max_lines=1)
        self.ui.draw_hint(surface, t("inventory.hint"))

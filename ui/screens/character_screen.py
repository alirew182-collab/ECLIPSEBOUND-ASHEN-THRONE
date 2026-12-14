import pygame
from ui.screens.base_screen import BaseScreen
from config import (
    COLOR_BG, COLOR_PANEL, COLOR_GOLD, COLOR_TEXT, COLOR_TEXT_DIM,
    COLOR_BORDER, COLOR_HEALTH, COLOR_MANA, COLOR_STAMINA, STATE_MENU, ATTRIBUTES
)
from localization.localization_manager import t


class CharacterScreen(BaseScreen):
    def __init__(self, game):
        super().__init__(game)
        self.tab = "attributes"
        self.font_norm = None
        self.font_small = None
        self.message = ""

    def on_enter(self):
        self.font_norm = self.ui.get_font(18)
        self.font_small = self.ui.get_font(14)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game.pop_state()
            elif event.key == pygame.K_TAB:
                self.tab = "equipment" if self.tab == "attributes" else "attributes"
            elif event.key == pygame.K_1:
                self.tab = "attributes"
            elif event.key == pygame.K_2:
                self.tab = "equipment"

    def draw(self, surface):
        surface.fill(COLOR_BG)
        w, h = surface.get_size()
        cx = w // 2

        self.ui.draw_text(surface, t("ui.character.title"), cx, 40, size=36, color=COLOR_GOLD, center=True)

        tab_a = t("ui.character.tabs").split("   ")[0].replace("[1] ", "") if self.tab == "attributes" else t("ui.character.tabs").split("   ")[0].replace("[1] ", "")
        tab_e = t("ui.character.tabs").split("   ")[1].replace("[2] ", "") if self.tab == "equipment" else t("ui.character.tabs").split("   ")[1].replace("[2] ", "")
        self.ui.draw_text(surface, f"[1] {t('ui.attributes.STR', 'Attributes')}   [2] {t('ui.inventory.items')}   TAB - {t('ui.game.controls2').split('  ')[0]}   ESC - {t('ui.game.controls2').split('  ')[-1]}", cx, 85, size=16, color=COLOR_TEXT_DIM, center=True)

        if self.tab == "attributes":
            self._draw_attributes(surface)
        else:
            self._draw_equipment(surface)

    def _draw_attributes(self, surface):
        x = 60
        y = 130
        self.ui.draw_panel(surface, x, y, 560, 430)
        self.ui.draw_text(surface, t("ui.character.attributes_title"), x + 15, y + 15, size=20, color=COLOR_GOLD)

        attrs = [
            ("STR", "strength"),
            ("AGI", "agility"),
            ("VIT", "vitality"),
            ("INT", "intellect"),
            ("WIS", "wisdom"),
            ("LUCK", "luck"),
        ]

        ay = y + 50
        for short, loc_key in attrs:
            val = self.player.attributes.get(short)
            loc_name = t(f"attributes.{short}", short)
            self.ui.draw_text(surface, f"{loc_name} ({short}): {val}", x + 25, ay, size=18, color=COLOR_TEXT)
            ay += 55

        dy = ay + 15
        self.ui.draw_text(surface, t("ui.character.derived_stats"), x + 25, dy, size=18, color=COLOR_GOLD)
        derived = [
            (t("ui.game.hp", current=self.player.stats.hp, max=self.player.stats.max_hp()), "health"),
            (t("ui.game.mp", current=self.player.stats.mp, max=self.player.stats.max_mp()), "mana"),
            (t("ui.game.stamina", current=int(self.player.stats.stamina), max=self.player.stats.max_stamina()), "stamina"),
        ]
        dy += 25
        for name, _ in derived:
            self.ui.draw_text(surface, name, x + 25, dy, size=16, color=COLOR_TEXT)
            dy += 24

        py_ = dy + 15
        self.ui.draw_text(surface, t("ui.game.attribute_points", points=self.player.attribute_points), x + 25, py_, size=18, color=COLOR_GOLD)
        self.ui.draw_text(surface, t("ui.character.attribute_hint"), x + 25, py_ + 24, size=14, color=COLOR_TEXT_DIM)

    def _draw_equipment(self, surface):
        x = 60
        y = 130
        self.ui.draw_panel(surface, x, y, 340, 430)
        self.ui.draw_text(surface, t("ui.character.equipment_slots"), x + 15, y + 15, size=18, color=COLOR_GOLD)

        slots = ["weapon", "shield", "armor", "accessory", "artifact", "rune"]
        slot_labels = {
            "weapon": t("ui.inventory.item_types.weapon", "Weapon"),
            "shield": t("ui.inventory.item_types.shield", "Shield"),
            "armor": t("ui.inventory.item_types.armor", "Armor"),
            "accessory": t("ui.inventory.item_types.accessory", "Accessory"),
            "artifact": t("ui.inventory.item_types.artifact", "Artifact"),
            "rune": t("ui.inventory.item_types.rune", "Rune"),
        }
        ay = y + 50
        for slot in slots:
            item = self.player.equipment.slots.get(slot)
            self.ui.draw_text(surface, slot_labels[slot], x + 25, ay, size=16, color=COLOR_TEXT_DIM)
            if item:
                self.ui.draw_text(surface, item.name, x + 25, ay + 20, size=16, color=item.get_color())
                self.ui.draw_text(surface, t("ui.inventory.item_level", level=item.level), x + 200, ay + 20, size=14, color=COLOR_TEXT_DIM)
            else:
                self.ui.draw_text(surface, t("ui.inventory.empty_slot"), x + 25, ay + 20, size=16, color=(90, 80, 90))
            ay += 60

        x2 = 440
        self.ui.draw_panel(surface, x2, y, 560, 430)
        self.ui.draw_text(surface, t("ui.character.equipment_bonuses"), x2 + 15, y + 15, size=18, color=COLOR_GOLD)
        total = self.player.equipment.get_total_stats()
        if not total:
            self.ui.draw_text(surface, t("ui.character.no_bonuses"), x2 + 25, y + 50, size=16, color=COLOR_TEXT_DIM)
        else:
            ey = y + 50
            for stat, val in sorted(total.items()):
                self.ui.draw_text(surface, f"+{val} {stat}", x2 + 25, ey, size=16, color=COLOR_GOLD)
                ey += 26

        ay2 = y + 300
        self.ui.draw_text(surface, t("ui.character.awakening"), x2 + 25, ay2, size=16, color=COLOR_GOLD)
        aw = self.player.awakening
        self.ui.draw_text(surface, f"{t('ui.character.awakened') if aw.is_awakened else t('ui.character.not_awakened')}", x2 + 25, ay2 + 24, size=16, color=COLOR_TEXT)
        self.ui.draw_text(surface, f"{t('ui.character.awakening_level', level=aw.awakening_level)}", x2 + 25, ay2 + 48, size=16, color=COLOR_TEXT)

    def update(self, dt):
        pass

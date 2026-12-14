"""Save / load slots. Slot 0 is the autosave (load only)."""

import time

import pygame

from config import AUTOSAVE_SLOT, COLOR_GOLD, COLOR_PANEL_HOVER, COLOR_TEXT, COLOR_TEXT_DIM, LOGICAL_WIDTH, \
    MAX_SAVE_SLOTS
from localization.localization_manager import t
from ui.screens.base_screen import BaseScreen


class SaveLoadScreen(BaseScreen):
    def __init__(self, game):
        super().__init__(game)
        self.mode = "load"
        self.index = 0
        self.saves = {}
        self.message = ""
        self.confirm = None  # ("overwrite"|"delete", slot)

    def slots(self):
        return list(range(AUTOSAVE_SLOT, MAX_SAVE_SLOTS + 1))

    def slot_rect(self, i):
        return pygame.Rect(LOGICAL_WIDTH // 2 - 380, 120 + i * 82, 760, 72)

    def on_enter(self):
        self.mode = self.game.save_mode if self.player is not None else "load"
        self.refresh()
        self.message = ""
        self.confirm = None
        self.index = 1 if self.mode == "save" else 0

    def refresh(self):
        self.saves = {s["slot"]: s for s in self.save_manager.list_saves()}

    def activate(self, slot):
        if self.mode == "save":
            if slot == AUTOSAVE_SLOT:
                self.message = t("save.autosave_readonly")
                return
            if slot in self.saves and self.confirm != ("overwrite", slot):
                self.confirm = ("overwrite", slot)
                self.message = t("save.confirm_overwrite")
                return
            self.confirm = None
            ok = self.game.save_slot(slot)
            self.message = t("save.saved") if ok else t("save.failed")
            self.sound.play_sfx("item_get" if ok else "menu_back")
            self.refresh()
        else:
            if slot not in self.saves:
                self.message = t("save.empty")
                return
            ok, key = self.game.load_slot(slot)
            if not ok:
                self.message = t(key)
                self.sound.play_sfx("menu_back")

    def delete(self, slot):
        if slot not in self.saves:
            return
        if self.confirm != ("delete", slot):
            self.confirm = ("delete", slot)
            self.message = t("save.confirm_delete")
            return
        self.save_manager.delete_save(slot)
        self.confirm = None
        self.message = t("save.deleted")
        self.refresh()

    def handle_event(self, event):
        if self.is_back(event) and not (event.type == pygame.KEYDOWN and event.key == pygame.K_BACKSPACE):
            self.back()
            return
        slots = self.slots()
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.index = (self.index - 1) % len(slots)
                self.confirm = None
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.index = (self.index + 1) % len(slots)
                self.confirm = None
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.activate(slots[self.index])
            elif event.key in (pygame.K_DELETE, pygame.K_x):
                self.delete(slots[self.index])
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, slot in enumerate(slots):
                rect = self.slot_rect(i)
                if rect.collidepoint(event.pos):
                    delete_rect = pygame.Rect(rect.right - 110, rect.y + 18, 96, 36)
                    if slot in self.saves and delete_rect.collidepoint(event.pos):
                        self.index = i
                        self.delete(slot)
                        return
                    if self.index != i:
                        self.confirm = None
                    self.index = i
                    self.activate(slot)
                    return

    def draw(self, surface):
        self.fill(surface)
        self.ui.draw_title(surface, t("save.title_save") if self.mode == "save" else t("save.title_load"), 40)
        mouse = self.game.mouse_pos()
        for i, slot in enumerate(self.slots()):
            rect = self.slot_rect(i)
            selected = i == self.index
            pygame.draw.rect(surface, COLOR_PANEL_HOVER if selected else (30, 26, 38), rect, border_radius=8)
            pygame.draw.rect(surface, COLOR_GOLD if selected else (60, 50, 70), rect, 2, border_radius=8)
            title = t("save.autosave_slot") if slot == AUTOSAVE_SLOT else t("save.slot", slot=slot)
            self.ui.draw_text(surface, title, rect.x + 16, rect.y + 8, size=16, color=COLOR_TEXT_DIM)
            info = self.saves.get(slot)
            if info:
                cls = t(f"classes.{info['character_class']}.name", default=info["character_class"])
                line = f"{info['character_name']} · {cls} · {t('hud.level', level=info['level'])}"
                self.ui.draw_text(surface, line, rect.x + 16, rect.y + 30, size=20, color=COLOR_TEXT)
                hours, rem = divmod(int(info.get("playtime_seconds") or 0), 3600)
                when = time.strftime("%Y-%m-%d %H:%M", time.localtime(info.get("saved_at") or 0))
                self.ui.draw_text(surface, f"{info.get('save_name') or ''}  ·  {hours}:{rem // 60:02d}  ·  {when}",
                                  rect.x + 300, rect.y + 8, size=14, color=COLOR_TEXT_DIM, width=330, max_lines=1)
                delete_rect = pygame.Rect(rect.right - 110, rect.y + 18, 96, 36)
                self.ui.draw_button(surface, delete_rect, t("save.delete"), hovered=delete_rect.collidepoint(mouse),
                                    size=15)
            else:
                self.ui.draw_text(surface, t("save.empty_slot"), rect.x + 16, rect.y + 32, size=18, color=(90, 85, 95))
        if self.message:
            self.ui.draw_text(surface, self.message, LOGICAL_WIDTH // 2, 628, size=18, color=(240, 200, 120),
                              center=True)
        self.ui.draw_hint(surface, t("save.hint"))

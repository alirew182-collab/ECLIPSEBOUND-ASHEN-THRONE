"""Eclipsebound: Ashen Throne — entry point.

Every screen draws onto a fixed 1280x720 logical canvas which is scaled
(letter-boxed) to the real window, so the UI works at any resolution, in
fullscreen and on phones. Mouse / touch coordinates are translated back.

Command line:
    --selftest            run the automated self test and exit (used for the EXE check)
    --screenshot DIR      with --selftest: save PNG screenshots of every screen
    --windowed / --fullscreen
"""

import argparse
import logging
import logging.handlers
import os
import sys
import time
import traceback

import pygame

from config import (
    GAME_TITLE, VERSION, WINDOW_WIDTH, WINDOW_HEIGHT, FPS, LOGICAL_WIDTH, LOGICAL_HEIGHT,
    COLOR_BG, STATE_MENU, STATE_GAME, STATE_PAUSE, STATE_CHARACTER_CREATION, STATE_INVENTORY,
    STATE_CHARACTER_SCREEN, STATE_SKILL_TREE, STATE_QUEST_LOG, STATE_WORLD_MAP, STATE_DIALOGUE,
    STATE_BOSS_SCREEN, STATE_SETTINGS, STATE_SAVE_LOAD, STATE_SECRET_JOURNAL, STATE_ENDINGS,
    STATE_NG_PLUS, STATE_LANGUAGE, STATE_SHOP, STATE_TRAINING, STATE_MASTER, STATE_CODEX, STATE_ARTS, STATE_TOWER_MAP,
    AUTOSAVE_SLOT, AUTOSAVE_INTERVAL,
    GRAPHICS_QUALITY, DEFAULT_GRAPHICS_QUALITY,
)
from engine.paths import resource_path, user_data_dir, is_android

logger = logging.getLogger("eclipsebound")


def setup_logging():
    log_dir = os.path.join(user_data_dir(), "logs")
    os.makedirs(log_dir, exist_ok=True)
    handler = logging.handlers.RotatingFileHandler(os.path.join(log_dir, "game.log"), maxBytes=512 * 1024,
                                                   backupCount=3, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
    root = logging.getLogger()
    root.setLevel(logging.INFO)
    root.addHandler(handler)
    if sys.stderr is not None:  # windowed EXE has no console
        console = logging.StreamHandler()
        console.setLevel(logging.WARNING)
        root.addHandler(console)
    return log_dir


FADE_TIME = 0.3  # seconds of cross-fade between scenes


class Game:
    def __init__(self, fullscreen=None, headless=False):
        pygame.init()
        pygame.display.set_caption(GAME_TITLE)
        self.headless = headless
        from db.save_manager import SaveManager
        self.save_manager = SaveManager()
        self.refresh_seen_endings()
        if fullscreen is None:
            fullscreen = bool(self.save_manager.get_setting("fullscreen", False)) or is_android()
        self.fullscreen = fullscreen
        try:
            pygame.display.set_icon(pygame.image.load(resource_path("assets", "gfx", "app_icon.png")))
        except (pygame.error, FileNotFoundError):
            logger.info("App icon not found")
        self.window = None
        self._create_window()
        self.canvas = pygame.Surface((LOGICAL_WIDTH, LOGICAL_HEIGHT)).convert()
        self.view_rect = pygame.Rect(0, 0, LOGICAL_WIDTH, LOGICAL_HEIGHT)
        self.clock = pygame.time.Clock()
        self.running = True
        self.dt = 0.0
        self.playtime = 0.0
        self.autosave_timer = 0.0
        self.toasts = []  # (text, color, time_left)

        from audio.sound_manager import SoundManager
        from localization.localization_manager import get_localization
        self.sound_manager = SoundManager()
        self.loc = get_localization()
        saved_lang = self.save_manager.get_setting("language", None)
        if saved_lang:
            self.loc.set_language(saved_lang)

        from engine.state_machine import StateMachine
        from ui.ui_manager import UIManager
        self.state_machine = StateMachine(self)
        self.ui_manager = UIManager(self)
        self.apply_settings()

        self.player = None
        self.world_manager = None
        self.quest_system = None
        self.pending_dialogue = None  # npc id for the dialogue screen
        self.pending_dialogue_id = None  # or a dialogue id to open directly (Tower scenes, memories)
        self.training_request = None  # {"kind", "variant", "difficulty", "threshold", "callback", ...}
        self.master_request = None  # master id for the master screen
        self.save_mode = "load"  # save/load screen mode
        self.ngplus_requested = False
        self.in_arena = False
        self.reached_ending = None  # ending id reached by the last final-boss victory
        self.endings_mode = "gallery"  # endings screen: "reached" or "gallery"
        self.arena_request = None  # {"mode": "boss"|"tower", ...}

        self._register_states()
        if not saved_lang:
            self.state_machine.push(STATE_LANGUAGE)
        else:
            self.state_machine.push(STATE_MENU)

    # ------------------------------------------------------------ window
    def _create_window(self):
        if self.headless:
            self.window = pygame.display.set_mode((LOGICAL_WIDTH, LOGICAL_HEIGHT))
        elif is_android():
            # Phones: let SDL scale the 1280x720 frame on the GPU. Scaling it on the CPU every frame
            # (smoothscale to a 2400x1080 screen) cost more than drawing the frame itself.
            try:
                self.window = pygame.display.set_mode((LOGICAL_WIDTH, LOGICAL_HEIGHT),
                                                      pygame.FULLSCREEN | pygame.SCALED)
            except pygame.error:
                self.window = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        elif self.fullscreen:
            self.window = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.window = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.RESIZABLE)
        self._update_view()

    def _update_view(self):
        ww, wh = self.window.get_size()
        scale = min(ww / LOGICAL_WIDTH, wh / LOGICAL_HEIGHT)
        w, h = int(LOGICAL_WIDTH * scale), int(LOGICAL_HEIGHT * scale)
        self.view_rect = pygame.Rect((ww - w) // 2, (wh - h) // 2, w, h)

    def set_fullscreen(self, on):
        self.fullscreen = bool(on)
        self.save_manager.set_setting("fullscreen", self.fullscreen)
        if not is_android():
            self._create_window()

    def to_logical(self, pos):
        x = (pos[0] - self.view_rect.x) * LOGICAL_WIDTH / max(1, self.view_rect.width)
        y = (pos[1] - self.view_rect.y) * LOGICAL_HEIGHT / max(1, self.view_rect.height)
        return int(x), int(y)

    def mouse_pos(self):
        """Mouse position in logical canvas coordinates."""
        return self.to_logical(pygame.mouse.get_pos())

    # ------------------------------------------------------------ settings
    def apply_settings(self):
        self.sound_manager.apply_settings(self.save_manager)
        if is_android() and self.save_manager.get_setting("graphics_quality", None) is None:
            self.save_manager.set_setting("graphics_quality", "low")  # first start on a phone: fastest
        quality = self.save_manager.get_setting("graphics_quality", DEFAULT_GRAPHICS_QUALITY)
        cfg = GRAPHICS_QUALITY.get(quality, GRAPHICS_QUALITY[DEFAULT_GRAPHICS_QUALITY])
        from engine.graphics import particle_system
        particle_system.set_quality(cfg["particles"], cfg["max_particles"])
        self.quality = cfg
        from engine.postfx import get_postfx
        self.postfx = get_postfx()
        self.postfx.configure(cfg.get("postfx", "grade"), cfg.get("grain", False))
        self._backdrops = {}
        self.ui_manager.clear_cache()

    def menu_backdrop(self):
        """Blurred, darkened painting of the current region: the background of every menu."""
        region = self.world_manager.get_current_region() if self.player is not None and self.world_manager else None
        key = region.id if region else "black_castle"
        backdrops = getattr(self, "_backdrops", None)
        if backdrops is None:
            backdrops = self._backdrops = {}
        surf = backdrops.get(key)
        if surf is None:
            from engine import art
            base = art.background(key, region.biome if region else "castle", (LOGICAL_WIDTH, LOGICAL_HEIGHT))
            surf = self.postfx.blurred(base.convert(), scale=4, radius=4)
            surf.fill((92, 86, 98), special_flags=pygame.BLEND_RGB_MULT)
            self.postfx.apply(surf, "menu")
            backdrops.clear()
            backdrops[key] = surf
        return surf

    def touch_controls_enabled(self):
        mode = self.save_manager.get_setting("touch_controls", "auto")
        return mode == "on" or (mode == "auto" and is_android())

    def _register_states(self):
        from ui.screens.main_menu import MainMenuScreen
        from ui.screens.game_screen import GameScreen
        from ui.screens.pause_screen import PauseScreen
        from ui.screens.boss_screen import BossScreen
        from ui.screens.character_creation import CharacterCreationScreen
        from ui.screens.inventory_screen import InventoryScreen
        from ui.screens.character_screen import CharacterScreen
        from ui.screens.skill_tree_screen import SkillTreeScreen
        from ui.screens.quest_log_screen import QuestLogScreen
        from ui.screens.world_map_screen import WorldMapScreen
        from ui.screens.dialogue_screen import DialogueScreen
        from ui.screens.settings_screen import SettingsScreen
        from ui.screens.save_load_screen import SaveLoadScreen
        from ui.screens.secret_journal_screen import SecretJournalScreen
        from ui.screens.endings_screen import EndingsScreen
        from ui.screens.ngplus_screen import NGPlusScreen
        from ui.screens.language_select import LanguageSelectScreen
        from ui.screens.shop_screen import ShopScreen
        from ui.screens.training_screen import TrainingScreen
        from ui.screens.master_screen import MasterScreen
        from ui.screens.codex_screen import CodexScreen
        from ui.screens.arts_screen import ArtsScreen
        from ui.screens.tower_map_screen import TowerMapScreen
        sm = self.state_machine
        for name, cls in (
            (STATE_MENU, MainMenuScreen), (STATE_GAME, GameScreen), (STATE_PAUSE, PauseScreen),
            (STATE_CHARACTER_CREATION, CharacterCreationScreen), (STATE_INVENTORY, InventoryScreen),
            (STATE_CHARACTER_SCREEN, CharacterScreen), (STATE_SKILL_TREE, SkillTreeScreen),
            (STATE_QUEST_LOG, QuestLogScreen), (STATE_WORLD_MAP, WorldMapScreen), (STATE_DIALOGUE, DialogueScreen),
            (STATE_BOSS_SCREEN, BossScreen), (STATE_SETTINGS, SettingsScreen), (STATE_SAVE_LOAD, SaveLoadScreen),
            (STATE_SECRET_JOURNAL, SecretJournalScreen), (STATE_ENDINGS, EndingsScreen), (STATE_NG_PLUS, NGPlusScreen),
            (STATE_LANGUAGE, LanguageSelectScreen), (STATE_SHOP, ShopScreen),
            (STATE_TRAINING, TrainingScreen), (STATE_MASTER, MasterScreen), (STATE_CODEX, CodexScreen),
            (STATE_ARTS, ArtsScreen),
            (STATE_TOWER_MAP, TowerMapScreen),
        ):
            sm.register(name, cls(self))

    # ------------------------------------------------------------ loop
    def run(self):
        while self.running:
            self.dt = min(self.clock.tick(FPS) / 1000.0, 0.05)
            self.step(self.dt)
        self.shutdown()

    def step(self, dt, events=None):
        """One frame: events, update, draw. ``events`` lets tests inject input."""
        if self.player is not None:
            self.playtime += dt
        self._handle_events(pygame.event.get() if events is None else events)
        self.state_machine.update(dt)
        self._update_toasts(dt)
        self._autosave_tick(dt)
        self.fade_left = max(0.0, getattr(self, "fade_left", 0.0) - dt)
        self.render()

    def begin_transition(self):
        """Cross-fade from the frame now on the canvas into whatever is drawn next."""
        self.fade_from = self.canvas.copy()
        self.fade_left = FADE_TIME

    def render(self):
        top = self.state_machine.current
        if top is not getattr(self, "_drawn_top", None):
            # a new scene (field, dialogue, arena, ending) fades in; menus and overlays switch instantly
            if getattr(self, "_drawn_top", None) is not None and getattr(top, "cinematic", False):
                self.begin_transition()
            self._drawn_top = top
        self.canvas.fill(COLOR_BG)
        self.state_machine.draw(self.canvas)
        if getattr(self, "fade_left", 0.0) > 0 and getattr(self, "fade_from", None) is not None:
            self.fade_from.set_alpha(int(255 * self.fade_left / FADE_TIME))
            self.canvas.blit(self.fade_from, (0, 0))
        self._draw_toasts(self.canvas)
        self.window.fill((0, 0, 0))
        if self.view_rect.size == self.canvas.get_size():
            self.window.blit(self.canvas, self.view_rect)
        else:
            pygame.transform.smoothscale(self.canvas, self.view_rect.size, self.window.subsurface(self.view_rect))
        pygame.display.flip()

    def _translate(self, event):
        if event.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
            data = dict(event.dict)
            data["pos"] = self.to_logical(event.pos)
            return pygame.event.Event(event.type, data)
        if event.type in (pygame.FINGERDOWN, pygame.FINGERMOTION, pygame.FINGERUP):
            ww, wh = self.window.get_size()
            data = dict(event.dict)
            data["pos"] = self.to_logical((event.x * ww, event.y * wh))
            return pygame.event.Event(event.type, data)
        return event

    def _handle_events(self, events):
        for event in events:
            if event.type == pygame.QUIT:
                self.running = False
                continue
            if event.type in (pygame.VIDEORESIZE, pygame.WINDOWSIZECHANGED):
                self._update_view()
                continue
            if event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
                self.set_fullscreen(not self.fullscreen)
                continue
            if event.type == pygame.KEYDOWN and event.key == pygame.K_AC_BACK:
                # Android back button behaves like Escape
                event = pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_ESCAPE, "mod": 0, "unicode": "",
                                                            "scancode": 0})
            self.state_machine.handle_event(self._translate(event))

    # ------------------------------------------------------------ toasts
    def toast(self, text, color=(235, 230, 220), duration=3.0):
        # A notification belongs to the screen that was on top when it appeared: loot found on the field
        # waits while a menu is open instead of covering it, and menu feedback shows inside the menu.
        self.toasts.append([text, color, duration, self.state_machine.current])
        del self.toasts[:-6]

    def _visible_toasts(self):
        top = self.state_machine.current
        return [x for x in self.toasts if x[3] is top or x[3] is None]

    def _update_toasts(self, dt):
        stack = self.state_machine.stack
        self.toasts = [x for x in self.toasts if x[3] is None or x[3] in stack]
        for item in self._visible_toasts():
            item[2] -= dt
        self.toasts = [x for x in self.toasts if x[2] > 0]

    def _draw_toasts(self, surface):
        from ui.hud_panels import get_hud_panel
        y = 96
        for text, color, left, _owner in self._visible_toasts():
            surf = self.ui_manager.render_text(text, 18, color)
            alpha = 255 if left > 0.5 else int(510 * left)
            # Use cached notification panel (gradient with gold border)
            panel_w = surf.get_width() + 24
            panel_h = surf.get_height() + 10
            bg = get_hud_panel(panel_w, panel_h, "notification")  # cached, shared: only its alpha changes
            bg.set_alpha(min(200, alpha))
            surf = surf.copy()
            surf.set_alpha(alpha)
            x = LOGICAL_WIDTH // 2 - panel_w // 2
            surface.blit(bg, (x, y))
            surface.blit(surf, (x + 12, y + 5))
            y += panel_h + 4

    # ------------------------------------------------------------ states
    def change_state(self, name):
        self.state_machine.change(name)

    def push_state(self, name):
        self.state_machine.push(name)

    def pop_state(self):
        self.state_machine.pop()

    # ------------------------------------------------------------ game flow
    def ngplus_profile(self):
        return self.save_manager.get_setting("ngplus_profile", None)

    def refresh_seen_endings(self):
        """Tell the story which endings this device has seen (the true ending needs all six)."""
        from story import endings
        profile = self.ngplus_profile() or {}
        endings.set_seen(r.get("ending_id") for r in profile.get("completed_playthroughs", []))

    def start_new_game(self, name, class_name, attribute_bonus=None, ngplus=False, appearance=None):
        from engine import session
        profile = self.ngplus_profile() if ngplus else None
        self.player, self.world_manager, self.quest_system = session.new_game(
            name, class_name, attribute_bonus, profile, appearance)
        self.playtime = 0.0
        self.autosave_timer = 0.0
        logger.info("New game: %s (%s) ng+=%s", name, class_name, bool(profile))
        self.state_machine.change(STATE_GAME)

    def load_slot(self, slot):
        """Load a slot. Returns ``(ok, message_key)``."""
        from db.save_manager import SaveCorruptedError
        from characters.player import Player
        from world.world_manager import WorldManager
        from quests.quest_system import QuestSystem
        from story.setup import attach_story_content
        try:
            result = self.save_manager.load_game(slot)
        except SaveCorruptedError:
            logger.exception("Corrupted save in slot %s", slot)
            return False, "save.corrupted"
        if not result:
            return False, "save.empty"
        try:
            data = result["data"]
            player = Player.from_dict(data.get("player", {}))
            attach_story_content(player)
            world = WorldManager()
            world.initialize()
            world.from_dict(data.get("world", {}))
            quests = QuestSystem.from_dict(data.get("quests", {}), world)
            player.quest_system = quests
        except Exception:
            logger.exception("Failed to restore save slot %s", slot)
            return False, "save.corrupted"
        self.player, self.world_manager, self.quest_system = player, world, quests
        self.playtime = float(result.get("playtime_seconds", 0) or 0)
        self.autosave_timer = 0.0
        self.state_machine.change(STATE_GAME)
        return True, "save.loaded"

    def save_slot(self, slot, save_name=None):
        if self.player is None:
            return False
        from localization.localization_manager import t
        if save_name is None:
            region = self.world_manager.get_current_region() if self.world_manager else None
            where = region.display_name if region else ""
            save_name = t("save.autosave_name") if slot == AUTOSAVE_SLOT else where
        try:
            self.save_manager.save_game(slot, save_name, self.player, self.world_manager, self.quest_system,
                                        playtime_seconds=int(self.playtime))
        except Exception:
            logger.exception("Saving slot %s failed", slot)
            return False
        return True

    def latest_save_slot(self):
        saves = self.save_manager.list_saves()
        if not saves:
            return None
        return max(saves, key=lambda s: s.get("saved_at") or 0)["slot"]

    def _autosave_tick(self, dt):
        if self.player is None or not self.state_machine.stack:
            return
        if self.state_machine.stack[-1] is not self.state_machine.states.get(STATE_GAME):
            return
        self.autosave_timer += dt
        if self.autosave_timer >= AUTOSAVE_INTERVAL:
            self.autosave_timer = 0.0
            self.autosave()

    def autosave(self):
        if self.save_slot(AUTOSAVE_SLOT):
            from localization.localization_manager import t
            self.toast(t("save.autosaved"), (160, 150, 140), 1.5)

    def quit_to_menu(self):
        self.player = None
        self.world_manager = None
        self.quest_system = None
        self.state_machine.change(STATE_MENU)

    def shutdown(self):
        try:
            self.save_manager.close()
        finally:
            pygame.quit()


def main(argv=None):
    parser = argparse.ArgumentParser(description=GAME_TITLE)
    parser.add_argument("--selftest", action="store_true", help="run the automated self test and exit")
    parser.add_argument("--screenshot", metavar="DIR", help="save screenshots during --selftest")
    parser.add_argument("--windowed", action="store_true")
    parser.add_argument("--fullscreen", action="store_true")
    args, _unknown = parser.parse_known_args(argv)
    if args.selftest:
        from engine.selftest import prepare_environment
        prepare_environment()
    log_dir = setup_logging()
    logger.info("%s %s starting (python %s, pygame %s, frozen=%s)", GAME_TITLE, VERSION,
                sys.version.split()[0], pygame.version.ver, getattr(sys, "frozen", False))
    if args.selftest:
        from engine.selftest import run_selftest
        return run_selftest(args.screenshot)
    fullscreen = True if args.fullscreen else (False if args.windowed else None)
    try:
        game = Game(fullscreen=fullscreen)
        game.run()
    except Exception:
        crash = os.path.join(log_dir, f"crash_{time.strftime('%Y%m%d_%H%M%S')}.txt")
        with open(crash, "w", encoding="utf-8") as f:
            f.write(traceback.format_exc())
        logger.exception("Fatal error, crash report: %s", crash)
        pygame.quit()
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

import pygame
import sys
import os

from config import (
    GAME_TITLE, WINDOW_WIDTH, WINDOW_HEIGHT, FPS, WINDOW_FLAGS,
    COLOR_BG, STATE_MENU, STATE_GAME, STATE_PAUSE, STATE_CHARACTER_CREATION,
    STATE_INVENTORY, STATE_CHARACTER_SCREEN, STATE_SKILL_TREE, STATE_QUEST_LOG,
    STATE_WORLD_MAP, STATE_DIALOGUE, STATE_BOSS_SCREEN, STATE_SETTINGS,
    STATE_SAVE_LOAD, STATE_SECRET_JOURNAL, STATE_ENDINGS, STATE_NG_PLUS
)
from engine.state_machine import StateMachine
from ui.ui_manager import UIManager
from db.save_manager import SaveManager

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
from audio.sound_manager import SoundManager
from localization.localization_manager import get_localization, set_language, get_language, t


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(GAME_TITLE)
        # App icon
        try:
            _icon = pygame.image.load(os.path.join("assets", "gfx", "app_icon.png"))
            pygame.display.set_icon(_icon)
        except Exception:
            pass
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT), WINDOW_FLAGS)
        self.clock = pygame.time.Clock()
        self.running = True
        self.dt = 0.0
        self.playtime = 0.0

        self.save_manager = SaveManager()
        self.sound_manager = SoundManager()
        
        # Initialize localization with saved language
        self.loc = get_localization()
        saved_lang = self.save_manager.get_setting("language", None)
        if saved_lang:
            set_language(saved_lang, self.save_manager)
        else:
            # First run - show language select before menu
            self.loc.set_language("en")  # default to English for first run

        self.state_machine = StateMachine(self)
        self.ui_manager = UIManager(self)

        # Player and world (set when a game is started/loaded)
        self.player = None
        self.world_manager = None
        self.quest_system = None

        # Register states
        self.state_machine.register(STATE_MENU, MainMenuScreen(self))
        self.state_machine.register(STATE_GAME, GameScreen(self))
        self.state_machine.register(STATE_PAUSE, PauseScreen(self))
        self.state_machine.register(STATE_CHARACTER_CREATION, CharacterCreationScreen(self))
        self.state_machine.register(STATE_INVENTORY, InventoryScreen(self))
        self.state_machine.register(STATE_CHARACTER_SCREEN, CharacterScreen(self))
        self.state_machine.register(STATE_SKILL_TREE, SkillTreeScreen(self))
        self.state_machine.register(STATE_QUEST_LOG, QuestLogScreen(self))
        self.state_machine.register(STATE_WORLD_MAP, WorldMapScreen(self))
        self.state_machine.register(STATE_DIALOGUE, DialogueScreen(self))
        self.state_machine.register(STATE_BOSS_SCREEN, BossScreen(self))
        self.state_machine.register(STATE_SETTINGS, SettingsScreen(self))
        self.state_machine.register(STATE_SAVE_LOAD, SaveLoadScreen(self))
        self.state_machine.register(STATE_SECRET_JOURNAL, SecretJournalScreen(self))
        self.state_machine.register(STATE_ENDINGS, EndingsScreen(self))
        self.state_machine.register(STATE_NG_PLUS, NGPlusScreen(self))
        self.state_machine.register("language_select", LanguageSelectScreen(self))

        # First run: show language select, then menu
        if not self.save_manager.get_setting("language", None):
            self.state_machine.push("language_select")
        else:
            self.state_machine.push(STATE_MENU)

    def run(self):
        while self.running:
            self.dt = self.clock.tick(FPS) / 1000.0
            self.playtime += self.dt
            self._handle_events()
            self.state_machine.update(self.dt)
            self.state_machine.draw(self.screen)
            pygame.display.flip()
        pygame.quit()
        sys.exit()

    def run(self):
        while self.running:
            self.dt = self.clock.tick(FPS) / 1000.0
            self.playtime += self.dt
            self._handle_events()
            self.state_machine.update(self.dt)
            self.state_machine.draw(self.screen)
            pygame.display.flip()
        pygame.quit()
        sys.exit()

    def _handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            self.state_machine.handle_event(event)

    def change_state(self, state_name):
        self.state_machine.change(state_name)

    def push_state(self, state_name):
        self.state_machine.push(state_name)

    def pop_state(self):
        self.state_machine.pop()

    def start_new_game(self, name, class_name):
        from characters.player import Player
        from world.world_manager import WorldManager
        from quests.quest_system import QuestSystem
        import json, os
        self.player = Player(name, class_name)
        self.world_manager = WorldManager()
        self.world_manager.initialize()
        self.world_manager.travel_to("ashen_capital")
        self.quest_system = QuestSystem(self.world_manager)
        self.quest_system.initialize()
        self.player.quest_system = self.quest_system
        self.playtime = 0.0
        # Load story content
        self._load_story_content()
        self.state_machine.change(STATE_GAME)

    def _load_story_content(self):
        """Load routes and endings from JSON into player systems."""
        import json, os
        data_path = os.path.join("data")
        # Routes
        try:
            with open(os.path.join(data_path, "story_routes.json"), "r", encoding="utf-8") as f:
                routes_data = json.load(f)
            from story.routes import Route
            for rd in routes_data.get("routes", []):
                route = Route(
                    route_id=rd["route_id"],
                    name=rd.get("name", rd["route_id"]),
                    description=rd.get("description", ""),
                    unlock_conditions=rd.get("unlock_conditions"),
                    consequences=rd.get("consequences"),
                    is_main=rd.get("is_main", False),
                )
                route.chapters = rd.get("chapters", [])
                self.player.route_manager.add_route(route)
        except Exception:
            pass
        # Endings
        try:
            with open(os.path.join(data_path, "story_endings.json"), "r", encoding="utf-8") as f:
                endings_data = json.load(f)
            from story.endings import Ending
            for ed in endings_data.get("endings", []):
                ending = Ending(
                    ending_id=ed["ending_id"],
                    name=ed.get("name", ed["ending_id"]),
                    category=ed.get("category", "neutral"),
                    description=ed.get("description", ""),
                    unlock_conditions=ed.get("unlock_conditions"),
                    epilogue_text=ed.get("epilogue_text"),
                    requires_ng_plus=ed.get("requires_ng_plus", False),
                    secret_hint=ed.get("secret_hint", ""),
                )
                self.player.ending_manager.add_ending(ending)
        except Exception:
            pass
        # Secrets
        try:
            with open(os.path.join(data_path, "story_secrets.json"), "r", encoding="utf-8") as f:
                secrets_data = json.load(f)
            from story.secret_journal import SecretEntry
            for sd in secrets_data.get("secrets", []):
                entry = SecretEntry(
                    entry_id=sd["entry_id"],
                    title=sd.get("title", sd["entry_id"]),
                    category=sd.get("category", "lore"),
                    description=sd.get("description", ""),
                    content=sd.get("content", ""),
                    discover_condition=sd.get("discover_condition"),
                    revealed=sd.get("revealed", False),
                )
                self.player.secret_journal.add_entry(entry)
        except Exception:
            pass

    def load_slot(self, slot):
        result = self.save_manager.load_game(slot)
        if not result:
            return False
        from characters.player import Player
        from world.world_manager import WorldManager
        from quests.quest_system import QuestSystem
        data = result["data"]
        self.player = Player.from_dict(data.get("player", {}))
        self.world_manager = WorldManager()
        self.world_manager.initialize()
        self.world_manager.from_dict(data.get("world", {}))
        self.quest_system = QuestSystem.from_dict(data.get("quests", {}), self.world_manager)
        self.player.quest_system = self.quest_system
        self.playtime = result.get("playtime_seconds", 0)
        self.state_machine.change(STATE_GAME)
        return True

    def save_slot(self, slot, save_name=None):
        if self.player is None:
            return False
        if save_name is None:
            save_name = f"Сохранение {slot}"
        self.save_manager.save_game(
            slot, save_name, self.player, self.world_manager, self.quest_system,
            playtime_seconds=int(self.playtime),
        )
        return True


if __name__ == "__main__":
    try:
        game = Game()
        game.run()
    except Exception as e:
        import traceback
        traceback.print_exc()
        pygame.quit()
        sys.exit(1)

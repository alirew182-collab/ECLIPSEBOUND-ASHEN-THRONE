import pygame

from config import COLOR_BG


class BaseScreen:
    """Common helpers for every screen. Overlays set ``transparent = True``."""

    transparent = False

    def __init__(self, game):
        self.game = game
        self.state_machine = game.state_machine
        self.ui = game.ui_manager

    # Convenience delegates to the game object
    @property
    def player(self):
        return self.game.player

    @property
    def world_manager(self):
        return self.game.world_manager

    @property
    def quest_system(self):
        return self.game.quest_system

    @property
    def save_manager(self):
        return self.game.save_manager

    @property
    def sound(self):
        return self.game.sound_manager

    def back(self):
        self.sound.play_sfx("menu_back")
        self.state_machine.pop()

    @staticmethod
    def is_back(event):
        return (event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE)) or \
            (event.type == pygame.MOUSEBUTTONDOWN and event.button == 3)

    def dim(self, surface, alpha=170):
        shade = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        shade.fill((8, 6, 12, alpha))
        surface.blit(shade, (0, 0))

    def fill(self, surface):
        surface.fill(COLOR_BG)

    def on_enter(self):
        pass

    def on_exit(self):
        pass

    def on_pause(self):
        pass

    def on_resume(self):
        pass

    def update(self, dt):
        pass

    def draw(self, surface):
        pass

    def handle_event(self, event):
        pass

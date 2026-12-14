from engine.state_machine import StateMachine


class BaseScreen:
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

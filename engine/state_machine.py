class StateMachine:
    def __init__(self, game):
        self.game = game
        self.states = {}
        self.stack = []

    def register(self, name, state):
        self.states[name] = state
        state.state_machine = self
        state.game = self.game

    def push(self, name):
        if name in self.states:
            if self.stack:
                self.stack[-1].on_pause()
            self.stack.append(self.states[name])
            self.stack[-1].on_enter()

    def pop(self):
        if self.stack:
            self.stack[-1].on_exit()
            self.stack.pop()
            if self.stack:
                self.stack[-1].on_resume()

    def change(self, name):
        while self.stack:
            self.stack[-1].on_exit()
            self.stack.pop()
        self.push(name)

    def update(self, dt):
        if self.stack:
            self.stack[-1].update(dt)

    def draw(self, surface):
        if self.stack:
            self.stack[-1].draw(surface)

    def handle_event(self, event):
        if self.stack:
            self.stack[-1].handle_event(event)

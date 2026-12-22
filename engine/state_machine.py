class StateMachine:
    """Stack of screens. Overlay screens (``transparent = True``) are drawn on top
    of the screen below them; only the top screen receives input and updates."""

    def __init__(self, game):
        self.game = game
        self.states = {}
        self.stack = []

    def register(self, name, state):
        self.states[name] = state
        state.state_machine = self
        state.game = self.game
        state.state_name = name

    @property
    def current(self):
        return self.stack[-1] if self.stack else None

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

    def replace(self, name):
        """Swap the top screen for another one."""
        if self.stack:
            self.stack[-1].on_exit()
            self.stack.pop()
        if name in self.states:
            self.stack.append(self.states[name])
            self.stack[-1].on_enter()

    def update(self, dt):
        if self.stack:
            self.stack[-1].update(dt)

    def draw(self, surface):
        if not self.stack:
            return
        start = len(self.stack) - 1
        while start > 0 and getattr(self.stack[start], "transparent", False):
            start -= 1
        top = self.stack[-1]
        for state in self.stack[start:]:
            state.covered = state is not top  # a screen under an overlay hides its transient pop-ups
            state.draw(surface)

    def handle_event(self, event):
        if self.stack:
            self.stack[-1].handle_event(event)

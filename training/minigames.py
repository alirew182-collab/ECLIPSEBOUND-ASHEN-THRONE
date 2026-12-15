"""Training minigames. Pure logic: no pygame. The screen turns keys, clicks and touches into
``press(action)`` / ``release(action)`` / ``tap(x, y)`` (x, y inside the W x H play area).

Actions: "up", "down", "left", "right", "confirm", "alt". Every game ends with a score 0..100,
a count of mistakes and ``bonus``: a hidden extra condition the player is not told about.

Kinds and variants (masters pick one):

* ``energy_hold``    — keep the energy level inside a drifting band by holding confirm.
                       variants: ``heat`` (staying above the band overheats), ``twin`` (two channels:
                       confirm and alt / left and right half of the screen)
* ``sword_rhythm``   — strike the direction of each mark when it reaches the line.
                       variants: ``feint`` (red marks must not be struck), ``mirror`` (left/right swapped)
* ``reaction_dodge`` — three lanes; step out of the lane before a blow lands.
                       variants: ``shadow`` (some blows are illusions: stepping wastes nothing, but
                       being hit by an illusion costs nothing either)
* ``rune_circuit``   — watch a circuit light up, then trace it from memory.
                       variants: ``unstable`` (nodes turn after the circuit goes dark), ``growth``
                       (one circuit that grows by a node each round)
* ``meditation``     — keep your balance centred against distractions; answer the true bell, let
                       false bells pass. variants: ``kain`` (the master's instruction is wrong on
                       purpose: every bell is false), ``twofold`` (breath and pulse: two balances)
* ``tactics``        — a short duel in turns: read the opponent's intent, spend focus wisely.
"""

import math
import random

W, H = 900, 420
KINDS = ("energy_hold", "sword_rhythm", "reaction_dodge", "rune_circuit", "meditation", "tactics")


class Minigame:
    kind = ""
    duration = 20.0

    def __init__(self, difficulty=1, variant=None, seed=None):
        self.difficulty = max(1, min(5, int(difficulty)))
        self.variant = variant
        self.rng = random.Random(seed)
        self.time = 0.0
        self.done = False
        self.mistakes = 0
        self.bonus = False
        self.held = set()
        self.feedback = []  # [(text_key, x, y, ttl, good)]
        self.started = False  # the first input or 2 s of reading start the clock

    # input
    def press(self, action):
        self.held.add(action)
        self.started = True

    def release(self, action):
        self.held.discard(action)

    def tap(self, x, y):
        self.started = True

    def update(self, dt):
        for fb in self.feedback:
            fb[3] -= dt
        self.feedback = [fb for fb in self.feedback if fb[3] > 0]
        if self.done:
            return
        self.time += dt
        if self.time >= self.duration:
            self.finish()

    def say(self, key, x, y, good=True):
        self.feedback.append([key, x, y, 0.8, good])

    def finish(self):
        self.done = True

    def score(self):
        return 0

    @property
    def progress(self):
        return min(1.0, self.time / self.duration)


# ---------------------------------------------------------------- energy
class EnergyHold(Minigame):
    kind = "energy_hold"

    def __init__(self, difficulty=1, variant=None, seed=None):
        super().__init__(difficulty, variant, seed)
        self.duration = 18.0 + 2 * self.difficulty
        self.channels = 2 if variant == "twin" else 1
        self.level = [0.3] * self.channels
        self.center = [0.5] * self.channels
        self.width = max(0.12, 0.30 - 0.035 * self.difficulty)
        self.inside_time = 0.0
        self.clean_end = True
        self.heat = 0.0
        self.phase = [self.rng.uniform(0, 6) for _ in range(self.channels)]
        self.jump_timer = self.rng.uniform(2.5, 4.0)

    def _keys(self, ch):
        if self.channels == 1:
            return ("confirm", "up", "alt")
        return ("confirm", "left") if ch == 0 else ("alt", "right")

    def tap(self, x, y):
        super().tap(x, y)

    def update(self, dt):
        super().update(dt)
        if self.done:
            return
        speed = 0.18 + 0.05 * self.difficulty
        self.jump_timer -= dt
        inside_all = True
        for ch in range(self.channels):
            rising = any(k in self.held for k in self._keys(ch))
            self.level[ch] += (0.55 if rising else -0.45) * dt
            self.level[ch] = min(1.0, max(0.0, self.level[ch]))
            self.phase[ch] += dt * speed * 4
            base = 0.5 + 0.28 * math.sin(self.phase[ch])
            self.center[ch] += (base - self.center[ch]) * min(1.0, dt * 2)
            lo, hi = self.band(ch)
            inside = lo <= self.level[ch] <= hi
            inside_all = inside_all and inside
            if self.variant == "heat" and self.level[ch] > hi:
                self.heat += dt
                if self.heat >= 1.5:  # overheated: the flow collapses
                    self.heat = 0.0
                    self.level[ch] = 0.1
                    self.mistakes += 1
                    self.say("train.overheat", 450, 200, False)
            elif self.variant == "heat":
                self.heat = max(0.0, self.heat - dt)
        if self.jump_timer <= 0:  # a pressure change: the band jumps
            self.jump_timer = self.rng.uniform(3.0, 5.0) - 0.3 * self.difficulty
            ch = self.rng.randrange(self.channels)
            self.center[ch] = min(0.85, max(0.15, self.center[ch] + self.rng.choice((-0.25, 0.25))))
            self.say("train.pressure", 450, 120, True)
        if self.started:
            if inside_all:
                self.inside_time += dt
            elif self.duration - self.time < 5:
                self.clean_end = False

    def band(self, ch):
        return self.center[ch] - self.width / 2, self.center[ch] + self.width / 2

    def finish(self):
        super().finish()
        self.bonus = self.started and self.clean_end and self.mistakes == 0 and self.score() >= 60

    def score(self):
        return int(round(100 * min(1.0, self.inside_time / max(1.0, self.duration - 1.0))))


# ---------------------------------------------------------------- rhythm
class SwordRhythm(Minigame):
    kind = "sword_rhythm"
    DIRS = ("up", "right", "down", "left")
    PERFECT, GOOD = 0.08, 0.17
    TRAVEL = 1.6  # seconds a mark takes to cross to the line

    def __init__(self, difficulty=1, variant=None, seed=None):
        super().__init__(difficulty, variant, seed)
        count = 14 + 3 * self.difficulty
        gap = max(0.38, 0.85 - 0.09 * self.difficulty)
        t = 2.2
        self.notes = []
        for i in range(count):
            feint = variant == "feint" and i > 2 and self.rng.random() < 0.22
            self.notes.append({"t": t, "dir": self.rng.choice(self.DIRS), "feint": feint, "hit": None})
            t += gap * self.rng.choice((1, 1, 1, 0.5, 1.5)) if self.difficulty > 1 else gap
        self.duration = t + 1.2
        self.perfect = self.good = 0
        self.combo = self.best_combo = 0

    def _map(self, action):
        if self.variant == "mirror" and action in ("left", "right"):
            return "right" if action == "left" else "left"
        return action

    def tap(self, x, y):  # four zones: top, right, bottom, left of the centre
        super().tap(x, y)
        dx, dy = x - W / 2, y - H / 2
        direction = ("right" if dx > 0 else "left") if abs(dx) > abs(dy) else ("down" if dy > 0 else "up")
        self.press(direction)
        self.release(direction)

    def press(self, action):
        super().press(action)
        if action not in self.DIRS or self.done:
            return
        action = self._map(action)
        best = None
        for n in self.notes:
            if n["hit"] is None and abs(n["t"] - self.time) <= self.GOOD:
                if best is None or abs(n["t"] - self.time) < abs(best["t"] - self.time):
                    best = n
        if best is None:
            self.mistakes += 1
            self.combo = 0
            self.say("train.early", 450, 300, False)
            return
        if best["feint"]:
            best["hit"] = "struck_feint"
            self.mistakes += 1
            self.combo = 0
            self.say("train.feint", 450, 300, False)
        elif best["dir"] != action:
            best["hit"] = "wrong"
            self.mistakes += 1
            self.combo = 0
            self.say("train.wrong_dir", 450, 300, False)
        else:
            perfect = abs(best["t"] - self.time) <= self.PERFECT
            best["hit"] = "perfect" if perfect else "good"
            self.perfect += perfect
            self.good += not perfect
            self.combo += 1
            self.best_combo = max(self.best_combo, self.combo)
            self.say("train.perfect" if perfect else "train.good", 450, 300, True)

    def update(self, dt):
        super().update(dt)
        for n in self.notes:
            if n["hit"] is None and self.time - n["t"] > self.GOOD:
                if n["feint"]:
                    n["hit"] = "let_pass"
                else:
                    n["hit"] = "miss"
                    self.mistakes += 1
                    self.combo = 0

    def real_notes(self):
        return [n for n in self.notes if not n["feint"]]

    def finish(self):
        super().finish()
        self.bonus = self.mistakes == 0

    def score(self):
        real = len(self.real_notes()) or 1
        raw = (self.perfect + 0.6 * self.good) / real
        feints = [n for n in self.notes if n["feint"]]
        if feints:
            raw *= 0.75 + 0.25 * sum(1 for n in feints if n["hit"] == "let_pass") / len(feints)
        return int(round(100 * min(1.0, raw)))


# ---------------------------------------------------------------- dodge
class ReactionDodge(Minigame):
    kind = "reaction_dodge"
    LANES = 3

    def __init__(self, difficulty=1, variant=None, seed=None):
        super().__init__(difficulty, variant, seed)
        self.duration = 20.0 + 2 * self.difficulty
        self.lane = 1
        self.blows = []  # {"lane", "t" (impact time), "fake", "done"}
        t = 2.0
        while t < self.duration - 0.5:
            lanes = [self.rng.randrange(self.LANES)]
            if self.difficulty >= 3 and self.rng.random() < 0.35:
                lanes.append((lanes[0] + self.rng.choice((1, 2))) % self.LANES)
            for lane in lanes:
                fake = variant == "shadow" and self.rng.random() < 0.3
                aimed = lane == lanes[0] and self.rng.random() < 0.7
                self.blows.append({"lane": lane, "t": t, "fake": fake, "done": False, "aimed": aimed})
            t += max(0.55, 1.2 - 0.12 * self.difficulty) * self.rng.uniform(0.8, 1.2)
        self.warn = max(0.55, 1.1 - 0.1 * self.difficulty)  # telegraph time
        self.hits = 0
        self.close_calls = 0
        self.last_move = -9.0

    def press(self, action):
        super().press(action)
        if action == "left":
            self._move(-1)
        elif action == "right":
            self._move(1)

    def tap(self, x, y):
        super().tap(x, y)
        self._move(-1 if x < W / 2 else 1)

    def _move(self, d):
        new = max(0, min(self.LANES - 1, self.lane + d))
        if new != self.lane:
            self.lane = new
            self.last_move = self.time

    def update(self, dt):
        super().update(dt)
        for b in self.blows:
            if b.get("aimed") and self.time >= b["t"] - self.warn:  # the blow picks its lane as it is telegraphed
                b["lane"], b["aimed"] = self.lane, False
            if not b["done"] and self.time >= b["t"]:
                b["done"] = True
                if b["lane"] == self.lane and not b["fake"]:
                    self.hits += 1
                    self.mistakes += 1
                    self.say("train.hit", 450, 330, False)
                elif b["lane"] != self.lane and self.time - self.last_move < 0.3 and not b["fake"]:
                    self.close_calls += 1
                    self.say("train.close_call", 450, 330, True)

    def finish(self):
        super().finish()
        self.bonus = self.hits == 0 and self.close_calls >= 5

    def score(self):
        real = sum(1 for b in self.blows if not b["fake"]) or 1
        return int(round(100 * max(0.0, 1 - self.hits / real * 2.2)))


# ---------------------------------------------------------------- runes
class RuneCircuit(Minigame):
    kind = "rune_circuit"
    NODES = 8

    def __init__(self, difficulty=1, variant=None, seed=None):
        super().__init__(difficulty, variant, seed)
        self.duration = 60.0
        self.rounds = 3
        self.round = 0
        self.lives = 3
        self.first_try = True
        self.angle = 0.0
        self.solved = 0
        self.base_len = 3 + self.difficulty // 2
        self.pattern = []
        self._new_round(grow=False)

    def node_pos(self, i):
        a = self.angle + i * math.tau / self.NODES - math.pi / 2
        return W / 2 + math.cos(a) * 160, H / 2 + math.sin(a) * 160

    def _new_round(self, grow=True):
        length = self.base_len + self.round
        if self.variant == "growth" and self.pattern and grow:
            self.pattern.append(self._next_node(self.pattern[-1]))
        else:
            self.pattern = [self.rng.randrange(self.NODES)]
            while len(self.pattern) < length:
                self.pattern.append(self._next_node(self.pattern[-1]))
        self.show = 0.9 + 0.55 * len(self.pattern)  # seconds the circuit stays lit
        self.input = []
        self.round_failed = False

    def _next_node(self, prev):
        choices = [n for n in range(self.NODES) if n != prev]
        return self.rng.choice(choices)

    def lit_index(self):
        """While showing: index into the pattern currently lit (or None)."""
        if self.show <= 0:
            return None
        elapsed = 0.9 + 0.55 * len(self.pattern) - self.show
        idx = int(elapsed / 0.55)
        return idx if idx < len(self.pattern) else None

    def tap(self, x, y):
        super().tap(x, y)
        if self.show > 0 or self.done:
            return
        best = min(range(self.NODES), key=lambda i: math.dist(self.node_pos(i), (x, y)))
        if math.dist(self.node_pos(best), (x, y)) < 48:
            self.choose(best)

    cursor = 0

    def press(self, action):
        super().press(action)
        if action in ("left", "up"):
            self.cursor = (self.cursor - 1) % self.NODES
        elif action in ("right", "down"):
            self.cursor = (self.cursor + 1) % self.NODES
        elif action == "confirm" and self.show <= 0:
            self.choose(self.cursor)

    def choose(self, node):
        expected = self.pattern[len(self.input)]
        if node != expected:
            self.mistakes += 1
            self.lives -= 1
            self.first_try = False
            self.say("train.wrong_node", 450, 380, False)
            if self.lives <= 0:
                self.finish()
                return
            self.show = 0.9 + 0.55 * len(self.pattern)  # show it again
            self.input = []
            return
        self.input.append(node)
        if len(self.input) == len(self.pattern):
            self.solved += 1
            self.round += 1
            self.say("train.circuit_ok", 450, 380, True)
            if self.round >= self.rounds:
                self.finish()
            else:
                self._new_round()

    def update(self, dt):
        if self.show > 0:
            self.show -= dt
        elif self.variant == "unstable" and not self.done:
            self.angle += dt * (0.25 + 0.08 * self.difficulty)
        super().update(dt)

    def finish(self):
        super().finish()
        self.bonus = self.first_try and self.solved == self.rounds

    def score(self):
        base = 100 * self.solved / self.rounds
        return int(round(max(0, base - 6 * self.mistakes)))


# ---------------------------------------------------------------- meditation
class Meditation(Minigame):
    kind = "meditation"

    def __init__(self, difficulty=1, variant=None, seed=None):
        super().__init__(difficulty, variant, seed)
        self.duration = 24.0
        self.balances = 2 if variant == "twofold" else 1
        self.pos = [0.0] * self.balances
        self.vel = [0.0] * self.balances
        self.center_time = 0.0
        self.cues = []
        t = 3.0
        while t < self.duration - 1.5:
            true_bell = variant != "kain" and self.rng.random() < 0.55
            self.cues.append({"t": t, "true": true_bell, "answered": False, "resolved": False})
            t += self.rng.uniform(2.2, 3.6)
        self.cue_score = 0
        self.push_timer = 1.0

    def _keys(self, b):
        if self.balances == 1:
            return ("left", "right")
        return ("left", "right") if b == 0 else ("down", "up")

    def active_cue(self):
        for c in self.cues:
            if c["t"] <= self.time <= c["t"] + 1.2 and not c["resolved"]:
                return c
        return None

    def press(self, action):
        super().press(action)
        if action in ("confirm", "alt"):
            self._answer()

    def tap(self, x, y):
        super().tap(x, y)
        if abs(x - W / 2) < 120 and y < 160:  # the bell area
            self._answer()

    def _answer(self):
        cue = self.active_cue()
        if cue is None:
            return
        cue["resolved"] = cue["answered"] = True
        if cue["true"]:
            self.cue_score += 1
            self.say("train.bell_true", 450, 90, True)
        else:
            self.mistakes += 1
            self.say("train.bell_false", 450, 90, False)

    def update(self, dt):
        super().update(dt)
        if self.done:
            return
        self.push_timer -= dt
        for b in range(self.balances):
            left, right = self._keys(b)
            force = (-1.4 if left in self.held else 0) + (1.4 if right in self.held else 0)
            if self.push_timer <= 0:
                self.vel[b] += self.rng.uniform(-0.9, 0.9) * (0.8 + 0.2 * self.difficulty)
            self.vel[b] += (force + math.sin(self.time * 0.9 + b) * 0.35 * self.difficulty) * dt
            self.vel[b] *= 0.96
            self.pos[b] = max(-1.0, min(1.0, self.pos[b] + self.vel[b] * dt))
        if self.push_timer <= 0:
            self.push_timer = self.rng.uniform(1.2, 2.2)
        if self.started and all(abs(p) < 0.28 for p in self.pos):
            self.center_time += dt
        for c in self.cues:
            if not c["resolved"] and self.time > c["t"] + 1.2:
                c["resolved"] = True
                if c["true"]:
                    self.mistakes += 1  # the true bell went unanswered

    def finish(self):
        super().finish()
        self.bonus = self.mistakes == 0

    def score(self):
        balance = min(1.0, self.center_time / (self.duration - 3))
        trues = sum(1 for c in self.cues if c["true"]) or 0
        falses_answered = sum(1 for c in self.cues if not c["true"] and c["answered"])
        cues = (self.cue_score / trues) if trues else 1.0
        cues = max(0.0, cues - 0.2 * falses_answered)
        return int(round(100 * (0.6 * balance + 0.4 * cues)))


# ---------------------------------------------------------------- tactics
class Tactics(Minigame):
    """Each turn the opponent shows an intent: strike, guard, charge or feint (a feint shows as a
    strike). You answer: strike, guard, counter, break (break costs focus). The opponent follows a
    pattern that repeats; reading it is the lesson."""
    kind = "tactics"
    INTENTS = ("strike", "guard", "charge", "feint")
    MOVES = ("strike", "guard", "counter", "break")
    TURN_TIME = 7.0

    def __init__(self, difficulty=1, variant=None, seed=None):
        super().__init__(difficulty, variant, seed)
        self.duration = 999.0  # ends by turns, not time
        base = ["strike", "guard", "charge", "strike", "feint"] if variant != "siege" else \
            ["guard", "guard", "charge", "feint", "strike"]
        self.rng.shuffle(base)
        self.pattern = base[: 3 + min(2, self.difficulty)]
        self.turn = 0
        self.max_turns = 12
        self.hp, self.foe_hp = 6, 10 + 2 * self.difficulty
        self.focus = 2
        self.turn_left = self.TURN_TIME
        self.log = []  # (intent, move, dealt, taken)
        self.taken = 0
        self.selected = 0
        self.charged = False

    def intent(self):
        return self.pattern[self.turn % len(self.pattern)]

    def shown_intent(self):
        return "strike" if self.intent() == "feint" else self.intent()

    def press(self, action):
        super().press(action)
        if action in ("left", "up"):
            self.selected = (self.selected - 1) % 4
        elif action in ("right", "down"):
            self.selected = (self.selected + 1) % 4
        elif action == "confirm":
            self.act(self.MOVES[self.selected])

    def tap(self, x, y):
        super().tap(x, y)
        if y > H - 110:
            idx = int(x // (W / 4))
            self.selected = max(0, min(3, idx))
            self.act(self.MOVES[self.selected])

    def act(self, move):
        if self.done:
            return
        if move == "break" and self.focus <= 0:
            self.say("train.no_focus", 450, 200, False)
            return
        intent = self.intent()
        dealt = taken = 0
        if move == "break":
            self.focus -= 1
        if intent == "strike":
            dealt, taken = {"strike": (2, 2), "guard": (0, 0), "counter": (3, 0), "break": (1, 2)}[move]
        elif intent == "feint":
            dealt, taken = {"strike": (2, 0), "guard": (0, 0), "counter": (0, 2), "break": (2, 0)}[move]
            self.focus += move == "guard"
        elif intent == "guard":
            dealt, taken = {"strike": (0, 0), "guard": (0, 0), "counter": (0, 0), "break": (3, 0)}[move]
            self.focus += move == "guard"  # catching your breath
        elif intent == "charge":
            dealt, taken = {"strike": (2, 0), "guard": (0, 1), "counter": (0, 4), "break": (2, 0)}[move]
        self.foe_hp -= dealt
        self.hp -= taken
        self.taken += taken
        if taken:
            self.mistakes += 1
        self.log.append((intent, move, dealt, taken))
        self.turn += 1
        self.turn_left = self.TURN_TIME
        if self.foe_hp <= 0 or self.hp <= 0 or self.turn >= self.max_turns:
            self.finish()

    def update(self, dt):
        super().update(dt)
        if self.done:
            return
        if self.started:
            self.turn_left -= dt
            if self.turn_left <= 0:  # hesitation: the opponent acts, you only guard late
                self.say("train.too_slow", 450, 200, False)
                self.act("guard")

    def finish(self):
        super().finish()
        self.bonus = self.foe_hp <= 0 and self.taken <= 1

    def won(self):
        return self.foe_hp <= 0

    def score(self):
        if self.won():
            return int(round(min(100, 60 + 8 * self.hp + 2 * (self.max_turns - self.turn))))
        start = 10 + 2 * self.difficulty
        return int(round(50 * (start - max(0, self.foe_hp)) / start))


GAMES = {g.kind: g for g in (EnergyHold, SwordRhythm, ReactionDodge, RuneCircuit, Meditation, Tactics)}


def create(kind, difficulty=1, variant=None, seed=None):
    return GAMES[kind](difficulty, variant, seed)

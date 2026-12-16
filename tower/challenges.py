"""Floor challenges of the Tower of Trials.

Every floor runs one ``Challenge``; killing every enemy is never the whole task. The arena
screen (ui/screens/boss_screen.py) is the adapter: it provides

    arena.field, arena.player, arena.rng            battlefield, hero, random source
    arena.spawn(etype, x=None, elite=False)         one enemy of the floor's level
    arena.spawn_boss(boss_id, data)                 a guardian with phases
    arena.say(text, color=None)                     short notification
    arena.read(title, text)                         an inscription / statement panel
    arena.ask(prop, title, options)                 a choice menu; answers come back in choose()
    arena.start_minigame(kind, variant, difficulty, threshold, callback(score, bonus))
    arena.open_master(master_id)

and calls setup / update / interact / choose / on_kill. Challenges keep no pygame state, so the
tests drive them with a fake arena.
"""

import math

from localization.localization_manager import loc_text, t
from story import director
from tower import puzzles

INTERACT_RADIUS = 95
GOLD, RED, BLUE, GREEN = (240, 200, 110), (235, 110, 95), (140, 180, 255), (130, 220, 150)


class Prop:
    """An interactive object on a floor: rune, statue, door, sigil, ward, lantern, altar, resident..."""

    def __init__(self, pid, kind, x, y, label="", **state):
        self.pid, self.kind, self.x, self.y, self.label = pid, kind, float(x), float(y), label
        self.state = state
        self.active = True  # can be used
        self.lit = False
        self.hidden = False  # drawn only when the hero is close (sigils, secrets)
        self.highlight = 0.0  # seconds of glow (rune flashes)

    def near(self, field, radius=INTERACT_RADIUS):
        return math.hypot(self.x - field.px, self.y - field.py) <= radius + 40


def _text(node, default=""):
    return loc_text(node, default) if isinstance(node, dict) else (node or default)


class Challenge:
    type = "combat"
    kind = "waves"

    def __init__(self, floor, data, player):
        self.floor = floor
        self.data = data
        self.params = dict(data.get("params", {}))
        self.player = player
        self.props = []
        self.rules = {}
        self.done = False
        self.failed = None  # reason key when the trial is lost (the floor can be retried)
        self.mistakes = 0
        self.notes = []  # (text, color) shown on the result card
        self.time = 0.0
        self.waves = []
        self.wave_index = -1
        self.secret = Secret.create(data.get("secret"), self)
        self.choice_flags = []  # story flags set by how the floor was solved
        self.hits_taken = 0

    # ------------------------------------------------------------ helpers
    def ground(self, arena, x):
        return arena.field.ground_at(x) - 60

    def ledges(self, arena):
        return sorted((s for s in arena.field.solids if s.oneway), key=lambda s: s.y)

    def spawn_wave(self, arena, types):
        width = arena.field.width
        for i, etype in enumerate(types):
            x = width * 0.55 + (i % 6) * (width * 0.4) / 5
            arena.spawn(etype, x)

    def next_wave(self, arena):
        self.wave_index += 1
        if self.wave_index >= len(self.waves):
            return False
        self.spawn_wave(arena, self.waves[self.wave_index])
        if self.wave_index > 0:
            arena.say(t("arena.wave", wave=self.wave_index + 1, total=len(self.waves)), GOLD)
        return True

    def default_waves(self, count=None):
        waves = self.player.tower.floor_waves(self.floor)
        return waves[:count] if count else waves

    def finish(self, arena):
        if not self.done:
            self.done = True
            arena.field.rules.clear()
            if self.secret:
                self.secret.on_finish(arena)

    def fail(self, reason):
        if not self.done and self.failed is None:
            self.failed = reason

    # ------------------------------------------------------------ hooks
    def setup(self, arena):
        arena.field.rules.update(self.rules)
        if self.secret:
            self.secret.setup(arena)
        # people whose own lives bring them to this floor (world_state schedules) stand near the start
        people = arena.people_here() if hasattr(arena, "people_here") else []
        for i, cid in enumerate(people):
            x = arena.field.width * (0.06 + 0.05 * i)
            self.props.append(Prop(f"person_{cid}", "person", x, self.ground(arena, x), arena.person_name(cid), person=cid))

    def update(self, dt, arena):
        self.time += dt
        for p in self.props:
            p.highlight = max(0.0, p.highlight - dt)
        if self.secret:
            self.secret.update(dt, arena)

    def interact(self, prop, arena):
        if self.secret and prop.kind == "secret":
            self.secret.interact(prop, arena)
        if prop.kind == "person":
            arena.talk(prop.state["person"])

    def choose(self, prop, action, arena):
        pass

    def on_kill(self, fe, arena):
        if self.secret:
            self.secret.on_kill(fe, arena)

    def on_player_hit(self, arena):
        self.hits_taken += 1
        if self.secret:
            self.secret.on_player_hit()

    def objective(self):
        """One line for the HUD: what to do right now."""
        return ""

    def prop_at(self, field):
        best, best_d = None, None
        for p in self.props:
            if not p.active or (p.hidden and not p.near(field, 220)):
                continue
            d = math.hypot(p.x - field.px, p.y - field.py)
            if d <= INTERACT_RADIUS + 40 and (best_d is None or d < best_d):
                best, best_d = p, d
        return best


class WavesChallenge(Challenge):
    """Waves of enemies, optionally under a rule: no_skills, no_potions, no_dash, no_basic, untouched."""
    kind = "waves"

    RULE_KEYS = {"no_skills": "tower.rule_no_skills", "no_potions": "tower.rule_no_potions",
                 "no_dash": "tower.rule_no_dash", "no_basic": "tower.rule_no_basic",
                 "untouched": "tower.rule_untouched"}

    def __init__(self, floor, data, player):
        super().__init__(floor, data, player)
        self.rule = self.params.get("rule")
        if self.rule:
            self.type = "combat"
            self.rules[self.rule] = True
        self.hits_left = int(self.params.get("max_hits", 3))
        self.waves = self.default_waves(self.params.get("waves"))

    def setup(self, arena):
        super().setup(arena)
        self.next_wave(arena)

    def update(self, dt, arena):
        super().update(dt, arena)
        if not self.done and not arena.field.alive_enemies() and not self.next_wave(arena):
            self.finish(arena)

    def on_player_hit(self, arena):
        super().on_player_hit(arena)
        if self.rule == "untouched":
            self.hits_left -= 1
            if self.hits_left < 0:
                self.fail("tower.fail_touched")

    def objective(self):
        # the arena HUD shows the enemy count on its own line (tower.enemies_left)
        text = t("arena.wave", wave=max(1, min(len(self.waves), self.wave_index + 1)), total=len(self.waves))
        if self.rule:
            text = t(self.RULE_KEYS[self.rule]) + "  ·  " + text
        if self.rule == "untouched":
            text += "  " + t("tower.hits_left", n=max(0, self.hits_left))
        return text.strip()


class SurviveChallenge(Challenge):
    """Hold out for N seconds; with ``drain`` the air hurts everywhere except near a lit ward."""
    type = "survival"
    kind = "survive"

    def setup(self, arena):
        super().setup(arena)
        self.left = float(self.params.get("seconds", 45))
        self.spawn_timer = 1.0
        self.drain = float(self.params.get("drain", 0.0))  # share of max HP per second
        width = arena.field.width
        for i in range(int(self.params.get("wards", 3 if self.drain else 0))):
            x = width * (0.2 + 0.6 * i / max(1, int(self.params.get("wards", 3)) - 1))
            self.props.append(Prop(f"ward{i}", "ward", x, self.ground(arena, x), t("tower.prop_ward")))
        self.ward_time = float(self.params.get("ward_time", 12))

    def interact(self, prop, arena):
        super().interact(prop, arena)
        if prop.kind == "ward":
            prop.lit = True
            prop.state["left"] = self.ward_time
            arena.say(t("tower.ward_lit"), BLUE)

    def update(self, dt, arena):
        super().update(dt, arena)
        if self.done:
            return
        self.left -= dt
        self.spawn_timer -= dt
        cap = int(self.params.get("cap", 6))
        if self.spawn_timer <= 0 and len(arena.field.alive_enemies()) < cap:
            self.spawn_timer = float(self.params.get("every", 4.0))
            pool = self.params.get("enemies") or self.default_waves()[0]
            side = arena.field.width * (0.08 if arena.rng.random() < 0.5 else 0.92)
            arena.spawn(arena.rng.choice(pool), side)
        safe = False
        for p in self.props:
            if p.kind == "ward" and p.lit:
                p.state["left"] = p.state.get("left", 0) - dt
                if p.state["left"] <= 0:
                    p.lit = False
                elif abs(p.x - arena.field.px) < 170:
                    safe = True
        if self.drain and not safe:
            stats = self.player.stats
            stats.hp = max(1, stats.hp - stats.max_hp() * self.drain * dt)
        if self.left <= 0:
            for fe in arena.field.alive_enemies():
                fe.enemy.stats.hp = 0
            self.finish(arena)

    def objective(self):
        text = t("tower.survive", seconds=max(0, int(self.left + 0.99)))
        return text + ("  ·  " + t("tower.drain_hint") if self.drain else "")


class SigilChallenge(Challenge):
    """Find hidden sigils (they shimmer only when you are close); some sit on high ledges."""
    type = "exploration"
    kind = "sigils"

    def setup(self, arena):
        super().setup(arena)
        count = int(self.params.get("count", 4))
        ledges = self.ledges(arena)
        width = arena.field.width
        rng = arena.rng
        for i in range(count):
            if i < len(ledges) and i % 2 == 0:
                s = ledges[i]
                x, y = s.x + s.w * 0.5, s.y - 40
            else:
                x = rng.uniform(width * 0.08, width * 0.92)
                y = self.ground(arena, x)
            p = Prop(f"sigil{i}", "sigil", x, y, t("tower.prop_sigil"))
            p.hidden = True
            self.props.append(p)
        if self.params.get("guards", True):
            self.spawn_wave(arena, self.default_waves(1)[0])

    def interact(self, prop, arena):
        super().interact(prop, arena)
        if prop.kind == "sigil" and prop.active:
            prop.active = False
            prop.lit = True
            left = sum(1 for p in self.props if p.kind == "sigil" and p.active)
            arena.say(t("tower.sigil_found", left=left), GOLD)
            if left == 0:
                self.finish(arena)

    def objective(self):
        left = sum(1 for p in self.props if p.kind == "sigil" and p.active)
        return t("tower.sigils_left", left=left)


class RuneChallenge(Challenge):
    """Activate runes in the order the tablet describes; a wrong rune resets them and wakes guards."""
    type = "logic"
    kind = "rune_order"

    def setup(self, arena):
        super().setup(arena)
        self.puzzle = puzzles.rune_puzzle(self.floor * 131 + 7, int(self.params.get("runes", 4)),
                                          self.params.get("rule", "ascending"))
        width = arena.field.width
        n = len(self.puzzle["values"])
        for i in range(n):
            x = width * (0.3 + 0.55 * i / max(1, n - 1))
            self.props.append(Prop(f"rune{i}", "rune", x, self.ground(arena, x), self.puzzle["labels"][i], index=i))
        tx = width * 0.16
        self.props.append(Prop("tablet", "tablet", tx, self.ground(arena, tx), t("tower.prop_tablet")))
        self.progress = []
        self.flash_queue = []
        if self.puzzle["rule"] in ("echo", "mirror"):
            self._queue_flash()

    def _queue_flash(self):
        self.flash_queue = [(0.9 + 0.8 * k, i) for k, i in enumerate(self.puzzle["flash"])]
        self.flash_clock = 0.0

    def clue(self):
        return t(f"tower.rune_rule_{self.puzzle['rule']}")

    def update(self, dt, arena):
        super().update(dt, arena)
        if self.flash_queue:
            self.flash_clock += dt
            while self.flash_queue and self.flash_queue[0][0] <= self.flash_clock:
                _, idx = self.flash_queue.pop(0)
                self.props[idx].highlight = 0.6
                arena.sound_play("menu_move")

    def interact(self, prop, arena):
        super().interact(prop, arena)
        if prop.kind == "tablet":
            arena.read(t("tower.prop_tablet"), _text(self.data.get("clue")) or self.clue())
            if self.puzzle["rule"] in ("echo", "mirror"):
                self._queue_flash()
            return
        if prop.kind != "rune" or prop.lit or self.done:
            return
        expected = self.puzzle["solution"][len(self.progress)]
        if prop.state["index"] == expected:
            prop.lit = True
            self.progress.append(expected)
            arena.sound_play("menu_select")
            if len(self.progress) == len(self.puzzle["solution"]):
                arena.say(t("tower.runes_solved"), GREEN)
                self.finish(arena)
        else:
            self.mistakes += 1
            self.progress = []
            for p in self.props:
                if p.kind == "rune":
                    p.lit = False
            arena.say(t("tower.runes_wrong"), RED)
            for _ in range(2):
                arena.spawn(arena.rng.choice(self.default_waves(1)[0]), arena.field.px + arena.rng.choice((-420, 420)))

    def objective(self):
        return t("tower.runes_progress", done=len(self.progress), total=len(self.puzzle["solution"]))


class LiarChallenge(Challenge):
    """Three statues speak about three doors. One statue lies. Open the safe door."""
    type = "logic"
    kind = "liar"

    def setup(self, arena):
        super().setup(arena)
        self.puzzle = puzzles.liar_statements(self.floor * 977 + 3)
        width = arena.field.width
        for i in range(3):
            x = width * (0.14 + 0.1 * i)
            self.props.append(Prop(f"statue{i}", "statue", x, self.ground(arena, x),
                                   t("tower.prop_statue", n=puzzles.NUMERALS[i]), index=i))
        for i in range(3):
            x = width * (0.55 + 0.15 * i)
            self.props.append(Prop(f"door{i}", "door", x, self.ground(arena, x),
                                   t("tower.prop_door", n=puzzles.NUMERALS[i]), index=i))

    def statement(self, i):
        door, safe = self.puzzle["statements"][i]
        key = "tower.liar_safe" if safe else "tower.liar_unsafe"
        return t(key, door=puzzles.NUMERALS[door])

    def interact(self, prop, arena):
        super().interact(prop, arena)
        if prop.kind == "statue":
            arena.read(prop.label, self.statement(prop.state["index"]) + "\n\n" + t("tower.liar_rule"))
        elif prop.kind == "door" and prop.active and not self.done:
            if prop.state["index"] == self.puzzle["safe"]:
                prop.lit = True
                arena.say(t("tower.door_right"), GREEN)
                self.finish(arena)
            else:
                prop.active = False
                self.mistakes += 1
                arena.say(t("tower.door_wrong"), RED)
                self.spawn_wave(arena, self.default_waves(1)[0][:3])

    def objective(self):
        return t("tower.liar_goal")


class TrialChallenge(Challenge):
    """A master's exercise at an altar: reach the score with a training minigame."""
    type = "mastery"
    kind = "trial"

    def setup(self, arena):
        super().setup(arena)
        x = arena.field.width * 0.5
        self.props.append(Prop("altar", "altar", x, self.ground(arena, x), t("tower.prop_altar")))
        self.best = 0

    def interact(self, prop, arena):
        super().interact(prop, arena)
        if prop.kind == "altar" and not self.done:
            p = self.params
            arena.start_minigame(p.get("minigame", "energy_hold"), p.get("variant"), int(p.get("difficulty", 1)),
                                 int(p.get("score", 60)), lambda score, bonus: self._result(score, bonus, arena))

    def _result(self, score, bonus, arena):
        self.best = max(self.best, score)
        if score >= int(self.params.get("score", 60)):
            if bonus:
                self.notes.append((t("tower.trial_bonus"), GOLD))
                self.choice_flags.append(f"tower_trial_bonus_{self.floor}")
            self.finish(arena)
        else:
            self.mistakes += 1
            arena.say(t("tower.trial_retry", score=score, need=self.params.get("score", 60)), RED)

    def objective(self):
        return t("tower.trial_goal", need=self.params.get("score", 60), best=self.best)


class DuelChallenge(Challenge):
    """One warded opponent: only a certain kind of hit breaks through (skills, an element,
    a strike right after a dodge, or a blow from behind). The floor text hints at it."""
    type = "combat"
    kind = "duel"

    def setup(self, arena):
        super().setup(arena)
        p = self.params
        self.foe = arena.spawn(p.get("enemy", "knight"), arena.field.width * 0.7, elite=True)
        self.foe.ward = p.get("ward", "skills")
        self.blocked = 0

    def update(self, dt, arena):
        super().update(dt, arena)
        blocked = getattr(arena.field, "warded_hits", 0)
        if blocked >= 3 and self.blocked < 3:
            arena.say(t(f"tower.ward_hint_{self.foe.ward.split(':')[0]}"), BLUE)
        self.blocked = blocked
        if not self.done and not self.foe.alive:
            self.finish(arena)

    def objective(self):
        return t("tower.duel_goal")


class TraitorChallenge(Challenge):
    """Floor residents each say something; one of them serves the enemy. Accuse the right one."""
    type = "social"
    kind = "traitor"

    def setup(self, arena):
        super().setup(arena)
        width = arena.field.width
        self.residents = self.params.get("residents", [])
        for i, r in enumerate(self.residents):
            x = width * (0.2 + 0.6 * i / max(1, len(self.residents) - 1))
            self.props.append(Prop(f"res{i}", "resident", x, self.ground(arena, x), _text(r.get("name")), index=i))
        self.heard = set()

    def interact(self, prop, arena):
        super().interact(prop, arena)
        if prop.kind == "resident" and not self.done:
            options = [(t("tower.listen"), "listen")]
            if len(self.heard) >= len(self.residents) - 1:
                options.append((t("tower.accuse"), "accuse"))
            options.append((t("tower.leave_be"), "leave"))
            arena.ask(prop, prop.label, options)

    def choose(self, prop, action, arena):
        i = prop.state["index"]
        if action == "listen":
            self.heard.add(i)
            arena.read(prop.label, _text(self.residents[i].get("line")))
        elif action == "accuse":
            if puzzles.traitor_check(self.residents, i):
                arena.say(t("tower.traitor_right"), GREEN)
                self.choice_flags.append(f"tower_traitor_found_{self.floor}")
                if self.params.get("flag"):
                    self.choice_flags.append(self.params["flag"])
            else:
                self.mistakes += 1
                arena.say(t("tower.traitor_wrong"), RED)
                self.choice_flags.append(f"tower_traitor_missed_{self.floor}")
                self.spawn_wave(arena, self.default_waves(1)[0][:3])
                self.notes.append((t("tower.traitor_escaped"), RED))
            for p in self.props:
                p.active = False
            if puzzles.traitor_check(self.residents, i):
                self.finish(arena)
            else:
                self.pending_finish = True  # the traitor's friends attack; the floor ends when they fall

    def update(self, dt, arena):
        super().update(dt, arena)
        if getattr(self, "pending_finish", False) and not arena.field.alive_enemies():
            self.pending_finish = False
            self.finish(arena)

    def objective(self):
        need = max(0, len(self.residents) - 1 - len(self.heard))
        return t("tower.traitor_goal") if need == 0 else t("tower.traitor_listen", n=need)


class DarkChallenge(Challenge):
    """A floor without light: you see only around you. Light the lanterns and clear the floor."""
    type = "survival"
    kind = "dark"

    def setup(self, arena):
        super().setup(arena)
        width = arena.field.width
        count = int(self.params.get("lanterns", 3))
        for i in range(count):
            x = width * (0.15 + 0.7 * i / max(1, count - 1))
            self.props.append(Prop(f"lantern{i}", "lantern", x, self.ground(arena, x), t("tower.prop_lantern")))
        self.waves = self.default_waves(2)
        self.next_wave(arena)

    def light_radius(self):
        lit = sum(1 for p in self.props if p.kind == "lantern" and p.lit)
        return int(self.params.get("radius", 210)) + lit * 120

    def interact(self, prop, arena):
        super().interact(prop, arena)
        if prop.kind == "lantern" and not prop.lit:
            prop.lit = True
            prop.active = False
            arena.say(t("tower.lantern_lit"), GOLD)

    def update(self, dt, arena):
        super().update(dt, arena)
        lanterns_done = all(p.lit for p in self.props if p.kind == "lantern")
        if not self.done and not arena.field.alive_enemies() and not self.next_wave(arena) and lanterns_done:
            self.finish(arena)

    def objective(self):
        left = sum(1 for p in self.props if p.kind == "lantern" and not p.lit)
        return t("tower.lanterns_left", left=left) if left else t("tower.clear_dark")


class HavenChallenge(Challenge):
    """A settlement inside the Tower. Residents each know part of the pass phrase; the warden
    of the stair lets you up only with the right one. Masters and traders live here."""
    type = "social"
    kind = "haven"

    def setup(self, arena):
        super().setup(arena)
        width = arena.field.width
        self.fragments = self.params.get("residents", [])
        for i, r in enumerate(self.fragments):
            x = width * (0.12 + 0.1 * i)
            self.props.append(Prop(f"res{i}", "resident", x, self.ground(arena, x), _text(r.get("name")), index=i))
        for j, master_id in enumerate(self.data.get("masters", [])):
            x = width * (0.48 + 0.08 * j)
            self.props.append(Prop(f"master_{master_id}", "master", x, self.ground(arena, x),
                                   arena.master_name(master_id), master=master_id))
        x = width * 0.82
        self.props.append(Prop("warden", "warden", x, self.ground(arena, x), _text(self.params.get("warden"),
                                                                                  t("tower.prop_warden"))))
        self.heard = set()
        self.cooldown = 0.0

    def interact(self, prop, arena):
        super().interact(prop, arena)
        if prop.kind == "resident":
            self.heard.add(prop.state["index"])
            arena.read(prop.label, _text(self.fragments[prop.state["index"]].get("line")))
        elif prop.kind == "master":
            arena.open_master(prop.state["master"])
        elif prop.kind == "warden" and not self.done:
            if getattr(self, "awaiting_boon", False):
                self._offer_boons(prop, arena)
                return
            if self.cooldown > 0:
                arena.say(t("tower.warden_wait"), RED)
                return
            options = [(_text(o), f"pass{i}") for i, o in enumerate(self.params.get("phrases", []))]
            arena.ask(prop, prop.label, options + [(t("tower.leave_be"), "leave")])

    def _offer_boons(self, prop, arena):
        from tower import boons
        options = [(boons.text(b), f"boon:{b}") for b in boons.offer(self.player, self.floor)]
        if not options or boons.offered_at(self.player, self.floor):
            self.awaiting_boon = False
            self.finish(arena)
            return
        self.awaiting_boon = True
        arena.ask(prop, t("tower.boon_title"), options)

    def choose(self, prop, action, arena):
        if action.startswith("boon:"):
            from tower import boons
            bid = action[5:]
            boons.take(self.player, bid, self.floor)
            self.notes.append((t("tower.boon_taken", name=boons.name(bid)), GOLD))
            self.awaiting_boon = False
            self.finish(arena)
            return
        if not action.startswith("pass"):
            return
        if int(action[4:]) == int(self.params.get("answer", 0)):
            arena.say(t("tower.warden_ok"), GREEN)
            self._offer_boons(prop, arena)
        else:
            self.mistakes += 1
            self.cooldown = 8.0
            arena.say(t("tower.warden_no"), RED)

    def update(self, dt, arena):
        super().update(dt, arena)
        self.cooldown = max(0.0, self.cooldown - dt)

    def objective(self):
        return t("tower.haven_goal")


class GuardianChallenge(Challenge):
    """A stratum guardian with phases. Some can be ended without a kill: if the hero knows their
    story (a flag), a parley stone appears and the right answer ends the fight."""
    type = "combat"
    kind = "guardian"

    def setup(self, arena):
        super().setup(arena)
        g = self.params["guardian"]
        self.boss = arena.spawn_boss(g["id"], g)
        parley = self.params.get("parley")
        self.parley = None
        if parley and director.check_condition(self.player, parley.get("condition", "")):
            x = arena.field.width * 0.12
            self.parley = Prop("parley", "parley", x, self.ground(arena, x), t("tower.prop_parley"))
            self.props.append(self.parley)

    def interact(self, prop, arena):
        super().interact(prop, arena)
        if prop.kind == "parley" and not self.done:
            options = [(_text(o["text"]), f"say{i}") for i, o in enumerate(self.params["parley"]["options"])]
            arena.ask(prop, _text(self.params["parley"].get("title")), options)

    def choose(self, prop, action, arena):
        if not action.startswith("say"):
            return
        option = self.params["parley"]["options"][int(action[3:])]
        arena.read(_text(self.params["guardian"].get("name")), _text(option.get("reply")))
        if option.get("ends"):
            self.boss.stats.hp = 0
            self.boss.spared = True
            self.choice_flags.append(self.params["parley"].get("flag", f"guardian_spared_{self.floor}"))
            self.notes.append((t("tower.guardian_spared"), GOLD))
            self.finish(arena)
        else:
            prop.active = False

    def update(self, dt, arena):
        super().update(dt, arena)
        if not self.done and self.boss.is_dead():
            self.finish(arena)

    def objective(self):
        return t("tower.guardian_goal") if not self.parley or not self.parley.active else t("tower.guardian_parley")


class Secret:
    """A hidden condition on a floor. Nothing on screen announces it; the floor text may hint."""

    def __init__(self, data, challenge):
        self.data = data
        self.challenge = challenge
        self.found = False
        self.type = data["type"]
        self.timer = 0.0
        self.hits = 0
        self.prop = None

    @classmethod
    def create(cls, data, challenge):
        return cls(data, challenge) if data else None

    def setup(self, arena):
        if self.type in ("statue", "ledge"):
            ledges = self.challenge.ledges(arena)
            if self.type == "ledge" and ledges:
                s = ledges[0]
                x, y = s.x + s.w * 0.5, s.y - 40
            else:
                x = arena.field.width * 0.04
                y = self.challenge.ground(arena, x)
            self.prop = Prop("secret", "secret", x, y, t("tower.prop_secret"))
            self.prop.hidden = True
            self.challenge.props.append(self.prop)

    def update(self, dt, arena):
        if self.found:
            return
        if self.type == "statue" and self.prop.near(arena.field, 70) and not arena.field.attack_timer > 0:
            self.timer += dt
            if self.timer >= float(self.data.get("seconds", 6)):
                self.reveal(arena)
        elif self.type == "statue":
            self.timer = 0.0

    def on_finish(self, arena):
        if self.found:
            return
        if self.type == "untouched" and self.hits == 0:
            self.reveal(arena)
        elif self.type == "quick" and self.challenge.time <= float(self.data.get("seconds", 60)):
            self.reveal(arena)
        elif self.type == "no_mistakes" and self.challenge.mistakes == 0:
            self.reveal(arena)
        elif self.type == "no_potion" and not getattr(arena, "potions_used", 0):
            self.reveal(arena)
        elif self.type == "spared" and getattr(getattr(self.challenge, "boss", None), "spared", False):
            self.reveal(arena)  # the guardian was talked down, not killed
        elif self.type == "few_hits" and self.hits <= int(self.data.get("max_hits", 3)):
            self.reveal(arena)

    def interact(self, prop, arena):
        if self.type == "ledge" and not self.found:
            self.reveal(arena)

    def on_kill(self, fe, arena):
        pass

    def on_player_hit(self):
        self.hits += 1

    def reveal(self, arena):
        self.found = True
        if self.prop:
            self.prop.active = False
        arena.secret_found(self.data)


KINDS = {cls.kind: cls for cls in (WavesChallenge, SurviveChallenge, SigilChallenge, RuneChallenge, LiarChallenge,
                                   TrialChallenge, DuelChallenge, TraitorChallenge, DarkChallenge, HavenChallenge,
                                   GuardianChallenge)}


def create(floor, data, player):
    data = data or {"kind": "waves"}
    cls = KINDS.get(data.get("kind", "waves"), WavesChallenge)
    challenge = cls(floor, data, player)
    challenge.type = data.get("type", challenge.type)
    return challenge

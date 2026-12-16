"""Automated end-to-end self test: ``python main.py --selftest`` or ``Eclipsebound.exe --selftest``.

Runs the real game loop with a hidden window in an isolated data directory and
drives it like a player: first-run language choice, character creation,
movement, combat, kills, travel, every menu screen, dialogue, shop, saving and
loading, a boss fight, a Tower floor, the final boss, the ending and NG+.

A JSON report is written to ``<data dir>/selftest_report.json`` (and printed
when a console exists). Exit code 0 means every step passed.
"""

import json
import os
import sys
import tempfile
import time
import traceback

STEPS = []


def _event(etype, **kw):
    import pygame
    return pygame.event.Event(etype, kw)


def _key(key, unicode=""):
    import pygame
    return [_event(pygame.KEYDOWN, key=key, mod=0, unicode=unicode, scancode=0),
            _event(pygame.KEYUP, key=key, mod=0, unicode=unicode, scancode=0)]


class SelfTest:
    def __init__(self, shots_dir=None):
        self.shots_dir = shots_dir
        self.game = None
        self.results = []

    def frames(self, n=1, events=None, dt=1 / 60):
        for i in range(n):
            self.game.step(dt, events if (events and i == 0) else [])

    def shot(self, name):
        if self.shots_dir:
            import pygame
            os.makedirs(self.shots_dir, exist_ok=True)
            pygame.image.save(self.game.canvas, os.path.join(self.shots_dir, f"{len(self.results):02d}_{name}.png"))

    def top(self):
        return self.game.state_machine.current

    def step(self, name, func):
        start = time.time()
        try:
            detail = func() or ""
            self.results.append({"step": name, "ok": True, "detail": str(detail), "ms": int((time.time() - start) * 1000)})
        except Exception as exc:  # report and keep going
            self.results.append({"step": name, "ok": False, "detail": f"{exc.__class__.__name__}: {exc}",
                                 "trace": traceback.format_exc(), "ms": int((time.time() - start) * 1000)})

    # ------------------------------------------------------------ scenario
    def run(self):
        import pygame
        from config import STATE_GAME, STATE_MENU
        from main import Game

        def boot():
            self.game = Game(fullscreen=False, headless=True)
            self.frames(5)
            assert self.top().state_name == "language_select", self.top().state_name
            self.shot("language_select")
            self.frames(1, _key(pygame.K_RETURN))
            assert self.top().state_name == STATE_MENU, self.top().state_name
            self.frames(5)
            self.shot("main_menu")
            return f"language={self.game.loc.get_language()}"

        def create():
            menu = self.top()
            menu._select("new")
            assert self.top().state_name == "character_creation"
            for ch in "Tester":
                self.game.step(1 / 60, [_event(pygame.TEXTINPUT, text=ch)])
            self.frames(1, _key(pygame.K_TAB))  # focus class list
            self.frames(1, _key(pygame.K_DOWN))
            self.shot("character_creation")
            cc = self.top()
            cc._click(cc.tab_rects["look"].center)  # appearance tab: change the hairstyle with the keyboard
            assert cc.panel == "look"
            self.frames(1, _key(pygame.K_DOWN))
            self.frames(1, _key(pygame.K_DOWN))
            self.frames(1, _key(pygame.K_RIGHT))
            look = dict(cc.look)
            assert look["hair_style"] == 1, look
            self.frames(20)
            self.shot("character_appearance")
            self.frames(1, _key(pygame.K_RETURN))
            assert self.top().state_name == STATE_GAME, self.top().state_name
            p = self.game.player
            assert p.name.startswith("Tester"), p.name
            assert p.appearance == look, (p.appearance, look)
            self.frames(30)
            self.shot("game_capital")
            return f"{p.name} {p.class_name} lvl {p.stats.level}"

        def move_and_act():
            gs = self.top()
            x0 = gs.field.px
            self.game.step(1 / 60, [_event(pygame.KEYDOWN, key=pygame.K_d, mod=0, unicode="d", scancode=0)])
            self.frames(40)
            self.game.step(1 / 60, [_event(pygame.KEYUP, key=pygame.K_d, mod=0, unicode="d", scancode=0)])
            moved = gs.field.px - x0
            assert moved > 50, f"player did not move ({moved:.1f})"
            self.frames(20)
            y0 = gs.field.py
            self.game.step(1 / 60, [_event(pygame.KEYDOWN, key=pygame.K_w, mod=0, unicode="w", scancode=0)])
            self.frames(12)
            self.game.step(1 / 60, [_event(pygame.KEYUP, key=pygame.K_w, mod=0, unicode="w", scancode=0)])
            assert y0 - gs.field.py > 60 and not gs.field.on_ground, "jump failed"
            self.frames(60)
            assert gs.field.on_ground, "did not land"
            for key in (pygame.K_SPACE, pygame.K_1, pygame.K_LSHIFT, pygame.K_h):
                self.frames(10, _key(key))
            return f"moved {moved:.0f}px, jumped and landed"

        def dialogue_and_quest():
            gs = self.top()
            self.game.pending_dialogue = "elder_marcus"
            self.game.state_machine.push("dialogue")
            self.frames(90)
            self.shot("dialogue")
            for _ in range(12):
                self.frames(30, _key(pygame.K_RETURN))
                if self.top().state_name != "dialogue" or self.top().showing_choices:
                    break
            self.shot("dialogue_choices")
            if self.top().state_name == "dialogue" and self.top().showing_choices:
                self.frames(1, _key(pygame.K_RETURN))  # first choice ("I'm ready": trust and morality up)
                self.frames(20)
                if self.top().state_name == "dialogue" and self.top().consequences:
                    self.shot("dialogue_consequence")
            for _ in range(10):
                if self.top().state_name != "dialogue":
                    break
                self.frames(30, _key(pygame.K_RETURN))
            assert self.top() is gs, self.top().state_name
            qs = self.game.quest_system
            assert "q_intro" in qs.quest_log.completed_quests, list(qs.quest_log.active_quests)
            return f"active quests: {sorted(qs.quest_log.active_quests)}"

        def shop():
            self.game.state_machine.push("shop")
            gold = self.game.player.gold
            potions = self.game.player.potions
            self.frames(1, _key(pygame.K_RETURN))
            self.shot("shop")
            assert self.game.player.potions == potions + 1 and self.game.player.gold < gold
            self.frames(1, _key(pygame.K_ESCAPE))
            return f"gold {gold} -> {self.game.player.gold}"

        def travel_and_fight():
            gs = self.top()
            assert gs.travel("ashen_forest"), "travel failed"
            self.frames(10)
            assert gs.field.alive_enemies(), "no enemies spawned"
            self.frames(30)  # let the region cross-fade finish
            self.shot("forest")
            kills_before = self.game.player.kills
            fe = gs.field.alive_enemies()[0]
            gs.field.place_player(fe.x - 40, fe.y)
            fe.enemy.stats.hp = 1
            for _ in range(60):
                self.frames(3, _key(pygame.K_SPACE))
                if self.game.player.kills > kills_before:
                    break
            assert self.game.player.kills > kills_before, "enemy was not killed"
            return f"kills={self.game.player.kills} xp={self.game.player.stats.xp} gold={self.game.player.gold}"

        def real_combat():
            gs = self.top()
            p = self.game.player
            hp0 = p.stats.hp
            fe = gs.field.alive_enemies()[0] if gs.field.alive_enemies() else None
            if fe is None:
                gs._spawn()
                fe = gs.field.alive_enemies()[0]
            gs.field.place_player(fe.x - 60, fe.y)
            dealt = 0
            for _ in range(240):
                before = fe.enemy.stats.hp
                self.frames(2, _key(pygame.K_SPACE))
                dealt += max(0, before - fe.enemy.stats.hp)
                if not fe.alive or gs.dead_timer > 0:
                    break
            self.shot("combat")
            assert dealt > 0, "no damage dealt in real combat"
            return f"damage dealt {dealt}, player hp {hp0}->{p.stats.hp}"

        def screens():
            opened = []
            for name in ("inventory", "character_screen", "skill_tree", "quest_log", "world_map", "secret_journal",
                         "pause", "settings"):
                self.game.state_machine.push(name)
                self.frames(25)  # returning to the field after the previous menu cross-fades for 0.3 s
                self.shot(name)
                for key in (pygame.K_DOWN, pygame.K_TAB):
                    self.frames(1, _key(key))
                assert self.top().state_name == name, f"{name} closed unexpectedly"
                self.frames(1, _key(pygame.K_ESCAPE))
                opened.append(name)
            assert self.top().state_name == STATE_GAME, self.top().state_name
            self.game.state_machine.push("secret_journal")
            for _ in range(3):  # the journal remembers its last tab
                if self.top().tab == "paths":
                    break
                self.frames(1, _key(pygame.K_TAB))
            assert self.top().tab == "paths" and self.top().entries(), "journal paths tab is empty"
            self.frames(2)
            self.shot("journal_paths")
            self.frames(1, _key(pygame.K_ESCAPE))
            return ", ".join(opened) + ", journal paths"

        def level_and_skills():
            p = self.game.player
            p.add_xp(5000)
            self.frames(2)
            self.game.state_machine.push("skill_tree")
            sp = p.skill_points
            self.frames(1, _key(pygame.K_DOWN))
            self.frames(1, _key(pygame.K_RETURN))
            self.frames(1, _key(pygame.K_ESCAPE))
            self.game.state_machine.push("character_screen")
            ap = p.attribute_points
            self.frames(1, _key(pygame.K_RETURN))
            self.frames(1, _key(pygame.K_ESCAPE))
            assert p.skill_points < sp or sp == 0, "skill point not spent"
            assert p.attribute_points == ap - 1, "attribute point not spent"
            return f"level {p.stats.level}, hotbar {p.hotbar}"

        def save_load():
            p = self.game.player
            assert self.game.save_slot(1), "save failed"
            name, level, gold, kills = p.name, p.stats.level, p.gold, p.kills
            ok, key = self.game.load_slot(1)
            assert ok, key
            q = self.game.player
            assert (q.name, q.stats.level, q.gold, q.kills) == (name, level, gold, kills)
            self.frames(5)
            self.game.save_mode = "save"
            self.game.state_machine.push("save_load")
            self.frames(25)  # let the fade from the load finish
            self.shot("save_screen")
            self.frames(1, _key(pygame.K_ESCAPE))
            return f"slot 1 round-trip ok ({name}, lvl {level})"

        def boss():
            gs = self.top()
            self.game.arena_request = {"mode": "boss", "boss_id": "drowned_warden"}
            self.game.state_machine.push("boss_screen")
            arena = self.top()
            self.frames(60)
            self.shot("boss")
            arena.boss.stats.hp = int(arena.boss.stats.max_hp() * 0.5)
            fe = next(e for e in arena.field.enemies if e.enemy is arena.boss)
            arena.field._damage_enemy(fe, None)
            self.frames(5)
            arena.boss.stats.hp = 1
            arena.field._damage_enemy(fe, None)
            self.frames(70)
            assert arena.state == "won" and arena.result, arena.state
            self.shot("boss_victory")
            self.frames(1, _key(pygame.K_RETURN))
            assert "drowned_warden" in self.game.player.bosses_defeated
            assert self.top() is gs, self.top().state_name
            return f"phase reached {arena.boss.phase}, flags ok={self.game.player.story_flags.has_flag('first_artefact_found')}"

        def tower():
            self.game.arena_request = {"mode": "tower"}
            self.game.state_machine.push("boss_screen")
            arena = self.top()
            if arena.reading:  # the floor's opening inscription: read it, then fight
                self.shot("tower_intro")
                self.frames(1, _key(pygame.K_RETURN))
                assert arena.reading is None, "inscription panel did not close"
            assert arena.challenge.objective(), "tower floor has no objective"
            for _ in range(12):
                for fe in list(arena.field.alive_enemies()):
                    fe.enemy.stats.hp = 1
                    arena.field._damage_enemy(fe, None)
                self.frames(5)
                if arena.state != "fight":
                    break
            self.frames(25)
            self.shot("tower")
            assert arena.state == "floor_done", arena.state
            assert 1 in self.game.player.tower.completed_floors
            self.frames(1, _key(pygame.K_ESCAPE))
            return f"floors {self.game.player.tower.completed_floors}"

        def tower_systems():
            """Training minigame played with real key events, a master, arts and the codex."""
            from progression import techniques
            p = self.game.player
            results = []
            self.game.training_request = {"kind": "energy_hold", "difficulty": 1, "threshold": 50,
                                          "callback": lambda score, bonus: results.append((score, bonus)),
                                          "title": "selftest"}
            self.game.state_machine.push("training")
            screen = self.top()
            assert screen.state_name == "training", screen.state_name
            self.frames(160)  # the instruction card
            self.shot("training_intro")
            held = False
            for _ in range(60 * 40):
                g = screen.game_obj
                if g.done:
                    break
                lo, hi = g.band(0)
                want = g.level[0] < (lo + hi) / 2
                if want != held:
                    held = want
                    etype = pygame.KEYDOWN if want else pygame.KEYUP
                    self.frames(1, [_event(etype, key=pygame.K_SPACE, mod=0, unicode=" ", scancode=0)])
                else:
                    self.frames(1)
            assert screen.game_obj.done, "minigame never ended"
            self.shot("training_result")
            self.frames(1, _key(pygame.K_ESCAPE))
            assert results and results[0][0] >= 50, results
            self.game.master_request = "odran"
            self.game.state_machine.push("master")
            self.frames(20)
            assert self.top().state_name == "master", self.top().state_name
            self.shot("master")
            self.frames(1, _key(pygame.K_ESCAPE))
            techniques.learn(p, "steady_breath")
            self.game.state_machine.push("arts")
            self.frames(25)
            self.shot("arts")
            self.frames(1, _key(pygame.K_TAB))
            self.frames(2)
            assert self.top().state_name == "arts"
            self.frames(1, _key(pygame.K_ESCAPE))
            self.game.state_machine.push("codex")
            for i in range(6):
                self.frames(25)
                self.shot(f"codex_{i}")
                self.frames(1, _key(pygame.K_RIGHT))
            assert self.top().state_name == "codex"
            self.frames(1, _key(pygame.K_ESCAPE))
            self.frames(25)
            assert self.top().state_name == STATE_GAME, self.top().state_name
            # the Tower map: travel to a cleared floor, then the daily trial
            self.game.state_machine.push("tower_map")
            self.frames(25)
            assert self.top().state_name == "tower_map", self.top().state_name
            self.shot("tower_map")
            self.top()._select(1)
            self.frames(1, _key(pygame.K_RETURN))
            self.frames(5)
            arena = self.top()
            assert arena.state_name == "boss_screen" and arena.floor == 1, (arena.state_name, getattr(arena, "floor", None))
            arena.leave()
            self.frames(25)
            self.game.state_machine.push("tower_map")
            self.frames(5)
            self.frames(1, _key(pygame.K_d))
            self.frames(30)
            arena = self.top()
            assert arena.state_name == "boss_screen" and arena.daily, "daily trial did not start"
            self.shot("daily_trial")
            rule = arena.daily["rule"]
            assert arena.field.rules.get(rule), f"daily rule {rule} not applied"
            arena.leave()
            self.frames(25)
            # the Endless Stair opens after floor 100
            p.story_flags.set_flag("loom_reached")
            self.game.state_machine.push("tower_map")
            self.frames(5)
            self.top()._act("endless")
            self.frames(30)
            arena = self.top()
            assert arena.state_name == "boss_screen" and arena.floor == 101, getattr(arena, "floor", None)
            assert arena.challenge.objective(), "endless floor has no objective"
            self.shot("endless_101")
            arena.leave()
            self.frames(25)
            assert self.top().state_name == STATE_GAME, self.top().state_name
            return f"energy score {results[0][0]}, master, arts, codex, tower map, daily ({rule}), endless 101"

        def final_boss_and_ngplus():
            self.game.arena_request = {"mode": "boss", "boss_id": "ashron"}
            self.game.state_machine.push("boss_screen")
            arena = self.top()
            fe = next(e for e in arena.field.enemies if e.enemy is arena.boss)
            arena.boss.stats.hp = 1
            arena.field._damage_enemy(fe, None)
            self.frames(70)
            self.frames(1, _key(pygame.K_RETURN))
            assert self.top().state_name == "endings", (self.top().state_name, arena.state, arena.timer,
                                                         arena.boss.stats.hp, getattr(arena, "reading", None))
            self.frames(1, _key(pygame.K_RETURN))
            self.frames(30)
            self.shot("ending")
            profile = self.game.ngplus_profile()
            assert profile and profile["playthrough_count"] == 1
            self.top()._menu("ngplus")
            assert self.top().state_name == "character_creation" and self.top().ngplus
            for ch in "Cycle":
                self.game.step(1 / 60, [_event(pygame.TEXTINPUT, text=ch)])
            self.frames(1, _key(pygame.K_RETURN))
            assert self.top().state_name == STATE_GAME
            return f"ending={self.game.reached_ending}, ng+ cycle {self.game.player.ngplus.playthrough_count + 1}"

        def languages():
            loc = self.game.loc
            done = []
            for code in ("ru", "zh", "ja", "ko", "ar", "kk", "en"):
                loc.set_language(code)
                self.game.apply_settings()
                self.game.state_machine.push("pause")
                self.frames(40)  # the screen cross-fade takes 0.3 s
                self.shot(f"lang_{code}")
                self.frames(1, _key(pygame.K_ESCAPE))
                done.append(code)
            return ", ".join(done)

        def quit_to_menu():
            self.game.state_machine.push("pause")
            self.top()._select("quit")
            self.top()._select("quit_yes")
            assert self.top().state_name == STATE_MENU
            self.frames(5)
            return f"saves: {[s['slot'] for s in self.game.save_manager.list_saves()]}"

        for name, func in (("boot + language select", boot), ("character creation", create),
                           ("movement + actions", move_and_act), ("dialogue + quest", dialogue_and_quest),
                           ("shop", shop), ("travel + kill", travel_and_fight), ("real-time combat", real_combat),
                           ("all menu screens", screens), ("level up + skills + attributes", level_and_skills),
                           ("save / load", save_load), ("boss fight", boss), ("tower floor", tower), ("tower systems", tower_systems),
                           ("final boss + ending + NG+", final_boss_and_ngplus), ("languages", languages),
                           ("quit to menu", quit_to_menu)):
            if self.game is None and name != "boot + language select":
                self.results.append({"step": name, "ok": False, "detail": "skipped: game did not boot"})
                continue
            self.step(name, func)
        missing = sorted(self.game.loc.missing_keys) if self.game else []
        return missing


def prepare_environment():
    """Isolated data dir + hidden window; must run before pygame/logging start."""
    data_dir = os.environ.get("ECLIPSEBOUND_DATA_DIR") or tempfile.mkdtemp(prefix="eclipsebound_selftest_")
    os.environ["ECLIPSEBOUND_DATA_DIR"] = data_dir
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    return data_dir


def run_selftest(shots_dir=None):
    data_dir = prepare_environment()
    test = SelfTest(shots_dir)
    missing = []
    try:
        missing = test.run()
    except Exception:
        test.results.append({"step": "harness", "ok": False, "detail": traceback.format_exc()})
    passed = sum(1 for r in test.results if r["ok"])
    report = {
        "passed": passed, "failed": len(test.results) - passed, "steps": test.results,
        "missing_translation_keys": missing, "data_dir": data_dir, "frozen": bool(getattr(sys, "frozen", False)),
        "time": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    path = os.path.join(data_dir, "selftest_report.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    if sys.stdout is not None:
        for r in test.results:
            print(("PASS " if r["ok"] else "FAIL ") + r["step"] + (f" — {r['detail']}" if r.get("detail") else ""))
            if not r["ok"] and r.get("trace"):
                print(r["trace"])
        print(f"{passed}/{len(test.results)} steps passed; missing translation keys: {len(missing)}")
        print(f"report: {path}")
    try:
        import pygame
        pygame.quit()
    except Exception:
        pass
    return 0 if passed == len(test.results) and test.results else 1

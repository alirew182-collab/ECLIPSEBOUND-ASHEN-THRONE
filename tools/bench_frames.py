"""Frame-time benchmark of the real game loop, without a window.

    python tools/bench_frames.py [--frames 300]

For every graphics quality (low, medium, high, ultra) it starts a new game, then measures
``Game.step`` (events + update + draw + post-processing) on the field of the capital with enemies
and on a Tower floor. Prints median, 95th percentile and worst frame in milliseconds and writes
reports/bench_frames.json. The numbers are for this machine only; the post-processing runs on
the CPU, so they depend on the cores Windows lets the game use.
"""
import json
import os
import statistics
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


def measure(game, frames):
    times = []
    for _ in range(20):  # warm-up: caches, prewarm queue
        game.step(1 / 60, [])
    for _ in range(frames):
        t0 = time.perf_counter()
        game.step(1 / 60, [])
        times.append((time.perf_counter() - t0) * 1000)
    times.sort()
    return {"median_ms": round(statistics.median(times), 2), "p95_ms": round(times[int(len(times) * 0.95) - 1], 2),
            "worst_ms": round(times[-1], 2), "frames": frames}


def main():
    frames = int(sys.argv[sys.argv.index("--frames") + 1]) if "--frames" in sys.argv else 300
    from engine.selftest import prepare_environment
    prepare_environment()
    from config import GRAPHICS_QUALITY, STATE_BOSS_SCREEN, STATE_GAME
    from engine import session
    from main import Game

    game = Game(fullscreen=False, headless=True)
    results = {"cpu_count": os.cpu_count(), "results": {}}
    for quality in GRAPHICS_QUALITY:
        game.save_manager.set_setting("graphics_quality", quality)
        game.apply_settings()
        player, world, quests = session.new_game("Bench", "Warrior")
        game.player, game.world_manager, game.quest_system = player, world, quests
        game.state_machine.change(STATE_GAME)
        field = measure(game, frames)
        game.arena_request = {"mode": "tower", "floor": 12}
        game.state_machine.push(STATE_BOSS_SCREEN)
        arena = game.state_machine.current
        arena.reading = None
        tower = measure(game, frames)
        game.state_machine.pop()
        results["results"][quality] = {"field": field, "tower_floor_12": tower}
        print(f"{quality:7s} field {field['median_ms']:6.2f} ms (p95 {field['p95_ms']:6.2f})   "
              f"tower {tower['median_ms']:6.2f} ms (p95 {tower['p95_ms']:6.2f})", flush=True)
    os.makedirs(os.path.join(ROOT, "reports"), exist_ok=True)
    with open(os.path.join(ROOT, "reports", "bench_frames.json"), "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())

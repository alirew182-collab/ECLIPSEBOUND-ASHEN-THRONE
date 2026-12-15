"""Deterministic floor puzzles. Every generator returns a puzzle with exactly one solution;
``solve_*`` functions are used by the tests to prove it."""

import itertools
import random

NUMERALS = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX"]

# rune_order rules: how the clue tablet tells the order
RUNE_RULES = ("ascending", "descending", "odd_even", "echo", "mirror")


def rune_puzzle(seed, count, rule):
    """Runes carry numerals; the solution is the order of rune indexes to activate.

    ascending / descending: by numeral value; odd_even: odd numerals ascending, then even ones;
    echo: the order the runes flash when the floor starts; mirror: that flash order reversed.
    """
    rng = random.Random(seed)
    values = rng.sample(range(1, 10), count)
    flash = list(range(count))
    rng.shuffle(flash)
    order = list(range(count))
    if rule == "ascending":
        order.sort(key=lambda i: values[i])
    elif rule == "descending":
        order.sort(key=lambda i: -values[i])
    elif rule == "odd_even":
        order.sort(key=lambda i: (values[i] % 2 == 0, values[i]))
    elif rule == "echo":
        order = flash[:]
    elif rule == "mirror":
        order = flash[::-1]
    else:
        raise ValueError(rule)
    return {"values": values, "labels": [NUMERALS[v - 1] for v in values], "flash": flash,
            "rule": rule, "solution": order}


def liar_statements(seed, doors=3):
    """Three statues speak about three doors; exactly one statue lies; exactly one door is safe.

    Returns {"safe": int, "liar": int, "statements": [(door, claims_safe), ...]} with a unique
    (safe door, liar) pair consistent with the rules.
    """
    rng = random.Random(seed)
    for _ in range(500):
        safe = rng.randrange(doors)
        liar = rng.randrange(doors)
        statements = []
        for speaker in range(doors):
            door = rng.randrange(doors)
            truth = door == safe
            statements.append((door, truth if speaker != liar else not truth))
        if solve_liar(statements, doors) == [(safe, liar)]:
            return {"safe": safe, "liar": liar, "statements": statements}
    raise RuntimeError("no unique liar puzzle")  # pragma: no cover - 500 tries always suffice


def solve_liar(statements, doors=3):
    """All (safe door, liar) pairs that make exactly one statement false."""
    found = []
    for safe, liar in itertools.product(range(doors), range(len(statements))):
        ok = all(((door == safe) == claim) != (speaker == liar)
                 for speaker, (door, claim) in enumerate(statements))
        if ok:
            found.append((safe, liar))
    return found


def traitor_check(residents, accused):
    """``residents`` from floor data: each has ``traitor`` true for exactly one of them."""
    return bool(residents[accused].get("traitor"))

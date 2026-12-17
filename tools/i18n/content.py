"""Story/data content translation pipeline.

Game data (data/*.json) stores player-facing text as {"en": ..., "ru": ...} dicts.
This tool exports every such dict under a stable id and applies translations
from tools/i18n/content/<lang>.json back into the data files.

    python tools/i18n/content.py export   # refresh content/en.json (source snapshot)
    python tools/i18n/content.py check    # report missing/stale/placeholder problems
    python tools/i18n/content.py apply    # write translations into data/*.json

Policy since 0.11: English and Russian are required for every text (CORE). The other
12 languages are kept where a translation exists; the game falls back to English.
A translation is "stale" when the English source changed after it was written
(content/en.json snapshot differs from the live data): ``export`` drops stale
translations from the tables and the data, so an outdated text is never shown.
"""
import json
import os
import string
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = os.path.join(ROOT, "data")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "content")
FILES = ["world", "quests", "skills", "story_dialogues", "story_endings", "story_secrets", "story_routes",
         "characters", "tower/strata", "tower/floors", "tower/factions", "tower/rankers", "tower/timeline",
         "tower/secret_items", "tower/events", "tower/character_dialogues", "abilities/disciplines",
         "abilities/techniques", "abilities/fusions", "saga/world", "saga/characters", "saga/dialogues", "saga/quests"]
CORE = ["en", "ru"]
TARGETS = ["kk", "de", "fr", "es", "pt", "it", "pl", "tr", "zh", "ja", "ko", "ar"]


def _load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _dump(path, data, indent=2):
    # data/*.json use indent 2; the translation tables in content/ use indent 1
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=indent)
        fh.write("\n")


def _walk(node, path, out):
    if isinstance(node, dict):
        if isinstance(node.get("en"), str):
            out.append((path, node))
            return
        for key, value in node.items():
            _walk(value, f"{path}/{key}", out)
    elif isinstance(node, list):
        for i, value in enumerate(node):
            # Prefer a stable id over the list index when the element has one.
            ident = None
            if isinstance(value, dict):
                for k in ("dialogue_id", "id", "ending_id", "secret_id", "quest_id", "route_id"):
                    if isinstance(value.get(k), str):
                        ident = value[k]
                        break
            _walk(value, f"{path}/{ident if ident else i}", out)


def collect():
    """Return {file: (data, [(id, node), ...])}."""
    result = {}
    for name in FILES:
        path = os.path.join(DATA, f"{name}.json")
        if not os.path.exists(path):
            continue
        data = _load(path)
        out = []
        _walk(data, name, out)
        result[name] = (data, out)
    return result


def _fields(text):
    return {f for _, f, _, _ in string.Formatter().parse(text) if f}


def export():
    """Refresh the English snapshot; drop translations whose English source changed."""
    os.makedirs(OUT, exist_ok=True)
    snap_path = os.path.join(OUT, "en.json")
    old = _load(snap_path) if os.path.exists(snap_path) else {}
    collected = collect()
    snapshot = {ident: node["en"] for _, (_, nodes) in collected.items() for ident, node in nodes}
    stale = {ident for ident, text in snapshot.items() if ident in old and old[ident] != text}
    for lang in TARGETS:
        path = os.path.join(OUT, f"{lang}.json")
        table = _load(path) if os.path.exists(path) else {}
        # keep translations written into the data directly (e.g. by a migration script)
        for _name, (_data, nodes) in collected.items():
            for ident, node in nodes:
                if ident in stale and lang != "ru":
                    if node.get(lang) == table.get(ident):
                        node.pop(lang, None)
                    table.pop(ident, None)
                elif node.get(lang):
                    table[ident] = node[lang]
        table = {k: v for k, v in table.items() if k in snapshot}
        _dump(path, table, indent=1)
    for name, (data, _nodes) in collected.items():
        _dump(os.path.join(DATA, f"{name}.json"), data)
    _dump(snap_path, snapshot, indent=1)
    print(f"exported {len(snapshot)} strings, dropped {len(stale)} stale translation(s)")


def coverage():
    """{lang: share of texts translated} for the optional languages."""
    live = {ident for _, (_, nodes) in collect().items() for ident, _ in nodes}
    out = {}
    for lang in TARGETS:
        path = os.path.join(OUT, f"{lang}.json")
        table = _load(path) if os.path.exists(path) else {}
        out[lang] = round(len(live & set(table)) / max(1, len(live)), 3)
    return out


def check(verbose=True):
    live = {ident: node["en"] for _, (_, nodes) in collect().items() for ident, node in nodes}
    snap_path = os.path.join(OUT, "en.json")
    snapshot = _load(snap_path) if os.path.exists(snap_path) else {}
    problems = []
    for ident, text in live.items():
        if snapshot.get(ident) != text:
            problems.append(f"en: source changed or not exported: {ident}")
    nodes = {ident: node for _, (_, ns) in collect().items() for ident, node in ns}
    for ident, node in nodes.items():
        tr = node.get("ru")
        if not isinstance(tr, str) or not tr.strip():
            problems.append(f"ru: missing {ident}")
        elif _fields(tr) != _fields(node["en"]):
            problems.append(f"ru: placeholders differ {ident}")
    for lang in TARGETS:
        if lang in CORE:
            continue
        path = os.path.join(OUT, f"{lang}.json")
        if not os.path.exists(path):
            problems.append(f"{lang}: no content table")
            continue
        table = _load(path)
        for ident, text in live.items():
            tr = table.get(ident)
            if tr is None:
                continue  # optional language: falls back to English
            if not isinstance(tr, str) or not tr.strip():
                problems.append(f"{lang}: empty {ident}")
            elif _fields(tr) != _fields(text):
                problems.append(f"{lang}: placeholders differ {ident}")
        for ident in table:
            if ident not in live:
                problems.append(f"{lang}: unknown id {ident}")
    if verbose:
        for p in problems[:60]:
            print(p)
        print(f"{len(problems)} problem(s)")
    return problems


def apply():
    tables = {}
    for lang in TARGETS:
        path = os.path.join(OUT, f"{lang}.json")
        if os.path.exists(path):
            tables[lang] = _load(path)
    for name, (data, nodes) in collect().items():
        changed = False
        for ident, node in nodes:
            for lang, table in tables.items():
                tr = table.get(ident)
                if isinstance(tr, str) and tr.strip() and node.get(lang) != tr:
                    node[lang] = tr
                    changed = True
        if changed:
            _dump(os.path.join(DATA, f"{name}.json"), data)
            print(f"updated data/{name}.json")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd == "export":
        export()
    elif cmd == "apply":
        if check(verbose=False) and "--force" not in sys.argv:
            check()
            sys.exit("refusing to apply with problems (use --force to apply partial tables)")
        apply()
    else:
        sys.exit(1 if check() else 0)

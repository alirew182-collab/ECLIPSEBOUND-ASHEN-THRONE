"""Story/data content translation pipeline.

Game data (data/*.json) stores player-facing text as {"en": ..., "ru": ...} dicts.
This tool exports every such dict under a stable id and applies translations
from tools/i18n/content/<lang>.json back into the data files.

    python tools/i18n/content.py export   # refresh content/en.json (source snapshot)
    python tools/i18n/content.py check    # report missing/stale/placeholder problems
    python tools/i18n/content.py apply    # write translations into data/*.json

A translation is "stale" when the English source text changed after it was written
(content/en.json snapshot differs from the live data) - re-translate those ids.
"""
import json
import os
import string
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = os.path.join(ROOT, "data")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "content")
FILES = ["world", "quests", "skills", "story_dialogues", "story_endings", "story_secrets", "story_routes"]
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
        data = _load(os.path.join(DATA, f"{name}.json"))
        out = []
        _walk(data, name, out)
        result[name] = (data, out)
    return result


def _fields(text):
    return {f for _, f, _, _ in string.Formatter().parse(text) if f}


def export():
    os.makedirs(OUT, exist_ok=True)
    snapshot = {ident: node["en"] for _, (_, nodes) in collect().items() for ident, node in nodes}
    _dump(os.path.join(OUT, "en.json"), snapshot, indent=1)
    print(f"exported {len(snapshot)} strings")


def check(verbose=True):
    live = {ident: node["en"] for _, (_, nodes) in collect().items() for ident, node in nodes}
    snap_path = os.path.join(OUT, "en.json")
    snapshot = _load(snap_path) if os.path.exists(snap_path) else {}
    problems = []
    for ident, text in live.items():
        if snapshot.get(ident) != text:
            problems.append(f"en: source changed or not exported: {ident}")
    for lang in TARGETS:
        path = os.path.join(OUT, f"{lang}.json")
        if not os.path.exists(path):
            problems.append(f"{lang}: no content table")
            continue
        table = _load(path)
        for ident, text in live.items():
            tr = table.get(ident)
            if not isinstance(tr, str) or not tr.strip():
                problems.append(f"{lang}: missing {ident}")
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

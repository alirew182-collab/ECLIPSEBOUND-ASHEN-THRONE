"""Merge the UI string tables in tools/i18n/<lang>.json into localization/<lang>.json.

The source tables are the single place where UI strings are edited. The legacy
``ui`` group (no longer referenced by code) is dropped. Run with ``--check`` to
only validate (used by the test-suite): every language must have every English
key with the same ``{placeholders}``.

    python tools/i18n/merge.py          # merge + validate
    python tools/i18n/merge.py --check  # validate only
"""

import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, "tools", "i18n")
DST = os.path.join(ROOT, "localization")
LANGS = ["ru", "en", "kk", "de", "fr", "es", "pt", "it", "pl", "tr", "zh", "ja", "ko", "ar"]
PH = re.compile(r"\{(\w+)\}")


def flatten(d, prefix=""):
    out = {}
    for k, v in d.items():
        key = f"{prefix}.{k}" if prefix else k
        if isinstance(v, dict):
            out.update(flatten(v, key))
        else:
            out[key] = v
    return out


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def validate():
    errors = []
    en = flatten(load(os.path.join(SRC, "en.json")))
    for lang in LANGS:
        path = os.path.join(SRC, f"{lang}.json")
        if not os.path.exists(path):
            errors.append(f"{lang}: missing source table")
            continue
        table = flatten(load(path))
        for key, text in en.items():
            if key not in table:
                errors.append(f"{lang}: missing {key}")
                continue
            if set(PH.findall(text)) != set(PH.findall(str(table[key]))):
                errors.append(f"{lang}: placeholder mismatch in {key}")
            if lang != "en" and not str(table[key]).strip():
                errors.append(f"{lang}: empty {key}")
        for key in table:
            if key not in en:
                errors.append(f"{lang}: unknown key {key}")
    return errors


def _deep_update(dst, src):
    for key, value in src.items():
        if isinstance(value, dict) and isinstance(dst.get(key), dict):
            _deep_update(dst[key], value)
        else:
            dst[key] = value


def merge():
    for lang in LANGS:
        dst_path = os.path.join(DST, f"{lang}.json")
        data = load(dst_path) if os.path.exists(dst_path) else {}
        data.pop("ui", None)
        for group, values in load(os.path.join(SRC, f"{lang}.json")).items():
            # Deep-merge: keep existing keys in the group (e.g. legacy ending texts).
            existing = data.get(group)
            data[group] = {**existing, **values} if isinstance(existing, dict) else values
        legacy = os.path.join(SRC, "legacy", f"{lang}.json")
        if os.path.exists(legacy):
            # Hand-checked replacements for older machine-translated groups (classes, attributes...).
            _deep_update(data, load(legacy))
        with open(dst_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
            f.write("\n")


if __name__ == "__main__":
    problems = validate()
    for p in problems:
        print(p)
    if problems:
        sys.exit(1)
    if "--check" not in sys.argv:
        merge()
        print("merged", len(LANGS), "languages")

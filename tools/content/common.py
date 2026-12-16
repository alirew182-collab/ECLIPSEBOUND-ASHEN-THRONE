"""Shared helpers for the content builders in tools/content/ (they write data/*.json)."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def L(en, ru):
    """A text in the two required languages; the others fall back to English in the game."""
    return {"en": en, "ru": ru}


def write(rel_path, data):
    path = os.path.join(ROOT, "data", rel_path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)  # same layout as tools/i18n/content.py
        fh.write("\n")
    print("wrote", rel_path)

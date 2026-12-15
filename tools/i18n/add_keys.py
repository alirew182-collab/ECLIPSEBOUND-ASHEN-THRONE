"""Add UI keys to every source table in tools/i18n/<lang>.json, then run merge.py.

    python tools/i18n/add_keys.py keys.json    # {"group.key": {"en": ..., "ru": ..., ...}}
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LANGS = ["ru", "en", "kk", "de", "fr", "es", "pt", "it", "pl", "tr", "zh", "ja", "ko", "ar"]


def add(keys):
    for lang in LANGS:
        path = os.path.join(HERE, f"{lang}.json")
        with open(path, encoding="utf-8") as fh:
            table = json.load(fh)
        for dotted, texts in keys.items():
            node = table
            *parents, leaf = dotted.split(".")
            for part in parents:
                node = node.setdefault(part, {})
            node[leaf] = texts.get(lang) or texts["en"]
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(table, fh, ensure_ascii=False, indent=2)
            fh.write("\n")


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as fh:
        add(json.load(fh))

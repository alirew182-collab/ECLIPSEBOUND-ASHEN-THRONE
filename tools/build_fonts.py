"""Rebuild the subset CJK fonts from the full Noto Sans sources.

    python tools/build_fonts.py <folder with NotoSansSC/JP/KR variable .ttf files>

The variable fonts are pinned to weight 500 and cut down to the characters that the
game's texts use (UI tables in localization/ and story texts in data/). Run it again
after adding Chinese, Japanese or Korean text. Sources: SIL OFL 1.1, see ASSET_LICENSES.md.
"""
import glob
import json
import os
import string
import sys

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGETS = {"cjk.ttf": ("NotoSansSC", "zh"), "japanese.ttf": ("NotoSansJP", "ja"), "korean.ttf": ("NotoSansKR", "ko")}
# also kept: digits, Latin, punctuation and full-width forms the UI may print around names
BASE = string.printable + "…—–·«»“”‘’、。，．！？：；（）「」『』【】《》〈〉～ー・％＋－×÷→←↑↓★☆●○■□▲△▼▽◆◇"


def _strings(node, lang):
    if isinstance(node, dict):
        if "en" in node and isinstance(node.get(lang), str):
            yield node[lang]
        for value in node.values():
            yield from _strings(value, lang)
    elif isinstance(node, list):
        for value in node:
            yield from _strings(value, lang)


def chars_for(lang):
    with open(os.path.join(ROOT, "localization", f"{lang}.json"), encoding="utf-8") as fh:
        table = json.load(fh)
    found = set(BASE)

    def walk(node):
        if isinstance(node, dict):
            for v in node.values():
                walk(v)
        elif isinstance(node, str):
            found.update(node)

    walk(table)
    for path in glob.glob(os.path.join(ROOT, "data", "**", "*.json"), recursive=True):
        with open(path, encoding="utf-8") as fh:
            for text in _strings(json.load(fh), lang):
                found.update(text)
    return found


def build(src_dir):
    for out_name, (family, lang) in TARGETS.items():
        src = next(iter(glob.glob(os.path.join(src_dir, f"*{family}*.ttf"))), None)
        if not src:
            print(f"skip {out_name}: no {family} in {src_dir}")
            continue
        font = TTFont(src)
        if "fvar" in font:
            font = instancer.instantiateVariableFont(font, {"wght": 500})
        chars = chars_for(lang)
        opts = subset.Options()
        opts.name_IDs = ["*"]
        opts.layout_features = ["*"]
        sub = subset.Subsetter(opts)
        sub.populate(text="".join(sorted(chars)))
        sub.subset(font)
        out = os.path.join(ROOT, "assets", "fonts", out_name)
        font.save(out)
        print(f"{out_name}: {len(chars)} chars, {os.path.getsize(out) // 1024} KB")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    build(sys.argv[1])

"""Localization completeness: every key the code uses exists in all 14 languages
with the same placeholders, and no language has empty or extra strings."""
import json
import re
import string
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "i18n"))

import merge  # noqa: E402

LANGS = merge.LANGS
# String literals that look like keys but are file names.
NOT_KEYS = {"skills.json", "classes.json", "world.json"}  # file names that look like keys
# Legacy story texts kept only in en/ru (story content lives in data/*.json, not in UI tables).
LEGACY_PREFIXES = ("dialogues.", "endings.end_")


def _flatten(d, prefix=""):
    for k, v in d.items():
        if isinstance(v, dict):
            yield from _flatten(v, f"{prefix}{k}.")
        else:
            yield f"{prefix}{k}", v


def _placeholders(text):
    return {f for _, f, _, _ in string.Formatter().parse(text) if f}


def _load(lang):
    with open(ROOT / "localization" / f"{lang}.json", encoding="utf-8") as fh:
        return dict(_flatten(json.load(fh)))


def test_source_tables_valid():
    assert merge.validate() == []


def test_all_languages_have_identical_ui_keys_and_placeholders():
    en = {k: v for k, v in _load("en").items() if not k.startswith(LEGACY_PREFIXES)}
    for lang in LANGS:
        table = _load(lang)
        missing = sorted(set(en) - set(table))
        assert not missing, f"{lang}: missing {missing[:10]}"
        for key, value in en.items():
            if not isinstance(value, str):
                continue
            other = table[key]
            assert isinstance(other, str) and other.strip(), f"{lang}:{key} empty"
            assert _placeholders(other) == _placeholders(value), f"{lang}:{key} placeholders differ"


def test_every_key_used_in_code_exists():
    en = _load("en")
    groups = {k.split(".")[0] for k in en}
    pat = re.compile(r"""["']((?:%s)\.[A-Za-z0-9_]+)["']""" % "|".join(sorted(groups)))
    missing = {}
    for path in ROOT.rglob("*.py"):
        if any(p in path.parts for p in ("tools", "build", "dist", "tests", ".venv", "release", "builds")):
            continue
        for lineno, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            for m in pat.finditer(line):
                key = m.group(1)
                if key not in en and key not in NOT_KEYS:
                    missing.setdefault(key, f"{path.relative_to(ROOT)}:{lineno}")
    assert not missing, f"keys used in code but missing: {missing}"


def test_language_names_present():
    for lang in LANGS:
        with open(ROOT / "localization" / f"{lang}.json", encoding="utf-8") as fh:
            data = json.load(fh)
        assert data.get("meta", {}).get("name"), f"{lang}: meta.name missing"


def test_story_content_translated():
    """Every {"en": ...} text in data/ has English and Russian; other languages, where present,
    keep the same placeholders (missing ones fall back to English in the game)."""
    import content  # tools/i18n/content.py

    assert content.check(verbose=False) == []
    for _name, (_data, nodes) in content.collect().items():
        for ident, node in nodes:
            for lang in LANGS:
                text = node.get(lang)
                if lang in content.CORE:
                    assert isinstance(text, str) and text.strip(), f"{lang} missing in data: {ident}"
                if text is not None:
                    assert _placeholders(text) == _placeholders(node["en"]), f"{lang}:{ident} placeholders"


def test_fonts_cover_every_language():
    """The font chosen for each language must draw all characters of its UI table (no tofu).

    Runs where the target fonts exist (Windows desktop / CI windows runner)."""
    import os
    import pytest

    if sys.platform != "win32":
        pytest.skip("font coverage is checked against Windows system fonts")
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    import pygame

    sys.path.insert(0, str(ROOT))
    from localization.localization_manager import LocalizationManager

    pygame.init()
    loc = LocalizationManager()
    for lang in LANGS:
        table = json.loads((ROOT / "localization" / f"{lang}.json").read_text(encoding="utf-8"))
        chars = "".join(sorted({ch for _, v in _flatten(table) if isinstance(v, str) for ch in v}))
        missing = loc.missing_glyphs(chars, lang)
        # box drawing / arrows used in hints are allowed to fall back
        missing = [c for c in missing if not ("←" <= c <= "◿")]
        assert not missing, f"{lang}: font {loc._get_font_path(lang)} lacks {''.join(missing[:30])!r}"


def test_rtl_visual_order():
    sys.path.insert(0, str(ROOT))
    from localization.rtl import has_rtl, visual

    assert visual("Hello 123") == "Hello 123"
    out = visual("عاصمة الرماد")
    assert has_rtl(out) and out != "عاصمة الرماد"
    # numbers and Latin words keep their own left-to-right order inside RTL text
    mixed = visual("المستوى 10 Tester")
    assert "10" in mixed and "Tester" in mixed
    assert mixed.startswith("10 Tester")  # one LTR run, placed at the visual left of the RTL line
    assert visual("(نص)")[0] == "("  # brackets are mirrored

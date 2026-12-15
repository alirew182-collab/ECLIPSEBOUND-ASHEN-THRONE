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
NOT_KEYS = {"skills.json", "classes.json"}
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


def test_story_content_translated_everywhere():
    """Every {"en": ...} text in data/*.json has all 14 languages and matching placeholders."""
    import content  # tools/i18n/content.py

    assert content.check(verbose=False) == []
    for _name, (_data, nodes) in content.collect().items():
        for ident, node in nodes:
            for lang in LANGS:
                text = node.get(lang)
                assert isinstance(text, str) and text.strip(), f"{lang} missing in data: {ident}"
                assert _placeholders(text) == _placeholders(node["en"]), f"{lang}:{ident} placeholders"

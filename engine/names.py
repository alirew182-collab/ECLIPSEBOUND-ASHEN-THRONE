"""Hero name validation shared by character creation, saves and tests.

Any script is allowed (Cyrillic, Kazakh, CJK, Arabic, accented Latin ...). The name is
NFC-normalised, inner whitespace is collapsed, and only letters, combining marks, digits,
spaces and a few joining characters (- ' . _) are accepted.
"""
import unicodedata

MAX_NAME = 16
ALLOWED_PUNCT = set("-'._ ’")


def normalize_name(raw):
    text = unicodedata.normalize("NFC", raw or "")
    return " ".join(text.split())


def name_error(raw):
    """Return ``None`` if the name is valid, otherwise ``(i18n_key, format_kwargs)``."""
    name = normalize_name(raw)
    if not name:
        return "create.error_empty", {}
    if len(name) > MAX_NAME:
        return "create.error_long", {"max": MAX_NAME}
    for ch in name:
        cat = unicodedata.category(ch)
        if cat[0] in ("L", "M", "N") or ch in ALLOWED_PUNCT:
            continue
        return "create.error_chars", {}
    if not any(unicodedata.category(ch)[0] == "L" for ch in name):
        return "create.error_chars", {}
    return None


def accept_char(ch):
    """Filter for typed characters (keeps IME/compose input, drops control/emoji/symbols)."""
    cat = unicodedata.category(ch)
    return cat[0] in ("L", "M", "N") or ch in ALLOWED_PUNCT

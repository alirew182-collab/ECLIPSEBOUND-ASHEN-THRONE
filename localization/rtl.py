"""Right-to-left text for pygame.

SDL_ttf (as bundled with pygame 2.6) shapes Arabic left-to-right, which mirrors words and
letters. ``visual()`` converts one logical line into display order: letters are joined with
``arabic_reshaper`` (MIT, pure Python) and runs are reordered with a small bidi algorithm
(RTL base direction; Latin words and numbers keep their own order; brackets are mirrored).
"""
try:
    import arabic_reshaper
    _reshaper = arabic_reshaper.ArabicReshaper(configuration={"delete_harakat": False})
except ImportError:  # the game still runs; Arabic is then drawn unjoined
    _reshaper = None

_MIRROR = str.maketrans("()[]{}<>«»", ")(][}{><»«")


def _is_rtl_char(ch):
    o = ord(ch)
    return (0x0590 <= o <= 0x08FF) or (0xFB1D <= o <= 0xFDFF) or (0xFE70 <= o <= 0xFEFF)


def _is_ltr_char(ch):
    return ch.isalnum() and not _is_rtl_char(ch)


def has_rtl(text):
    return any(_is_rtl_char(ch) for ch in text)


def visual(text):
    """Display-order version of one line of (possibly mixed) RTL text."""
    if not text or not has_rtl(text):
        return text
    shaped = _reshaper.reshape(text) if _reshaper else text
    # split into runs: 'R', 'L' or 'N' (neutral)
    runs = []
    for ch in shaped:
        kind = "R" if _is_rtl_char(ch) else "L" if _is_ltr_char(ch) else "N"
        if runs and runs[-1][0] == kind:
            runs[-1][1].append(ch)
        else:
            runs.append([kind, [ch]])
    # resolve neutrals: between two L runs -> L, otherwise R (paragraph direction)
    for i, run in enumerate(runs):
        if run[0] == "N":
            prev_kind = runs[i - 1][0] if i > 0 else "R"
            next_kind = runs[i + 1][0] if i + 1 < len(runs) else "R"
            run[0] = "L" if prev_kind == next_kind == "L" else "R"
    # merge neighbours of the same direction
    merged = []
    for kind, chars in runs:
        if merged and merged[-1][0] == kind:
            merged[-1][1].extend(chars)
        else:
            merged.append([kind, list(chars)])
    out = []
    for kind, chars in reversed(merged):
        segment = "".join(chars)
        out.append(segment[::-1].translate(_MIRROR) if kind == "R" else segment)
    return "".join(out)

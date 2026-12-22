"""Acceptance check for a translation of the saga: python tools/book/check_translation.py en [nums]

For every chapter that exists in ru/ it checks the translated file: present, heading "## Chapter N. ",
no Cyrillic left, not shorter than the Russian (a summary instead of a translation), the "# Epilogue" part
line where the Russian has one, every Memory line (*italic paragraph*) kept, and a finished last line.
Prints one line per problem; with no chapter numbers also prints totals. Exit code 1 on any problem.
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SAGA = os.path.join(ROOT, "books", "eclipsebound-saga")
HEAD = {"en": "## Chapter {n}. "}
PART = {"en": {"# Эпилог": "# Epilogue"}}
MIN_RATIO = 1.05  # English runs ~1.2x the Russian word count; under 1.05 means text was dropped


def words(text):
    return len(text.split())


def check(lang, n):
    ru_path = os.path.join(SAGA, "ru", f"ch{n:03d}.md")
    path = os.path.join(SAGA, lang, f"ch{n:03d}.md")
    if not os.path.exists(path):
        return ["нет файла"], 0
    ru = open(ru_path, encoding="utf-8").read()
    text = open(path, encoding="utf-8").read()
    out = []
    if not any(line.startswith(HEAD[lang].format(n=n)) for line in text.splitlines()):
        out.append(f"нет заголовка «{HEAD[lang].format(n=n)}…»")
    cyr = re.findall(r"[А-Яа-яЁё]+", text)
    if cyr:
        out.append(f"осталась кириллица ×{len(cyr)}: {' '.join(cyr[:5])}")
    ratio = words(text) / max(1, words(ru))
    if ratio < MIN_RATIO:
        out.append(f"короче оригинала: {words(text)} слов против {words(ru)} (×{ratio:.2f}) — сокращено?")
    paras = lambda t: len([q for q in t.split("\n\n") if q.strip()])  # noqa: E731
    if paras(text) < paras(ru) * 0.95:
        out.append(f"абзацев {paras(text)}, в оригинале {paras(ru)} — пропущены?")
    if lang == "en":
        ws = re.findall(r"[A-Za-z']+", text.lower())
        share = sum(w in ("the", "a", "an") for w in ws) / max(1, len(ws))
        if share < 0.075:  # healthy chapters run 8.5-12 %; broken "telegraph" English drops to 2-7 %
            out.append(f"ломаный английский: артиклей {share:.1%} (норма от 8 %)")
        if re.search(r"\bCain\b", text):
            out.append("«Cain» вместо Kain")
    for src, dst in PART.get(lang, {}).items():
        if src in ru and dst not in text:
            out.append(f"нет строки «{dst}»")
    ru_mem = sum(1 for p in ru.split("\n\n") if p.strip().startswith("*") and not p.strip().startswith("**"))
    mem = sum(1 for p in text.split("\n\n") if p.strip().startswith("*") and not p.strip().startswith("**"))
    if mem < ru_mem:
        out.append(f"строк Памяти (*курсив*) {mem}, в оригинале {ru_mem}")
    last = text.rstrip()[-1:] if text.strip() else ""
    if last not in '.!?…"”’*)':
        out.append(f"обрыв в конце: «{text.rstrip()[-40:]}»")
    return out, words(text)


def main():
    lang = sys.argv[1] if len(sys.argv) > 1 else "en"
    nums = [int(a) for a in sys.argv[2:]]
    every = sorted(int(os.path.basename(p)[2:5]) for p in glob.glob(os.path.join(SAGA, "ru", "ch*.md")))
    bad, total, missing = 0, 0, []
    for n in nums or every:
        problems, w = check(lang, n)
        total += w
        if problems == ["нет файла"] and not nums:
            missing.append(n)
            continue
        for p in problems:
            print(f"{lang}/ch{n:03d}.md: {p}")
            bad += 1
    if not nums:
        print(f"{lang}: глав {len(every) - len(missing)}/{len(every)}, слов {total}, брак {bad}, нет: {missing}")
    return 1 if bad or (missing and not nums) else 0


if __name__ == "__main__":
    sys.exit(main())

"""Acceptance check for the saga chapters: length, heading, banned clichés, repeated paragraphs.

    python tools/book/check_chapters.py            # every chapter
    python tools/book/check_chapters.py 87 96      # only these
Exit code 1 if any chapter fails.
"""
import collections
import pathlib
import re
import sys

RU = pathlib.Path(__file__).resolve().parents[2] / "books" / "eclipsebound-saga" / "ru"
MIN_WORDS = 3000
OLD_NORM = (2700, 39)  # chapters 1-39 were written to the first norm of 2 700 words
BANNED = ["в мире, где", "судьба ждёт", "гобелен", "замедленной съёмке", "сердце пропустило",
          "словно время остановилось", "пронзил", "волна эмоций", "мурашки"]


def check(path):
    text = path.read_text(encoding="utf-8")
    problems = []
    words = len(text.split())
    num = int(path.stem[2:])
    floor = OLD_NORM[0] if num <= OLD_NORM[1] else MIN_WORDS
    if words < floor:
        problems.append(f"мало слов: {words} < {floor}")
    if not re.search(rf"^## Глава {num}\. \S", text, re.M):
        problems.append(f"нет заголовка «## Глава {num}. …»")
    low = text.lower()
    for b in BANNED:
        n = low.count(b)
        if n:
            problems.append(f"штамп «{b}» ×{n}")
    paras = [p.strip() for p in text.split("\n\n") if len(p.strip()) > 60 and not p.strip().startswith("*")]  # Memory lines may repeat on purpose
    dup = [p for p, c in collections.Counter(paras).items() if c > 1]
    if dup:
        problems.append(f"повтор абзаца ×{len(dup)}: «{dup[0][:50]}…»")
    if not text.rstrip().endswith((".", "»", "!", "?", "…", "*")):
        problems.append("обрыв в конце (глава не закончена)")
    return words, problems


def main(argv):
    wanted = {int(a) for a in argv}
    files = sorted(RU.glob("ch*.md"))
    bad = 0
    total = 0
    for f in files:
        if wanted and int(f.stem[2:]) not in wanted:
            continue
        words, problems = check(f)
        total += words
        if problems:
            bad += 1
            print(f"{f.name}: " + "; ".join(problems))
    missing = sorted(set(range(1, 116)) - {int(f.stem[2:]) for f in files})
    if not wanted:
        print(f"глав: {len(files)}, слов: {total}, ≈страниц: {total // 275}, брак: {bad}, нет файлов: {missing}")
    return 1 if bad or (missing and not wanted) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

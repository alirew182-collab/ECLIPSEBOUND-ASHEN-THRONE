# Eclipsebound — the novella / новелла

![cover](dist/cover-en.jpg)

**EN.** *Eclipse: The Ashen Throne — Kairen's Seventh Cycle.* The full story of the game as a novella: one hunter,
seven cycles, six wrong endings and the True Ending on the hundredth floor of the Tower. Everything the hero
does can be done in the game, so the book doubles as a walkthrough; an appendix lists the steps.

**RU.** *Затмение: Пепельный трон — Седьмой цикл Кайрена.* Полный сюжет игры в форме новеллы: охотник, семь
циклов, шесть неверных концов и истинная концовка на сотом этаже Башни. Всё, что делает герой, можно сделать в
игре, поэтому книга работает и как прохождение; в приложении — шаги списком.

## Download / Скачать

| Language / Язык | EPUB | FB2 |
|---|---|---|
| Русский (оригинал) | [eclipsebound-novella-ru.epub](dist/eclipsebound-novella-ru.epub) | [eclipsebound-novella-ru.fb2](dist/eclipsebound-novella-ru.fb2) |
| English | [eclipsebound-novella-en.epub](dist/eclipsebound-novella-en.epub) | [eclipsebound-novella-en.fb2](dist/eclipsebound-novella-en.fb2) |

EPUB opens in Apple Books, Google Play Books, Calibre, KOReader, most e-readers. FB2 opens in FBReader, ReadEra,
PocketBook, Calibre. / EPUB открывается в Apple Books, Google Play Книгах, Calibre, KOReader и большинстве
читалок; FB2 — в FBReader, ReadEra, PocketBook, Calibre.

## Contents / Содержание

| | EN | RU |
|---|---|---|
| About the book, notes for narration | [00_intro](en/00_intro.md) | [00_intro](ru/00_intro.md) |
| Prologue, Part One: the first cycle (ch. 1–6) | [01](en/01_part1_first_cycle.md) | [01](ru/01_part1_first_cycle.md) |
| Part Two: five endings (ch. 7–11) | [02](en/02_part2_five_endings.md) | [02](ru/02_part2_five_endings.md) |
| Part Three: the seventh cycle, floors 1–60 (ch. 12–17) | [03](en/03_part3_seventh_cycle_a.md) | [03](ru/03_part3_seventh_cycle_a.md) |
| Part Three: floors 61–100, the Knot, the Oracle (ch. 18–23) | [04](en/04_part3_seventh_cycle_b.md) | [04](ru/04_part3_seventh_cycle_b.md) |
| Epilogue | [05](en/05_epilogue.md) | [05](ru/05_epilogue.md) |
| Appendix: the road to the True Ending | [06](en/06_guide.md) | [06](ru/06_guide.md) |

About 11 400 words in Russian, 13 700 in English (23 chapters, epilogue, appendix).

## Build / Сборка

```
python tools/book/build_book.py --check
```

Rebuilds every EPUB and FB2 from the Markdown sources and checks that every XML part is well-formed. The cover is
drawn from the game's own art.

## Status / Состояние

- Russian is the original; English is a full translation by the same author. Other languages are not done yet.
- The texts are written to be read aloud (narration notes in `00_intro`), for a future audiobook.
- The game's art on the cover was generated locally with Animagine XL 4.0 (see `ASSET_LICENSES.md`).

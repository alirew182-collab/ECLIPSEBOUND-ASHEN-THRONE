# How to translate a chapter into English (brief for translators)

Source: `ru/chNNN.md`. Target: `en/chNNN.md` (same number). Names and terms: `GLOSSARY_EN.md`, exactly.

1. Translate EVERYTHING, paragraph by paragraph. Never summarise, merge, skip or shorten. Same number of
   paragraphs, same scenes, same order. English is normally ~1.2x the Russian word count.
2. Literary British-neutral English, past tense, third person, as a published fantasy novel. Keep the
   author's short sentences and dry tone; no added adjectives, no clichés ("tapestry", "a testament to",
   "in a world where", "sent shivers", "time seemed to stop").
3. Russian dialogue dashes become normal English quotation marks: — Иди, — сказал он. -> "Go," he said.
4. Keep markdown: `## Глава N. Название` -> `## Chapter N. Title`; `# Часть …` -> `# Part …`;
   `# Эпилог` -> `# Epilogue`; *italic* Memory lines stay italic, one paragraph each, second person
   ("You never asked her to teach you."); `***` scene breaks stay; `**Конец**` -> `**The End**`.
5. Write the file in UTF-8. Translate one chapter at a time: read it, write the English file, go on.
6. After each chapter run `python C:/Users/memch/dark_fantasy_rpg/tools/book/check_translation.py en N`
   and fix everything it prints until it prints nothing.

# STORY_TEST_REPORT.md — Проверка сюжета и систем

Дата: 2026-12-16. Отчёт пишет `tools/content/build_docs.py --tests`: он сам запускает тесты и вставляет их вывод.

## pytest

```
320 passed in 2.39s
```

Что проверяется (tests/test_tower.py и tests/test_gameplay.py):

- 100 этажей: каждый создаётся, сразу не завершается и имеет задачу; ссылки на события и наставников существуют;
- каждый вид испытания проходится правильным решением и наказывает ошибку (руны, лжец, предатель, пароль, испытание, страж с переговорами, тёмный этаж, метки);
- головоломки однозначны (загадка лжеца — 200 зёрен);
- мини-игры: бездействие даёт низкий счёт без бонуса, правильная игра — высокий;
- мастерство: предел практики (4) и тренировки (6), адаптация и скрытое свойство; слияние и отдача;
- отношения: уход ревнивой героини, две жены, дом на троих, раскрытие скрытых отношений;
- ранги, контракты, события мира, реликвии между циклами, миграция старых сохранений;
- граф диалогов: все переходы ведут в существующие диалоги, все говорящие известны;
- истинная концовка закрыта без шести концовок и без Узла;
- (tests/test_numbers.py) Печать на каждом 10-м этаже и её условия (пощада стража, мало попаданий); десять Чисел вместе открывают все 12 классов, Число I даёт воину заклинания мага и переживает сохранение; Число X требует девяти остальных; пять способов слияния с их условиями; у рецептов нет общих частей; дары, испытание дня (одно на день, серия, награда один раз), звёзды, достижения, бесконечная лестница (40 этажей создаются и не завершаются сами), старые сохранения без новых полей.

## Самопроверка игры (`python main.py --selftest`, без окна)

```
PASS boot + language select — language=en
PASS character creation — Tester Knight lvl 1
PASS movement + actions — moved 190px, jumped and landed
PASS dialogue + quest — active quests: ['q_forest']
PASS shop — gold 150 -> 115
PASS travel + kill — kills=1 xp=98 gold=117
PASS real-time combat — damage dealt 109, player hp 190->205
PASS all menu screens — inventory, character_screen, skill_tree, quest_log, world_map, secret_journal, pause, settings, journal paths
PASS level up + skills + attributes — level 18, hotbar ['knight_shield_bash', 'knight_holy_charge']
PASS save / load — slot 1 round-trip ok (Tester, lvl 18)
PASS boss fight — phase reached 2, flags ok=True
PASS tower floor — floors [1]
PASS tower systems — energy score 99, master, arts, codex, tower map, daily (no_skills), endless 101
PASS final boss + ending + NG+ — ending=end_good, ng+ cycle 2
PASS languages — ru, zh, ja, ko, ar, kk, en
PASS quit to menu — saves: [0, 1]
16/16 steps passed; missing translation keys: 0
```

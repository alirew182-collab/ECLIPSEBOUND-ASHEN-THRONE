"""Design documents generated from the game data, so every count in them is the real one.

    python tools/content/build_docs.py            # writes the docs into the project root
    python tools/content/build_docs.py --tests    # also runs pytest and the self-test for STORY_TEST_REPORT.md

Written in Russian (the project's design language); names are given as ru / en.
"""
import collections
import datetime
import json
import os
import re
import subprocess
import sys

from common import ROOT

sys.path.insert(0, ROOT)


def load(rel):
    with open(os.path.join(ROOT, "data", rel), encoding="utf-8") as fh:
        return json.load(fh)


def ru(node, default="—"):
    if isinstance(node, dict):
        return node.get("ru") or node.get("en") or default
    return node if node else default


def both(node):
    if isinstance(node, dict) and node.get("en") and node.get("ru") and node["en"] != node["ru"]:
        return f"{node['ru']} / {node['en']}"
    return ru(node)


def write(name, lines):
    with open(os.path.join(ROOT, name), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines).rstrip() + "\n")
    print("wrote", name)


HEADER = "> Документ собран из данных игры скриптом `tools/content/build_docs.py`. Цифры посчитаны по файлам, а не вписаны вручную."

KIND_RU = {"waves": "волны", "survive": "выживание", "sigils": "поиск меток", "rune_order": "порядок рун",
           "liar": "загадка лжеца", "trial": "испытание наставника", "duel": "дуэль с защитой", "traitor": "найти предателя",
           "dark": "тёмный этаж", "haven": "поселение", "guardian": "страж яруса"}
TYPE_RU = {"combat": "бой", "logic": "логика", "social": "социальный", "survival": "выживание", "mastery": "мастерство",
           "exploration": "исследование", "hidden": "скрытый"}


# ---------------------------------------------------------------- tower
def tower_doc():
    floors = load("tower/floors.json")["floors"]
    strata = load("tower/strata.json")
    strata = strata.get("strata", strata)
    kinds = collections.Counter(f["kind"] for f in floors)
    types = collections.Counter(f.get("type") for f in floors)
    secrets = [f for f in floors if f.get("secret")]
    out = ["# TOWER_STRUCTURE.md — Башня Испытаний", "", HEADER, "",
           f"**Этажей:** {len(floors)} · **ярусов:** {len(strata)} · **этажей с секретом:** {len(secrets)}", "",
           "Ни один этаж не проходится только убийством всех врагов: у волн есть правило (без зелий, без техник, "
           "без рывков, только техники, не попадаться), остальные этажи решаются чтением, разговором, мини-игрой "
           "или выживанием. Первый этаж — обучающий.", "",
           "## Виды испытаний", "", "| Вид | Этажей |", "|---|---|"]
    out += [f"| {KIND_RU.get(k, k)} (`{k}`) | {n} |" for k, n in kinds.most_common()]
    out += ["", "## Типы этажей", "", "| Тип | Этажей |", "|---|---|"]
    out += [f"| {TYPE_RU.get(k, k)} | {n} |" for k, n in types.most_common()]
    out += ["", "## Ярусы", ""]
    for s in strata:
        out += [f"### {s['first']}–{s['last']}. {both(s['name'])}", "", ru(s.get("description"), ""), "",
                f"Враги: {', '.join(s.get('enemies', []))}." + (" Скрыт до прихода." if s.get("hidden_until_reached") else ""), ""]
        out += ["| Этаж | Название | Испытание | Наставники | Событие | Секрет |", "|---|---|---|---|---|---|"]
        for f in floors:
            if s["first"] <= f["floor"] <= s["last"]:
                rule = f.get("params", {}).get("rule")
                kind = KIND_RU.get(f["kind"], f["kind"]) + (f": {rule}" if rule else "")
                sec = f["secret"]["type"] if f.get("secret") else ""
                ev = ", ".join(x for x in (f.get("event"), f.get("after"), f.get("memory")) if x)
                out.append(f"| {f['floor']} | {ru(f['name'])} | {kind} | {', '.join(f.get('masters', []))} | {ev} | {sec} |")
        out.append("")
    out += ["## Карта, испытание дня, дары и бесконечная лестница", "",
            "- **Карта Башни** (вход в Башню): путешествие на любой пройденный этаж и следующий; звёзды (до 3 за этаж: "
            "пройден, без ошибок, секрет или норматив времени), найденные Печати, рекорды.",
            "- **Испытание дня**: один этаж в день, одинаковый для всех в этот день, с правилом и лимитом времени; "
            "первое прохождение за день даёт золото и славу, дни подряд образуют серию.",
            "- **Дары Башни**: после верного пароля в поселении выбираешь один дар из трёх; дары складываются и "
            "действуют до конца цикла (15 даров).",
            "- **Бесконечная лестница**: после 100-го этажа — этажи 101+ из зерна, сложность растёт, рекорд глубины "
            "хранится; каждый 10-й этаж даёт дар.", "",
            "## Секреты этажей", "", "Секрет не объявляется: условие узнают из надписей, слухов и наставников. "
            "На каждом 10-м этаже лежит Печать яруса.", "",
            "| Этаж | Условие | Награда |", "|---|---|---|"]
    out += [f"| {f['floor']} | {f['secret']['type']} | {f['secret'].get('relic', '')} |" for f in secrets]
    write("TOWER_STRUCTURE.md", out)
    return len(floors), kinds, len(secrets)


# ---------------------------------------------------------------- abilities and masters
def abilities_docs():
    disc = load("abilities/disciplines.json")
    disc = disc.get("disciplines", disc)
    techs = load("abilities/techniques.json")
    techs = techs.get("techniques", techs)
    fusions = load("abilities/fusions.json")
    fusions = fusions.get("fusions", fusions)
    out = ["# ABILITY_SYSTEM.md — Техники, мастерство и слияния", "", HEADER, "",
           f"**Дисциплин:** {len(disc)} · **техник:** {len(techs)} · **рецептов слияния:** {len(fusions)} "
           f"(скрытых: {sum(1 for f in fusions.values() if f.get('hidden'))})", "",
           "Классов нет: герой учит техники у наставников, находит их в реликвиях и получает слиянием. "
           "Старые классовые умения остались и относятся к дисциплинам.", "",
           "## Девять ступеней мастерства", "",
           "| Ступень | Как её получить |", "|---|---|",
           "| 1–4 | Применение в бою (не больше 15 очков за бой) |",
           "| 5–6 | Упражнения наставника (мини-игры) |",
           "| 7 Личная адаптация | Скрытый бонус упражнения на 6-й ступени — открывает скрытое свойство |",
           "| 8 Эволюция | Условие техники (поле `evolve.condition`) |",
           "| 9 Уникальная форма | Условие `unique.condition`, часто только в следующих циклах |", "",
           "## Дисциплины", "", "| Дисциплина | Противоположна |", "|---|---|"]
    out += [f"| {both(d['name'])} | {', '.join(d.get('opposes', [])) or '—'} |" for d in disc.values()]
    out += ["", "## Техники", ""]
    for tid, t in techs.items():
        ev = t.get("evolve") or {}
        out += [f"### {both(t['name'])} (`{tid}`)", "",
                f"- Ранг: {t.get('rank', '—')} · тип: {t.get('type', '—')} · дисциплина: {t.get('discipline')} · ярус {t.get('tier', '—')}",
                f"- Источник: {t.get('source', '—')}; как выучить: {ru((t.get('learn') or {}).get('how'), (t.get('learn') or {}).get('minigame', '—'))}",
                f"- Требования: {', '.join(t.get('requires', [])) or 'нет'}",
                f"- Совместима: {', '.join(t.get('compatible', [])) or '—'}; несовместима: {', '.join(t.get('incompatible', [])) or '—'}",
                f"- Скрытое свойство: {ru(t.get('hidden'))}",
                f"- Эволюция: {ru(ev.get('name'))} — условие `{ev.get('condition', '—')}`",
                f"- Ветви: {', '.join(t.get('branches', [])) or '—'}", "", ru(t.get("description"), ""), ""]
    methods = collections.Counter(f.get("method", "pair") for f in fusions.values())
    out += ["## Слияния", "",
            "Пять способов: **пара** (две техники, 4-я ступень), **сплетение** (три техники, 5-я), **ковка Печатью** "
            "(две техники на 5-й + Печать яруса: так получаются Числа), **резонанс** (две адаптированные техники, 7-я, и "
            "доверие наставника), **эхо** (техника из прошлого цикла + нынешняя). Несовместимая пара бьёт по герою: "
            "−30 мастерства каждой технике и −20% здоровья.", "",
            "Рецептов по способам: " + ", ".join(f"{k} — {n}" for k, n in methods.most_common()) + ".", "",
            "| Способ | Части | Результат | Катализатор / условие | Скрыт | Упражнение |", "|---|---|---|---|---|---|"]
    for f in fusions.values():
        mg = f.get("minigame", {})
        extra = ", ".join(x for x in (f.get("catalyst"), f.get("requires"), f.get("echo") and f"эхо: {f['echo']}") if x)
        out.append(f"| {f.get('method', 'pair')} | {' + '.join(f['parts'])} | {f['result']} | {extra or '—'} | "
                   f"{'да' if f.get('hidden') else 'нет'} | {mg.get('minigame')} {mg.get('variant') or ''} ≥ {mg.get('threshold', 70)} |")
    out += ["", "## Числа", "", "Десять Чисел куются с Печатями ярусов (Печать лежит на каждом 10-м этаже за скрытым "
            "условием). Каждое Число открывает дерево умений другого класса: мечник с Числом I учит заклинания Мага за "
            "очки умений. Число X требует девять остальных.", "", "| Число | Части | Печать | Открывает классы |", "|---|---|---|---|"]
    for i in range(1, 11):
        tdata = techs.get(f"number_{i}", {})
        rec = fusions.get(f"f_number_{i}", {})
        out.append(f"| {both(tdata.get('name'))} | {' + '.join(rec.get('parts', []))} | {rec.get('catalyst')} | "
                   f"{', '.join(tdata.get('grants_classes', []))} |")
    write("ABILITY_SYSTEM.md", out)

    chars = load("characters.json")
    chars = chars.get("characters", chars)
    masters = {c: d for c, d in chars.items() if d.get("master")}
    floors = load("tower/floors.json")["floors"]
    where = {m: f["floor"] for f in floors for m in f.get("masters", [])}
    out = ["# MASTERS_AND_TRAINING.md — Наставники и тренировки", "", HEADER, "",
           f"**Наставников:** {len(masters)} · **мини-игр:** 6 (у каждой есть варианты и скрытый бонус)", "",
           "## Мини-игры", "",
           "| Мини-игра | Суть | Варианты | Управление |", "|---|---|---|---|",
           "| energy_hold | держать уровень энергии в плывущей полосе | heat, twin | Пробел / удержание экрана |",
           "| sword_rhythm | бить по направлению метки на черте | feint, mirror | стрелки / касание стороны |",
           "| reaction_dodge | уходить с дорожки до удара | shadow | ←/→ / половины экрана |",
           "| rune_circuit | запомнить и повторить схему | unstable, growth | касание узла / стрелки + Пробел |",
           "| meditation | держать равновесие, отвечать только настоящему колоколу | kain, twofold | стрелки, Пробел / касания |",
           "| tactics | пошаговый поединок: читать намерение | siege | 1–4 / кнопки |", "",
           "Результат 0–100, ошибки и скрытый бонус. Попытки не ограничены; выход через Esc считается отказом.", "",
           "## Наставники", ""]
    for cid, c in masters.items():
        m = c["master"]
        out += [f"### {both(c['name'])}", "", f"- Где: этаж {where.get(cid, '—')}",
                f"- Роль: {ru(c.get('role'))}", f"- Философия: {ru(c.get('philosophy'))}",
                f"- Учит: {', '.join(m.get('teaches', []))}",
                f"- Откроется: `{m.get('opens_if', '') or 'сразу'}`; откажет: `{m.get('refuses_if', '') or 'никогда'}`", ""]
    write("MASTERS_AND_TRAINING.md", out)
    return len(techs), len(fusions), len(masters)


# ---------------------------------------------------------------- factions, rankers, relics
def world_docs():
    fac = load("tower/factions.json")
    fac = fac.get("factions", fac)
    rk = load("tower/rankers.json")
    tl = load("tower/timeline.json")
    tl = tl.get("events", tl)
    out = ["# FACTIONS_AND_RANKERS.md — Фракции, ранги и мир", "", HEADER, "",
           f"**Фракций:** {len(fac)} · **рангов:** {len(rk['ranks'])} · **ранкеров:** {len(rk['rankers'])} · "
           f"**контрактов:** {len(rk['contracts'])} · **титулов:** {len(rk['titles'])} · **событий мира:** {len(tl)}", "",
           "## Фракции", ""]
    for f in fac.values():
        out += [f"### {both(f['name'])}", "", ru(f.get("description"), ""), "",
                f"- История: {ru(f.get('history'))}", f"- Цель: {ru(f.get('goal'))}", ""]
    out += ["## Ранги", "", "| Ранг | Слава | Экзамен (этаж) |", "|---|---|---|"]
    out += [f"| {both(r['name'])}{' (скрытый)' if r.get('hidden') else ''} | {r.get('renown', 0)} | {r.get('exam_floor') or '—'} |"
            for r in rk["ranks"]]
    out += ["", "## Ранкеры (публичная доска)", "", "| Имя | Ранг | Очки на старте |", "|---|---|---|"]
    out += [f"| {both(r['name'])} | {ru(r.get('rank'))} | {r['score']} |" for r in rk["rankers"].values() if not r.get("hidden_only")]
    out += ["", "Скрытая книга Стана открывается после флага `index_read`.", "", "## Контракты", "",
            "| Контракт | Этаж | Условие | Слава | Золото |", "|---|---|---|---|---|"]
    out += [f"| {ru(c['name'])} | {c.get('floor')} | {c.get('condition')} | {c.get('renown', 0)} | {c.get('gold', 0)} |"
            for c in rk["contracts"].values()]
    out += ["", "## Мир движется без героя", "", "| После этажа | Событие | Исходы |", "|---|---|---|"]
    out += [f"| {e['at_floor']} | {ru(e.get('name'), e['id'])} | {', '.join(o['id'] for o in e['outcomes'])} |" for e in tl]
    write("FACTIONS_AND_RANKERS.md", out)

    items = load("tower/secret_items.json")
    items = items.get("items", items.get("relics", items))
    rar = collections.Counter(i.get("rarity") for i in items.values())
    out = ["# SECRET_ITEMS.md — Реликвии", "", HEADER, "",
           f"**Реликвий:** {len(items)} · переходят между циклами: {sum(1 for i in items.values() if i.get('carry'))}", "",
           "| Редкость | Штук |", "|---|---|"] + [f"| {k} | {n} |" for k, n in rar.most_common()] + ["",
           "| Реликвия | Редкость | Где | Между циклами |", "|---|---|---|---|"]
    out += [f"| {both(i['name'])} | {i.get('rarity')} | {i.get('source', '—')} | {'да' if i.get('carry') else 'нет'} |"
            for i in items.values()]
    write("SECRET_ITEMS.md", out)
    return len(fac), len(rk["rankers"]), len(items), len(tl)


# ---------------------------------------------------------------- endings
def endings_doc():
    e = load("story_endings.json")
    out = ["# ENDINGS_AND_NG_PLUS.md — Концовки и новые циклы", "", HEADER, "",
           f"**Концовок:** {len(e['endings'])} (6 обычных, тайная концовка Лиры, истинная) · "
           f"**продолжений эпилога:** {len(e.get('codas', []))}", "",
           "## Концовки", "", "| Концовка | Категория | Как открыть |", "|---|---|---|"]
    out += [f"| {both(x['name'])} | {x['category']} | {ru(x.get('secret_hint'))} |" for x in e["endings"]]
    out += ["", "Истинная концовка: все шесть обычных концовок увидены (в любых циклах) и Узел на 100-м этаже "
            "развязан (`flag:loom_unknotted`: нужна Последняя нить и прочитанный Указатель). Выбор у Оракула виден "
            "заранее, но затемнён и показывает подсказку.", "",
            "## Эпилог по сценам", "", "Эпилог показывается страницами: основной текст концовки, затем каждое продолжение, "
            "условие которого выполнено в этом прохождении.", "", "| Продолжение | Условие | Только для |", "|---|---|---|"]
    out += [f"| {c['id']} | `{c['if']}` | {', '.join(c.get('endings', [])) or 'все'} |" for c in e.get("codas", [])]
    out += ["", "## Между циклами", "",
            "- Увиденные концовки, найденные реликвии и слияния, встреченные персонажи хранятся в профиле NG+.",
            "- Реликвии с отметкой «между циклами» возвращаются в начале нового цикла.",
            "- Воспоминания (`mem_NNN`) на каждом 5-м этаже: в первом цикле герой знает мало, позже — больше.",
            "- Условие `cycle >= N` открывает часть разговоров и уникальные формы техник."]
    write("ENDINGS_AND_NG_PLUS.md", out)


# ---------------------------------------------------------------- characters (appendix to the hand-written database)
def characters_doc():
    chars = load("characters.json")
    chars = chars.get("characters", chars)
    out = ["# CHARACTER_DATABASE_TOWER.md — Люди Башни", "", HEADER, "",
           f"**Персонажей:** {len(chars)} · наставников: {sum(1 for c in chars.values() if c.get('master'))} · "
           f"с романтической линией: {sum(1 for c in chars.values() if c.get('romance'))}", "",
           "Все персонажи с романтической линией — взрослые. Сцены без откровенного содержания. У каждой героини своё "
           "отношение к тому, что у героя есть другие: `exclusive` — уйдёт, `shared` — примет, `shared_if_trust` — "
           "примет при доверии. Если скрыть отношения, это раскроется через пять этажей.", ""]
    for cid, c in chars.items():
        out += [f"## {both(c['name'])} (`{cid}`)", ""]
        for key, label in (("role", "Роль"), ("age", "Возраст"), ("personality", "Характер"), ("goal", "Цель"),
                           ("secret", "Тайна"), ("philosophy", "Убеждение")):
            if c.get(key):
                out.append(f"- {label}: {ru(c[key]) if not isinstance(c[key], int) else c[key]}")
        if c.get("romance"):
            out.append(f"- Отношения: {c['romance'].get('stance')}; сцены: {', '.join(s['id'] for s in c.get('scenes', []))}")
        if c.get("schedule"):
            out.append("- Где бывает: " + "; ".join(f"{s['where']} до этажа {s.get('until_floor', '∞')}" for s in c["schedule"]))
        out.append("")
    write("CHARACTER_DATABASE_TOWER.md", out)
    return len(chars)


# ---------------------------------------------------------------- test report
def test_report(run):
    out = ["# STORY_TEST_REPORT.md — Проверка сюжета и систем", "",
           f"Дата: {datetime.date.today().isoformat()}. Отчёт пишет `tools/content/build_docs.py --tests`: он сам "
           "запускает тесты и вставляет их вывод.", ""]
    if not run:
        out.append("Тесты при этой сборке документа не запускались.")
        write("STORY_TEST_REPORT.md", out)
        return
    py = sys.executable
    res = subprocess.run([py, "-m", "pytest", "-q", "-p", "no:cacheprovider"], cwd=ROOT, capture_output=True, text=True)
    summary = [ln for ln in res.stdout.splitlines() if re.search(r"\d+ (passed|failed)", ln)]
    st = subprocess.run([py, "main.py", "--selftest"], cwd=ROOT, capture_output=True, text=True)
    steps = [ln for ln in st.stdout.splitlines() if ln.startswith(("PASS", "FAIL")) or "steps passed" in ln]
    out += ["## pytest", "", "```", *(summary or ["(нет итоговой строки)"]), "```", "",
            "Что проверяется (tests/test_tower.py и tests/test_gameplay.py):", "",
            "- 100 этажей: каждый создаётся, сразу не завершается и имеет задачу; ссылки на события и наставников существуют;",
            "- каждый вид испытания проходится правильным решением и наказывает ошибку (руны, лжец, предатель, пароль, "
            "испытание, страж с переговорами, тёмный этаж, метки);",
            "- головоломки однозначны (загадка лжеца — 200 зёрен);",
            "- мини-игры: бездействие даёт низкий счёт без бонуса, правильная игра — высокий;",
            "- мастерство: предел практики (4) и тренировки (6), адаптация и скрытое свойство; слияние и отдача;",
            "- отношения: уход ревнивой героини, две жены, дом на троих, раскрытие скрытых отношений;",
            "- ранги, контракты, события мира, реликвии между циклами, миграция старых сохранений;",
            "- граф диалогов: все переходы ведут в существующие диалоги, все говорящие известны;",
            "- истинная концовка закрыта без шести концовок и без Узла;",
            "- (tests/test_numbers.py) Печать на каждом 10-м этаже и её условия (пощада стража, мало попаданий); "
            "десять Чисел вместе открывают все 12 классов, Число I даёт воину заклинания мага и переживает сохранение; "
            "Число X требует девяти остальных; пять способов слияния с их условиями; у рецептов нет общих частей; "
            "дары, испытание дня (одно на день, серия, награда один раз), звёзды, достижения, бесконечная лестница "
            "(40 этажей создаются и не завершаются сами), старые сохранения без новых полей.", "",
            "## Самопроверка игры (`python main.py --selftest`, без окна)", "", "```", *steps, "```"]
    write("STORY_TEST_REPORT.md", out)


if __name__ == "__main__":
    tower_doc()
    abilities_docs()
    world_docs()
    endings_doc()
    characters_doc()
    test_report("--tests" in sys.argv)

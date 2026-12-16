"""UI keys for 0.12: Tower map and travel, daily trial, boons, Seals, Numbers and the fusion methods.
English and Russian by hand; other languages get English from add_keys.py until translated.

    python tools/i18n/batches/keys_0120_numbers.py && python tools/i18n/merge.py
"""
import json
import os
import subprocess
import sys

K = {}


def k(key, en, ru):
    K[key] = {"en": en, "ru": ru}


for key, en, ru in [
    ("class_opened", "A new art is open to you: {cls}", "Тебе открыто новое искусство: {cls}"),
    ("fuse_n", "Fuse {names}", "Слить: {names}"),
    ("fusion_title_n", "Fusion: {names}", "Слияние: {names}"),
    ("fusion_low_stage_n", "Every part needs stage {stage}.", "Каждой части нужна {stage}-я ступень."),
    ("fusion_need_catalyst_n", "This fusion needs the Seal of floor {floor}.", "Для этого слияния нужна Печать {floor}-го этажа."),
    ("fusion_need_catalyst", "This fusion needs a Seal.", "Для этого слияния нужна Печать."),
    ("fusion_need_condition", "Something is still missing: a master's trust, or the other Numbers.",
     "Чего-то ещё не хватает: доверия наставника или других Чисел."),
    ("fusion_need_adapted", "Resonance needs both techniques adapted (stage 7).",
     "Резонансу нужно, чтобы обе техники были адаптированы (7-я ступень)."),
    ("fusion_need_echo", "An echo needs a technique you knew in an earlier life.",
     "Эху нужна техника, которую ты знал в прошлой жизни."),
    ("min_stage", "parts at stage {stage}+", "части от {stage}-й ступени"),
    ("opens_classes", "Opens the skills of: {classes}", "Открывает умения классов: {classes}"),
    ("method_pair", "Pair", "Пара"),
    ("method_braid", "Braid (three techniques)", "Сплетение (три техники)"),
    ("method_seal", "Seal forging (a Number)", "Ковка Печатью (Число)"),
    ("method_resonance", "Resonance", "Резонанс"),
    ("method_echo", "Echo of a past life", "Эхо прошлой жизни"),
]:
    k(f"arts.{key}", en, ru)

for key, en, ru in [
    ("map", "Tower map", "Карта Башни"),
    ("map_title", "The Tower", "Башня"),
    ("map_summary", "Floors cleared: {cleared} · stars {stars}/{max} · Seals {seals}/10",
     "Пройдено этажей: {cleared} · звёзды {stars}/{max} · Печати {seals}/10"),
    ("map_hint", "Arrows: floor · Enter: go · D: daily trial · Esc: back",
     "Стрелки: этаж · Enter: идти · D: испытание дня · Esc: назад"),
    ("go_floor", "Go to floor {floor}", "Идти на {floor}-й этаж"),
    ("floor_card", "Floor {floor}. {name}", "Этаж {floor}. {name}"),
    ("floor_locked", "Closed. Clear the floors below it first.", "Закрыт. Сначала пройди этажи ниже."),
    ("floor_record", "Best: {time}, mistakes {mistakes} · par {par} s", "Лучшее: {time}, ошибок {mistakes} · норматив {par} с"),
    ("secret_here", "Something on this floor is still hidden.", "На этом этаже что-то ещё спрятано."),
    ("secret_here_found", "Secret found.", "Секрет найден."),
    ("seal_short", "◆ Seal", "◆ Печать"),
    ("seal_rumour", "Rumour: {text}", "Слух: {text}"),
    ("daily_button", "Daily trial", "Испытание дня"),
    ("daily_line", "Today: floor {floor}, rule «{rule}», {limit} s · streak {streak}",
     "Сегодня: этаж {floor}, правило «{rule}», {limit} с · серия {streak}"),
    ("daily_best", "best today {time} s, mistakes {mistakes}", "лучшее сегодня {time} с, ошибок {mistakes}"),
    ("daily_banner", "Daily trial · {rule} · {limit} s", "Испытание дня · {rule} · {limit} с"),
    ("daily_done", "Daily trial cleared: +{gold} gold, +{renown} renown · streak {streak}",
     "Испытание дня пройдено: +{gold} золота, +{renown} славы · серия {streak}"),
    ("daily_timeout", "Time is up.", "Время вышло."),
    ("boon_title", "The settlement offers you a boon. Take one:", "Поселение предлагает дар. Возьми один:"),
    ("boon_taken", "Boon: {name}", "Дар: {name}"),
    ("endless_floor", "Endless Stair · {name}", "Бесконечная лестница · {name}"),
    ("endless_button", "Endless Stair (best: {best})", "Бесконечная лестница (рекорд: {best})"),
    ("endless_cleared", "Floor {floor} of the Endless Stair: +{gold} gold", "Этаж {floor} Бесконечной лестницы: +{gold} золота"),
    ("endless_record", "New depth record: floor {floor}", "Новый рекорд глубины: этаж {floor}"),
    ("kind_waves", "waves", "волны"), ("kind_survive", "survival", "выживание"), ("kind_sigils", "hidden marks", "метки"),
    ("kind_rune_order", "runes", "руны"), ("kind_liar", "the liar", "лжец"), ("kind_trial", "master's trial", "испытание"),
    ("kind_duel", "warded duel", "дуэль"), ("kind_traitor", "the traitor", "предатель"), ("kind_dark", "dark floor", "тьма"),
    ("kind_haven", "haven", "поселение"), ("kind_guardian", "guardian", "страж"),
]:
    k(f"tower.{key}", en, ru)

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "keys_0120_numbers.json")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(K, fh, ensure_ascii=False, indent=1)
    subprocess.run([sys.executable, os.path.join(os.path.dirname(here), "add_keys.py"), path], check=True)
    print(len(K), "keys")

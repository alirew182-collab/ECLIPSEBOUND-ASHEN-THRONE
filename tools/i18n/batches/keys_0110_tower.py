"""UI keys for the Tower, training, masters, arts, codex, ranks, relics and romance (0.11).
English and Russian are written by hand; the other 12 languages get the English text
(add_keys.py fills them) until someone translates them.

    python tools/i18n/batches/keys_0110_tower.py && python tools/i18n/merge.py
"""
import json
import os
import subprocess
import sys

K = {}


def k(key, en, ru):
    K[key] = {"en": en, "ru": ru}


# ---- training
for kind, en, ru, how_en, how_ru, tip_en, tip_ru, bonus_en, bonus_ru in [
    ("energy_hold", "Energy control", "Контроль энергии",
     "Hold Space (or hold the screen) to raise the energy, release to let it fall. Keep the level inside the green band; the band drifts and jumps.",
     "Держи Пробел (или палец на экране), чтобы поднять энергию, отпусти — она опустится. Держи уровень в зелёной полосе; полоса плывёт и прыгает.",
     "Short taps hold the level better than long presses.", "Короткие нажатия держат уровень лучше длинных.",
     "Hidden bonus: you ended clean, with no mistakes, inside the band.", "Скрытый бонус: ты закончил чисто, без ошибок, внутри полосы."),
    ("sword_rhythm", "Sword rhythm", "Ритм меча",
     "Press the arrow of each mark (or tap that side of the screen) when it reaches the gold line.",
     "Нажимай стрелку каждой метки (или касайся той стороны экрана), когда она доходит до золотой черты.",
     "Watch the line, not the marks. Strike on the line.", "Смотри на черту, а не на метки. Бей по черте.",
     "Hidden bonus: not a single mistake.", "Скрытый бонус: ни одной ошибки."),
    ("reaction_dodge", "Reaction and dodge", "Реакция и уклонение",
     "Three lanes. A red lane is about to be struck: step out of it with Left/Right (or tap the left/right half).",
     "Три дорожки. По красной сейчас ударят: уйди с неё влево/вправо (или коснись левой/правой половины).",
     "Move as the colour deepens, not when it first appears.", "Уходи, когда цвет густеет, а не когда он только появился.",
     "Hidden bonus: untouched, with five close calls.", "Скрытый бонус: без единого попадания и с пятью уходами в последний миг."),
    ("rune_circuit", "Rune circuit", "Рунная схема",
     "Watch the circuit light up, then trace the same nodes in order: tap them, or move with arrows and press Space.",
     "Смотри, как загорается схема, затем пройди те же узлы по порядку: касанием или стрелками и Пробелом.",
     "Say the positions to yourself: top, right, bottom...", "Проговаривай позиции: верх, право, низ...",
     "Hidden bonus: every circuit on the first try.", "Скрытый бонус: каждая схема с первой попытки."),
    ("meditation", "Meditation", "Медитация",
     "Keep the dot in the green zone with Left/Right (or hold the left/right half). Answer the true bell (gold) with Space or a tap on it; let grey bells pass.",
     "Держи точку в зелёной зоне стрелками (или удерживая левую/правую половину). На настоящий колокол (золотой) отвечай Пробелом или касанием; серые пропускай.",
     "Small corrections. The drift pulls harder the further you are.", "Мелкие поправки. Чем дальше точка, тем сильнее её тянет.",
     "Hidden bonus: no false answer, no missed bell.", "Скрытый бонус: ни одного ложного ответа, ни одного пропущенного колокола."),
    ("tactics", "Tactics", "Тактика",
     "Read the opponent's intent and answer: Strike, Guard, Counter, or Break (costs focus). The opponent repeats a pattern.",
     "Прочитай намерение противника и ответь: Удар, Защита, Контрудар или Пролом (тратит концентрацию). Противник повторяет схему.",
     "Write the pattern down in your head. A 'strike' may be a feint.", "Запоминай схему. «Удар» может оказаться финтом.",
     "Hidden bonus: you won taking at most one hit.", "Скрытый бонус: победа, пропущено не больше одного удара."),
]:
    k(f"train.kind_{kind}", en, ru)
    k(f"train.howto_{kind}", how_en, how_ru)
    k(f"train.tip_{kind}", tip_en, tip_ru)
    k(f"train.bonus_{kind}", bonus_en, bonus_ru)
k("train.howto_meditation_kain", "Kain's exercise. Keep your balance and listen to the bells.", "Упражнение Каина. Держи равновесие и слушай колокола.")
k("train.tip_meditation_kain", "Kain told you to answer every bell. Did any of them sound true?", "Каин велел отвечать на каждый колокол. Хоть один звучал по-настоящему?")
k("train.bonus_meditation_kain", "Hidden bonus: you did not do what Kain said. That was the lesson.", "Скрытый бонус: ты не сделал того, что сказал Каин. В этом и был урок.")
k("train.howto_meditation_twofold", "Two balances: Left/Right for breath, Up/Down for pulse. Answer the true bells.", "Два равновесия: влево/вправо — дыхание, вверх/вниз — пульс. Отвечай на настоящие колокола.")
k("train.howto_energy_hold_twin", "Two channels: Space (or the left half) and Shift (or the right half). Keep both in their bands.", "Два канала: Пробел (или левая половина) и Shift (или правая). Держи оба в своих полосах.")
k("train.howto_energy_hold_heat", "Keep the energy in the band. Staying above it overheats the flow and drops it to nothing.", "Держи энергию в полосе. Если долго держать выше, поток перегреется и упадёт до нуля.")
k("train.howto_sword_rhythm_feint", "Strike each white mark on the line. Red marks are feints: let them pass.", "Бей каждую белую метку на черте. Красные — финты: пропускай их.")
k("train.howto_sword_rhythm_mirror", "Strike each mark on the line, but left and right are swapped.", "Бей каждую метку на черте, но лево и право поменяны местами.")
k("train.howto_reaction_dodge_shadow", "Step out of struck lanes. Flickering blows are illusions: they cannot hurt you.", "Уходи с дорожек под ударом. Мерцающие удары — иллюзии: они не ранят.")
k("train.howto_rune_circuit_unstable", "Trace the circuit from memory. When it goes dark the nodes start turning.", "Пройди схему по памяти. Когда она гаснет, узлы начинают вращаться.")
k("train.howto_rune_circuit_growth", "One circuit that grows by a node each round. Trace it all each time.", "Одна схема, которая растёт на узел каждый раунд. Проходи её целиком каждый раз.")
for key, en, ru in [
    ("ready", "Ready...", "Приготовься..."), ("passed", "Passed", "Пройдено"), ("failed", "Not yet", "Пока нет"),
    ("retry", "Try again", "Ещё раз"), ("leave", "Leave", "Уйти"),
    ("status", "Score {score} / {need}   Mistakes {mistakes}", "Очки {score} / {need}   Ошибки {mistakes}"),
    ("result", "Score {score} (needed {need}), mistakes: {mistakes}", "Очки: {score} (нужно {need}), ошибок: {mistakes}"),
    ("bonus", "Hidden bonus found!", "Найден скрытый бонус!"),
    ("overheat", "Overheated!", "Перегрев!"), ("pressure", "Pressure change", "Скачок давления"), ("heat", "Heat", "Жар"),
    ("early", "Too early", "Рано"), ("feint", "That was a feint", "Это был финт"), ("wrong_dir", "Wrong side", "Не та сторона"),
    ("perfect", "Perfect", "Точно"), ("good", "Good", "Хорошо"), ("combo", "Combo {n}", "Серия {n}"),
    ("hit", "Hit!", "Попадание!"), ("close_call", "Close!", "На волосок!"),
    ("wrong_node", "Wrong node", "Не тот узел"), ("circuit_ok", "Circuit closed", "Схема замкнута"),
    ("watch", "Watch...", "Смотри..."), ("trace", "Trace: {done} / {total}", "Пройдено: {done} / {total}"),
    ("round", "Round {n} of {total}", "Раунд {n} из {total}"),
    ("bell_true", "True bell", "Настоящий колокол"), ("bell_false", "False bell", "Ложный колокол"),
    ("foe_intent", "Opponent: {intent}", "Противник: {intent}"), ("you", "You: {hp}", "Ты: {hp}"), ("foe", "Opponent: {hp}", "Противник: {hp}"),
    ("focus", "Focus {n}", "Концентрация {n}"), ("turn", "Turn {n}/{total}", "Ход {n}/{total}"),
    ("log", "{intent} → {move}: dealt {dealt}, took {taken}", "{intent} → {move}: нанесено {dealt}, получено {taken}"),
    ("no_focus", "No focus left", "Нет концентрации"), ("too_slow", "Too slow: you only guarded", "Слишком медленно: успел только защититься"),
    ("intent_strike", "strike", "удар"), ("intent_guard", "guard", "защита"), ("intent_charge", "charge", "натиск"), ("intent_feint", "feint", "финт"),
    ("move_strike", "Strike", "Удар"), ("move_guard", "Guard", "Защита"), ("move_counter", "Counter", "Контрудар"), ("move_break", "Break", "Пролом"),
]:
    k(f"train.{key}", en, ru)

# ---- masters and requirements
for key, en, ru in [
    ("train", "Train", "Тренироваться"), ("learn", "Learn this technique", "Выучить технику"), ("talk", "Talk", "Поговорить"),
    ("leave", "Leave", "Уйти"), ("teaches", "Teaches:", "Учит:"), ("not_learned", "not learned", "не изучено"),
    ("not_open", "Will not teach you yet.", "Пока не станет тебя учить."), ("refuses", "Refuses to teach you.", "Отказывается тебя учить."),
    ("not_yet", "Not good enough yet: {need} needed.", "Пока недостаточно: нужно {need}."),
    ("attitude", "Attitude: {attitude}", "Отношение: {attitude}"),
    ("hint", "Up/Down: technique   Enter: act   Esc: back", "Вверх/вниз: техника   Enter: действие   Esc: назад"),
]:
    k(f"master.{key}", en, ru)
for key, en, ru in [
    ("mastery", "{name}: {stage}", "{name}: {stage}"), ("knows", "Know {name}", "Знать «{name}»"), ("floor", "Reach floor {n}", "Дойти до {n}-го этажа"),
    ("rank", "Rank: {rank}", "Ранг: {rank}"), ("relic", "Have {name}", "Иметь «{name}»"), ("var", "{var} at least {n}", "{var} не меньше {n}"),
    ("secret", "A condition you have not discovered", "Условие, которое ты ещё не раскрыл"),
    ("rel_trust", "{name} trusts you", "{name} тебе доверяет"), ("rel_respect", "{name} respects you", "{name} тебя уважает"),
    ("rel_affection", "{name} is fond of you", "{name} к тебе привязана"), ("rel_rivalry", "Rivalry with {name}", "Соперничество с {name}"),
    ("rel_debt", "{name} owes you", "{name} у тебя в долгу"),
]:
    k(f"req.{key}", en, ru)

# ---- arts
for key, en, ru in [
    ("title", "Arts", "Искусства"), ("recipes_title", "Fusion recipes", "Рецепты слияния"),
    ("stage_acquaintance", "1 · Acquaintance", "1 · Знакомство"), ("stage_first_grasp", "2 · First grasp", "2 · Первое понимание"),
    ("stage_basic_use", "3 · Basic use", "3 · Базовое владение"), ("stage_confident", "4 · Confident use", "4 · Уверенное владение"),
    ("stage_advanced", "5 · Advanced", "5 · Продвинутое"), ("stage_mastery", "6 · Mastery", "6 · Мастерство"),
    ("stage_adaptation", "7 · Personal adaptation", "7 · Личная адаптация"), ("stage_evolution", "8 · Evolution", "8 · Эволюция"),
    ("stage_unique_form", "9 · Unique form", "9 · Уникальная форма"),
    ("stage_up", "{name}: {stage}", "{name}: {stage}"), ("trained", "{name}: mastery {points}", "{name}: мастерство {points}"),
    ("adapted", "{name}: hidden property revealed", "{name}: раскрыто скрытое свойство"), ("learned", "Learned: {name}", "Изучено: {name}"),
    ("backlash", "{a} and {b} tore each other apart. Mastery lost.", "{a} и {b} разорвали друг друга. Мастерство потеряно."),
    ("fusion_new", "New fusion: {name}", "Новое слияние: {name}"), ("fusion_title", "Fusion: {a} + {b}", "Слияние: {a} + {b}"),
    ("fusion_failed", "The fusion did not hold.", "Слияние не удержалось."),
    ("fusion_nothing", "Nothing happens. These two do not combine.", "Ничего не происходит. Эти двое не сочетаются."),
    ("fusion_low_stage", "Both techniques need stage 4 (Confident use).", "Обеим техникам нужна 4-я ступень (уверенное владение)."),
    ("fusion_known", "You already know what these two make.", "Ты уже знаешь, что дают эти двое."),
    ("mark", "Mark for fusion", "Отметить для слияния"), ("unmark", "Remove the mark", "Снять отметку"),
    ("fuse", "Fuse {a} + {b}", "Слить {a} + {b}"), ("marked", "Marked: {name}", "Отмечено: {name}"),
    ("recipes", "Fusion recipes", "Рецепты слияния"), ("back_to_arts", "Back to arts", "К искусствам"),
    ("rank", "rank {rank}", "ранг {rank}"), ("hidden", "Hidden property", "Скрытое свойство"),
    ("hidden_locked", "??? (reach stage 6 and earn a training exercise's hidden bonus)", "??? (дойди до 6-й ступени и получи скрытый бонус в тренировке)"),
    ("evolution", "Evolution: {name} — {cond}", "Эволюция: {name} — {cond}"), ("evolved", "evolved", "свершилась"),
    ("how_to_grow", "Using a technique in fights raises it to stage 4. Masters' exercises raise it to 6. Stages 7-9 need hidden bonuses, conditions and later cycles.",
     "Применение в бою поднимает технику до 4-й ступени. Упражнения наставников — до 6-й. Ступени 7–9 требуют скрытых бонусов, условий и следующих циклов."),
    ("recipe_found", "Found", "Найдено"), ("recipe_unknown", "Not yet found", "Ещё не найдено"),
    ("none", "You know no techniques yet.", "Ты пока не знаешь ни одной техники."),
    ("no_recipes", "No fusion recipe is known yet. Learn techniques from masters: a recipe shows up once you know one of its parts. Hidden recipes have to be found.",
     "Пока не известно ни одного рецепта слияния. Учись у наставников: рецепт появляется, когда знаешь одну из его частей. Скрытые рецепты нужно найти."),
    ("hint", "Up/Down: choose   Enter: act   Tab: recipes   Esc: back", "Вверх/вниз: выбор   Enter: действие   Tab: рецепты   Esc: назад"),
]:
    k(f"arts.{key}", en, ru)

# ---- tower
for key, en, ru in [
    ("rule_no_skills", "Techniques sealed", "Техники запечатаны"), ("rule_no_potions", "No potions", "Без зелий"),
    ("rule_no_dash", "No dashing", "Без рывков"), ("rule_no_basic", "Techniques only", "Только техники"),
    ("rule_untouched", "Do not get hit", "Не попадайся под удары"), ("hits_left", "hits left: {n}", "осталось ударов: {n}"),
    ("fail_touched", "You were hit too many times.", "Тебя задели слишком много раз."), ("failed", "Trial failed", "Испытание провалено"),
    ("retry", "Try the floor again", "Пройти этаж заново"), ("enemies_left", "Enemies: {n}", "Врагов: {n}"),
    ("survive", "Hold out: {seconds} s", "Продержись: {seconds} с"), ("drain_hint", "stand near a lit ward", "стой у зажжённого оберега"),
    ("prop_ward", "Ward stone", "Обережный камень"), ("ward_lit", "The ward is lit", "Оберег зажжён"),
    ("prop_sigil", "Mark", "Метка"), ("sigil_found", "Mark found. Left: {left}", "Метка найдена. Осталось: {left}"),
    ("sigils_left", "Find the hidden marks: {left} left", "Найди спрятанные метки: осталось {left}"),
    ("prop_tablet", "Tablet", "Табличка"), ("runes_progress", "Runes: {done} / {total}", "Руны: {done} / {total}"),
    ("runes_solved", "The runes are in order", "Руны в нужном порядке"), ("runes_wrong", "Wrong rune. They go dark.", "Не та руна. Они гаснут."),
    ("rune_rule_ascending", "Light the runes from the smallest number to the largest.", "Зажги руны от меньшего числа к большему."),
    ("rune_rule_descending", "Light the runes from the largest number to the smallest.", "Зажги руны от большего числа к меньшему."),
    ("rune_rule_odd_even", "Odd numbers first, smallest to largest, then the even ones the same way.", "Сначала нечётные, от меньшего к большему, потом чётные так же."),
    ("rune_rule_echo", "Watch which runes flash, then light them in the same order.", "Посмотри, какие руны вспыхнут, и зажги их в том же порядке."),
    ("rune_rule_mirror", "Watch the flashes, then light them in reverse order.", "Посмотри на вспышки и зажги руны в обратном порядке."),
    ("prop_statue", "Statue {n}", "Статуя {n}"), ("prop_door", "Door {n}", "Дверь {n}"),
    ("liar_safe", "Door {door} is safe.", "Дверь {door} безопасна."), ("liar_unsafe", "Door {door} is not safe.", "Дверь {door} небезопасна."),
    ("liar_rule", "Exactly one statue lies. Exactly one door is safe.", "Лжёт ровно одна статуя. Безопасна ровно одна дверь."),
    ("liar_goal", "Talk to the statues, then open the safe door", "Выслушай статуи и открой безопасную дверь"),
    ("door_right", "The door opens onto the stair.", "Дверь открывается на лестницу."), ("door_wrong", "Wrong door. Something comes out.", "Не та дверь. Оттуда что-то выходит."),
    ("prop_altar", "Altar", "Алтарь"), ("trial_goal", "Reach {need} points at the altar (best: {best})", "Набери {need} очков у алтаря (лучшее: {best})"),
    ("trial_retry", "{score} of {need}. Try again at the altar.", "{score} из {need}. Попробуй ещё раз у алтаря."),
    ("trial_bonus", "The altar noticed something more.", "Алтарь заметил нечто большее."),
    ("duel_goal", "Find what gets through the ward", "Найди, что пробивает защиту"),
    ("ward_hint_skills", "Plain blows do nothing. Try a technique.", "Обычные удары не действуют. Попробуй технику."),
    ("ward_hint_after_dash", "It only opens up right after you dodge.", "Он открывается только сразу после твоего рывка."),
    ("ward_hint_back", "It guards its front. Get behind it.", "Он прикрывает грудь. Зайди сзади."),
    ("ward_hint_element", "It is warded against this kind of damage.", "Он защищён от такого урона."),
    ("listen", "Listen", "Выслушать"), ("accuse", "Accuse", "Обвинить"), ("leave_be", "Leave", "Отойти"),
    ("traitor_listen", "Listen to the residents: {n} more", "Выслушай жителей: ещё {n}"),
    ("traitor_goal", "Accuse the one who lies", "Обвини того, кто лжёт"),
    ("traitor_right", "Caught. The others breathe out.", "Пойман. Остальные выдыхают."),
    ("traitor_wrong", "Wrong person. The real one runs.", "Не тот человек. Настоящий бежит."),
    ("traitor_escaped", "The traitor escaped. Someone will remember that.", "Предатель ушёл. Кто-то это запомнит."),
    ("prop_lantern", "Lantern", "Фонарь"), ("lantern_lit", "Lantern lit", "Фонарь зажжён"),
    ("lanterns_left", "Light the lanterns: {left} left", "Зажги фонари: осталось {left}"), ("clear_dark", "Clear the floor", "Очисти этаж"),
    ("prop_warden", "Warden", "Привратник"), ("haven_goal", "Ask the residents, then give the warden the right words", "Расспроси жителей и скажи привратнику верные слова"),
    ("warden_ok", "The warden steps aside.", "Привратник отходит в сторону."), ("warden_no", "'No.' He turns away for a while.", "«Нет». Он на время отворачивается."),
    ("warden_wait", "The warden is not listening yet.", "Привратник пока не слушает."),
    ("prop_parley", "Speak", "Заговорить"), ("guardian_goal", "Defeat the guardian", "Победи стража"),
    ("guardian_parley", "Defeat the guardian — or speak to it", "Победи стража — или заговори с ним"),
    ("guardian_spared", "The guardian stands aside. It will remember.", "Страж отступает. Он запомнит."),
    ("prop_secret", "?", "?"), ("secret_found", "A hidden condition was met", "Выполнено скрытое условие"),
]:
    k(f"tower.{key}", en, ru)

# ---- ranks, relics, world, romance
for key, en, ru in [("promoted", "New rank: {rank}", "Новый ранг: {rank}"), ("renown", "+{n} renown", "+{n} славы"),
                    ("title", "Title: {name}", "Титул: {name}"), ("contract_done", "Contract fulfilled: {name}", "Контракт выполнен: {name}")]:
    k(f"rank.{key}", en, ru)
k("relic.found", "Relic: {name} ({rarity})", "Реликвия: {name} ({rarity})")
k("relic.known_before", "You have held this in another life.", "Ты держал это в другой жизни.")
for key, en, ru in [("common", "common", "обычная"), ("rare", "rare", "редкая"), ("epic", "epic", "эпическая"),
                    ("legendary", "legendary", "легендарная"), ("mythic", "mythic", "мифическая"), ("ancient", "ancient", "древняя"),
                    ("sealed", "sealed", "запечатанная"), ("unique", "unique", "уникальная")]:
    k(f"relic.rarity_{key}", en, ru)
k("world.news", "While you climbed: {news}", "Пока ты поднимался: {news}")
for key, en, ru in [
    ("accepts", "{name} knows about the others, and stays.", "{name} знает о других и остаётся."),
    ("declined", "{name} will not share you. She said no.", "{name} не станет тебя делить. Она отказала."),
    ("left", "{name} has left you.", "{name} ушла от тебя."),
    ("stage_interest", "{name} is interested in you.", "{name} тобой заинтересовалась."),
    ("stage_close", "You and {name} are close.", "Вы с {name} сблизились."),
    ("stage_courting", "You are courting {name}.", "Ты ухаживаешь за {name}."),
    ("stage_partner", "{name} is with you now.", "{name} теперь с тобой."),
    ("stage_betrothed", "You and {name} are betrothed.", "Вы с {name} помолвлены."),
    ("stage_married", "You and {name} are married.", "Вы с {name} поженились."),
    ("label_none", "nothing between you", "между вами ничего нет"), ("label_interest", "interest", "интерес"),
    ("label_close", "close", "близость"), ("label_courting", "courting", "ухаживание"), ("label_partner", "together", "вместе"),
    ("label_betrothed", "betrothed", "помолвлены"), ("label_married", "married", "женаты"),
    ("ended_left_for_another", "left when you chose another", "ушла, когда ты выбрал другую"),
    ("ended_betrayed", "left: you hid the others from her", "ушла: ты скрывал от неё других"),
    ("ended_declined", "refused to share you", "отказалась тебя делить"), ("ended_ended_by_hero", "you ended it", "ты сам всё закончил"),
]:
    k(f"romance.{key}", en, ru)

# ---- codex
for key, en, ru in [
    ("title", "Codex", "Кодекс"), ("tab_people", "People", "Люди"), ("tab_factions", "Factions", "Фракции"),
    ("tab_ranking", "Ranking", "Рейтинг"), ("tab_contracts", "Contracts", "Контракты"), ("tab_relics", "Relics", "Реликвии"),
    ("tab_news", "World", "Мир"), ("empty", "Nothing here yet.", "Здесь пока пусто."),
    ("hint", "Left/Right: tab   Up/Down: choose   Enter: take a contract   Esc: back", "Влево/вправо: вкладка   Вверх/вниз: выбор   Enter: взять контракт   Esc: назад"),
    ("attitude_devoted", "devoted", "предан"), ("attitude_friendly", "friendly", "дружелюбен"), ("attitude_neutral", "neutral", "нейтрален"),
    ("attitude_wary", "wary", "насторожен"), ("attitude_hostile", "hostile", "враждебен"), ("attitude_rival", "rival", "соперник"),
    ("attitude_dead", "dead", "мёртв"), ("attitude_missing", "missing", "пропал"), ("attitude_gone", "gone", "ушёл"),
    ("axis_trust", "Trust", "Доверие"), ("axis_respect", "Respect", "Уважение"), ("axis_rivalry", "Rivalry", "Соперничество"),
    ("axis_debt", "Debt", "Долг"), ("axis_affection", "Affection", "Привязанность"),
    ("romance", "Romance: {state}", "Отношения: {state}"), ("personality", "Character", "Характер"), ("goal", "Wants", "Хочет"),
    ("philosophy", "Believes", "Верит"), ("status_dead", "Dead.", "Мёртв."), ("status_missing", "Missing.", "Пропал."),
    ("status_gone", "Gone.", "Ушёл."), ("member", "You are a member.", "Ты в её рядах."), ("standing", "Your standing: {n}", "Твоё положение: {n}"),
    ("your_rank", "Your rank: {rank} · renown {renown}", "Твой ранг: {rank} · слава {renown}"),
    ("next_rank", "Next: {rank} — {renown} renown and the exam on floor {floor}", "Дальше: {rank} — {renown} славы и экзамен на {floor}-м этаже"),
    ("titles", "Titles", "Титулы"), ("hidden_ledger", "The Loom's ledger: anchors and their cycles", "Книга Стана: якоря и их циклы"),
    ("cycles", "{n} cycles", "циклов: {n}"), ("contract_active", "taken", "взят"), ("contract_open", "open", "открыт"),
    ("contract_terms", "Floor {floor} · {renown} renown · {gold} gold", "Этаж {floor} · {renown} славы · {gold} золота"),
    ("contract_accept", "Enter or tap again: take it (three at most)", "Enter или повторное касание: взять (не больше трёх)"),
    ("contract_taken", "Contract taken", "Контракт взят"), ("contract_limit", "You already carry three contracts", "У тебя уже три контракта"),
    ("relic_unknown", "Not found in any of your lives.", "Не найдено ни в одной из твоих жизней."),
    ("relic_owned", "In your hands.", "У тебя в руках."), ("relic_past_cycle", "Found in an earlier cycle.", "Найдено в одном из прошлых циклов."),
    ("relic_carry", "Comes back to you in every new cycle.", "Возвращается к тебе в каждом новом цикле."),
    ("news_floor", "After floor {floor}", "После {floor}-го этажа"),
]:
    k(f"codex.{key}", en, ru)
k("pause.arts", "Arts", "Искусства")
k("pause.codex", "Codex", "Кодекс")

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "keys_0110_tower.json")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(K, fh, ensure_ascii=False, indent=1)
    subprocess.run([sys.executable, os.path.join(os.path.dirname(here), "add_keys.py"), path], check=True)
    print(len(K), "keys")

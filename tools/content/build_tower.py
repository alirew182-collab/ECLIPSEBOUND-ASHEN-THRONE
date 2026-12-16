"""Writes data/tower/strata.json and data/tower/floors.json: the Tower of 100 floors.

Run: python tools/content/build_tower.py

Every floor has its own name, its own text and one challenge kind (tower/challenges.py). Killing
everything is never the whole task: waves come with rules, logic floors are solved by reading,
havens by listening, guardians can sometimes be ended by knowing their story.
"""

import os

from common import ROOT, L, write

STRATA = [
    ("threshold", 1, L("The Threshold", "Порог"), "tower", None, ["goblin", "wolf", "bandit"],
     L("The Registry's floors. Clerks, porters and climbers who have not yet learned what the Tower wants.",
       "Этажи Реестра. Писцы, носильщики и восходящие, которые ещё не поняли, чего хочет Башня.")),
    ("grey_orchard", 11, L("The Grey Orchard", "Серый сад"), "forest", "ashen_forest", ["wolf", "goblin", "wraith"],
     L("An orchard that grows indoors under a ceiling of bark. The Seedwardens tend it and do not like visitors.",
       "Сад, растущий под потолком из коры. За ним следят Хранители Семян, и гостей они не любят.")),
    ("drowned_stair", 21, L("The Drowned Stair", "Затопленная лестница"), "ruins", "sunken_ruins",
     ["skeleton", "wraith", "shadow"],
     L("Sea water on the twenty-first floor of a tower that stands in a desert. The Brine Compact sells passage.",
       "Морская вода на двадцать первом этаже башни, стоящей посреди пустыни. Проход продаёт Солёный договор.")),
    ("clockless_city", 31, L("The Clockless City", "Город без часов"), "urban", "ashen_capital",
     ["bandit", "cultist", "knight"],
     L("A whole city inside ten floors. Every clock in it was stopped by the Hour Choir.",
       "Целый город внутри десяти этажей. Каждые часы в нём остановлены Часовым хором.")),
    ("ember_reach", 41, L("Ember Reach", "Тлеющий предел"), "desert", "scar_desert", ["scorpion", "cultist", "drake"],
     L("Glass furnaces that never cool. The Glasswrights make lenses here that see through lies.",
       "Стеклянные печи, которые никогда не остывают. Стеклодувы делают здесь линзы, видящие ложь.")),
    ("hanging_isles", 51, L("The Hanging Isles", "Висячие острова"), "mountain", "iron_peak_mountains",
     ["drake", "golem", "wolf"],
     L("Rocks hanging on chains in an open sky. The Kite Clans cross between them on silk.",
       "Скалы на цепях в открытом небе. Воздушные кланы переходят между ними по шёлку.")),
    ("archive_of_ash", 61, L("The Archive of Ash", "Пепельный архив"), "castle", "black_castle",
     ["wraith", "shadow", "cultist"],
     L("Shelves of burnt books that can still be read. On the sixty-third floor lies the Index of every name.",
       "Полки сгоревших книг, которые всё ещё можно прочесть. На шестьдесят третьем этаже лежит Указатель всех имён.")),
    ("inverted_kingdom", 71, L("The Inverted Kingdom", "Перевёрнутое королевство"), "castle", "black_castle",
     ["knight", "wraith", "golem"],
     L("A kingdom hanging upside down from the ceiling. Its court still sits, and still judges.",
       "Королевство, висящее вниз головой с потолка. Его двор всё ещё заседает и всё ещё судит.")),
    ("hollow_choir", 81, L("The Hollow Choir", "Полый хор"), "tower", None, ["shadow", "wraith", "knight"],
     L("Empty halls that sing. The Wardens of the Loom keep the last stair and decide who reaches it.",
       "Пустые залы, которые поют. Стражи Стана держат последнюю лестницу и решают, кто до неё дойдёт.")),
    ("unwritten", 91, L("The Unwritten", "Ненаписанное"), "tower", None,
     ["shadow", "wraith", "knight", "drake", "golem"],
     L("Floors nobody has described, because nobody came back down from them.",
       "Этажи, которые никто не описал, потому что никто с них не вернулся.")),
]
TINTS = {"threshold": (120, 90, 170), "grey_orchard": (120, 140, 110), "drowned_stair": (80, 130, 150),
         "clockless_city": (150, 130, 110), "ember_reach": (200, 110, 70), "hanging_isles": (130, 160, 200),
         "archive_of_ash": (120, 110, 110), "inverted_kingdom": (150, 90, 120), "hollow_choir": (110, 100, 160),
         "unwritten": (190, 190, 210)}


# ---------------------------------------------------------------- challenge helpers
def waves(rule=None, count=None, max_hits=None):
    p = {}
    if rule:
        p["rule"] = rule
    if count:
        p["waves"] = count
    if max_hits is not None:
        p["max_hits"] = max_hits
    return "waves", "combat", p


def survive(seconds, every=4.0, cap=6, drain=0.0, wards=None):
    p = {"seconds": seconds, "every": every, "cap": cap, "drain": drain}
    if wards is not None:
        p["wards"] = wards
    return "survive", "survival", p


def sigils(count, guards=True, hidden=False):
    return "sigils", "hidden" if hidden else "exploration", {"count": count, "guards": guards}


def runes(count, rule):
    return "rune_order", "logic", {"runes": count, "rule": rule}


def liar():
    return "liar", "logic", {}


def trial(minigame, score, difficulty=1, variant=None):
    p = {"minigame": minigame, "score": score, "difficulty": difficulty}
    if variant:
        p["variant"] = variant
    return "trial", "mastery", p


def duel(enemy, ward):
    return "duel", "combat", {"enemy": enemy, "ward": ward}


def traitor(residents, flag=None):
    p = {"residents": [{"name": n, "line": line, "traitor": bad} for n, line, bad in residents]}
    if flag:
        p["flag"] = flag
    return "traitor", "social", p


def dark(lanterns, radius=210):
    return "dark", "survival", {"lanterns": lanterns, "radius": radius}


def haven(warden, residents, phrases, answer):
    return "haven", "social", {"warden": warden, "residents": [{"name": n, "line": line} for n, line in residents],
                               "phrases": phrases, "answer": answer}


def guardian(gid, name, sprite, dtype, hp, dmg, phases, parley=None):
    g = {"id": gid, "name": name, "sprite": sprite, "dtype": dtype, "hp_mult": hp, "dmg_mult": dmg,
         "phases": [{"threshold": th, "name": n} for th, n in phases], "rewards": {"xp": 0, "gold": 0}}
    p = {"guardian": g}
    if parley:
        p["parley"] = parley
    return "guardian", "combat", p


def parley(condition, title, options, flag):
    return {"condition": condition, "title": title, "flag": flag,
            "options": [{"text": text, "reply": reply, "ends": ends} for text, reply, ends in options]}


def secret(kind, relic=None, lore=None, seconds=None, result=None):
    s = {"type": kind}
    for key, val in (("relic", relic), ("lore", lore), ("seconds", seconds), ("result", result)):
        if val is not None:
            s[key] = val
    return s


F = {}


def floor(n, name, intro, challenge, sec=None, event=None, after=None, masters=None, clue=None):
    kind, ftype, params = challenge
    rec = {"floor": n, "name": name, "intro": intro, "kind": kind, "type": ftype, "params": params,
           "secret": sec, "event": event, "after": after, "memory": f"mem_{n:03d}" if n % 5 == 0 else None,
           "haven": kind == "haven", "masters": masters or []}
    if clue:
        rec["clue"] = clue
    F[n] = rec


# ================================================================ 1-10 The Threshold
floor(1, L("The Clerk's Hall", "Зал писцов"),
      L("Desks, ink and a Registry clerk who writes your name before you have said it. Beyond the desks, the first beasts of the Tower.",
        "Столы, чернила и писец Реестра, который записывает твоё имя раньше, чем ты его назвал. За столами — первые твари Башни."),
      waves(count=2))
floor(2, L("The Porters' Stair", "Лестница носильщиков"),
      L("A sign on the wall: 'Porters carry. Climbers climb. Nobody drinks on the stair.' The porters' potion crates are nailed shut.",
        "Табличка на стене: «Носильщики носят. Восходящие восходят. На лестнице никто не пьёт». Ящики с зельями заколочены."),
      waves("no_potions", 2), sec=secret("no_potion", relic="porters_token"))
floor(3, L("Six Marks", "Шесть меток"),
      L("Climbers before you hid their marks in this hall so that the next ones would learn to look up. Some marks are on the ledges.",
        "Восходящие до тебя спрятали в этом зале свои метки, чтобы следующие научились смотреть вверх. Часть меток на уступах."),
      sigils(4))
floor(4, L("The Counting Room", "Счётная"),
      L("Four runes and a tablet. The Registry trains its clerks here: light the runes from the smallest number to the largest.",
        "Четыре руны и табличка. Здесь Реестр учит писцов: зажечь руны от меньшего числа к большему."),
      runes(4, "ascending"), sec=secret("statue", lore="registry_founding", seconds=6),
      clue=L("The tablet: 'Count up, as a clerk counts coin.' A statue in the corner has stood here longer than the desks.",
             "Табличка: «Считай вверх, как писец считает монеты». Статуя в углу стоит здесь дольше столов."))
floor(5, L("First Landing", "Первая площадка"),
      L("The Registry's outpost. Climbers rest, trade and look for teachers. The stair clerk lets nobody up without the Registry's motto.",
        "Застава Реестра. Восходящие отдыхают, торгуют и ищут учителей. Писец лестницы не пускает наверх без девиза Реестра."),
      haven(L("Stair clerk", "Писец лестницы"),
            [(L("Old porter", "Старый носильщик"), L("The motto? Starts with 'One stair', same as every year.",
                                                     "Девиз? Начинается с «Одна лестница», как каждый год.")),
             (L("Tired climber", "Уставший восходящий"),
              L("Last year it ended with 'one name'. They changed it after someone's name went missing from the books.",
                "В прошлом году он кончался на «одно имя». Его сменили, когда чьё-то имя пропало из книг.")),
             (L("Registry scribe", "Писарь Реестра"),
              L("Climbers mock the new motto. It says every one of them owes something, and only one thing.",
                "Восходящие смеются над новым девизом. Он говорит, что каждый из них что-то должен, и только одно."))],
            [L("One stair, one name.", "Одна лестница, одно имя."), L("One stair, one debt.", "Одна лестница, один долг."),
             L("Two stairs, one debt.", "Две лестницы, один долг."), L("One stair, no debt.", "Одна лестница, без долгов.")], 1),
      masters=["odran", "brannoch"])
floor(6, L("The Practice Yard", "Учебный двор"),
      L("Brannoch's students left their wooden posts here. A note: 'Today you fight with your techniques only. The arm that swings without thinking stays down.'",
        "Ученики Бранноха оставили здесь деревянные столбы. Записка: «Сегодня бьёшь только техниками. Рука, которая машет без мысли, остаётся опущенной»."),
      waves("no_basic", 2))
floor(7, L("The Three Doors", "Три двери"),
      L("Three statues guard three doors. One statue lies. The Registry calls this floor 'the first honest question'.",
        "Три статуи стерегут три двери. Одна статуя лжёт. Реестр называет этот этаж «первым честным вопросом»."),
      liar(), sec=secret("no_mistakes", relic="first_honest_coin"))
floor(8, L("The Waiting Room", "Зал ожидания"),
      L("Three climbers are stuck here, waiting for a group to go up with. A Registry notice says one of the morning group was a scout of the Hand of Ashar.",
        "Здесь застряли трое восходящих, ждут группу, чтобы идти дальше. В объявлении Реестра сказано: один из утренней группы — разведчик Руки Ашара."),
      traitor([(L("Mott, porter", "Мотт, носильщик"),
                L("I came up with the morning group. Twelve of us. The stairs took three.", "Я поднялся с утренней группой. Нас было двенадцать. Лестница забрала троих."), False),
               (L("Selka, scribe", "Селка, писарь"),
                L("Twelve in the morning group, I counted them for the Registry. Three fell on the stairs.", "В утренней группе двенадцать, я считала для Реестра. Трое упали на лестнице."), False),
               (L("Fenn, hunter", "Фенн, охотник"),
                L("Morning group? I was in it. Nine of us, nobody lost. Easy climb.", "Утренняя группа? Я в ней был. Нас девять, никто не потерялся. Лёгкий подъём."), True)],
              flag="hand_scout_caught"))
floor(9, L("The Lampless Hall", "Зал без ламп"),
      L("The lamps on this floor were broken on purpose. Three lanterns are still whole, if you can find them.",
        "Лампы на этом этаже разбиты нарочно. Три фонаря ещё целы, если их найти."),
      dark(3), sec=secret("untouched", relic="lamplighters_wick"))
floor(10, L("The Gate That Counts", "Врата, что считают"),
      L("The Gatekeeper counts every climber who passes. He has counted you before. The number did not match.",
        "Привратник считает каждого восходящего. Тебя он уже считал. Число не сошлось."),
      guardian("gatekeeper", L("The Gatekeeper Who Counts", "Привратник-счетовод"), "knight", "physical", 7, 1.3,
               [(0.6, L("Second Ledger", "Вторая книга")), (0.25, L("Final Tally", "Последний итог"))],
               parley("flag:knows_gate_count", L("The Gatekeeper's ledger", "Книга Привратника"),
                      [(L("You counted me twice. I died at your gate and came back.",
                          "Ты посчитал меня дважды. Я умер у твоих ворот и вернулся."),
                        L("He looks at the ledger a long time. Then he strikes out a line and steps aside.",
                          "Он долго смотрит в книгу. Потом вычёркивает строку и отходит в сторону."), True),
                       (L("Count again.", "Посчитай заново."), L("'I always count again.' He raises the axe.",
                                                                 "«Я всегда считаю заново». Он поднимает топор."), False)],
                      "gatekeeper_recounted")))

# ================================================================ 11-20 The Grey Orchard
floor(11, L("Bark Ceiling", "Потолок из коры"),
      L("Roots hang from above like ropes. The orchard's wolves hunt in packs and come in turns.",
        "Корни свисают сверху, как канаты. Волки сада охотятся стаями и приходят по очереди."),
      waves(count=3))
floor(12, L("The Grafting Rows", "Ряды прививок"),
      L("Every tree here is grafted from two others. The Seedwardens hid grafting marks among them; some are high in the branches.",
        "Каждое дерево здесь привито от двух других. Хранители Семян спрятали среди них метки прививки; часть — высоко в ветвях."),
      sigils(5), sec=secret("ledge", relic="grey_seed"))
floor(13, L("Spore Fog", "Споровый туман"),
      L("The air here eats at the lungs. The Seedwardens planted warding stones; near a lit one you can breathe.",
        "Воздух здесь разъедает лёгкие. Хранители поставили обережные камни: рядом с зажжённым можно дышать."),
      survive(40, every=4.5, cap=5, drain=0.012, wards=3))
floor(14, L("Rings of the Old Tree", "Кольца старого дерева"),
      L("Runes cut into a stump. The tablet beside it is in the Seedwardens' hand.",
        "Руны, вырезанные на пне. Рядом табличка почерком Хранителей Семян."),
      runes(5, "descending"),
      clue=L("The tablet: 'Read the rings from the oldest inward... no, from the outside in. The outer ring is the largest number.'",
             "Табличка: «Читай кольца от старшего внутрь... нет, снаружи внутрь. Внешнее кольцо — самое большое число»."))
floor(15, L("The Seedwardens' Grove", "Роща Хранителей"),
      L("A village of the Seedwardens under the largest tree. Their gate-keeper asks for the grove's word before anyone may climb on.",
        "Деревня Хранителей Семян под самым большим деревом. Привратник рощи требует слово рощи, прежде чем пустить выше."),
      haven(L("Grove gate-keeper", "Привратник рощи"),
            [(L("Child with a basket", "Ребёнок с корзинкой"),
              L("The word is a tree name! Granny says it's the tree that grows back after fire.", "Слово — это имя дерева! Бабушка говорит, это дерево, которое отрастает после пожара.")),
             (L("Seedwarden", "Хранитель Семян"),
              L("Not the oak. Oaks die in fire, whatever the songs say.", "Не дуб. Дубы гибнут в огне, что бы ни пели в песнях.")),
             (L("Beekeeper", "Пасечник"),
              L("Birch burns like paper, the ash tree sprouts from its own roots after a fire. Don't mix them up.",
                "Берёза горит как бумага, а ясень после пожара даёт побеги от корней. Не путай."))],
            [L("Oak.", "Дуб."), L("Birch.", "Берёза."), L("Ash tree.", "Ясень."), L("Willow.", "Ива.")], 2),
      masters=["tamsin"])
floor(16, L("The Thief in the Orchard", "Вор в саду"),
      L("Someone has been cutting the grey branches that keep the orchard alive. Four pickers worked here today.",
        "Кто-то срезает серые ветви, на которых держится сад. Сегодня здесь работали четверо сборщиков."),
      traitor([(L("Hale, picker", "Хейл, сборщик"),
                L("I picked the east rows alone all day. Nobody else came east.", "Весь день собирал на восточных рядах один. На восток больше никто не приходил."), False),
               (L("Bryn, picker", "Брин, сборщица"),
                L("I worked the west rows with Corra. Neither of us left the other.", "Я работала на западных рядах с Коррой. Ни одна из нас не отходила от другой."), False),
               (L("Corra, picker", "Корра, сборщица"),
                L("Bryn and I were together on the west rows the whole day.", "Мы с Брин весь день были вместе на западных рядах."), False),
               (L("Dunmore, picker", "Данмор, сборщик"),
                L("I was on the east rows with Hale all day. He'll tell you.", "Я весь день был на восточных рядах с Хейлом. Он подтвердит."), True)],
              flag="orchard_spared"))
floor(17, L("Root Hollow", "Корневая яма"),
      L("A pit under the roots, dark as a cellar. The Seedwardens keep lanterns here for the night harvest.",
        "Яма под корнями, тёмная, как погреб. Хранители держат здесь фонари для ночного сбора."),
      dark(4))
floor(18, L("The Rival", "Соперница"),
      L("A climber in grey leathers waits on the stair. She is a Registry ranker, she says, and nobody passes her floor without proving something. Her armour stops anything but a technique.",
        "На лестнице ждёт восходящая в серой коже. Говорит, что она ранкер Реестра и через её этаж никто не проходит, ничего не доказав. Её доспех держит всё, кроме техники."),
      duel("bandit", "skills"), event="ev_dara_rival")
floor(19, L("Pruning Season", "Пора обрезки"),
      L("The orchard is pruning itself. Branches fall without warning. Do not get hit: the Seedwardens test their apprentices here.",
        "Сад обрезает сам себя. Ветви падают без предупреждения. Не попадайся под удары: здесь Хранители испытывают учеников."),
      waves("untouched", 2, max_hits=4), sec=secret("quick", relic="pruning_hook", seconds=70))
floor(20, L("The Pruner", "Обрезчик"),
      L("The orchard's guardian cuts away whatever is sick. It decided long ago that climbers are a sickness.",
        "Страж сада срезает всё больное. Давным-давно он решил, что восходящие — болезнь."),
      guardian("pruner", L("The Pruner", "Обрезчик"), "golem", "poison", 8, 1.35,
               [(0.5, L("Second Growth", "Вторая поросль"))],
               parley("flag:orchard_spared", L("The Pruner listens", "Обрезчик слушает"),
                      [(L("The one who cut your grey branches is caught. The orchard is not sick.",
                          "Того, кто резал твои серые ветви, поймали. Сад не болен."),
                        L("The shears stop. The Pruner turns back to the trees.", "Ножницы замирают. Обрезчик поворачивается к деревьям."), True),
                       (L("Then cut me.", "Тогда режь меня."), L("It does.", "Он режет."), False)],
                      "pruner_spared")))

# ================================================================ 21-30 The Drowned Stair
floor(21, L("Salt Landing", "Соляная площадка"),
      L("Water to the knees. The drowned climb out of it in waves. A Brine Compact boatman watches and does not help.",
        "Вода по колено. Утопленники выходят из неё волнами. Лодочник Солёного договора смотрит и не помогает."),
      waves(count=3))
floor(22, L("The Tide Clock", "Часы прилива"),
      L("The water rises every few seconds. Hold out until the tide turns. Lit wards keep the cold off.",
        "Вода поднимается каждые несколько секунд. Продержись, пока прилив не повернёт. Зажжённые обереги не пускают холод."),
      survive(45, every=3.5, cap=6, drain=0.01, wards=3))
floor(23, L("The Pressure Gauge", "Манометр"),
      L("A Brine Compact pump keeps this floor dry. Its gauge is broken. Hold the pressure in the band by hand, as the pumpmen do.",
        "Насос Солёного договора держит этаж сухим. Его манометр сломан. Держи давление в полосе вручную, как насосники."),
      trial("energy_hold", 60, 2))
floor(24, L("Echo Chamber", "Эхо-камера"),
      L("Runes that light up in an order and fade. The Compact's divers learn to repeat what the echo says.",
        "Руны загораются по порядку и гаснут. Ныряльщики договора учатся повторять то, что говорит эхо."),
      runes(5, "echo"), sec=secret("no_mistakes", relic="drowned_lantern"))
floor(25, L("The Compact's Moorings", "Причал договора"),
      L("Boats tied to the stair rails. The Brine Compact runs the passage up. The ferryman asks for the toll word.",
        "Лодки, привязанные к перилам. Солёный договор держит переправу наверх. Перевозчик спрашивает слово пошлины."),
      haven(L("Ferryman", "Перевозчик"),
            [(L("Net-mender", "Чинильщица сетей"),
              L("The toll word is a number of knots. Always odd, the Compact hates even numbers.", "Слово пошлины — число узлов. Всегда нечётное, договор ненавидит чётные.")),
             (L("Diver", "Ныряльщик"),
              L("More than three, I know that. Three knots is for children.", "Больше трёх, это я знаю. Три узла — для детей.")),
             (L("Drunk sailor", "Пьяный матрос"),
              L("Fewer than nine! Nine knots is the drowning knot, nobody says that.", "Меньше девяти! Девять узлов — узел утопленника, его не говорят."))],
            [L("Three knots.", "Три узла."), L("Six knots.", "Шесть узлов."), L("Seven knots.", "Семь узлов."),
             L("Nine knots.", "Девять узлов.")], 2),
      masters=["hollin"])
floor(26, L("The Drowned Duelist", "Утонувший дуэлянт"),
      L("A drowned knight still guards the stair. The water slows its turn: it cannot guard its back.",
        "Утонувший рыцарь всё ещё стережёт лестницу. Вода замедляет его поворот: спину он не прикрывает."),
      duel("skeleton", "back"))
floor(27, L("The Brother", "Брат"),
      L("A young man sits on the steps with a Cult of the Deep mark on his hand. He knows your face. You know his name before he says it: Ivo.",
        "На ступенях сидит юноша со знаком Культа Глубин на руке. Он знает твоё лицо. Ты знаешь его имя раньше, чем он его называет: Иво."),
      waves(count=2), event="ev_ivo_stair")
floor(28, L("Black Water", "Чёрная вода"),
      L("No light reaches this floor. Divers leave lanterns on the posts for each other.",
        "Свет сюда не доходит. Ныряльщики оставляют друг другу фонари на столбах."),
      dark(3, radius=180), sec=secret("untouched", relic="bell_tongue"))
floor(29, L("The Bell Ringers", "Звонари"),
      L("The Tide-Bell's ringers live here. One of them rang it early in your last life. Listen to them before the bell.",
        "Здесь живут звонари Колокола Прилива. Один из них в прошлой жизни ударил в него раньше времени. Выслушай их до колокола."),
      traitor([(L("Head ringer", "Старший звонарь"),
                L("The bell rings at high tide. Never before. I keep the tide book myself.", "Колокол звонит в полный прилив. Никогда раньше. Книгу приливов веду я сам."), False),
               (L("Young ringer", "Молодой звонарь"),
                L("High tide is at the third mark today. The head ringer showed me.", "Полный прилив сегодня на третьей отметке. Старший показал мне."), False),
               (L("Rope keeper", "Хранитель верёвок"),
                L("High tide is at the first mark today. I'd ring at the first mark, to be safe.", "Полный прилив сегодня на первой отметке. Я бы ударил на первой, для верности."), True)],
              flag="bell_ringer_caught"))
floor(30, L("The Tide-Bell", "Колокол Прилива"),
      L("A bell the size of a house hangs over the water. In your last life Lira died under it. This time you know how it sounds.",
        "Над водой висит колокол размером с дом. В прошлой жизни под ним погибла Лира. В этот раз ты знаешь, как он звучит."),
      guardian("tide_bell", L("The Tide-Bell", "Колокол Прилива"), "wraith", "ice", 9, 1.4,
               [(0.66, L("Rising Tide", "Прилив")), (0.33, L("Drowning Peal", "Тонущий звон"))],
               parley("relic:bell_tongue", L("The bell's tongue", "Язык колокола"),
                      [(L("Strike the bell with its own tongue, backwards.", "Ударить колокол его же языком, в обратную сторону."),
                        L("The note goes down instead of up. The water falls back. The bell is silent.",
                          "Нота идёт вниз, а не вверх. Вода отступает. Колокол молчит."), True),
                       (L("Throw the tongue into the water.", "Бросить язык в воду."),
                        L("The bell rings anyway.", "Колокол всё равно звонит."), False)],
                      "tide_bell_silenced")))

# ================================================================ 31-40 The Clockless City
floor(31, L("Stopped Square", "Остановившаяся площадь"),
      L("A market square where every clock shows the same minute. Street thieves work the crowd in groups.",
        "Рыночная площадь, где все часы показывают одну и ту же минуту. Карманники работают толпой."),
      waves(count=3))
floor(32, L("The Clockmaker's Shop", "Мастерская часовщика"),
      L("A clockmaker left his gears in two piles: odd teeth and even teeth. The runes on his bench want the same order.",
        "Часовщик разложил шестерни на две кучки: с нечётным числом зубцов и с чётным. Руны на верстаке хотят того же порядка."),
      runes(6, "odd_even"),
      clue=L("A note on the bench: 'Odd ones first, smallest to largest. Then the even ones, the same way.'",
             "Записка на верстаке: «Сначала нечётные, от меньшего к большему. Потом чётные, так же»."))
floor(33, L("Bell Tower Without Bells", "Колокольня без колоколов"),
      L("The Hour Choir took the bells away. What is left is rhythm: strike when the mark reaches the line.",
        "Часовой хор унёс колокола. Остался ритм: бей, когда метка дойдёт до черты."),
      trial("sword_rhythm", 60, 2))
floor(34, L("Curfew", "Комендантский час"),
      L("The city guard has orders to seize anyone on the street. Hold out until the curfew bell that never rings... rings.",
        "У стражи приказ хватать всех на улице. Продержись, пока колокол комендантского часа, который никогда не звонит... не зазвонит."),
      survive(50, every=3.5, cap=7))
floor(35, L("The Choir House", "Дом хора"),
      L("The Hour Choir's hall, where time is kept still. Kain, a teacher with an odd reputation, lives in its cellar. The choir's doorkeeper asks for the hour.",
        "Зал Часового хора, где время держат неподвижным. В его подвале живёт Каин, учитель со странной славой. Привратник хора спрашивает час."),
      haven(L("Choir doorkeeper", "Привратник хора"),
            [(L("Choir boy", "Певчий"), L("The answer is an hour on the clock face, between one and twelve.", "Ответ — час на циферблате, от одного до двенадцати.")),
             (L("Lamplighter", "Фонарщик"), L("It's the hour all the clocks stopped at, of course.", "Это час, на котором остановились все часы, конечно.")),
             (L("Beggar", "Нищий"), L("Look at any clock in the square: both hands point straight down, together.", "Посмотри на любые часы на площади: обе стрелки смотрят прямо вниз, вместе."))],
            [L("Twelve.", "Двенадцать."), L("Six.", "Шесть."), L("Half past six.", "Половина седьмого."), L("Three.", "Три.")], 2),
      masters=["kain"])
floor(36, L("The Watchmen", "Дозорные"),
      L("A watch post of the city. Its captain's sword is enchanted against magic and blades alike, unless it is struck right after a dodge.",
        "Пост городской стражи. Меч капитана зачарован и от магии, и от клинков, если только удар не идёт сразу после уклонения."),
      duel("knight", "after_dash"))
floor(37, L("The Archive Clerk", "Архивариус"),
      L("A city clerk keeps records of everyone who passed. Someone has been paying him to forget one name: Corvin Vale's.",
        "Городской архивариус записывает всех, кто проходит. Кто-то платит ему, чтобы он забыл одно имя: Корвина Вейла."),
      sigils(5), sec=secret("statue", relic="corvin_seal", seconds=7))
floor(38, L("Lightless Quarter", "Квартал без света"),
      L("The lamplighters went on strike. Light the street lanterns yourself.",
        "Фонарщики бастуют. Зажги уличные фонари сам."),
      dark(4))
floor(39, L("The Choir's Informer", "Осведомитель хора"),
      L("Somebody tells the Hour Choir everything the climbers plan. Three locals offer to help you; one of them is the informer.",
        "Кто-то пересказывает Часовому хору все планы восходящих. Трое местных предлагают помощь; один из них — осведомитель."),
      traitor([(L("Locksmith", "Слесарь"),
                L("I never go near the Choir House. They pay badly and talk worse.", "Я к Дому хора не хожу. Платят плохо, говорят ещё хуже."), False),
               (L("Seamstress", "Швея"),
                L("Your friend Kain? I've never met him. I don't know anyone in that house.", "Твой друг Каин? Никогда его не видела. Я никого в том доме не знаю."), False),
               (L("Candle seller", "Продавец свечей"),
                L("Kain the teacher? Lives in the cellar, likes his tea cold. Never been there myself, of course.",
                  "Каин-учитель? Живёт в подвале, пьёт холодный чай. Сам я там, конечно, не бывал."), True)],
              flag="kain_unmasked"))
floor(40, L("The Stopped Choir", "Остановленный хор"),
      L("The choir that stopped every clock in the city stands here, singing one held note. It has held it for three hundred years.",
        "Хор, остановивший все часы города, стоит здесь и поёт одну тянущуюся ноту. Тянет её триста лет."),
      guardian("stopped_choir", L("The Stopped Choir", "Остановленный хор"), "shadow", "shadow", 9, 1.45,
               [(0.6, L("Second Voice", "Второй голос")), (0.3, L("Breath Run Out", "Кончилось дыхание"))],
               parley("flag:kain_unmasked", L("The held note", "Тянущаяся нота"),
                      [(L("Your informer is gone. Nobody is listening for you any more. Let the note end.",
                          "Твой осведомитель раскрыт. Тебя больше никто не слушает. Дай ноте закончиться."),
                        L("The note breaks. Somewhere below, every clock in the city ticks once.",
                          "Нота обрывается. Где-то внизу все часы города разом делают один удар."), True),
                       (L("Sing with them.", "Петь с ними."), L("Your voice is not enough.", "Твоего голоса не хватает."), False)],
                      "choir_released")))

# ================================================================ 41-50 Ember Reach
floor(41, L("The Cooling Yard", "Остывочный двор"),
      L("Glass cools here in rows. Scorpions come for the warmth. Your techniques are sealed by the heat: fight with the blade.",
        "Здесь рядами остывает стекло. Скорпионы приходят погреться. Жар запечатывает техники: дерись клинком."),
      waves("no_skills", 3))
floor(42, L("The Furnace Gauge", "Мера печи"),
      L("A Glasswright furnace with two flues. Keep both fires in the band at once, or the glass cracks.",
        "Печь стеклодувов с двумя дымоходами. Держи оба огня в полосе одновременно, иначе стекло треснет."),
      trial("energy_hold", 65, 3, variant="twin"))
floor(43, L("The Lens Rows", "Ряды линз"),
      L("Runes etched into lenses. Read them as if in a mirror: the Glasswrights write backwards so that the glass reads forwards.",
        "Руны, вытравленные на линзах. Читай их как в зеркале: стеклодувы пишут наоборот, чтобы стекло читало прямо."),
      runes(5, "mirror"), sec=secret("no_mistakes", relic="glasswright_lens"))
floor(44, L("Heat Haze", "Марево"),
      L("The air shimmers and burns. The Glasswrights' cold stones are the only shelter.",
        "Воздух дрожит и жжёт. Холодные камни стеклодувов — единственное укрытие."),
      survive(50, every=4.0, cap=6, drain=0.014, wards=3))
floor(45, L("The Glasswrights' Hall", "Зал стеклодувов"),
      L("A guild hall made of glass. Saelis Wren teaches runes here, and only to ranked climbers. The hall's porter asks for the colour of the day.",
        "Гильдейский зал из стекла. Здесь Саэлис Рен учит рунам, и только ранкеров. Привратник зала спрашивает цвет дня."),
      haven(L("Glass porter", "Стекольный привратник"),
            [(L("Apprentice", "Ученица"), L("The colour of the day is the colour of the glass we pour today. Not clear glass, that's every day.",
                                            "Цвет дня — цвет стекла, которое льют сегодня. Не прозрачное, оно каждый день.")),
             (L("Furnace hand", "Кочегар"), L("Today we add copper. Copper never gives red in our furnaces, too cold.",
                                              "Сегодня добавляем медь. Красного медь в наших печах не даёт, слишком холодно.")),
             (L("Lens grinder", "Шлифовщик"), L("Copper in a cool furnace: blue, not green. Green is iron.",
                                                "Медь в нежаркой печи — синяя, не зелёная. Зелёный — это железо."))],
            [L("Clear.", "Прозрачный."), L("Red.", "Красный."), L("Green.", "Зелёный."), L("Blue.", "Синий.")], 3),
      masters=["saelis", "aurel"])
floor(46, L("The Smelters' Strike", "Стачка плавильщиков"),
      L("Smelters threw down their tools. Their foreman wears a glass coat that only techniques crack.",
        "Плавильщики бросили инструмент. Их бригадир носит стеклянную куртку, которую раскалывают только техники."),
      duel("cultist", "skills"))
floor(47, L("The Kiln Saint's Cell", "Келья Святого Печи"),
      L("An empty cell with a bed of glass. Aurel lived here before the Tower made him its guardian. His marks are hidden on the walls.",
        "Пустая келья со стеклянной постелью. Здесь жил Аурел, прежде чем Башня сделала его стражем. Его знаки спрятаны на стенах."),
      sigils(4, guards=False, hidden=True), sec=secret("statue", lore="kiln_saint", seconds=8, result="flag:kiln_truth"))
floor(48, L("The Ash Pit", "Зольная яма"),
      L("Below the furnaces it is dark and full of ash. Drakes nest here. Find the old furnace lamps.",
        "Под печами темно и полно золы. Здесь гнездятся драконы. Найди старые печные лампы."),
      dark(3))
floor(49, L("Burnt Hands", "Обожжённые руки"),
      L("A Glasswright who will not drink potions tests you: climb this floor without one, as she climbed it.",
        "Стеклодув, которая не пьёт зелий, проверяет тебя: пройди этот этаж без единого, как прошла она."),
      waves("no_potions", 3), sec=secret("untouched", relic="ember_glass_shard"))
floor(50, L("The Kiln Saint", "Святой Печи"),
      L("Aurel burns in the middle of the Reach. He was a healer once. The Tower gave him a fire and a stair to guard.",
        "Аурел горит посреди Предела. Когда-то он был лекарем. Башня дала ему огонь и лестницу, которую надо стеречь."),
      guardian("aurel", L("Aurel, the Kiln Saint", "Аурел, Святой Печи"), "cultist", "fire", 10, 1.5,
               [(0.6, L("White Heat", "Белый жар")), (0.3, L("Glass Rain", "Стеклянный дождь"))],
               parley("flag:kiln_truth", L("Aurel remembers", "Аурел вспоминает"),
                      [(L("You were a healer. You kept this fire small so it would not hurt anyone.",
                          "Ты был лекарем. Ты держал этот огонь маленьким, чтобы он никого не ранил."),
                        L("The fire sinks to a candle. 'Small,' he says. 'Yes. I remember small.'",
                          "Огонь опускается до свечи. «Маленьким, — говорит он. — Да. Я помню маленьким»."), True),
                       (L("Burn out.", "Сгори дотла."), L("He tries to.", "Он пытается."), False)],
                      "guardian_spared_50")))

# ================================================================ 51-60 The Hanging Isles
floor(51, L("The First Chain", "Первая цепь"),
      L("You climb out onto a rock hanging on a chain. The wind is strong and so are the drakes.",
        "Ты выходишь на скалу, висящую на цепи. Ветер сильный, драконы тоже."),
      waves(count=3))
floor(52, L("Kite Lines", "Нити змеев"),
      L("The Kite Clans train their young to dodge falling stones. They will let you try.",
        "Воздушные кланы учат молодых уворачиваться от падающих камней. Тебе дадут попробовать."),
      trial("reaction_dodge", 60, 3))
floor(53, L("The Clan Marks", "Знаки кланов"),
      L("Each clan carves its mark on the highest rock it has reached. Find them.",
        "Каждый клан вырезает знак на самой высокой скале, до которой добрался. Найди их."),
      sigils(6), sec=secret("ledge", relic="kite_spool"))
floor(54, L("Storm Front", "Грозовой фронт"),
      L("A storm passes between the isles. Hold on until it moves on.", "Между островами идёт гроза. Держись, пока она не уйдёт."),
      survive(55, every=3.2, cap=7))
floor(55, L("The Kite Market", "Рынок змеев"),
      L("Silk, rope and gossip. Dara Quill trains climbers here, for a price. The clan elder asks for the knot that holds a kite in a storm.",
        "Шёлк, верёвки и сплетни. Здесь за плату учит Дара Квилл. Старейшина клана спрашивает узел, который держит змея в грозу."),
      haven(L("Clan elder", "Старейшина клана"),
            [(L("Rope maker", "Канатчик"), L("A storm knot is never a slip knot. Slip knots let go.", "Грозовой узел — никогда не скользящий. Скользящий отпускает.")),
             (L("Kite child", "Ребёнок-змеевик"), L("It has a bird's name! All our good knots do.", "У него птичье имя! У всех наших хороших узлов птичьи.")),
             (L("Old flyer", "Старый лётчик"), L("Not the heron. The heron is for calm days.", "Не цапля. Цапля — для тихих дней."))],
            [L("The slip knot.", "Скользящий узел."), L("The heron.", "Цапля."), L("The swift.", "Стриж."), L("The carrick bend.", "Кэррик.")], 2),
      masters=["dara"])
floor(56, L("The Unbowed", "Несгибаемый"),
      L("Hask the Unbowed, a ranker, holds this rock against all comers. He turns slowly. Strike his back.",
        "Хаск Несгибаемый, ранкер, держит эту скалу против всех. Он медленно поворачивается. Бей в спину."),
      duel("golem", "back"), event="ev_hask")
floor(57, L("The Fallen Isle", "Упавший остров"),
      L("An isle that broke its chain and caught on the one below. Its runes are tilted, and their order mirrored.",
        "Остров, сорвавшийся с цепи и зацепившийся за нижний. Его руны перекошены, а порядок отражён."),
      runes(6, "mirror"))
floor(58, L("The Cut Rope", "Перерезанная верёвка"),
      L("Someone cut a bridge rope and a clan lost three flyers. Four clan members were near the rope.",
        "Кто-то перерезал верёвку моста, и клан потерял трёх лётчиков. У верёвки были четверо из клана."),
      traitor([(L("Wren", "Рен"), L("I was flying, I never touched the rope. Ask the spotters.", "Я был в воздухе, верёвки не касался. Спроси наблюдателей."), False),
               (L("Spotter Ade", "Наблюдатель Адэ"), L("Wren was in the air the whole time. I watched him.", "Рен всё время был в воздухе. Я следил за ним."), False),
               (L("Spotter Lune", "Наблюдательница Луна"), L("Ade and I were together at the spotting post. Neither of us went near the rope.", "Мы с Адэ были вместе на посту. Никто из нас к верёвке не подходил."), False),
               (L("Rigger Tull", "Такелажник Талл"), L("The rope was cut with a knife from the air side. Only a flyer could do it. Wren did it.", "Верёвку срезали ножом со стороны воздуха. Это мог сделать только лётчик. Это Рен."), True)],
              flag="isle_saboteur_caught"))
floor(59, L("The Night Crossing", "Ночная переправа"),
      L("The clans cross at night with lanterns tied to the ropes. Light them.", "Кланы переходят ночью с фонарями на верёвках. Зажги их."),
      dark(4, radius=190), sec=secret("quick", relic="sky_compass", seconds=80))
floor(60, L("The Wind Without a Name", "Ветер без имени"),
      L("The clans say this wind once had a name and lost it. Since then it throws everyone off the isles.",
        "Кланы говорят, у этого ветра когда-то было имя, и он его потерял. С тех пор он сбрасывает всех с островов."),
      guardian("nameless_wind", L("The Wind Without a Name", "Ветер без имени"), "drake", "lightning", 10, 1.55,
               [(0.5, L("Gale Force", "Шквал")), (0.2, L("Eye of the Storm", "Глаз бури"))],
               parley("relic:kite_spool", L("The spool", "Катушка"),
                      [(L("Call it by the name on the clan spool: Tamar.", "Назвать его именем с клановой катушки: Тамар."),
                        L("The wind drops to a breeze and lifts the spool out of your hands, very gently.",
                          "Ветер стихает до бриза и очень бережно поднимает катушку из твоих рук."), True),
                       (L("Shout into it.", "Кричать в него."), L("It shouts back.", "Он кричит в ответ."), False)],
                      "wind_named")))

# ================================================================ 61-70 The Archive of Ash
floor(61, L("Burnt Stacks", "Сгоревшие стеллажи"),
      L("Shelves of burnt books. The ash is still warm. Things made of it walk between the stacks.",
        "Полки сгоревших книг. Пепел ещё тёплый. Между стеллажами ходит то, что из него сделано."),
      waves(count=3))
floor(62, L("The Reading Room", "Читальный зал"),
      L("The Quiet Order allows no noise here. Fight without dashing: the scuff of boots wakes the librarians.",
        "Тихий орден не допускает здесь шума. Дерись без рывков: шарканье будит библиотекарей."),
      waves("no_dash", 3))
floor(63, L("The Index", "Указатель"),
      L("A book as long as a road, with every name the Loom has ever woven. Your name is in it, many times.",
        "Книга длиной с дорогу, в ней каждое имя, которое когда-либо соткал Стан. Твоё имя там много раз."),
      sigils(5, guards=False, hidden=True), event="ev_index", sec=secret("no_mistakes", relic="index_shard"))
floor(64, L("The Catalogue Runes", "Каталожные руны"),
      L("A librarian's catalogue in runes. The Quiet Order echoes every reading.",
        "Библиотечный каталог в рунах. Тихий орден повторяет каждое чтение."),
      runes(6, "echo"))
floor(65, L("The Quiet Order", "Тихий орден"),
      L("Monks who copy what burns. Vey the Last Scribe and Ysolde the Cartographer live among them. The librarian asks for the shelf mark.",
        "Монахи, переписывающие то, что горит. Среди них живут Вей, Последний писец, и Изольда-картограф. Библиотекарь спрашивает шифр полки."),
      haven(L("Librarian", "Библиотекарь"),
            [(L("Copyist", "Переписчик"), L("Shelf marks are a letter and a number.", "Шифр — буква и число.")),
             (L("Novice", "Послушник"), L("The letter is the first letter of 'Loom'.", "Буква — первая буква слова «Loom», Стан.")),
             (L("Blind monk", "Слепой монах"), L("The number is how many Artefacts there are. Not the Hearts, the Artefacts.",
                                                  "Число — сколько всего Артефактов. Не Сердец, Артефактов."))],
            [L("L-2.", "L-2."), L("L-9.", "L-9."), L("A-9.", "A-9."), L("L-10.", "L-10.")], 1),
      masters=["vey", "ysolde"])
floor(66, L("The Censor's Clerk", "Писец Цензора"),
      L("A clerk of the Censor guards the stair. His ink burns blades. Only techniques reach him.",
        "Лестницу стережёт писец Цензора. Его чернила жгут клинки. Достают до него только техники."),
      duel("wraith", "skills"))
floor(67, L("The Unlit Wing", "Неосвещённое крыло"),
      L("A wing of the Archive where lamps are forbidden. The Order hid reading lanterns anyway.",
        "Крыло Архива, где лампы запрещены. Орден всё равно спрятал там лампы для чтения."),
      dark(5, radius=180))
floor(68, L("The Thousand Second Test", "Испытание тысячи секунд"),
      L("Vey's students sit here and keep two balances at once: breath and pulse.", "Ученики Вея сидят здесь и держат два равновесия сразу: дыхание и пульс."),
      trial("meditation", 65, 3, variant="twofold"), sec=secret("no_mistakes", lore="nine_artefacts"))
floor(69, L("The Forger", "Подделыватель"),
      L("Someone in the Archive forges entries in the Index. Three copyists work on the volume with your name.",
        "Кто-то в Архиве подделывает записи в Указателе. Над томом с твоим именем работают трое переписчиков."),
      traitor([(L("Copyist Arn", "Переписчик Арн"), L("I copy in black ink only. The Order forbids any other.", "Я пишу только чёрными чернилами. Орден запрещает другие."), False),
               (L("Copyist Mae", "Переписчица Мэй"), L("Black ink, always. The forged lines are in brown ink, I saw them.", "Всегда чёрными. Поддельные строки — коричневыми, я видела."), False),
               (L("Copyist Brenn", "Переписчик Бренн"), L("I never saw the forged lines. Shame about your name, though: struck out three times, page four hundred.", "Поддельных строк я не видел. Жаль только твоё имя: вычеркнуто трижды, страница четыреста."), True)],
              flag="forger_caught"))
floor(70, L("The Censor", "Цензор"),
      L("The Censor strikes names from the Index so that the Loom forgets them. Yours is next on his list.",
        "Цензор вычёркивает имена из Указателя, чтобы Стан их забыл. Твоё — следующее в его списке."),
      guardian("censor", L("The Censor", "Цензор"), "knight", "shadow", 11, 1.6,
               [(0.6, L("Red Ink", "Красные чернила")), (0.3, L("Blank Page", "Чистая страница"))],
               parley("flag:index_read", L("The Censor's list", "Список Цензора"),
                      [(L("Read your own name aloud. It is on your list too.", "Прочти вслух своё имя. Оно тоже в твоём списке."),
                        L("He reads it. He keeps reading it. He puts the pen down.", "Он читает его. Читает снова и снова. Он кладёт перо."), True),
                       (L("Strike mine, then.", "Тогда вычеркни моё."), L("He tries. The ink will not take.", "Он пытается. Чернила не ложатся."), False)],
                      "censor_stopped")))

# ================================================================ 71-80 The Inverted Kingdom
floor(71, L("The Upside-Down Gate", "Перевёрнутые ворота"),
      L("You walk on the ceiling of a kingdom. Its soldiers march below your feet and then turn to face you.",
        "Ты идёшь по потолку королевства. Его солдаты маршируют под твоими ногами, а потом поворачиваются к тебе."),
      waves(count=4))
floor(72, L("The Court of Questions", "Суд вопросов"),
      L("Three judges, three doors. One judge always lies. The kingdom calls this justice.",
        "Три судьи, три двери. Один судья всегда лжёт. Королевство называет это правосудием."),
      liar())
floor(73, L("The War Table", "Военный стол"),
      L("A general hanging upside down offers a game of war. Beat him and he shows you the stair.",
        "Генерал, висящий вниз головой, предлагает сыграть в войну. Обыграй его — он покажет лестницу."),
      trial("tactics", 65, 3))
floor(74, L("The Untouched Guard", "Неприкасаемая стража"),
      L("Royal guards duel by the old rule: whoever is touched three times loses.", "Королевская стража дерётся по старому правилу: кого коснулись трижды — проиграл."),
      waves("untouched", 3, max_hits=3), sec=secret("untouched", relic="inverted_crown_pin"))
floor(75, L("The Exiles' Cellar", "Подвал изгнанников"),
      L("Those the kingdom judged guilty live here, right way up. Their gate-keeper asks for the kingdom's sentence.",
        "Те, кого королевство признало виновными, живут здесь, головой вверх. Их привратник спрашивает приговор королевства."),
      haven(L("Exiles' gate-keeper", "Привратник изгнанников"),
            [(L("Exiled knight", "Изгнанный рыцарь"), L("The sentence always starts with 'Up'.", "Приговор всегда начинается со слова «Вверх».")),
             (L("Exiled cook", "Изгнанный повар"), L("It isn't death. The kingdom doesn't kill. It turns people over.", "Это не смерть. Королевство не убивает. Оно переворачивает людей.")),
             (L("Exiled child", "Изгнанный ребёнок"), L("They told me: 'Up is down for you now.'", "Мне сказали: «Теперь для тебя верх — это низ»."))],
            [L("Down is death.", "Вниз — смерть."), L("Up is down for you now.", "Теперь для тебя верх — это низ."),
             L("Up to the gallows.", "Вверх, на виселицу."), L("Up is death.", "Вверх — смерть.")], 1))
floor(76, L("The King's Champion", "Королевский поборник"),
      L("The champion's armour bends every blow except one struck from behind, where the king cannot see.",
        "Доспех поборника отводит любой удар, кроме нанесённого сзади, где король не видит."),
      duel("knight", "back"))
floor(77, L("The Mirror Hall", "Зеркальный зал"),
      L("Runes in a hall of mirrors. Everything here is reflected, including the order.", "Руны в зеркальном зале. Здесь всё отражено, и порядок тоже."),
      runes(7, "mirror"), sec=secret("statue", lore="inverted_king", seconds=8))
floor(78, L("The Dungeon Above", "Темница наверху"),
      L("The kingdom's dungeon is at the top, of course. No light. Find the jailers' lamps.",
        "Темница королевства, разумеется, наверху. Света нет. Найди лампы тюремщиков."),
      dark(5))
floor(79, L("The Siege", "Осада"),
      L("The kingdom is besieged by its own reflection. Hold the wall until the siege lifts.",
        "Королевство осаждает его собственное отражение. Держи стену, пока осаду не снимут."),
      survive(60, every=3.0, cap=8))
floor(80, L("The Crowned Reflection", "Коронованное отражение"),
      L("On the throne sits someone with your face and a crown. It is what you become in one of your endings.",
        "На троне сидит кто-то с твоим лицом и в короне. Это то, кем ты становишься в одной из своих концовок."),
      guardian("crowned_reflection", L("The Crowned Reflection", "Коронованное отражение"), "knight", "holy", 11, 1.65,
               [(0.6, L("Royal Decree", "Королевский указ")), (0.3, L("Usurper", "Узурпатор"))],
               parley("endings_seen >= 3", L("The reflection waits", "Отражение ждёт"),
                      [(L("I have worn that crown. It did not save anyone.", "Я носил эту корону. Она никого не спасла."),
                        L("The reflection takes the crown off and offers it to you. You do not take it. It fades.",
                          "Отражение снимает корону и протягивает тебе. Ты не берёшь. Оно бледнеет."), True),
                       (L("Give me the crown.", "Отдай мне корону."), L("It laughs with your voice.", "Оно смеётся твоим голосом."), False)],
                      "crown_refused")))

# ================================================================ 81-90 The Hollow Choir
floor(81, L("The Singing Hall", "Поющий зал"),
      L("An empty hall that sings in a voice like many people at once. Shadows come out of the song.",
        "Пустой зал поёт голосом, похожим на многих людей сразу. Из песни выходят тени."),
      waves(count=4))
floor(82, L("The Unwalked Hall", "Нехоженый зал"),
      L("Nobody has walked here in centuries. Do not use your techniques: the hall eats them.", "Здесь веками никто не ходил. Не используй техники: зал их съедает."),
      waves("no_skills", 3))
floor(83, L("The Wardens' Ward", "Обереги Стражей"),
      L("The Wardens of the Loom test every climber in the dark. Light the old lamps.", "Стражи Стана испытывают каждого восходящего в темноте. Зажги старые лампы."),
      dark(5, radius=170))
floor(84, L("The Warden's Circuit", "Схема стража"),
      L("A circuit of runes that turns as you trace it. Only those who remember can pass.", "Схема рун, которая поворачивается, пока ты её чертишь. Пройдут только те, кто помнит."),
      trial("rune_circuit", 70, 4, variant="unstable"))
floor(85, L("The Last Hearth", "Последний очаг"),
      L("The Wardens of the Loom keep the last warm room in the Tower. Their elder asks why you climb.",
        "Стражи Стана держат последнюю тёплую комнату в Башне. Их старший спрашивает, зачем ты поднимаешься."),
      haven(L("Elder Warden", "Старший страж"),
            [(L("Young Warden", "Молодой страж"), L("He doesn't want a reason. He wants the true one, and the true one is short.", "Ему не нужна причина. Ему нужна настоящая, а настоящая — короткая.")),
             (L("Old Warden", "Старый страж"), L("Climbers who say 'to win' are sent back down. Winning is what the Loom wants.", "Тех, кто говорит «чтобы победить», отправляют вниз. Победы хочет Стан.")),
             (L("Cook", "Повар"), L("He likes the ones who climb to end something, not to start something.", "Ему нравятся те, кто поднимается, чтобы что-то закончить, а не начать."))],
            [L("To win.", "Чтобы победить."), L("To become the new anchor.", "Чтобы стать новым якорем."),
             L("To end it.", "Чтобы это закончить."), L("Because the Registry told me to, and because I owe the dead an explanation.",
                                                        "Потому что так велел Реестр и потому что я должен мёртвым объяснение.")], 2))
floor(86, L("The Echo Choir", "Хор эха"),
      L("The choir sings a phrase and waits. Repeat it in runes.", "Хор поёт фразу и ждёт. Повтори её рунами."),
      runes(7, "echo"))
floor(87, L("The Faithless Warden", "Неверный страж"),
      L("One of the Wardens has already sold the last stair to the Hand of Ashar. Three Wardens stand at the door.",
        "Один из Стражей уже продал последнюю лестницу Руке Ашара. У двери стоят трое Стражей."),
      traitor([(L("Warden Ilse", "Страж Ильза"), L("Corm taught me this door, and he taught Pell after me. The Hand has never set foot here.", "Корм учил меня держать эту дверь, а после меня — Пелла. Рука сюда ни разу не ступала."), False),
               (L("Warden Corm", "Страж Корм"), L("I have kept this door forty-one years. Every Warden here learned it from me.", "Я держу эту дверь сорок один год. Каждый страж здесь учился у меня."), False),
               (L("Warden Pell", "Страж Пелл"), L("I am the oldest here. I was at this door before both of them, forty-five years.", "Я тут старший. Я был у этой двери раньше их обоих, сорок пять лет."), True)],
              flag="warden_traitor_caught"))
floor(88, L("The Long Note", "Долгая нота"),
      L("The Hollow Choir holds one note for as long as you can hold out against what it calls.", "Полый хор тянет одну ноту так долго, сколько ты выстоишь против того, что она зовёт."),
      survive(70, every=2.8, cap=9), sec=secret("no_potion", relic="hollow_reed"))
floor(89, L("The Duel of Breaths", "Поединок дыханий"),
      L("A Warden who has not breathed in a century. Only a strike right after you dodge reaches him.",
        "Страж, который не дышал сто лет. Достать его можно только ударом сразу после уклонения."),
      duel("wraith", "after_dash"))
floor(90, L("Warden Sorrow", "Страж Скорбь"),
      L("The last Warden. She has stopped every anchor before you, and she cried for each of them.",
        "Последний Страж. Она останавливала каждого якоря до тебя и плакала по каждому."),
      guardian("warden_sorrow", L("Warden Sorrow", "Страж Скорбь"), "wraith", "holy", 12, 1.7,
               [(0.66, L("First Grief", "Первое горе")), (0.33, L("Last Grief", "Последнее горе"))],
               parley("flag:ivo_saved | flag:tide_bell_silenced", L("Sorrow listens", "Скорбь слушает"),
                      [(L("This time someone did not die. Ask me who.", "В этот раз кто-то не умер. Спроси меня кто."),
                        L("She asks. You tell her. She stands aside and does not cry.", "Она спрашивает. Ты отвечаешь. Она отходит в сторону и не плачет."), True),
                       (L("Cry for me too.", "Поплачь и обо мне."), L("She already is.", "Она уже плачет."), False)],
                      "sorrow_comforted")))

# ================================================================ 91-100 The Unwritten
floor(91, L("The First Unwritten Floor", "Первый ненаписанный этаж"),
      L("No walls, no floor, a stair made of lines of text that have not been written yet.",
        "Ни стен, ни пола, лестница из строк, которые ещё не написаны."),
      waves(count=4))
floor(92, L("The Blank Stair", "Пустая лестница"),
      L("The stair forgets you as you climb. Hold on while it writes you back.", "Лестница забывает тебя, пока ты поднимаешься. Держись, пока она вписывает тебя обратно."),
      survive(70, every=2.6, cap=9, drain=0.012, wards=4))
floor(93, L("The Hundred Rewinds", "Сто перемоток"),
      L("Runes that were activated in every cycle before this one. Their order is the order of your deaths.",
        "Руны, которые зажигали в каждом цикле до этого. Их порядок — порядок твоих смертей."),
      runes(8, "descending"), sec=secret("no_mistakes", relic="anchor_splinter"))
floor(94, L("The Unwritten Duel", "Ненаписанный поединок"),
      L("Your own shadow from a cycle you do not remember. It knows your techniques and blocks everything else.",
        "Твоя тень из цикла, которого ты не помнишь. Она знает твои техники и блокирует всё остальное."),
      duel("shadow", "skills"))
floor(95, L("The Margin", "Поле страницы"),
      L("Where the people who did not fit the story live. Nexus waits here. The margin's keeper asks your real name.",
        "Здесь живут те, кто не поместился в историю. Здесь ждёт Нексус. Хранитель поля спрашивает твоё настоящее имя."),
      haven(L("Keeper of the margin", "Хранитель поля"),
            [(L("Forgotten climber", "Забытый восходящий"), L("Not the name the Registry wrote. That one is a number.", "Не то имя, что записал Реестр. То — номер.")),
             (L("Nexus", "Нексус"), L("Not 'Ashar'. I am what is left of Ashar. You are not him.", "Не «Ашар». Я — то, что осталось от Ашара. Ты не он.")),
             (L("Child of the margin", "Ребёнок поля"), L("The name you came back with, at the gate. The one they buried.", "Имя, с которым ты вернулся, у ворот. То, которое похоронили."))],
            [L("The Registry number.", "Номер в Реестре."), L("Ashar.", "Ашар."), L("The name I was buried with.", "Имя, с которым меня похоронили."),
             L("Anchor.", "Якорь.")], 2))
floor(96, L("The Last Lanterns", "Последние фонари"),
      L("Nothing here has ever been lit. You carry the only fire.", "Здесь никогда ничего не горело. Единственный огонь несёшь ты."),
      dark(6, radius=160))
floor(97, L("The Weaver's Test", "Испытание ткача"),
      L("A circuit that grows each time you trace it, as the Loom grows each cycle.", "Схема, которая растёт с каждым прочтением, как растёт Стан с каждым циклом."),
      trial("rune_circuit", 75, 5, variant="growth"))
floor(98, L("All Rules at Once", "Все правила сразу"),
      L("The Tower tests everything it taught you. No potions.", "Башня проверяет всё, чему научила. Без зелий."),
      waves("no_potions", 4))
floor(99, L("The Threshold of the Loom", "Порог Стана"),
      L("Three voices from three of your past lives speak about three doors. One of you lies.",
        "Три голоса из трёх твоих прошлых жизней говорят о трёх дверях. Один из тебя лжёт."),
      liar(), sec=secret("no_mistakes", relic="last_thread"))
floor(100, L("The Loom", "Стан"),
      L("The Loom fills the top of the Tower. In its middle is a knot, and the knot is you.",
        "Стан занимает вершину Башни. В его середине узел, и этот узел — ты."),
      guardian("the_knot", L("The Knot", "Узел"), "shadow", "shadow", 14, 1.8,
               [(0.75, L("First Thread", "Первая нить")), (0.5, L("Hundredth Thread", "Сотая нить")),
                (0.25, L("The Anchor's Thread", "Нить якоря"))],
               parley("endings_seen >= 6 & relic:last_thread & flag:index_read",
                      L("The knot", "Узел"),
                      [(L("Untie it. Not cut: untie, thread by thread, the way it was tied.",
                          "Развязать. Не разрубить: развязать, нить за нитью, так, как завязывали."),
                        L("It takes a long time. When the last thread comes loose, the Loom stops.",
                          "Это занимает много времени. Когда последняя нить отходит, Стан останавливается."), True),
                       (L("Cut it.", "Разрубить."), L("Every cut ties a new knot.", "Каждый удар завязывает новый узел."), False)],
                      "loom_unknotted")))

AFTER = {27: "ev_ivo_after", 30: "ev_bell_after", 63: "ev_index_after", 100: "ev_loom_after"}


def main():
    strata = []
    for sid, first, name, biome, backdrop, enemies, desc in STRATA:
        # 0.13: each stratum has its own painting once tools/art has produced it; until then the
        # nearest region painting (or the procedural tower) stands in
        painted = os.path.join(ROOT, "assets", "art", "bg", f"tower_{sid}.jpg")
        if os.path.exists(painted):
            backdrop = f"tower_{sid}"
        strata.append({"id": sid, "name": name, "first": first, "last": first + 9, "biome": biome,
                       "backdrop": backdrop, "enemies": enemies, "tint": TINTS[sid], "description": desc,
                       "hidden_until_reached": sid == "unwritten"})
    floors = []
    for n in range(1, 101):
        rec = F[n]
        rec["stratum"] = next(s["id"] for s in strata if s["first"] <= n <= s["last"])
        if n in AFTER:
            rec["after"] = AFTER[n]
        floors.append(rec)
    # opening floors of each stratum: waves with the stratum's first rule (floor 1 is the plain tutorial)
    openers = {11: ("untouched", 6), 21: ("no_potions", None), 27: ("untouched", 6), 31: ("no_basic", None),
               51: ("no_dash", None), 61: ("untouched", 5), 71: ("no_skills", None), 81: ("no_potions", None),
               91: ("no_dash", None)}
    for n, (rule, hits) in openers.items():
        floors[n - 1]["params"]["rule"] = rule
        if hits:
            floors[n - 1]["params"]["max_hits"] = hits
    from numbers_data import SEAL_SECRETS
    for n, (kind, extra) in SEAL_SECRETS.items():  # every tenth floor hides its stratum's Seal
        floors[n - 1]["secret"] = dict(secret(kind, relic=f"seal_{n // 10}"), **extra)
    assert len(floors) == 100
    write("tower/strata.json", {"strata": strata})
    write("tower/floors.json", {"floors": floors})
    kinds = {}
    for f in floors:
        kinds[f["kind"]] = kinds.get(f["kind"], 0) + 1
    print(len(floors), "floors;", kinds, ";", sum(1 for f in floors if f["secret"]), "secrets")


if __name__ == "__main__":
    main()

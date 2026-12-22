"""Writes data/saga/world.json, characters.json, dialogues.json and quests.json: the people and scenes of
the saga "Eclipse: The Ashen Throne" (books/eclipsebound-saga/STORY_BIBLE.md, sections 2, 3 and 5).

Run: python tools/content/build_saga.py

Rules of the game text (bible, section 5):
* people speak in their own voice; the hero speaks only through short choices;
* the narrator (speaker "narrator") talks to the player in the second person and only about what is seen and
  heard -- never about the hero's thoughts or feelings;
* the cycle of the playthrough is `cycle`: scenes are chosen by `cycle == N` / `cycle >= N`, floors, flags.

How a scene is reached: data/characters.json style "scenes" [{"id", "if"}] play once, before the ordinary
dialogue of the character (story/director.py scene_for). A first-meeting dialogue is `dialogue`, the repeat
dialogue `dialogue_after`. Quests are offered by `give_quest:<id>` (guarded by `<npc>_offered` flags) and
finish when the last "talk" objective is closed (ui/screens/dialogue_screen.py notifies every talk).
"""
import copy
import json
import os

from common import L, ROOT, write

NARR = "narrator"
Q = "q_saga_"  # quest id prefix

# --------------------------------------------------------------------------- helpers
DIALOGUES = []


def s(en, ru, emo=None, c=None):
    """A line of the NPC who owns the dialogue."""
    return {"who": "@", "en": en, "ru": ru, "emo": emo, "c": c}


def nar(en, ru, c=None):
    """The narrator: second person, only what is seen and heard."""
    return {"who": NARR, "en": en, "ru": ru, "emo": None, "c": c}


def who(speaker, en, ru, emo=None, c=None):
    return {"who": speaker, "en": en, "ru": ru, "emo": emo, "c": c}


def ch(en, ru, res=None, nxt=None, c=None):
    """A choice: the short line of the player."""
    return {"en": en, "ru": ru, "res": res, "nxt": nxt, "c": c}


def D(did, npc, lines, choices):
    out_lines = []
    for ln in lines:
        speaker = npc if ln["who"] == "@" else ln["who"]
        line = {"speaker": speaker, "text": L(ln["en"], ln["ru"]), "conditions": [ln["c"]] if ln["c"] else []}
        if ln["emo"]:
            line["emotion"] = ln["emo"]
        out_lines.append(line)
    out_choices = [{"text": L(c["en"], c["ru"]), "result": c["res"], "next": c["nxt"],
                    "conditions": [c["c"]] if c["c"] else []} for c in choices]
    DIALOGUES.append({"dialogue_id": did, "npc": npc, "lines": out_lines, "choices": out_choices})


def scenes(*pairs):
    return [{"id": i, "if": cond} for i, cond in pairs]


def quest(name, desc, level, objectives, rewards, flags, variables=None):
    return {
        "name": name, "description": desc, "type": "side", "level_req": level,
        "objectives": [{"id": f"o{i}", "type": t, "target": tg, "amount": a, "description": d}
                       for i, (t, tg, a, d) in enumerate(objectives)],
        "rewards": rewards, "next": [], "on_complete": {"flags": flags, "variables": variables or {}},
        "auto_accept": False,
    }


NEW_NPCS = {}      # id -> world npc entry
PLACEMENTS = {}    # region -> [{"id", "pos"}]
NEW_CHARS = {}     # id -> full profile
QUESTS = {}


def person(cid, region, pos, name, role, age, origin, faction, appearance, personality, goal, fear, secret,
           history, philosophy, speech, portrait, scene_list, schedule=None):
    NEW_NPCS[cid] = {"name": name, "role": role, "dialogue": f"sg_{SHORT[cid]}_1", "dialogue_after": f"sg_{SHORT[cid]}_r"}
    PLACEMENTS.setdefault(region, []).append({"id": cid, "pos": pos})
    NEW_CHARS[cid] = {
        "name": name, "role": role, "age": age, "origin": origin, "faction": faction, "appearance": appearance,
        "personality": personality, "goal": goal, "fear": fear, "secret": secret, "history": history,
        "philosophy": philosophy, "speech": speech, "schedule": schedule or [], "relations": {},
        "scenes": scenes(*scene_list), "dialogue": f"sg_{SHORT[cid]}_1", "dialogue_after": f"sg_{SHORT[cid]}_r",
    }


SHORT = {"gravedigger_tam": "tam", "sister_adeline": "adeline", "captain_roin": "roin", "urchin_pip": "pip",
         "ranger_orsa": "orsa", "diver_maeve": "maeve", "caravan_zara": "zara", "smith_helga": "helga",
         "sir_walter": "walter"}

# --------------------------------------------------------------------------- the nine people
# Portraits: every saga person has painted faces of their own (tools/art/generate_local.py, seeds 1301-1317);
# the old stand-in argument is kept in the calls but no longer written to the data.
person("gravedigger_tam", "ashen_capital", [480, 880],
       L("Tam the Gravedigger", "Тэм-гробовщик"), L("Gravedigger at the gate", "Гробовщик у ворот"), 71,
       L("The capital, the gate quarter", "Столица, воротный квартал"), None,
       L("Tall, stooped, grey stubble, a leather apron, clay dust in the creases of his hands.",
         "Высокий, сутулый, седая щетина, кожаный фартук, глиняная пыль в складках рук."),
       L("Slow, patient, never asks anything.", "Медленный, терпеливый, ничего не спрашивает."),
       L("Dig every grave that is owed, and write it down.", "Выкопать каждую положенную яму и записать её."),
       L("A grave nobody can fill.", "Яму, которую некому засыпать."),
       L("Corvin paid him for years to stop counting aloud. He never stopped counting.",
         "Корвин годами платил ему, чтобы он не считал вслух. Считать он не перестал."),
       L("Forty years at the gate. Keeps a book of pits: one line for every Returned he buried.",
         "Сорок лет у ворот. Ведёт книжку ям: по строчке на каждого Возвращённого, которого он зарыл."),
       L("The dead are owed a hole and a name. Nothing else.", "Мёртвым положены яма и имя. Больше ничего."),
       L("Slow. Statements only. A question is a door he does not open.",
         "Медленно. Только утверждения. Вопрос — дверь, которую он не открывает."),
       "odran",
       [("sg_tam_2", "cycle == 2"), ("sg_tam_3", "cycle == 3"), ("sg_tam_4", "cycle == 4"),
        ("sg_tam_5", "cycle == 5"), ("sg_tam_6", "cycle == 6"), ("sg_tam_7", "cycle >= 7")])

person("sister_adeline", "ashen_capital", [1420, 880],
       L("Sister Adeline", "Сестра Аделин"), L("Healer of the Chapel of the Last Light", "Целительница часовни Последнего света"), 40,
       L("The capital", "Столица"), None,
       L("A woman of forty, short dark hair, a grey habit, burned fingertips.",
         "Женщина лет сорока, короткие тёмные волосы, серая ряса, обожжённые пальцы."),
       L("Warm and exact. Writes everything down.", "Тёплая и точная. Записывает всё."),
       L("Keep every Returned alive long enough to be heard.", "Поставить на ноги каждого Возвращённого и дослушать его до конца."),
       L("A fever she cannot name.", "Лихорадка, у которой нет имени."),
       L("In every cycle you rave the same words in your sleep: water to the throat.",
         "В каждом цикле ты в бреду говоришь одни и те же слова: вода по горло."),
       L("Heals the Returned at the chapel and keeps a notebook of what they say in fever.",
         "Лечит Возвращённых в часовне и ведёт тетрадь того, что они говорят в бреду."),
       L("A wound is a sentence. Read it before you close it.", "Рана — это фраза. Прочти её, прежде чем зашивать."),
       L("Warm, level, counts doses aloud.", "Тепло, ровно, дозы считает вслух."),
       "ysolde",
       [("sg_adeline_2", "cycle == 2 & floor >= 15"), ("sg_adeline_3", "cycle == 3"), ("sg_adeline_4", "cycle == 4"),
        ("sg_adeline_5", "cycle == 5"), ("sg_adeline_6", "cycle == 6"), ("sg_adeline_7", "cycle >= 7")])

person("captain_roin", "ashen_capital", [1760, 520],
       L("Captain Roin Hart", "Капитан Ройн Харт"), L("Captain of the Gate Watch", "Капитан стражи ворот"), 50,
       L("The capital", "Столица"), "registry",
       L("Fifty, a scar across the nose, a brigandine, a halberd that has seen use.",
         "Лет пятидесяти, шрам через нос, бригантина, алебарда, которой часто пользовались."),
       L("Loud, short, honest to the point of rudeness.", "Громкий, короткий, честный до грубости."),
       L("A gate nobody dies at unseen.", "Ворота, у которых никто не умирает незамеченным."),
       L("Learning he served the wrong side.", "Узнать, что он служил не тем."),
       L("In the fifth cycle he watches Corvin walk to the gate at night and does not stop him.",
         "В пятом цикле он видит, как Корвин ночью идёт к воротам, и не останавливает его."),
       L("Serves the Registry and knows nothing of the Hand. He keeps the gate ledger himself.",
         "Служит Реестру и ничего не знает о Руке. Журнал ворот ведёт сам."),
       L("An order is an order until it is a crime. Then it is still an order, and you are the crime.",
         "Приказ — приказ, пока он не станет преступлением. Тогда это всё ещё приказ, а преступление — ты."),
       L("Loud. Four words where others use ten.", "Громко. Четыре слова там, где другим нужно десять."),
       "brannoch",
       [("sg_roin_2", "cycle == 2"), ("sg_roin_3", "cycle == 3 & flag:lira_died_again"),
        ("sg_roin_4", "cycle == 5 & flag:index_read"), ("sg_roin_5", "cycle == 5"), ("sg_roin_7", "cycle >= 7")])

person("urchin_pip", "ashen_capital", [1000, 1050],
       L("Pip", "Пип"), L("Errand boy of the square", "Мальчишка-посыльный с площади"), 12,
       L("The capital, the square", "Столица, площадь"), None,
       L("Red hair, bare feet, a cap three sizes too big.", "Рыжий, босой, кепка на три размера больше."),
       L("Quick, cheerful, sells his attention to anyone.", "Быстрый, весёлый, продаёт своё внимание любому."),
       L("A pair of boots.", "Пара сапог."),
       L("Being nobody's.", "Остаться ничьим."),
       L("The Hand pays him to carry notes signed K. V. He has never read one.",
         "Рука платит ему за записки с подписью «К. В.». Он ни разу их не читал."),
       L("Carries notes for coins and runs between the stalls of the square.",
         "Носит записки за монеты и бегает между лотками площади."),
       L("Whoever pays first is right.", "Прав тот, кто заплатил первым."),
       L("Fast, swallows words, always already leaving.", "Быстро, глотает слова, всегда уже уходит."),
       "tamsin",
       [("sg_pip_2", "cycle == 2"), ("sg_pip_3", "cycle == 3"), ("sg_pip_4", "cycle == 4"),
        ("sg_pip_5", "cycle == 5"), ("sg_pip_6", "cycle >= 7 & flag:pip_employed"), ("sg_pip_7", "cycle >= 7")])

person("ranger_orsa", "ashen_forest", [900, 760],
       L("Orsa the Quiet", "Орса Тихая"), L("Forest warden and tracker", "Лесничая и следопыт"), 35,
       L("The Ashen Forest", "Пепельный лес"), None,
       L("Thirty-five, an ash-coloured braid, a wolfskin cloak, a short bow.",
         "Тридцать пять, пепельная коса, плащ из волчьей шкуры, короткий лук."),
       L("Quiet as a trap. Trusts tracks over words.", "Тихая, как капкан. Верит следам, а не словам."),
       L("Keep the forest road open and the goblins out of it.", "Сохранить лесную дорогу открытой, а гоблинов — вдали от неё."),
       L("A forest with no sound in it.", "Лес, в котором нет ни звука."),
       L("She knows the Cult drove the goblins onto the road.", "Она знает, что гоблинов на дорогу пригнал Культ."),
       L("Reads the forest. She will teach whoever listens the way a footprint speaks.",
         "Читает лес. Научит всякого, кто слушает, как говорит след."),
       L("Every track is a sentence. Do not step on the last word.", "Каждый след — фраза. Не наступай на последнее слово."),
       L("A whisper, always. Even when she is angry.", "Всегда шёпотом. Даже когда сердита."),
       "mirela",
       [("sg_orsa_2", "cycle == 2"), ("sg_orsa_3", "cycle == 2 & floor >= 24"),
        ("sg_orsa_4", "cycle == 4"), ("sg_orsa_5", "cycle == 5 & floor >= 69"), ("sg_orsa_7", "cycle >= 7")])

person("diver_maeve", "sunken_ruins", [900, 940],
       L("Maeve the Salt", "Мэйв Солёная"), L("Diver of the Cult of the Deep", "Ныряльщица Культа Глубин"), 23,
       L("The Sunken Ruins", "Тонущие руины"), "cult_of_deep",
       L("Twenty-three, a shaved head, a wave tattooed up the neck, an eel-leather diving suit.",
         "Двадцать три, бритая голова, татуировка волн на шее, гидрокостюм из угриной кожи."),
       L("Mocking, brave, doubts everything she was taught.", "Насмешливая, смелая, сомневается во всём, чему её учили."),
       L("Pull Ivo out of the Cult before the water keeps him.", "Вытащить Иво из Культа, пока его не оставила себе вода."),
       L("That the Cult is right.", "Что Культ прав."),
       L("She has not spoken the Cult's prayer since the winter she turned eighteen.",
         "Она не произносила молитву Культа с зимы, когда ей исполнилось восемнадцать."),
       L("Ivo's friend. Dives for the Cult and doubts it in secret.", "Подруга Иво. Ныряет для Культа и втайне в нём сомневается."),
       L("The water does not care who is right.", "Воде всё равно, кто прав."),
       L("Mocking. Laughs first, means it second.", "Насмешливо. Сначала смеётся, потом говорит всерьёз."),
       "dara",
       [("sg_maeve_2", "cycle == 1 & quest_done:q_saga_drowned_friend"),
        ("sg_maeve_3", "cycle == 3"), ("sg_maeve_4", "cycle == 5 & floor >= 70"),
        ("sg_maeve_5", "cycle == 5"), ("sg_maeve_7", "cycle >= 7")])

person("caravan_zara", "scar_desert", [1180, 820],
       L("Zara the Caravaner", "Зара-караванщица"), L("Mistress of the last caravan", "Хозяйка последнего каравана"), 45,
       L("The Scar Desert", "Пустыня Шрама"), None,
       L("Forty-five, dark-skinned, an eyepatch, a mail scarf.", "Сорок пять, смуглая, повязка на глазу, кольчужный платок."),
       L("Brisk, laughing, counts everything in coin.", "Деловая, смешливая, всё считает в монетах."),
       L("Get one more caravan across the sand.", "Провести через пески ещё один караван."),
       L("An empty road.", "Пустая дорога."),
       L("The empty lodge on her route is the one where you died in your second cycle.",
         "Пустая сторожка на её маршруте — та, где ты умер во втором цикле."),
       L("The last caravan of the desert; the others have gone under the sand or into the Cult.",
         "Последний караван пустыни; остальные ушли под песок или в Культ."),
       L("A load is a promise, and a promise is the only thing the sand cannot bury.",
         "Груз — это обещание, а обещание — единственное, что песок не может засыпать."),
       L("Quick, funny, price first, feelings last.", "Быстро, смешно, сначала цена, потом чувства."),
       "nadira",
       [("sg_zara_2", "cycle == 2"), ("sg_zara_3", "cycle >= 7 & flag:maeve_left_cult"),
        ("sg_zara_4", "cycle == 4"), ("sg_zara_7", "cycle >= 7")])

person("smith_helga", "iron_peak_mountains", [880, 940],
       L("Helga Anvil", "Хельга Наковальня"), L("The last smith of the Peaks", "Последний кузнец Пиков"), 60,
       L("The Iron Peaks", "Железные пики"), None,
       L("Sixty, massive, grey braids, a leather apron, old burns to the elbow, a hammer.",
         "Шестьдесят, могучая, седые косы, кожаный фартук, старые ожоги до локтей, молот."),
       L("Low voice, long silences, hands that do the talking.", "Низкий голос, долгие паузы, говорят её руки."),
       L("Stop the Colossus, not kill it.", "Остановить Колосса, а не убить его."),
       L("A forge gone cold.", "Остывший горн."),
       L("The Colossus was her husband's last work. His hand is in every plate.",
         "Колосс — последняя работа её мужа. Его рука в каждой пластине."),
       L("Her husband built the Iron Colossus. She stayed when the forges went dark.",
         "Её муж строил Железного Колосса. Она осталась, когда горны погасли."),
       L("Steel remembers every blow. So should you.", "Сталь помнит каждый удар. Ты тоже должен."),
       L("Low. Short. A hammer after every sentence.", "Низко. Коротко. После каждой фразы удар молота."),
       "ysolde",
       [("sg_helga_2", "cycle == 2"), ("sg_helga_3", "cycle == 6 & flag:crown_taken"),
        ("sg_helga_4", "cycle >= 7 & relic:seal_1"), ("sg_helga_5", "cycle == 5"), ("sg_helga_7", "cycle >= 7")])

person("sir_walter", "black_castle", [1160, 940],
       L("Sir Walter the Ashen", "Сэр Вальтер Пепельный"), L("The last knight of the castle", "Последний рыцарь замка"), 70,
       L("The Black Castle", "Чёрный замок"), None,
       L("Seventy, rusted armour, a white beard, a sword without a scabbard.",
         "Семьдесят, ржавый доспех, белая борода, меч без ножен."),
       L("Solemn and tired. Keeps his word like a wall.", "Торжественный и усталый. Держит слово, как стену."),
       L("Keep the stair to the Oracle until someone worth opening it for comes.",
         "Стеречь лестницу к Оракулу, пока не придёт тот, ради кого её стоит открыть."),
       L("Opening it for the wrong one.", "Открыть её не тому."),
       L("Forty years ago he served in the Hand of Ashar and walked out of it. He knows the Oracle is Stan's prisoner.",
         "Сорок лет назад он служил в Руке Ашара и ушёл из неё. Он знает, что Оракул — пленница Стана."),
       L("The last of the castle's knights. He swore two oaths in his life and kept the second.",
         "Последний из рыцарей замка. Он давал в жизни две клятвы и сдержал вторую."),
       L("An oath is the only door that opens from both sides.", "Клятва — единственная дверь, которая открывается с обеих сторон."),
       L("Solemn, slow, every sentence a verdict he has already served.",
         "Торжественно, медленно, каждая фраза — приговор, который он уже отбыл."),
       "odran",
       [("sg_walter_2", "cycle == 2"), ("sg_walter_3", "cycle == 3 | cycle == 4"),
        ("sg_walter_4", "cycle == 6 & flag:crown_taken"), ("sg_walter_5", "cycle == 5"),
        ("sg_walter_6", "cycle == 6"), ("sg_walter_7", "cycle >= 7")])

# --------------------------------------------------------------------------- the nine quests (bible, section 3)
QUESTS[Q + "graves"] = quest(
    L("The Book of Pits", "Книжка ям"),
    L("Tam the gravedigger keeps a book of every Returned he has buried. Climb to floor 10 of the Tower and come back to him.",
      "Тэм-гробовщик ведёт книжку всех Возвращённых, которых он похоронил. Поднимитесь на 10-й этаж Башни и вернитесь к нему."),
    2, [("tower", "10", 1, L("Climb to floor 10 of the Tower", "Поднимитесь на 10-й этаж Башни")),
        ("talk", "gravedigger_tam", 1, L("Show Tam what you saw", "Расскажите Тэму, что вы видели"))],
    {"xp": 700, "gold": 150}, ["tam_book_read"], {"knowledge": 10})
QUESTS[Q + "fever"] = quest(
    L("Words in Fever", "Слова в бреду"),
    L("Sister Adeline needs fresh wolf hides for the fever beds. Bring ten and hear what she has written down.",
      "Сестре Аделин нужны свежие волчьи шкуры для лихорадочных коек. Принесите десять и выслушайте, что она записала."),
    2, [("kill", "wolf", 10, L("Kill ash wolves", "Убейте пепельных волков")),
        ("talk", "sister_adeline", 1, L("Return to Sister Adeline", "Вернитесь к сестре Аделин"))],
    {"xp": 600, "gold": 120}, ["fever_notes"])
QUESTS[Q + "gate_watch"] = quest(
    L("The Gate Watch", "Стража ворот"),
    L("Captain Roin wants the cultists near the capital gone and the desert road walked end to end. Then report to him.",
      "Капитан Ройн хочет, чтобы культисты у столицы исчезли, а дорогу пустыни прошли от края до края. Потом доложите ему."),
    10, [("kill", "cultist", 8, L("Defeat cultists", "Победите культистов")),
         ("reach", "scar_desert", 1, L("Reach the Scar Desert", "Дойдите до Пустыни Шрама")),
         ("talk", "captain_roin", 1, L("Report to Captain Roin", "Доложите капитану Ройну"))],
    {"xp": 1400, "gold": 400}, ["roin_report"], {"trust": 5})
QUESTS[Q + "messenger"] = quest(
    L("A Note for Elena", "Записка для Елены"),
    L("Pip has a note he cannot read and a boot he cannot afford. Take his note to Elena, then tell Pip what she said.",
      "У Пипа есть записка, которую он не умеет читать, и сапог, который он не может купить. Отнесите записку Елене, потом расскажите Пипу, что она ответила."),
    1, [("talk", "merchant_elena", 1, L("Take the note to Merchant Elena", "Отнесите записку торговке Елене")),
        ("talk", "urchin_pip", 2, L("Talk to Pip (hear him out, then bring him the answer)", "Поговорите с Пипом (выслушайте, потом принесите ответ)"))],
    {"xp": 300, "gold": 60}, ["pip_employed"])
QUESTS[Q + "tracks"] = quest(
    L("Reading the Tracks", "Читая следы"),
    L("Orsa shows you what the goblins left behind and who drove them to the road. Cut down six goblins and six wolves, then come back.",
      "Орса показывает, что оставили гоблины и кто пригнал их на дорогу. Убейте шестерых гоблинов и шесть волков и вернитесь."),
    2, [("kill", "goblin", 6, L("Kill goblins on the road", "Убейте гоблинов на дороге")),
        ("kill", "wolf", 6, L("Kill wolves of the pack", "Убейте волков из стаи")),
        ("talk", "ranger_orsa", 1, L("Return to Orsa", "Вернитесь к Орсе"))],
    {"xp": 800, "gold": 160}, ["orsa_trusts"])
QUESTS[Q + "drowned_friend"] = quest(
    L("The Drowned Friend", "Утонувший друг"),
    L("Maeve dives for the Cult and wants out. The Drowned Warden holds the stair she must use. Defeat it and tell her.",
      "Мэйв ныряет для Культа и хочет уйти. Лестницу, по которой ей уходить, держит Утопленный Страж. Победите его и скажите ей."),
    7, [("reach", "sunken_ruins", 1, L("Reach the Sunken Ruins", "Дойдите до Тонущих руин")),
        ("boss", "drowned_warden", 1, L("Defeat the Drowned Warden", "Победите Утопленного Стража")),
        ("talk", "diver_maeve", 1, L("Tell Maeve", "Скажите Мэйв"))],
    {"xp": 1200, "gold": 300}, ["maeve_left_cult"])
QUESTS[Q + "caravan"] = quest(
    L("The Last Caravan", "Последний караван"),
    L("Scorpions have taken the wells on Zara's route. Clear ten of them and collect your pay.",
      "Скорпионы заняли колодцы на маршруте Зары. Уничтожьте десятерых и получите плату."),
    11, [("kill", "scorpion", 10, L("Kill scorpions on the route", "Убейте скорпионов на маршруте")),
         ("talk", "caravan_zara", 1, L("Return to Zara", "Вернитесь к Заре"))],
    {"xp": 1300, "gold": 800}, [])
QUESTS[Q + "last_forge"] = quest(
    L("The Last Forge", "Последний горн"),
    L("Helga will light her forge again if the Colossus is stopped, not murdered. Break six golems, put the Colossus down, and tell her how it ended.",
      "Хельга снова разожжёт горн, если Колосса остановят, а не убьют. Разбейте шесть големов, остановите Колосса и расскажите ей, чем всё кончилось."),
    18, [("kill", "golem", 6, L("Break forge golems", "Разбейте кузнечных големов")),
         ("boss", "iron_colossus", 1, L("Defeat the Iron Colossus", "Победите Железного Колосса")),
         ("talk", "smith_helga", 1, L("Return to Helga", "Вернитесь к Хельге"))],
    {"xp": 2400, "gold": 600}, ["helga_forged"])
QUESTS[Q + "last_knight"] = quest(
    L("The Last Knight", "Последний рыцарь"),
    L("Sir Walter guards the stair to the Oracle. Speak to him twice: once to be measured, once to be known.",
      "Сэр Вальтер стережёт лестницу к Оракулу. Поговорите с ним дважды: чтобы вас измерили и чтобы вас узнали."),
    22, [("talk", "sir_walter", 2, L("Speak with Sir Walter (twice)", "Поговорите с сэром Вальтером (дважды)"))],
    {"xp": 2000, "gold": 400}, ["walter_met"])


# --------------------------------------------------------------------------- shared choices
def bye(en="Goodbye.", ru="Прощай."):
    return ch(en, ru)


def job(short, qid, c_extra=""):
    """The way into the job dialogue until the quest is offered or done."""
    return ch("Is there work?", "Есть работа?", nxt=f"sg_{short}_job", c=f"!flag:{short}_offered & !quest_done:{Q}{qid}")


# =========================================================================== TAM
npc = "gravedigger_tam"
D("sg_tam_1", npc, [
    nar("Tam lowers the spade. The earth by the gate is loose and dark, still damp from the ash-rain.",
        "Тэм опускает лопату. Земля у ворот рыхлая и тёмная, ещё влажная после пепельного дождя."),
    s("Forty years I've dug at this gate. Three days ago that hole was yours. You climbed out of it yourself. It does not happen often.",
      "Сорок лет я копаю у этих ворот. Три дня назад эта яма была твоя. Ты вылез из неё сам. Так бывает редко.", c="cycle == 1"),
    s("The earth by the gate is softer for you. I don't know why. The spade goes in like into dough.",
      "Земля у ворот мягче для тебя. Не знаю почему. Лопата входит как в тесто.", c="cycle == 1"),
    s("You are at the gate again. I know the step. So does the earth.",
      "Ты снова у ворот. Я узнаю шаг. Земля тоже узнаёт.", c="cycle >= 2"),
    s("Last year's hole has not grown over. I did not fill it. I kept it, in case.",
      "Яма с прошлого года не заросла. Я её не засыпал. Оставил на случай.", c="cycle >= 2"),
], [
    ch("Did you bury me?", "Ты меня хоронил?", nxt="sg_tam_1b"),
    job("tam", "graves"),
    bye("Nothing.", "Ничего."),
])

D("sg_tam_1b", npc, [
    s("I did. I wrap them in sacking and lay them head to the city. My father taught me that.",
      "Хоронил. Заворачиваю в мешковину, кладу головой к городу. Так учил отец."),
    s("Nobody asked me to. Nobody pays. It is not a job. It is a debt.",
      "Никто не просил. Никто не платит. Это не работа. Это долг.", "serious"),
], [
    ch("Thank you, Tam.", "Спасибо, Тэм.", "rel:gravedigger_tam.trust+3, mem:gravedigger_tam:thanked"),
    bye(),
])

D("sg_tam_job", npc, [
    s("There is a task. On floor ten of the Tower the climbers write their names on the wall. My knees will not take me up there.",
      "Есть дело. На десятом этаже Башни те, кто поднялся, пишут имена на стене. Колени не донесут меня туда."),
    s("Go up. Come back and tell me which names are worn away. I will check them against my book.",
      "Поднимись. Вернёшься — скажешь, какие имена стёрлись. Я сверю их с книжкой."),
], [
    ch("I'll do it.", "Сделаю.", "give_quest:q_saga_graves, flag:tam_offered"),
    ch("Later.", "Потом."),
])

D("sg_tam_r", npc, [
    s("The spade is hungry. There is always work.", "Лопата голодная. Работа всегда найдётся.", c="!flag:tam_offered"),
    s("Floor ten. Until you come back, the book stays shut.", "Десятый этаж. Пока ты не вернёшься, книжка закрыта.",
      c="flag:tam_offered & !quest_done:q_saga_graves"),
    s("You know the book now. I have nothing to add. Nothing to dig, either, for now.",
      "Книжку ты теперь знаешь. Добавить мне нечего. Копать пока тоже нечего.", c="quest_done:q_saga_graves"),
], [
    job("tam", "graves"),
    ch("I have been to floor ten.", "Я был на десятом.", nxt="sg_tam_report",
       c="flag:tam_offered & !quest_done:q_saga_graves & floor >= 10"),
    ch("Show me the book.", "Покажи книжку.", nxt="sg_tam_book", c="quest_done:q_saga_graves"),
    bye(),
])

D("sg_tam_report", npc, [
    nar("Tam takes a battered book from inside his apron. The pages are filled with columns of short lines.",
        "Тэм достаёт из-под фартука потрёпанную книжку. Страницы исписаны столбцами коротких строк."),
    s("Say which names are worn away. I will strike them out. Whoever is scraped off the wall is no longer looked for.",
      "Скажи, какие имена стёрлись. Я их вычеркну. Кого соскоблили со стены, того больше не ищут."),
], [
    ch("Almost all of them.", "Почти все.", "mem:gravedigger_tam:reported_wall", "sg_tam_book"),
    ch("One name was scratched in again.", "Одно имя нацарапали заново.", "mem:gravedigger_tam:reported_wall", "sg_tam_book"),
])

D("sg_tam_book", npc, [
    nar("Tam lays the book on a coffin lid and opens it. The lines run in columns, each with a date and a small mark like a pit.",
        "Тэм кладёт книжку на крышку гроба и раскрывает её. Строки идут столбцами, у каждой дата и знак, похожий на яму."),
    s("Here is your line. One. Further back, other names. One of them repeats. I did not read it aloud.",
      "Вот твоя строка. Одна. Дальше назад другие имена. Одно повторяется. Я не стал читать вслух.", c="cycle == 1"),
    s("Your lines are more than one now. I did not strike them out.",
      "Строк с твоим именем теперь больше одной. Я их не вычёркивал.", c="cycle >= 2"),
    s("I tied your pages with twine. They are thicker than the others.",
      "Страницы с твоим именем я перевязал бечёвкой. Они толще остальных.", c="cycle >= 3"),
], [
    ch("Thank you, Tam.", "Спасибо, Тэм.", "knowledge_add_5, rel:gravedigger_tam.trust+4"),
    bye(),
])

def tam_scene(did, lines, choices):
    D(did, npc, lines, choices + [job("tam", "graves"), bye()])

tam_scene("sg_tam_2", [
    nar("Tam stands by a fresh hole. The spade is stuck in the heap beside it. He does not raise his head.",
        "Тэм стоит у свежей ямы. Лопата воткнута в кучу рядом. Он не поднимает головы."),
    s("Twice. I wrote it down. You came out of the hole the way you did last time, and you walk faster.",
      "Дважды. Я записал. Ты вылез из ямы так же, как в прошлый раз, и ходишь быстрее."),
    s("A man buried yesterday should not walk so sure.", "Человек, которого вчера закопали, не должен ходить так уверенно."),
], [
    ch("You remember me.", "Ты меня помнишь.", "rel:gravedigger_tam.trust+3, mem:gravedigger_tam:remembered"),
    ch("Mind your own hole.", "Копай свою яму.", "rel:gravedigger_tam.trust-3"),
])

tam_scene("sg_tam_3", [
    nar("Tam takes the book out of his apron. The spine is worn to the leather, and the pages are sewn with twine in several places.",
        "Тэм достаёт книжку из-под фартука. Корешок стёрт до кожи, страницы в нескольких местах прошиты бечёвкой."),
    s("Sit. I will show you.", "Садись. Я покажу."),
    s("There. This is your name: {player_name}. Ninety-nine times. Every time a hole. Every time a stroke of the pen.",
      "Вот. Это твоё имя: {player_name}. Девяносто девять раз. Каждый раз яма. Каждый раз чёрточка пером.", "serious"),
    s("You are not the first I have shown it to. You are the first who did not look away.",
      "Ты не первый, кому я это показываю. Ты первый, кто не отвёл глаз."),
], [
    ch("Ninety-nine.", "Девяносто девять.", "mem:gravedigger_tam:book_99, knowledge_add_5, flag:tam_book_99"),
    ch("Don't show me that.", "Не показывай мне это.", "rel:gravedigger_tam.trust-1"),
])

tam_scene("sg_tam_4", [
    nar("The bells of the capital ring at the wrong hours. Tam does not look up at them. He is wiping the spade with a rag.",
        "Колокола столицы бьют не в те часы. Тэм не поднимает на них глаз. Он вытирает лопату тряпкой."),
    s("There are no clocks in this city now. I count by holes. The bells lie. A hole does not.",
      "В этом городе больше нет часов. Я считаю по ямам. Колокола врут. Яма не врёт."),
    s("They brought the Seedwarden's son in at dawn. Tobin. Corvin carried him himself, in his arms. Corvin was crying.",
      "На рассвете принесли сына Хранителей. Тобина. Корвин нёс его сам, на руках. Корвин плакал.",
      "sad", c="floor >= 40"),
    s("I dug nothing for the gold-ranker. The garden took him. I wrote the day down and kept quiet.",
      "Для золотого я ничего не копал. Его забрал сад. Я записал день и промолчал.", c="floor >= 40"),
], [
    ch("Corvin cried?", "Корвин плакал?", "mem:gravedigger_tam:corvin_cried", c="floor >= 40"),
    ch("Bells lie.", "Колокола врут.", "knowledge_add_2"),
])

tam_scene("sg_tam_5", [
    nar("Tam is not digging. He sits on the edge of a pit with the spade across his knees. The boot-prints around him are not his.",
        "Тэм не копает. Он сидит на краю ямы, лопата лежит у него на коленях. Следы сапог вокруг не его."),
    s("Corvin Vale. He comes at night. He pays in silver, never more than six coins at a time. So that I would not count aloud.",
      "Корвин Вейл. Приходит ночью. Платит серебром, не больше шести монет за раз. Чтобы я не считал вслух.", "serious"),
    s("I counted. Under my breath. It lasts longer than aloud.", "Я считал. Про себя. Так выходит дольше, чем вслух."),
    s("He killed you at this gate. Not I. I only dug afterwards. That is not an excuse. It is the order of the work.",
      "Он убивал тебя у этих ворот. Не я. Я только копал потом. Это не оправдание. Это порядок работы.", "sad"),
], [
    ch("You kept quiet.", "Ты молчал.", "flag:tam_confessed, mem:gravedigger_tam:confessed, rel:gravedigger_tam.trust+4"),
    ch("I don't blame you.", "Я тебя не виню.", "flag:tam_confessed, mem:gravedigger_tam:confessed, rel:gravedigger_tam.trust+8, knowledge_add_4"),
    ch("You should have said it sooner.", "Надо было сказать раньше.", "flag:tam_confessed, mem:gravedigger_tam:confessed, rel:gravedigger_tam.trust-2"),
])

tam_scene("sg_tam_6", [
    nar("Tam stands at the gate with the spade driven into the ground like a banner. The sky behind him is red as an open forge.",
        "Тэм стоит у ворот, лопата воткнута в землю, как знамя. Небо за его спиной красное, как открытый горн."),
    s("You are going by the terrible road. People talk. They whisper at the gate.",
      "Ты идёшь страшным путём. Люди говорят. У ворот шепчутся."),
    s("I dug your hole ahead of time. Deep. Deeper than needed. You should know there is room for you in this earth.",
      "Яму для тебя я выкопал заранее. Глубокую. Глубже, чем нужно. Ты должен знать, что в этой земле тебе места хватит."),
    s("Fire I do not bury. If you do what you are about to do, I will have to dig for the whole city. One spade will not do.",
      "Огонь я не хороню. Если ты сделаешь то, что задумал, мне придётся копать всему городу. Одной лопаты не хватит.", "serious"),
], [
    ch("You won't need a spade.", "Лопата не понадобится.", "moral_alignment_add_-3, rel:gravedigger_tam.trust-4"),
    ch("I know.", "Я знаю.", "rel:gravedigger_tam.trust+1"),
    ch("You are right.", "Ты прав.", "moral_alignment_add_3, rel:gravedigger_tam.trust+3"),
])

tam_scene("sg_tam_7", [
    nar("The spade leans against the gate. The hole beside it is clean and even, and Tam does not look at it.",
        "Лопата прислонена к воротам. Яма рядом чистая и ровная, и Тэм на неё не смотрит."),
    s("This hole I will not dig.", "Эту яму я не вырою.", "serious"),
    s("I dug it a hundred times. The book is full. There is no page for the hundred and first.",
      "Я копал её сто раз. Книжка полна. На сто первую страницы нет."),
    nar("Tam closes the book and puts it back inside his apron. His hands do not shake.",
        "Тэм закрывает книжку и убирает её под фартук. Руки у него не дрожат."),
], [
    ch("Then I will not die.", "Тогда я не умру.", "flag:tam_refused, mem:gravedigger_tam:refused_grave, rel:gravedigger_tam.trust+6"),
    ch("Thank you, Tam.", "Спасибо, Тэм.", "flag:tam_refused, mem:gravedigger_tam:refused_grave, rel:gravedigger_tam.trust+6"),
])

# =========================================================================== ADELINE
npc = "sister_adeline"
D("sg_adeline_1", npc, [
    nar("The chapel smells of wax and mint. Adeline unwinds a bandage from someone's arm and does not look up.",
        "В часовне пахнет воском и мятой. Аделин разматывает бинт на чьей-то руке и не поднимает головы."),
    s("I know the Returned by their hands. Cold palms, blue nails. After three days they warm. Yours are already warm. Sit, I will look at you.",
      "Возвращённых я узнаю по рукам. Ладони холодные, ногти синие. Через три дня теплеют. У тебя уже тёплые. Садись, я посмотрю.",
      c="cycle == 1"),
    s("I write down what you say in your sleep. Not for the Registry. For myself. People forget where they came from. Words they keep.",
      "Я записываю, что вы говорите во сне. Не для Реестра. Для себя. Люди забывают, откуда пришли. Слова они помнят."),
    s("There you are again. Sit. Your fingers are colder than last time. Or mine are warmer. I have stopped counting.",
      "Вот ты и снова здесь. Садись. Пальцы у тебя холоднее, чем в прошлый раз. Или мои теплее. Я перестала считать.",
      c="cycle >= 2"),
], [
    ch("What did I say?", "Что я говорил?", nxt="sg_adeline_1b"),
    job("adeline", "fever"),
    bye("I have to go.", "Мне пора."),
])

D("sg_adeline_1b", npc, [
    s("The same words. Night after night. \"Water to the throat.\" Three words, over and over.",
      "Одни и те же слова. Ночь за ночью. «Вода по горло». Три слова, снова и снова.", "serious"),
    s("I do not know what they mean. I write them down. That is what I can do.",
      "Что они значат, я не знаю. Я их записываю. Это то, что я умею."),
], [
    ch("Thank you.", "Спасибо.", "rel:sister_adeline.trust+3, mem:sister_adeline:told_words"),
    bye(),
])

D("sg_adeline_job", npc, [
    s("The fever beds need hides. Wolf, fresh, ten of them. The forest is the nearest place to get them.",
      "Для лихорадочных коек нужны шкуры. Волчьи, свежие, десять. Ближе, чем в лесу, их не найти."),
    s("Bring them and I will read you what I wrote. The first night is the one that matters.",
      "Принеси их, и я прочту тебе, что записала. Важна первая ночь."),
], [
    ch("I'll bring them.", "Принесу.", "give_quest:q_saga_fever, flag:adeline_offered"),
    ch("Later.", "Потом."),
])

D("sg_adeline_r", npc, [
    s("The cots are never empty. But I make the time. Sit.", "Койки никогда не пустуют. Но время я найду. Садись.", c="!flag:adeline_offered"),
    s("Ten wolf hides. The cots are cold without them.", "Десять волчьих шкур. Без них койки остывают.",
      c="flag:adeline_offered & !quest_done:q_saga_fever"),
    s("The notebook is closed again. But the three words are still in it.",
      "Тетрадь снова закрыта. Но три слова в ней остались.", c="quest_done:q_saga_fever"),
], [
    job("adeline", "fever"),
    ch("I have the hides.", "Шкуры у меня.", nxt="sg_adeline_report", c="flag:adeline_offered & !quest_done:q_saga_fever"),
    bye(),
])

D("sg_adeline_report", npc, [
    s("Whole, no tears. Good. I will lay them under the cots myself.", "Целые, без разрывов. Хорошо. Я сама подложу их под койки."),
    s("Here. The first night, word for word: \"Water to the throat. They ring and I cannot hear.\" Nothing else.",
      "Вот. Первая ночь, слово в слово: «Вода по горло. Звонят, а я не слышу». Больше ничего.", "serious"),
], [
    ch("Who rings?", "Кто звонит?", "mem:sister_adeline:read_first_night, knowledge_add_4, rel:sister_adeline.trust+3"),
    ch("Thank you, Sister.", "Спасибо, сестра.", "rel:sister_adeline.trust+3"),
])

def ade_scene(did, lines, choices):
    D(did, npc, lines, choices + [job("adeline", "fever"), bye()])

ade_scene("sg_adeline_2", [
    nar("Adeline presses a wet cloth to your side. The cloth darkens. The chapel is full of the smell of vinegar.",
        "Аделин прижимает к твоему боку мокрую ткань. Ткань темнеет. Часовня полна запаха уксуса."),
    s("The Cutter. No mistaking it. He cuts the way one cuts rope: level, without malice. One finger more and I would have been sewing something other than a side.",
      "Обрезчик. Ни с чем не спутаешь. Режет, как режут верёвку: ровно, без злобы. Ещё палец, и я бы зашивала не бок."),
    s("Breathe. One. Two. Three. You talk while I stitch. Do you want to know what?",
      "Дыши. Раз. Два. Три. Ты говоришь, пока я штопаю. Хочешь знать что?"),
    s("\"Water to the throat.\" Again.", "«Вода по горло». Опять.", "serious"),
], [
    ch("What does it mean?", "Что это значит?", "rel:sister_adeline.trust+2, mem:sister_adeline:asked_meaning"),
    ch("Keep stitching.", "Шей дальше."),
])

ade_scene("sg_adeline_3", [
    s("A girl with a bow came here to ask about you. Lira. She said she would go after you. I told her: not near the water.",
      "Сюда приходила девушка с луком. Спрашивала о тебе. Лира. Сказала, что пойдёт за тобой. Я сказала ей: не к воде."),
    s("She laughed. People who laugh like that listen to nobody.", "Она засмеялась. Те, кто так смеётся, никого не слушают.", "sad"),
    s("If you walk beside her, hold her by the sleeve.", "Если пойдёшь рядом, держи её за рукав."),
], [
    ch("I'll watch over her.", "Я присмотрю за ней.", "mem:sister_adeline:promised_lira, rel:sister_adeline.trust+3"),
    ch("She decides for herself.", "Она решает сама.", None),
])

ade_scene("sg_adeline_4", [
    nar("Adeline sets a notebook in a linen cover on the table. The corners are scorched.",
        "Аделин кладёт на стол тетрадь в холщовой обложке. Углы обгорели."),
    s("This is yours. I call it so. Every night of yours I have written down is in it.",
      "Это твоя тетрадь. Я её так называю. Здесь все твои ночи, какие я записала."),
    s("You want to forget. It will not work. The words stay. If you want to read it, read. If you want to burn it, the stove is lit.",
      "Ты хочешь всё забыть. Не получится. Слова остаются. Хочешь прочесть, читай. Хочешь сжечь, печь горит."),
], [
    ch("Give it to me.", "Дай её мне.", "flag:fever_notes, knowledge_add_8, mem:sister_adeline:gave_notebook, rel:sister_adeline.trust+4"),
    ch("Burn it.", "Сожги.", "flag:adeline_burned_notes, mem:sister_adeline:burned_notebook, rel:sister_adeline.trust-2"),
    ch("Keep it with you.", "Оставь у себя.", "rel:sister_adeline.trust+2"),
])

ade_scene("sg_adeline_5", [
    nar("Three men lie on the cots by the wall. Their arms are wrapped to the shoulder. The Cult's wave is tattooed on their necks.",
        "У стены на койках лежат трое. Руки у них замотаны до плеч. На шеях татуировка Культа: волна."),
    s("They are from the Deep. Burned. I treat everyone who has a pulse. That is not a reproach.",
      "Они из Глубин. Обожжённые. Я лечу каждого, у кого есть пульс. Это не упрёк.", "serious"),
    s("You burned them. I say it so that you hear it from someone who sews them up.",
      "Ты их жёг. Я говорю это, чтобы ты услышал от той, кто их зашивает."),
], [
    ch("They killed people.", "Они убивали людей.", "rel:sister_adeline.trust-1"),
    ch("I know.", "Я знаю.", "rel:sister_adeline.trust+2"),
    ch("Can you save them?", "Ты их спасёшь?", "rel:sister_adeline.trust+3, flag:adeline_saved_cultists"),
])

ade_scene("sg_adeline_6", [
    nar("Adeline stands in the chapel door and does not let you past the threshold. Her hands are hidden in her sleeves.",
        "Аделин стоит в дверях часовни и не пускает тебя за порог. Руки спрятаны в рукавах рясы."),
    s("Do not do what you have planned. I do not know what it is. It shows on you. At night your words have changed.",
      "Не делай того, что задумал. Я не знаю, что это. По тебе видно. Ночью твои слова изменились.", "serious"),
    s("\"Water to the throat\" was fear. Now the notebook says another word. \"Crown.\" I wrote it four times. Fire is a decision.",
      "«Вода по горло» была страхом. Теперь в тетради другое слово. «Корона». Я записала его четыре раза. Огонь — это решение."),
], [
    ch("I have to.", "Я должен.", "rel:sister_adeline.trust-5, flag:adeline_pleaded"),
    ch("I will think about it.", "Я подумаю.", "rel:sister_adeline.trust+3, flag:adeline_pleaded"),
])

ade_scene("sg_adeline_7", [
    nar("The chapel is lit with every candle it owns. Adeline is laying out bread and wax on a long table.",
        "Часовня освещена всеми свечами, какие в ней есть. Аделин раскладывает хлеб и воск на длинном столе."),
    s("You did not come for bandages. Good.", "Ты пришёл не за бинтами. Это хорошо."),
    s("Marcus told me yesterday. The wedding. I will bring wax and bread. I will bless it, if you let me, with Marcus beside me. He is older than I am and cries louder.",
      "Маркус вчера сказал мне. Свадьба. Я принесу воск и хлеб. Благословлю, если позволишь, рядом с Маркусом. Он старше меня и плачет громче.",
      "happy", c="romance:lira >= 5"),
    s("Lately the notebook has other words. Not \"water to the throat.\" \"Warm.\" Three times. If there is someone you call to, call.",
      "В последнее время в тетради другие слова. Не «вода по горло». «Тепло». Три раза. Если есть кто-то, кого ты зовёшь, зови.",
      c="!romance:lira >= 5"),
], [
    ch("Bless it.", "Благослови.", "flag:adeline_blessed, mem:sister_adeline:blessed, rel:sister_adeline.trust+8", c="romance:lira >= 5"),
    ch("I will call.", "Я позову.", "rel:sister_adeline.trust+4", c="!romance:lira >= 5"),
])

# =========================================================================== ROIN
npc = "captain_roin"
D("sg_roin_1", npc, [
    nar("Captain Roin stands at the gate with the halberd planted on the stone. The watch behind him does not stir.",
        "Капитан Ройн стоит у ворот, алебарда упёрта в камень. Стража за его спиной не шевелится."),
    s("Halt. Name. Where from.", "Стой. Имя. Откуда.", "serious", c="cycle == 1"),
    s("A Returned. Clear. The gate is shut at night, open by day. Do not climb the wall.",
      "Возвращённый. Ясно. Ночью ворота закрыты, днём открыты. На стену не лазить.", c="cycle == 1"),
    s("You again. I will write it down. I keep the gate ledger myself. Your line is already in it.",
      "Опять ты. Запишу. Журнал ворот я веду сам. Твоя строка в нём уже есть.", c="cycle >= 2"),
    s("I am Roin Hart. The gate is mine. Nobody dies here unseen. That is the rule.",
      "Я Ройн Харт. Ворота мои. Здесь никто не умирает незамеченным. Это правило."),
], [
    ch("What does the watch do?", "Чем занята стража?", nxt="sg_roin_1b"),
    job("roin", "gate_watch"),
    bye(),
])

D("sg_roin_1b", npc, [
    s("The watch is twelve men and three torches. The Registry pays, I command. The Cult comes from the north. It used to come at night. Now it comes by day.",
      "Стража — двенадцать человек и три факела. Реестр платит, я командую. Культ лезет с севера. Раньше по ночам. Теперь днём."),
], [ch("I'll help.", "Помогу.", "rel:captain_roin.trust+2", "sg_roin_job", c="!flag:roin_offered"), bye()])

D("sg_roin_job", npc, [
    s("Cultists at the outskirts. Eight of them. Put them down. Then walk the desert road end to end and report.",
      "Культисты на окраинах. Восьмерых убери. Потом пройди дорогу пустыни от края до края и доложи."),
    s("The Registry needs a witness, not a report.", "Реестру нужен свидетель, а не отчёт."),
], [
    ch("Understood.", "Понял.", "give_quest:q_saga_gate_watch, flag:roin_offered"),
    ch("Later.", "Потом."),
])

D("sg_roin_r", npc, [
    s("Report.", "Докладывай.", c="flag:roin_offered & !quest_done:q_saga_gate_watch"),
    s("The gate holds. Move along.", "Ворота держат. Проходи.", c="!flag:roin_offered | quest_done:q_saga_gate_watch"),
], [
    job("roin", "gate_watch"),
    ch("Eight cultists, the desert road walked.", "Восемь культистов, пустыня пройдена.", nxt="sg_roin_report",
       c="flag:roin_offered & !quest_done:q_saga_gate_watch"),
    ch("The Registry's thanks?", "Благодарность Реестра?", nxt="sg_roin_thanks", c="quest_done:q_saga_gate_watch & !flag:roin_thanked"),
    bye(),
])

D("sg_roin_report", npc, [
    s("Eight. The desert. Good. I will mark it in the ledger.", "Восемь. Пустыня. Хорошо. Отмечу в журнале."),
    s("A witness who walks back is worth ten reports.", "Свидетель, который вернулся своими ногами, стоит десяти отчётов."),
], [ch("Goodbye, Captain.", "Прощай, капитан.", "rel:captain_roin.trust+3")])

D("sg_roin_thanks", npc, [
    s("The Registry sends its thanks. In a letter. I have no use for letters. You have my hand.",
      "Реестр шлёт благодарность. Письмом. Письма мне ни к чему. Вот тебе моя рука."),
], [ch("Take it.", "Пожать.", "faction:registry+10, flag:roin_thanked, rel:captain_roin.respect+5")])

def roin_scene(did, lines, choices):
    D(did, npc, lines, choices + [job("roin", "gate_watch"), bye()])

roin_scene("sg_roin_2", [
    s("The ledger says: a Returned at the gate. Twice, the same man. I dislike repeats. A repeat means someone is swapping someone.",
      "В журнале: Возвращённый у ворот. Дважды, один и тот же. Повторы мне не нравятся. Повтор значит, что кого-то подменяют.", "serious"),
    s("I'm not accusing. I am noting.", "Я не обвиняю. Я отмечаю."),
], [
    ch("It is the same man.", "Это тот же человек.", "rel:captain_roin.trust+1"),
    ch("Note what you like.", "Отмечай что хочешь.", "rel:captain_roin.trust-1"),
])

roin_scene("sg_roin_5", [
    nar("Roin stands on the wall at night. The torches are out. He speaks without looking at you.",
        "Ройн стоит на стене, факелов нет. Он говорит, не глядя на тебя."),
    s("I saw Corvin Vale. At the gate, after midnight. The champion of the Registry. He raised his hand: do not interfere.",
      "Я видел Корвина Вейла. У ворот, за полночь. Чемпион Реестра. Он поднял руку: не мешать.", "serious"),
    s("I did not interfere. In the morning there was a body at the gate. I wrote: found. Not: who. Not: by whom.",
      "Я не мешал. Утром у ворот лежало тело. Я записал: найдено. Не «кто». Не «кем».", "sad"),
], [
    ch("You could not have known.", "Ты не мог знать.", "flag:roin_doubts, rel:captain_roin.trust+4, mem:captain_roin:confessed_gate"),
    ch("Now you know.", "Теперь ты знаешь.", "flag:roin_doubts, rel:captain_roin.respect+3, knowledge_add_4"),
])

roin_scene("sg_roin_7", [
    s("Mirela's list. Six names. Scouts of the Hand. I took four. Two are in the wall.",
      "Список Мирелы. Шесть имён. Разведчики Руки. Четверых взял. Двое в стене."),
    s("\"A Registry without the Hand inside it.\" She said it. I am for that Registry.",
      "«Реестр без Руки внутри». Это сказала она. Я за такой Реестр.", "happy"),
    s("The gate is clean tonight. Nobody will die unseen.", "Ворота сегодня чистые. Никто не умрёт незамеченным."),
], [
    ch("Thank you, Captain.", "Спасибо, капитан.", "faction:registry+5, flag:roin_arrested_scouts, rel:captain_roin.trust+6"),
])

roin_scene("sg_roin_3", [
    nar("Roin stands at the cemetery gate. His halberd is planted in the ground. He does not look at the grave.",
        "Ройн стоит у кладбищенских ворот. Алебарда воткнута в землю. На могилу он не смотрит."),
    s("I saw her go past the gate the morning before it happened. Quick step, a bow on the back. I did not stop her.",
      "Я видел, как она прошла мимо ворот за утро до того, как это случилось. Быстрый шаг, лук за спиной. Не остановил.", "sad"),
    s("The ledger has her name. I put a mark beside it I have not put before. I do not want to explain the mark.",
      "В журнале есть её имя. Я поставил рядом отметку, которую не ставил раньше. Объяснять её не хочу.", "serious"),
], [
    ch("She knew the risk.", "Она знала риск.", "rel:captain_roin.trust+1"),
    ch("You couldn't have known.", "Ты не мог знать.", "rel:captain_roin.trust+3, mem:captain_roin:lira_grave"),
])

roin_scene("sg_roin_4", [
    nar("Roin spreads the night ledger on the gatehouse table. His finger follows a line without touching it.",
        "Ройн раскладывает ночной журнал на столе у ворот. Палец ведёт по строке, не касаясь."),
    s("Light coat. Came at the second hour. Gave the Registry countersign and walked through. I had no reason to stop him.",
      "Светлое пальто. Пришёл в два. Назвал ответный пароль Реестра и прошёл. Оснований задерживать не было.", "serious"),
    s("The countersign is for captains only. Nobody else should have it. I have been standing here since dawn counting who could have passed it on.",
      "Ответный пароль знают только капитаны. Больше никому знать не положено. Я стою здесь с рассвета и считаю, кто мог его передать."),
    s("Tonight I will watch the gate myself. If the light coat comes again, I will have something to put in the other ledger.",
      "Ночью я стану у ворот сам. Если светлое пальто придёт снова, мне будет что внести во вторую книгу."),
], [
    ch("Who else knows the countersign?", "Кто ещё знает пароль?", "rel:captain_roin.trust+3, knowledge_add_4, mem:captain_roin:night_ledger"),
    ch("Wait for him.", "Жди его.", "rel:captain_roin.trust+2"),
])

# =========================================================================== PIP
npc = "urchin_pip"
D("sg_pip_1", npc, [
    nar("A boy in an enormous cap darts out from behind a stall and is at once underfoot. His bare heels are black with ash.",
        "Мальчишка в огромной кепке выскакивает из-за лотка и тут же оказывается у вас под ногами. Босые пятки у него чёрные от пепла."),
    s("Notes! I carry notes! A coin, and I'll take it wherever you point, quick as a rumour!",
      "Записки! Я ношу записки! Монетка, и донесу куда скажешь, быстрее слуха!", "happy"),
    s("You climbed out of Tam's hole, didn't you? I wouldn't have climbed out. I'd have stayed.",
      "Ты вылез из Тэмовой ямы, да? Я бы не вылез. Я бы там остался.", c="cycle == 1"),
    s("You again! Good. A coin? A note? Anything at all?", "Опять ты! Здорово. Монета есть? Записка есть? Хоть что-нибудь?", c="cycle >= 2"),
], [
    ch("Do you have a note for me?", "Есть записка для меня?", nxt="sg_pip_1b"),
    job("pip", "messenger"),
    bye(),
])

D("sg_pip_1b", npc, [
    s("Maybe! Not mine. Whose, I won't say. Signed K. V. Can't read. But the letters are pretty.",
      "Может! Не моя. Чья, не скажу. Подпись «К. В.». Читать не умею. Но буквы красивые."),
    s("It said: wait at floor ten. I remembered, I'm quick.", "Там было: жди у десятого. Я запомнил, я быстрый."),
], [ch("Thanks, Pip.", "Спасибо, Пип.", "rel:urchin_pip.trust+2, mem:urchin_pip:carried_note"), bye()])

D("sg_pip_job", npc, [
    s("Do me a favour! Take this to Elena at the stall. Not me. She sees bare feet and thinks I stole it!",
      "Сделай одолжение! Отнеси вот это Елене на лоток. Не я. Она видит босые ноги и думает, что я украл!"),
    s("Then come tell me what she said. I need to know! About a job. And boots.",
      "Потом приди и скажи, что она ответила. Мне надо знать! Насчёт работы. И сапог."),
], [
    ch("All right.", "Ладно.", "give_quest:q_saga_messenger, flag:pip_offered"),
    ch("Later.", "Потом."),
])

D("sg_pip_r", npc, [
    s("Elena! Did she say anything?! Anything?!", "Елена! Она что-нибудь сказала?! Хоть что-нибудь?!",
      c="flag:pip_offered & !quest_done:q_saga_messenger"),
    s("I work at Elena's! A broom! Barefoot, but with a broom!", "Я у Елены! Метла! Босой, но с метлой!",
      "happy", c="quest_done:q_saga_messenger"),
    s("Busy! Always busy!", "Занят! Вечно занят!", c="!flag:pip_offered"),
], [
    job("pip", "messenger"),
    ch("Elena says you can come on Monday.", "Елена говорит, можешь приходить в понедельник.", "rel:urchin_pip.trust+4, mem:urchin_pip:got_work",
       c="flag:pip_offered & !quest_done:q_saga_messenger"),
    bye(),
])

def pip_scene(did, lines, choices):
    D(did, npc, lines, choices + [job("pip", "messenger"), bye()])

pip_scene("sg_pip_2", [
    s("A note for you! Not mine. From a tall one. Grey temples, kind smile. Signed K. V. He said: tell him I am waiting.",
      "Тебе записка! Не моя. От высокого. Виски седые, улыбка добрая. Подпись «К. В.». Сказал: передай, что я жду."),
], [
    ch("Read it aloud.", "Прочти вслух.", "rel:urchin_pip.trust+1"),
    ch("Burn it.", "Сожги.", "rel:urchin_pip.trust-1, flag:pip_burned_note"),
    ch("Give it here.", "Дай сюда.", "flag:pip_note_taken"),
])

pip_scene("sg_pip_4", [
    s("Another one! The same hand. A stain on the corner. Blood? Ink? I don't know.",
      "Ещё одна! Тот же почерк. Пятно на уголке. Кровь? Чернила? Не знаю."),
    s("He gave me two coins this time. Two! Nobody gives two for a note.",
      "В этот раз дал две монеты. Две! Никто не даёт две за записку.", "surprised"),
], [
    ch("Don't take his coins.", "Не бери его монет.", "rel:urchin_pip.trust+1, flag:pip_warned"),
    ch("Give it here.", "Дай сюда.", "flag:pip_note_taken"),
])

pip_scene("sg_pip_5", [
    s("Two the same, identical! They asked where you sleep. I said I don't know. I'm not telling them anything!",
      "Двое одинаковых! Спрашивали, где ты ночуешь. Я сказал, не знаю. Им я ничего не говорю!", "scared"),
    s("They did not give coins. They asked with a knife. One of them.", "Монет не дали. Спрашивали с ножом. Один из них."),
], [
    ch("Thank you, Pip.", "Спасибо, Пип.", "rel:urchin_pip.trust+6, mem:urchin_pip:kept_quiet"),
    ch("Stay out of this.", "Держись подальше.", "rel:urchin_pip.trust+2"),
])

pip_scene("sg_pip_7", [
    s("No notes today! None! The tall one does not come. No coins. No boots. But also no notes, and without them I don't know why to run.",
      "Сегодня записок нет! Ни одной! Высокий не приходит. Монет нет. Сапог нет. Но и записок нет, а без них я не знаю, зачем бегать."),
], [
    ch("Go to Elena. Say it's from me.", "Иди к Елене. Скажи, что от меня.", "flag:pip_employed, rel:urchin_pip.trust+8, mem:urchin_pip:given_work"),
    ch("Here's a coin.", "Держи монету.", "rel:urchin_pip.trust+3"),
])

pip_scene("sg_pip_3", [
    nar("Pip stands at the well with his cap in his hands. The stone beside the curb is new, without moss.",
        "Пип стоит у колодца, кепка в руках. Камень у сруба новый, без мха."),
    s("I carried a note to the girl with the bow. The same tall man gave it. It said: Ivo is on twenty-eight, go to him.",
      "Я носил записку девушке с луком. Всё тот же высокий дал. Там было: Иво на двадцать восьмом, иди к нему.", "scared"),
    s("She went. She did not come back. I did not read the note. I never read them. But I carried it.",
      "Она пошла. Не вернулась. Я записки не читал. Никогда не читаю. Но я её нёс.", "sad"),
    s("I am sorry. I didn't know. I swear I didn't know.", "Прости. Я не знал. Клянусь, не знал."),
], [
    ch("I believe you.", "Я тебе верю.", "rel:urchin_pip.trust+6, mem:urchin_pip:confessed_note"),
    ch("You should have read it.", "Надо было прочитать.", "rel:urchin_pip.trust-2, mem:urchin_pip:confessed_note"),
])

pip_scene("sg_pip_6", [
    nar("Pip stands at Elena's stall. He wears boots. They are too big, stuffed with cloth at the toes. He grins.",
        "Пип стоит у лотка Елены. На нём сапоги. Слишком большие, с набитыми тряпкой носками. Он ухмыляется."),
    s("No notes! Not one! The tall man stopped coming when I started sweeping here. Elena said: a man who earns does not carry.",
      "Никаких записок! Ни одной! Высокий перестал приходить, когда я начал мести здесь. Елена сказала: кто зарабатывает, тот не носит.", "happy"),
    s("I have a broom. And boots. And I know where everything is in the square. That is a whole life.",
      "У меня есть метла. И сапоги. И я знаю, где что лежит на площади. Это целая жизнь."),
], [
    ch("Good, Pip.", "Молодец, Пип.", "flag:pip_employed, rel:urchin_pip.trust+8, mem:urchin_pip:found_work"),
])

# =========================================================================== ORSA
npc = "ranger_orsa"
D("sg_orsa_1", npc, [
    nar("A woman in a wolfskin cloak steps from behind a trunk. The bow is lowered, but the string is drawn tight.",
        "Из-за ствола выходит женщина в плаще из волчьей шкуры. Лук опущен, но тетива натянута."),
    s("Quiet. Sound carries here.", "Тише. Здесь далеко слышно.", "serious"),
    s("Those tracks on the road are goblin. But goblins do not walk heel to toe, as if on a rule. Someone drove them.",
      "Следы на дороге гоблинские. Но гоблины не ходят пяткой к носку, как по линейке. Их кто-то гнал.", c="cycle == 1"),
    s("You walk quieter than you did. Or I hear worse. Come.", "Ходишь тише, чем раньше. Или я слышу хуже. Подойди.", c="cycle >= 2"),
], [
    ch("Who drove them?", "Кто их гнал?", nxt="sg_orsa_1b"),
    job("orsa", "tracks"),
    bye(),
])

D("sg_orsa_1b", npc, [
    s("The Cult. I found its sign: a wave cut into bark. A goblin would have picked another road.",
      "Культ. Я нашла знак: волна, вырезанная на коре. Гоблин выбрал бы другую дорогу."),
], [ch("Show me.", "Покажи.", "rel:ranger_orsa.trust+2, mem:ranger_orsa:shown_sign", "sg_orsa_job", c="!flag:orsa_offered"), bye()])

D("sg_orsa_job", npc, [
    s("Six goblins. Six wolves from the pack. Then come back and I will teach you to read what they leave.",
      "Шесть гоблинов. Шесть волков из стаи. Потом вернись, я научу читать, что они оставляют."),
], [
    ch("I will.", "Сделаю.", "give_quest:q_saga_tracks, flag:orsa_offered"),
    ch("Later.", "Потом."),
])

D("sg_orsa_r", npc, [
    s("The forest has been quiet since the road was cleared. Quiet is the best sound.",
      "С тех пор как дорогу расчистили, лес молчит. Тишина — лучший звук.", c="quest_done:q_saga_tracks"),
    s("Six and six. Count them out loud only to yourself.", "Шесть и шесть. Считай про себя.",
      c="flag:orsa_offered & !quest_done:q_saga_tracks"),
    s("A track speaks if you know the language.", "След говорит, если знаешь язык.", c="!flag:orsa_offered"),
], [
    job("orsa", "tracks"),
    ch("Six goblins, six wolves.", "Шесть гоблинов, шесть волков.", nxt="sg_orsa_report",
       c="flag:orsa_offered & !quest_done:q_saga_tracks"),
    bye(),
])

D("sg_orsa_report", npc, [
    s("A beast's track is a beast's. A track left on purpose is a man's. Now you read it.",
      "След зверя — звериный. След, оставленный нарочно, — человечий. Теперь ты читаешь."),
    s("Heel last, never first. That is the whole art. The rest is patience.",
      "Пятку ставь последней, никогда первой. Вот и всё искусство. Остальное — терпение."),
], [ch("Thank you, Orsa.", "Спасибо, Орса.", "rel:ranger_orsa.trust+4, knowledge_add_3")])

def orsa_scene(did, lines, choices):
    D(did, npc, lines, choices + [job("orsa", "tracks"), bye()])

orsa_scene("sg_orsa_2", [
    s("You walk the forest as if you knew where everything lies. You do. You also make noise.",
      "Ты идёшь по лесу так, будто знаешь, что где лежит. Знаешь. Но шумишь."),
    s("A step is not speed. A step is when you are not where you were.", "Шаг — это не быстрота. Шаг — это когда тебя нет там, где ты был."),
], [
    ch("Teach me.", "Научи.", "rel:ranger_orsa.trust+3, knowledge_add_2"),
    ch("I will manage.", "Справлюсь.", None),
])

orsa_scene("sg_orsa_4", [
    s("The forest got quiet. The birds are silent though nothing is hunting them. That is not a sound. That is an absence.",
      "Лес стал тише. Птицы молчат, хотя на них никто не охотится. Это не звук. Это отсутствие.", "serious"),
    s("The Cult has stopped driving. They do not need to now.", "Культ перестал гнать. Теперь это не нужно."),
], [
    ch("Why not?", "Почему не нужно?", "rel:ranger_orsa.trust+1, knowledge_add_2"),
    ch("Show me the sign.", "Покажи знак.", "rel:ranger_orsa.trust+2"),
])

orsa_scene("sg_orsa_7", [
    s("Helga at the Peaks needs charcoal. I know a path. Marks on the bark: a notch, a notch, a ring.",
      "Хельге на Пиках нужен уголь. Я знаю тропу. Зарубки на коре: зарубка, зарубка, кольцо.", "happy"),
    s("I will carry the first load myself. You carry the news.", "Первую ношу донесу сама. Ты несёшь новости."),
], [
    ch("I'll tell her.", "Передам ей.", "flag:orsa_path, rel:ranger_orsa.trust+5, mem:ranger_orsa:marked_path"),
])

orsa_scene("sg_orsa_3", [
    nar("Orsa steps out of the trees with someone over her shoulder. The wolfskin cloak is dark with blood.",
        "Орса выходит из деревьев с кем-то на плече. Волчий плащ потемнел от крови."),
    s("She is breathing. The bolt went wide of the lung. I packed it with moss. That is all I could do out there.",
      "Дышит. Болт прошёл мимо лёгкого. Я заткнула мхом. Это всё, что я могла сделать там.", "serious"),
    nar("Orsa lowers Lira onto the ground. Her hands move quickly, checking, counting.",
        "Орса опускает Лиру на землю. Руки движутся быстро, проверяют, считают."),
    s("Take this. Leather cord, knotted once. If you find water where there should be none, tie a second knot and leave it where I can see.",
      "Возьми вот это. Кожаный шнурок, один узел. Если найдёшь воду там, где её не должно быть, завяжи второй узел и оставь там, где я увижу.", "serious"),
], [
    ch("I'll take her to Adeline.", "Отнесу её к Аделин.", "rel:ranger_orsa.trust+5, mem:ranger_orsa:carried_lira"),
    ch("Who did this?", "Кто это сделал?", "rel:ranger_orsa.trust+3, knowledge_add_3"),
])

orsa_scene("sg_orsa_5", [
    nar("Smoke hangs over the mill quarter. Orsa blocks the cellar steps. The bow is raised.",
        "Над мельничным кварталом висит дым. Орса стоит на ступенях подвала, лук поднят."),
    s("There are children in that cellar. Cult families. Some of them were carried in.",
      "В этом подвале дети. Семьи Культа. Некоторых внесли на руках.", "serious"),
    s("You are burning families. I know what the Cult is. I know. But a child is not a chapter of a book you close.",
      "Ты выжигаешь семьи. Я знаю, что такое Культ. Знаю. Но ребёнок — это не глава книги, которую ты закрываешь.", "angry"),
    s("If you go in, go in with water. Not fire.", "Если пойдёшь туда, иди с водой. Не с огнём."),
], [
    ch("Stand aside.", "Отойди.", "rel:ranger_orsa.trust-6, moral_alignment_add_-3, mem:ranger_orsa:chose_fire"),
    ch("Show me another way.", "Покажи другой путь.", "rel:ranger_orsa.trust+5, moral_alignment_add_3, mem:ranger_orsa:chose_water"),
])

# =========================================================================== MAEVE
npc = "diver_maeve"
D("sg_maeve_1", npc, [
    nar("A woman with a shaved head sits on a broken column above the black water. A wave is tattooed up her neck.",
        "Женщина с бритой головой сидит на сломанной колонне над чёрной водой. Вдоль шеи у неё вытатуирована волна."),
    s("The water doesn't care who is right. I learned that at twenty. Have a seat, hunter, I'm not on duty.",
      "Воде всё равно, кто прав. Я поняла это в двадцать. Садись, охотник, я не на службе.", c="cycle == 1"),
    s("Ivo's friend, that's me. Maeve. They call me the Salt, because I do not rust.",
      "Я подруга Иво. Мэйв. Меня зовут Солёной, потому что я не ржавею."),
    s("You again. The same face, the same sword. Do you think the water doesn't notice?",
      "Опять ты. То же лицо, тот же меч. Думаешь, вода этого не замечает?", c="cycle >= 2"),
], [
    ch("You are with the Cult.", "Ты из Культа.", nxt="sg_maeve_1b"),
    job("maeve", "drowned_friend"),
    bye(),
])

D("sg_maeve_1b", npc, [
    s("Yes. I dive for it. I carry what it gives. Whether it is right, I haven't said in three winters.",
      "Да. Я ныряю для него. Несу, что оно велит. Прав ли Культ, я не говорила вслух три зимы.", "serious"),
    s("Ask me nothing else. The water keeps its own.", "Больше не спрашивай. Вода держит своё."),
], [ch("I won't tell.", "Не расскажу.", "rel:diver_maeve.trust+3, mem:diver_maeve:kept_secret"), bye()])

D("sg_maeve_job", npc, [
    s("The Drowned Warden holds the stair out. If I try to leave, he drags me back. Put him down.",
      "Утопленный Страж держит лестницу наружу. Если я попробую уйти, он затащит меня обратно. Положи его."),
    s("Then come tell me. I'll know. The water talks.", "Потом приди и скажи мне. Я узнаю. Вода болтлива."),
], [
    ch("I'll do it.", "Сделаю.", "give_quest:q_saga_drowned_friend, flag:maeve_offered"),
    ch("Later.", "Потом."),
])

D("sg_maeve_r", npc, [
    s("Still down here. Still wet. Still waiting.", "Всё ещё здесь. Всё ещё мокрая. Всё ещё жду.",
      c="flag:maeve_offered & !quest_done:q_saga_drowned_friend"),
    s("The stair is open. I don't go up it yet. But I know I can.", "Лестница открыта. Пока я по ней не иду. Но знаю, что могу.",
      c="quest_done:q_saga_drowned_friend"),
    s("Salt keeps. Salt doesn't rust.", "Соль хранит. Соль не ржавеет.", c="!flag:maeve_offered"),
], [
    job("maeve", "drowned_friend"),
    ch("The Warden is down.", "Страж повержен.", nxt="sg_maeve_report", c="flag:maeve_offered & !quest_done:q_saga_drowned_friend"),
    bye(),
])

D("sg_maeve_report", npc, [
    s("I felt it. The water went slack, like a rope cut.", "Я почувствовала. Вода обмякла, как перерезанная верёвка.", "happy"),
    s("I leave the Cult. Not today. Today I only say it aloud. Do not tell Ivo.",
      "Я ухожу из Культа. Не сегодня. Сегодня я только говорю это вслух. Не говори Иво."),
], [ch("Not a word.", "Ни слова.", "rel:diver_maeve.trust+6, flag:maeve_resolved, mem:diver_maeve:left_the_cult")])

def maeve_scene(did, lines, choices):
    D(did, npc, lines, choices + [job("maeve", "drowned_friend"), bye()])

maeve_scene("sg_maeve_3", [
    s("Ivo says you have the face of someone who knows how this ends. Does it end well?",
      "Иво говорит, у тебя лицо человека, который знает, чем это кончится. Хорошо кончается?"),
    s("If there is a fire coming, I'd rather hear it from you than from the water.",
      "Если идёт огонь, я лучше услышу о нём от тебя, чем от воды.", "serious"),
], [
    ch("There will be a fire.", "Огонь будет.", "mem:diver_maeve:warned, rel:diver_maeve.trust+3"),
    ch("It ends. That's all.", "Кончается. Это всё.", "rel:diver_maeve.trust+1"),
])

maeve_scene("sg_maeve_5", [
    nar("The ruins stink of smoke. Maeve is not on her column. Her diving suit hangs on a rusty nail, cut open from neck to hip.",
        "Руины пахнут дымом. Мэйв нет на колонне. Её гидрокостюм висит на ржавом гвозде, разрезанный от шеи до бедра."),
    nar("The suit sways on its nail. A coil of smoke still hangs over the column, and the water below is warm.",
        "Костюм качается на гвозде. Над колонной ещё висит завиток дыма, а вода внизу тёплая."),
], [
    ch("Take the suit.", "Забрать костюм.", "flag:maeve_suit, mem:diver_maeve:burned"),
    ch("Leave it.", "Оставить.", "knowledge_add_1"),
])

maeve_scene("sg_maeve_7", [
    s("I brought nine of them. Divers. They put down the tridents. Holline will take them to the harbour.",
      "Я привела девятерых. Ныряльщиков. Они положили трезубцы. Холлин возьмёт их в гавань.", "happy"),
    s("Ivo is still in the Cult. But he saw. Nine faces on the stair and none of them yelling.",
      "Иво пока в Культе. Но он видел. Девять лиц на лестнице, и никто не кричит."),
], [
    ch("Thank you, Maeve.", "Спасибо, Мэйв.", "flag:maeve_left_cult, rel:diver_maeve.trust+8, mem:diver_maeve:led_them_out"),
])

maeve_scene("sg_maeve_2", [
    nar("Maeve sits on the broken column. The black water below is still. The Drowned Warden's shape is gone from it.",
        "Мэйв сидит на сломанной колонне. Чёрная вода внизу спокойна. Силуэта Утопленного Стража в ней больше нет."),
    s("He kept the stair. For years. I never understood why. He was not in the Cult when he was alive.",
      "Он держал лестницу. Годами. Я никогда не понимала зачем. При жизни он не был в Культе.", "serious"),
    s("You put him down without taking his teeth. That is a thing I will remember.",
      "Ты положил его, не взяв зубов. Это я запомню."),
    s("Ivo needs to hear this. That the stair is open. I cannot go to him, they are watching me. Tell him: the stair is open.",
      "Иво должен это услышать. Что лестница открыта. Я не могу идти к нему, за мной следят. Скажи ему: лестница открыта.", "sad"),
], [
    ch("I'll tell him.", "Скажу ему.", "rel:diver_maeve.trust+5, mem:diver_maeve:told_ivo_stair"),
    ch("He won't come.", "Он не придёт.", "rel:diver_maeve.trust+2, knowledge_add_2"),
])

maeve_scene("sg_maeve_4", [
    nar("Maeve stands between you and the settlement gate. Her hands are empty. Smoke rises from the mill behind her.",
        "Мэйв стоит между тобой и воротами посёлка. Руки пустые. За её спиной из мельницы поднимается дым."),
    s("There are forty people in there. Children. Old ones. They joined the Cult because the Cult fed them.",
      "Там сорок человек. Дети. Старики. Они вступили в Культ, потому что Культ их кормил.", "serious"),
    s("Not today. You do not burn this today.", "Не сегодня. Это ты сегодня не жжёшь.", "angry"),
    nar("Maeve does not move. The fire at the mill takes the roof. A child's voice calls from inside the gate.",
        "Мэйв не двигается. Огонь на мельнице захватывает крышу. Из-за ворот доносится детский голос."),
    s("I am going in for them. You do what you have to.", "Я иду за ними. Ты делай, что должен.", "sad"),
], [
    ch("I'll cover you.", "Я прикрою тебя.", "rel:diver_maeve.trust+8, moral_alignment_add_3, mem:diver_maeve:covered_children"),
    ch("Go. I'll hold the gate.", "Иди. Я держу ворота.", "rel:diver_maeve.trust+6, moral_alignment_add_2, mem:diver_maeve:held_gate"),
    ch("I cannot stop the fire.", "Я не могу остановить огонь.", "rel:diver_maeve.trust-4, moral_alignment_add_-3, mem:diver_maeve:did_not_stop"),
])

# =========================================================================== ZARA
npc = "caravan_zara"
D("sg_zara_1", npc, [
    nar("A woman with an eyepatch counts sacks on the last camel of the caravan. A mail scarf glints under her chin.",
        "Женщина с повязкой на глазу пересчитывает мешки на последнем верблюде каравана. Под подбородком поблёскивает кольчужный платок."),
    s("Price first, feelings later. That is not rudeness. That is arithmetic.",
      "Сначала цена, потом чувства. Это не грубость. Это арифметика.", "happy"),
    s("Zara. The last caravan of the desert. The others went under the sand or into the Cult. I stayed. I owe the desert.",
      "Зара. Последний караван пустыни. Остальные ушли под песок или к Культу. Я осталась. Я в долгу перед пустыней.", c="cycle == 1"),
    s("You again. A good face for business. Honest, bad at lying.",
      "Опять ты. Хорошее лицо для торговли. Честное, врать не умеет.", c="cycle >= 2"),
], [
    ch("What do you carry?", "Что везёшь?", nxt="sg_zara_1b"),
    job("zara", "caravan"),
    bye(),
])

D("sg_zara_1b", npc, [
    s("Water, salt, lamp oil. Whatever the sand has not eaten. A load is a promise, and a promise is the one thing the sand cannot bury.",
      "Воду, соль, лампадное масло. Всё, что песок не доел. Груз — это обещание, а обещание — единственное, что песок не может засыпать."),
], [ch("Good words.", "Хорошо сказано.", "rel:caravan_zara.trust+2"), bye()])

D("sg_zara_job", npc, [
    s("Scorpions took the wells on my route. Ten of them, big as dogs. Clear them out.",
      "Скорпионы заняли колодцы на моём маршруте. Десять штук, размером с собаку. Вычисти их."),
    s("Eight hundred when it is done. Not before. I have a principle.", "Восемьсот, когда закончишь. Не раньше. У меня принцип."),
], [
    ch("Done deal.", "Договорились.", "give_quest:q_saga_caravan, flag:zara_offered"),
    ch("Later.", "Потом."),
])

D("sg_zara_r", npc, [
    s("Ten scorpions. The wells are waiting.", "Десять скорпионов. Колодцы ждут.",
      c="flag:zara_offered & !quest_done:q_saga_caravan"),
    s("The wells are mine again. I drink to you. With water, so do not think badly.",
      "Колодцы снова мои. Пью за тебя. Водой, не думай дурного.", "happy", c="quest_done:q_saga_caravan"),
    s("Business first.", "Сначала дело.", c="!flag:zara_offered"),
], [
    job("zara", "caravan"),
    ch("The scorpions are cleared.", "Скорпионы убиты.", nxt="sg_zara_report", c="flag:zara_offered & !quest_done:q_saga_caravan"),
    bye(),
])

D("sg_zara_report", npc, [
    s("Ten. I counted the tails you left on the sand. Eight hundred. And a drink for you.",
      "Десять. Я пересчитала хвосты, которые ты оставил на песке. Восемьсот. И питьё за мой счёт."),
], [ch("Pleasure doing business.", "Приятно иметь с тобой дело.", "rel:caravan_zara.trust+4")])

def zara_scene(did, lines, choices):
    D(did, npc, lines, choices + [job("zara", "caravan"), bye()])

zara_scene("sg_zara_2", [
    s("The lodge on the third mile is mine. Empty, because nobody wants it. If you need a place for the winter, I have the key.",
      "Сторожка на третьей миле моя. Пустая, потому что никому не нужна. Если нужно место на зиму, ключ у меня."),
    s("It does not smell good. People died in it. One of them could have been you.",
      "Пахнет там нехорошо. В ней умирали. Один из них мог быть тобой.", "serious"),
], [
    ch("Give me the key.", "Дай ключ.", "flag:zara_key, rel:caravan_zara.trust+2"),
    ch("I'll pass.", "Обойдусь.", "rel:caravan_zara.trust+0"),
])

zara_scene("sg_zara_4", [
    s("They say you forgot everything you knew. I like such people. Few plans, much money.",
      "Говорят, ты забыл всё, что умел. Мне такие нравятся. Мало планов, много денег.", "happy"),
    s("A sword is a bad load. A sack of salt will not decide to kill the carrier.",
      "Меч — плохой груз. Мешок соли не решит убить носильщика."),
], [
    ch("I'm in no hurry.", "Я не тороплюсь.", "rel:caravan_zara.trust+1"),
    ch("Not the sword. Not yet.", "Меч оставлю.", "rel:caravan_zara.trust+1"),
])

zara_scene("sg_zara_7", [
    nar("Zara stands in the doorway of the lodge on the third mile. The door has new hinges and a lamp burns inside.",
        "Зара стоит в дверях сторожки на третьей миле. На двери новые петли, внутри горит лампа."),
    s("You gave me the lodge back alive. I never thought I would say that sentence.",
      "Ты вернул мне сторожку живой. Я не думала, что когда-нибудь скажу такую фразу.", "happy"),
    s("There is a stove now. And a bed. And the smell is gone. Come in, the first night is free. The only one.",
      "Теперь там печь. И кровать. И запах ушёл. Заходи, первая ночь бесплатно. Единственная."),
], [
    ch("Keep the key.", "Оставь ключ себе.", "flag:zara_lodge_returned, rel:caravan_zara.trust+8, mem:caravan_zara:lodge_alive"),
])

zara_scene("sg_zara_3", [
    nar("Zara counts coins on the saddlebag. She counts them again, then sets them in a row on the stone.",
        "Зара пересчитывает монеты на седельной сумке. Пересчитывает снова, затем выкладывает в ряд на камень."),
    s("That diver — Maeve — she went from the ruins to Holline. The Cult's hold on this road is broken. Nine people walked out.",
      "Эта ныряльщица — Мэйв — ушла из руин к Холлин. Хватка Культа на этой дороге сломана. Девять человек вышли оттуда.", "happy"),
    s("That lodge on the third mile was cursed, they said. Cursed is a word merchants use for Cult. No Cult, no curse.",
      "Говорили, та сторожка на третьей миле проклята. Проклята — это слово, которым торговцы называют Культ. Нет Культа, нет проклятия."),
    s("Here. What I owe you. And a little more. For the road.", "Держи. Что должна. И немного сверху. За дорогу."),
], [
    ch("I didn't do it for the gold.", "Я делал это не ради золота.", "rel:caravan_zara.trust+5, mem:caravan_zara:paid_gold"),
    ch("Much obliged.", "Благодарю.", "rel:caravan_zara.trust+3"),
])

# =========================================================================== HELGA
npc = "smith_helga"
D("sg_helga_1", npc, [
    nar("A hammer falls on glowing iron in the cold forge. The sparks go out before they touch the floor. A massive woman does not turn around.",
        "В остывшем горне молот падает на раскалённое железо. Искры гаснут, не долетев до пола. Могучая женщина не оборачивается."),
    s("This forge was my husband's. The Colossus was his last work. It is not evil. It does not know it must not walk.",
      "Этот горн принадлежал моему мужу. Колосс — его последняя работа. Он не злой. Он не знает, что ему нельзя ходить.", c="cycle == 1"),
    s("The same sword. The same hands. They've had the edge tuned wrong again.",
      "Тот же меч. Те же руки. Кромку опять заточили неправильно.", c="cycle >= 2"),
    s("I do not want it killed. I want it stopped. There is a difference, and you will learn it.",
      "Я не хочу, чтобы его убили. Я хочу, чтобы его остановили. Разница есть, и ты её узнаешь.", "serious"),
], [
    ch("Tell me about your husband.", "Расскажи о муже.", nxt="sg_helga_1b"),
    job("helga", "last_forge"),
    bye(),
])

D("sg_helga_1b", npc, [
    s("Garrick. He sang when he worked. Out of tune. Every plate of the Colossus has his hand on it. His thumb is in the iron.",
      "Гаррик. Пел, когда работал. Фальшиво. На каждой пластине Колосса — его рука. Его большой палец отпечатан в железе."),
], [ch("I'm sorry.", "Мне жаль.", "rel:smith_helga.trust+3, mem:smith_helga:heard_husband"), bye()])

D("sg_helga_job", npc, [
    s("Six forge golems are breaking my forge. Break them. Then the Colossus. Put it down so I can take it apart. Do not chop it to pieces.",
      "Шесть кузнечных големов ломают мой горн. Разбей их. Потом Колосс. Положи его так, чтобы я могла разобрать. Не руби на куски."),
], [
    ch("I'll try.", "Попробую.", "give_quest:q_saga_last_forge, flag:helga_offered"),
    ch("Later.", "Потом."),
])

D("sg_helga_r", npc, [
    s("Six golems. The Colossus. Then you.", "Шесть големов. Колосс. Потом ты.", c="flag:helga_offered & !quest_done:q_saga_last_forge"),
    s("The anvil rings again. Not much. But it rings.", "Наковальня снова звенит. Не сильно. Но звенит.", c="quest_done:q_saga_last_forge"),
    s("Steel remembers every blow. So should you.", "Сталь помнит каждый удар. Ты тоже должен.", c="!flag:helga_offered"),
], [
    job("helga", "last_forge"),
    ch("The Colossus is down.", "Колосс повержен.", nxt="sg_helga_report", c="flag:helga_offered & !quest_done:q_saga_last_forge"),
    bye(),
])

D("sg_helga_report", npc, [
    s("It fell. I heard it. A long way off, a bell without a clapper.", "Упал. Я слышала. Далеко, как колокол без языка.", "sad"),
    s("I will go up and take it apart plate by plate. I will keep the thumb.", "Поднимусь, разберу по пластине. Большой палец оставлю себе."),
    s("You did what had to be done. I do not forgive it. I say thanks. Two different things.",
      "Ты сделал, что должен был. Я не прощаю. Я благодарю. Это разные вещи.", c="cycle == 1"),
], [ch("I understand.", "Я понимаю.", "rel:smith_helga.trust+3, flag:helga_resolved")])

def helga_scene(did, lines, choices):
    D(did, npc, lines, choices + [job("helga", "last_forge"), bye()])

helga_scene("sg_helga_2", [
    s("Your blade is fine steel and badly balanced. The point is heavy, the heel is light. A man who swings it tires on the third blow.",
      "Клинок хорошей стали, но сбалансирован плохо. Остриё тяжёлое, пятка лёгкая. Кто им машет, устаёт на третьем ударе."),
    s("I could fix that. I am not doing it now. Come back when you know why you hold it.",
      "Я могла бы исправить. Не сейчас. Вернись, когда будешь знать, зачем ты его держишь."),
], [
    ch("I'll come back.", "Вернусь.", "rel:smith_helga.trust+2"),
    ch("Fix it now.", "Исправь сейчас.", "rel:smith_helga.trust-1"),
])

helga_scene("sg_helga_5", [
    s("The Colossus walks at night. I hear it. My husband gave it a step that found no road. It keeps looking for one.",
      "Колосс ходит по ночам. Я слышу. Муж вложил в него шаг, который не нашёл дороги. Он всё ищет её."),
    s("Smiths from the lower forges came and left. They said it is a machine. I said: a machine with a thumbprint.",
      "Кузнецы из нижних горнов приходили и ушли. Говорили: машина. Я сказала: машина с отпечатком пальца.", "sad"),
], [
    ch("Let me help.", "Позволь помочь.", "rel:smith_helga.trust+3, mem:smith_helga:offered_help"),
    ch("What did he want?", "Чего он хотел?", "rel:smith_helga.trust+2, knowledge_add_2"),
])

helga_scene("sg_helga_3", [
    nar("Helga sets the hammer down without a word. She looks at the crown, not at you. A long silence fills the forge.",
        "Хельга кладёт молот без слов. Смотрит на корону, а не на тебя. Долгая тишина заполняет кузницу."),
    s("You are not the one who came before.",
      "Ты не тот, кто приходил.", "serious"),
    s("The one who came before asked how to stop it. The one standing here is asking something else. I hear it.",
      "Тот, кто приходил, спрашивал, как остановить. Тот, кто стоит здесь, спрашивает другое. Я слышу."),
    nar("She goes to the far wall, lifts a key from a wooden peg, and hangs it on a nail above the door. The bow is shaped like a gear, the iron worn smooth.",
        "Она идёт к дальней стене, снимает с колышка ключ и вешает его на гвоздь над дверью. Дужка в форме шестерёнки, железо отполировано."),
    s("Olvár's key. The Colossus stops for it. Not for a blade.",
      "Ключ Ольвара. Колосс останавливается на него. Не на клинок."),
    s("That key is not for the crown. It is for the hand that knows what it is stopping.",
      "Этот ключ не для короны. Он для руки, которая знает, что она останавливает.", "serious"),
], [
    ch("I'll come back without the crown.", "Вернусь без короны.", "rel:smith_helga.trust+3, mem:smith_helga:heard_key"),
    ch("I'll take it now.", "Возьму сейчас.", "flag:helga_key_taken, rel:smith_helga.trust-2"),
])

helga_scene("sg_helga_4", [
    nar("The forge is burning for the first time in years. The heat reaches you in the doorway. Helga stands at the anvil with her hammer already in her hand.",
        "Горн горит впервые за многие годы. Жара достаёт тебя ещё в дверях. Хельга стоит у наковальни с молотом уже в руке."),
    s("Seal of Count. Iron Line. Forge Spark. Put them on the iron.",
      "Печать Счёта. Железная линия. Искра печи. Положи их на железо.", "serious"),
    nar("She does not look at you. The fire changes when the relics touch the anvil — from orange to a cold blue that has no colour in it.",
        "Она не смотрит на тебя. Огонь меняется, когда реликвии касаются наковальни, — из оранжевого в холодный синий, у которого нет цвета."),
    s("I told you on the second cycle the balance was wrong. You did not come back with what I needed.",
      "Я говорила тебе на втором цикле, что баланс неверный. Ты не вернулся с тем, что мне было нужно."),
    s("Give me the sword. I will tune it to Number One. One note, no more. More than one note and the steel splits.",
      "Давай меч. Я настрою его под Число Первое. Одна нота, не больше. Больше одной ноты, и сталь расколется."),
    nar("She works in silence. The hammer falls seven times. Each strike is shorter and quieter than the last. When she stops, the blade is the same length and the weight has moved.",
        "Она работает молча. Молот падает семь раз. Каждый удар короче и тише предыдущего. Когда она останавливается, клинок той же длины, а вес сместился."),
    s("It will ring once at the right moment. If it rings at any other time, do not follow the sound.",
      "Он зазвенит один раз в нужный момент. Если зазвенит в любое другое время, не иди на звук."),
], [
    ch("Thank you, Helga.", "Спасибо, Хельга.", "flag:helga_forged_7, rel:smith_helga.trust+5, mem:smith_helga:number_one"),
    ch("Will it hold?", "Выдержит?", "rel:smith_helga.trust+2, knowledge_add_2"),
])

helga_scene("sg_helga_7", [
    nar("Helga holds out a leather-wrapped hand. The forge is burning for the first time in years. The hammer stands on the anvil.",
        "Хельга протягивает руку, обёрнутую кожей. Горн горит впервые за много лет. Молот стоит на наковальне."),
    s("Give me the sword. I will rework the edge for Number One. A single note. No more, or it will break.",
      "Дай меч. Перекую кромку под Число Первое. Одна нота. Больше нельзя, сломается.", "serious"),
    s("It will ring when it should. When it should not, it will be silent.", "Он зазвенит, когда нужно. Когда не нужно, промолчит."),
], [
    ch("Here.", "Держи.", "flag:helga_reforged, rel:smith_helga.trust+8, mem:smith_helga:reforged_blade"),
    ch("Not yet.", "Ещё нет.", "rel:smith_helga.trust+0"),
])

# =========================================================================== WALTER
npc = "sir_walter"
D("sg_walter_1", npc, [
    nar("On the top step of the stair stands an old man in rusted armour. His sword has no scabbard and its point rests on the stone. His beard is white as ash.",
        "На верхней ступени лестницы стоит старик в ржавом доспехе. Меч у него без ножен, остриё упёрто в камень. Борода белая, как зола."),
    s("These steps lead to the Oracle. I have kept them for forty years.", "Эти ступени ведут к Оракулу. Я стерёг их сорок лет.", "serious"),
    s("I was in the Hand of Ashar once. I walked out. They did not forgive. I did not ask.",
      "Я был в Руке Ашара. Давно. Ушёл. Они не простили. Я не просил.", c="cycle == 1"),
    s("The Oracle is no seer. She sees every loop of the world. That is not a gift. That is a cell.",
      "Оракул — не провидица. Она видит каждую петлю мира. Это не дар. Это камера.", c="cycle == 1"),
    s("You have been here before. I know the step.", "Ты уже бывал здесь. Я знаю шаг.", c="cycle >= 2"),
], [
    ch("A cell?", "Камера?", nxt="sg_walter_1b"),
    job("walter", "last_knight"),
    bye(),
])

D("sg_walter_1b", npc, [
    s("Ask the one who sits above. Not me. I keep a door. I do not know what is behind it.",
      "Спроси ту, что сидит выше. Не меня. Я стерегу дверь. Что за ней, я не знаю.", "serious"),
    s("I know only this: she sees too much. Whoever keeps her has an interest in her blindness.",
      "Знаю только: она видит слишком много. Тому, кто её держит, нужна её слепота."),
], [ch("I will remember.", "Запомню.", "rel:sir_walter.trust+3, knowledge_add_3"), bye()])

D("sg_walter_job", npc, [
    s("Speak with me twice. Once, so that I measure you. Once, so that I know you. A knight does not open a door to a stranger.",
      "Поговори со мной дважды. Один раз, чтобы я тебя измерил. Второй, чтобы я тебя узнал. Рыцарь не открывает дверь чужому."),
], [
    ch("Agreed.", "Согласен.", "give_quest:q_saga_last_knight, flag:walter_offered"),
    ch("Later.", "Потом."),
])

D("sg_walter_r", npc, [
    s("I have measured you. A little more, and I shall know you.", "Я измерил тебя. Ещё немного, и я узнаю.",
      c="flag:walter_offered & !quest_done:q_saga_last_knight"),
    s("The door is yours to open or to leave. I will not hinder.", "Дверь твоя: открыть или оставить. Мешать не стану.",
      c="quest_done:q_saga_last_knight"),
    s("The stair is not for strangers.", "Лестница не для чужих.", c="!flag:walter_offered"),
], [
    job("walter", "last_knight"),
    bye(),
])

def walter_scene(did, lines, choices):
    D(did, npc, lines, choices + [job("walter", "last_knight"), bye()])

walter_scene("sg_walter_2", [
    s("You climb faster than the living climb. You know which steps creak. I have told nobody which they are.",
      "Ты поднимаешься быстрее, чем поднимаются живые. Знаешь, какие ступени скрипят. Я никому не говорил, какие.", "serious"),
    s("I do not ask. A knight does not ask what he will not like to hear.",
      "Я не спрашиваю. Рыцарь не спрашивает о том, что ему не понравится услышать."),
], [
    ch("Some steps always creak.", "Некоторые ступени скрипят всегда.", "rel:sir_walter.trust+2"),
    ch("Step aside.", "Отойди.", "rel:sir_walter.trust-2"),
])

walter_scene("sg_walter_3", [
    s("A third time I see you turn from the stair. A fourth. I do not ask. But the stair keeps count.",
      "В третий раз я вижу, как ты сворачиваешь с лестницы. В четвёртый. Я не спрашиваю. Но лестница ведёт счёт."),
    s("A door that is not opened learns patience. A man who does not enter learns something else.",
      "Дверь, которую не открывают, учится терпению. Человек, который не входит, учится другому."),
], [
    ch("I am not ready.", "Я не готов.", "rel:sir_walter.trust+2, mem:sir_walter:turned_back"),
    ch("The door can wait.", "Дверь подождёт.", "rel:sir_walter.trust+1"),
])

walter_scene("sg_walter_4", [
    nar("Sir Walter is on the top step, his sword drawn and held level. His eyes do not leave the crown.",
        "Сэр Вальтер на верхней ступени, меч обнажён и держится горизонтально. Глаза не отрываются от короны."),
    s("Not with that on your head. I will not stand aside for it.",
      "Не с этим на голове. Я не отойду ради него.", "serious"),
    s("I kept this stair forty years. I did not keep it for this.",
      "Я стерёг эту лестницу сорок лет. Не ради этого.", "angry"),
    nar("He comes down. He fights the way old stone holds — without noise, without hesitation. When you wound him, he falls against the wall and does not fall further.",
        "Он спускается. Он сражается, как держит старый камень, — без звука, без колебаний. Когда ты его ранишь, он падает к стене и дальше не падает."),
    s("She is Stan's prisoner. She sees every loop of the world and cannot change any of it. That is not sight. That is a cage.",
      "Она пленница Стана. Она видит каждую петлю мира и не может ничего изменить. Это не дар. Это клетка.", "sad"),
    s("You want to break her only door. I am telling you so you cannot say you were not told.",
      "Ты хочешь разбить её единственную дверь. Я говорю тебе это, чтобы ты не сказал, что тебе не говорили."),
], [
    ch("I heard you.", "Я услышал.", "flag:walter_heard_oracle, knowledge_add_6, rel:sir_walter.trust+1"),
    ch("Move.", "Уйди.", "flag:walter_pushed_past, moral_alignment_add_-2, rel:sir_walter.trust-3"),
])

walter_scene("sg_walter_5", [
    s("There is the smell of cult smoke on you, and the blood of men who could have been saved. I do not argue. I tell you.",
      "От тебя пахнет дымом Культа и кровью людей, которых можно было спасти. Я не спорю. Я говорю тебе.", "serious"),
    s("Two oaths I swore in my life. One I broke. The second I have kept so long that it grew into the stone.",
      "Две клятвы я давал в жизни. Одну нарушил. Вторую держу так долго, что она вросла в камень."),
], [
    ch("They were not saints.", "Они не были святыми.", "rel:sir_walter.trust-1"),
    ch("I carry it.", "Я это несу.", "rel:sir_walter.trust+3, mem:sir_walter:acknowledged_blood"),
])

walter_scene("sg_walter_6", [
    nar("Sir Walter has come down three steps. His blade is raised, the point trembling a hand's width above the stone.",
        "Сэр Вальтер спустился на три ступени. Клинок поднят, остриё дрожит в ладони над камнем."),
    s("Not this road. I will not let you walk it. I broke one oath once. I will not break the second to your crown.",
      "Не по этой дороге. Я не позволю по ней идти. Одну клятву я уже нарушал. Вторую к твоей короне не сломаю.", "angry"),
    s("Put the crown down and I will open the door. Take it up and you pass over me.",
      "Опусти корону, и я открою дверь. Поднимешь её, пройдёшь по мне.", "serious"),
], [
    ch("Stand aside.", "Отойди.", "flag:walter_fought, rel:sir_walter.trust-6, moral_alignment_add_-3"),
    ch("I will not take it.", "Я её не возьму.", "flag:walter_heard, rel:sir_walter.trust+6, moral_alignment_add_3"),
])

walter_scene("sg_walter_7", [
    nar("Sir Walter stands aside from the door. The sword lies on the step, point toward him. Slowly, with a noise of rusted joints, he goes down on one knee.",
        "Сэр Вальтер отступает от двери. Меч лежит на ступени остриём к нему. Медленно, со скрипом ржавых суставов, он опускается на одно колено."),
    s("I have kept this stair for forty years for one man. I did not know who. I know now.",
      "Я стерёг эту лестницу сорок лет ради одного человека. Не знал, кого. Теперь знаю.", "happy"),
    s("Go up. She has been waiting a very long time for someone to take off her blindfold.",
      "Поднимайся. Она давно ждёт, чтобы кто-нибудь снял с неё повязку."),
], [
    ch("Rise, Sir Walter.", "Встань, сэр Вальтер.", "flag:walter_kneels, rel:sir_walter.trust+10, mem:sir_walter:knelt"),
    ch("Thank you for the stair.", "Спасибо за лестницу.", "flag:walter_kneels, rel:sir_walter.trust+10, mem:sir_walter:knelt"),
])

# =========================================================================== RANKERS (existing ids, full profiles)
RANKERS = {}


def ranker(cid, age, origin, appearance, personality, goal, fear, secret, philosophy, speech, portrait, floor_at, scene_list):
    key = "twins" if cid == "twins_kest" else cid
    RANKERS[cid] = {
        "age": age, "origin": origin, "appearance": appearance, "personality": personality, "goal": goal,
        "fear": fear, "secret": secret, "philosophy": philosophy, "speech": speech,
        "schedule": [{"until_floor": 999, "where": f"floor:{floor_at}"}],
        "scenes": scenes(*scene_list), "dialogue": f"sg_{key}_1", "dialogue_after": f"sg_{key}_2",
    }


ranker("tobin", 25, L("The Seedwardens' orchard", "Сад Хранителей семян"),
       L("Stocky, a red beard, a pruning axe on his belt, soil under his nails.",
         "Коренастый, рыжая борода, садовый топор на поясе, земля под ногтями."),
       L("Cheerful, stubborn, talks to trees.", "Весёлый, упрямый, разговаривает с деревьями."),
       L("Reach the top and bring the orchard a seed from it.", "Дойти до вершины и принести саду семя оттуда."),
       L("Dying before the orchard blooms.", "Умереть раньше, чем зацветёт сад."),
       L("He has dreamed his own death on floor 40 a dozen times and goes up anyway.",
         "Он десяток раз видел во сне собственную смерть на 40-м этаже и всё равно идёт вверх."),
       L("What you plant, you owe.", "Что посадил, то и должен."),
       L("Booming, laughs at the end of his sentences.", "Басом, смеётся в конце фраз."),
       "hask", 38, [("sg_tobin_3", "cycle >= 7 & flag:choir_released"), ("sg_tobin_7", "cycle >= 7")])

ranker("petra", 40, L("The Registry's examination hall", "Экзаменационный зал Реестра"),
       L("Round spectacles, a Registry uniform buttoned to the throat, an inkpot on a chain.",
         "Круглые очки, мундир Реестра, застёгнутый до горла, чернильница на цепочке."),
       L("Dry, fair, impossible to flatter.", "Сухая, справедливая, лести не поддаётся."),
       L("Fail anyone who has not earned it, and pass anyone who has.", "Не пропустить того, кто не заслужил, и пропустить того, кто заслужил."),
       L("A rank given by mistake.", "Ранг, выданный по ошибке."),
       L("She has passed three people on the first try in her whole life. She wrote their names on the inside of her inkpot lid.",
         "За всю жизнь она пропустила с первой попытки троих. Их имена написаны под крышкой её чернильницы."),
       L("An exam is a mirror that charges a fee.", "Экзамен — это зеркало, которое берёт плату."),
       L("Dry, precise, numbers before adjectives.", "Сухо, точно, числа раньше прилагательных."),
       "mirela", 20, [("sg_petra_exam", "rank >= 2")])

ranker("gideon", 55, L("The Brine Compact docks", "Доки Соляного договора"),
       L("One-armed, a pipe clenched in his teeth, a captain's coat with one sleeve pinned.",
         "Однорукий, трубка в зубах, капитанский плащ с одним пришпиленным рукавом."),
       L("Calm, sardonic, afraid of nothing except one sound.", "Спокойный, язвительный, не боится ничего, кроме одного звука."),
       L("Keep climbers from the Tide-Bell until they are ready.", "Не пустить подъёмщиков к Колоколу Прилива, пока они не готовы."),
       L("The bell ringing at the wrong hour.", "Колокол, звонящий не в тот час."),
       L("He knows when the bell rings falsely. He has never told anyone how.",
         "Он знает, когда колокол звонит ложно. Никому не говорил, как."),
       L("A bell is a promise. A false bell is a lie told by a promise.", "Колокол — обещание. Ложный колокол — ложь, сказанная обещанием."),
       L("Slow, through the pipe, the pauses are the sentences.", "Медленно, сквозь трубку, паузы и есть фразы."),
       "hollin", 30, [("sg_gideon_7", "cycle >= 7")])

ranker("wen", 30, L("The Wardens of the Loom", "Стражи Станка"),
       L("White hair, a thin straight sword, a face the colour of paper.",
         "Белые волосы, тонкий прямой меч, лицо цвета бумаги."),
       L("Quiet, formal, apologises before he speaks.", "Тихий, церемонный, извиняется, прежде чем заговорить."),
       L("Reach floor 90 and meet his mother.", "Дойти до 90-го этажа и увидеть мать."),
       L("That she will not know him.", "Что она его не узнает."),
       L("He has written to his mother every year. The letters come back unopened.",
         "Он писал матери каждый год. Письма возвращаются нераспечатанными."),
       L("Grief is a debt you pay in small coins, and you do not get to see the till.",
         "Скорбь — долг, который платят мелкой монетой, и кассы не видно."),
       L("Soft, formal, each sentence ends with a small bow.", "Мягко, церемонно, каждая фраза заканчивается лёгким поклоном."),
       "vey", 88, [("sg_wen_90", "floor >= 85")])

ranker("ilsabet", 28, L("The Hour Choir", "Хор Часов"),
       L("Dark-skinned, the lips scarred in a thin line where a note once cut them.",
         "Тёмная кожа, на губах тонкая линия шрамов от ноты."),
       L("Sharp, restless, laughs in the wrong places.", "Резкая, беспокойная, смеётся не к месту."),
       L("Sing one note that is her own.", "Спеть одну ноту, которая принадлежит ей."),
       L("The held note coming back.", "Что вернётся тянущаяся нота."),
       L("She hums the held note in her sleep and wakes with blood on her lips.",
         "Во сне она напевает тянущуюся ноту и просыпается с кровью на губах."),
       L("If you laugh at it first, it cannot laugh at you.", "Если засмеёшься первой, оно не засмеётся над тобой."),
       L("Quick, ironic, ends on a laugh.", "Быстро, иронично, кончает смехом."),
       "saelis", 36, [("sg_ilsabet_kain", "floor >= 35")])

ranker("oswin", 19, L("The porters' quarter", "Квартал носильщиков"),
       L("Skinny, freckled, a porter's belt with a sword sword-knotted onto it, scraped knuckles.",
         "Тощий, веснушчатый, носильщицкий пояс с привязанным к нему мечом, сбитые костяшки."),
       L("Eager, loud, sure he is immortal.", "Горячий, громкий, уверен, что бессмертен."),
       L("Become S-rank before twenty.", "Стать S-рангом до двадцати."),
       L("Being carried like his father.", "Что его будут носить, как отца."),
       L("His father carried climbers' bodies down for a living. Oswin has never told anyone.",
         "Его отец носил тела подъёмщиков вниз за плату. Освин никому об этом не говорил."),
       L("Floors are numbers. I'm a bigger number.", "Этажи — числа. Я — число побольше."),
       L("Fast, shouting, finishes your sentence.", "Быстро, громко, договаривает за тебя."),
       "kain", 12, [("sg_oswin_7", "cycle >= 7")])

ranker("juno", 26, L("The Kite Clans", "Воздушные кланы"),
       L("Wiry, a wind-bitten face, a patched flight coat, goggles pushed up into black hair.",
         "Жилистая, обветренное лицо, залатанный лётный плащ, очки подняты на чёрные волосы."),
       L("Reckless, funny, listens to the wind more than to people.",
         "Безрассудная, смешная, ветер слушает больше, чем людей."),
       L("Find the name of the wind that carries her.", "Найти имя ветра, который её несёт."),
       L("Falling silent mid-air.", "Замолчать в воздухе."),
       L("The clans cut her rope themselves. She jumped before they could.",
         "Верёвку ей перерезали сами кланы. Она прыгнула раньше, чем они успели."),
       L("A name is what the wind answers to.", "Имя — это то, на что отзывается ветер."),
       L("Quick, laughing, half the words get lost to the wind.", "Быстро, со смехом, половина слов теряется ветром."),
       "dara", 58, [("sg_juno_3", "cycle >= 7 & relic:kite_spool"), ("sg_juno_7", "cycle >= 7")])

ranker("twins_kest", 24, L("Kest", "Кест"),
       L("Two of them, identical, grey eyes, lean, one scar each on opposite cheeks.",
         "Их двое, одинаковые, серые глаза, поджарые, у каждого по шраму на противоположной щеке."),
       L("Polite, complete each other's sentences, laugh at the same time.",
         "Вежливые, договаривают друг за друга, смеются в одно время."),
       L("Fulfil the contract.", "Исполнить контракт."),
       L("Being told apart.", "Что их различат."),
       L("They sell the same contract twice and always keep the second payment.",
         "Они продают один и тот же контракт дважды и вторую плату всегда оставляют себе."),
       L("A contract is a sentence we finish together.", "Контракт — это фраза, которую мы договариваем вместе."),
       L("Duet. The second line is always the first one's end.", "Дуэтом. Вторая реплика всегда договаривает первую."),
       "nadira", 47, [("sg_twins_5", "cycle == 5"), ("sg_twins_7", "cycle >= 7")])


def rk(did, npc_id, lines, choices):
    D(did, npc_id, lines, choices)


# ---- Tobin
rk("sg_tobin_1", "tobin", [
    s("Ha! Another climber with no boots for the orchard. I am Tobin. I carry seeds up and nothing down.",
      "Ха! Ещё один подъёмщик без сапог для сада. Я Тобин. Таскаю семена вверх и ничего вниз.", "happy"),
    s("The Seedwardens say the Tower is a tree turned inside out. I say: then it must bear something.",
      "Хранители семян говорят, что Башня — дерево, вывернутое наизнанку. Я говорю: тогда оно должно приносить плоды.", c="cycle < 7"),
    s("There is a floor above here where I do not go. Floor forty. The roots are cold there. I'll be gone by then.",
      "Есть этаж выше, на который я не хожу. Сороковой. Корни там холодные. Я к тому времени уйду.", "serious", c="cycle < 7"),
    s("A good year. Corvin does not come to carry me. They say he has gone away. The orchard stays.",
      "Хороший год. Корвин не приходит нести меня. Говорят, он исчез. Сад остаётся.", "happy", c="cycle >= 7"),
], [
    ch("Be careful on forty.", "Береги себя на сороковом.", "rel:tobin.trust+3, mem:tobin:warned"),
    ch("Take a seed from me.", "Возьми у меня семя.", "rel:tobin.trust+2"),
    ch("Goodbye.", "Прощай."),
])
rk("sg_tobin_2", "tobin", [
    s("Still here. The tree still has no fruit. Give it time. Give me time.", "Всё ещё здесь. Дерево всё ещё без плодов. Дай ему время. Дай время мне."),
], [bye()])
rk("sg_tobin_3", "tobin", [
    nar("The choir hall is silent. Tobin stands near the far pillar with an apple in his hand, turning it over. The pruning axe is at his belt.",
        "Зал хора замолк. Тобин стоит у дальней колонны с яблоком в руке, вертит его. Садовый топор на поясе."),
    s("I have nothing to fear with you. I told myself that at thirty. I believe it now.",
      "Мне нечего опасаться с тобой. Я говорил себе это с тридцатого. Теперь я верю.", "happy"),
    s("At thirty-nine you said: the informant is exposed, let the note finish. I did not understand what it meant. I do now. The note finished.",
      "На тридцать девятом ты сказал: осведомитель раскрыт, дай ноте закончиться. Я не понял, что это значило. Теперь понял. Нота закончилась."),
    nar("He bites the apple. The sound carries in the empty hall.",
        "Он откусывает яблоко. Звук разносится по пустому залу."),
    s("I dreamed this floor a dozen times. It never sounded like an apple.",
      "Мне снился этот этаж десятки раз. Он никогда не звучал как яблоко.", "happy"),
], [
    ch("Good to see you standing.", "Рад видеть тебя живым.", "rel:tobin.trust+5, flag:tobin_alive_40, mem:tobin:survived_choir"),
    ch("Take the stairs slowly.", "Иди по ступеням осторожно.", "rel:tobin.trust+3"),
])

rk("sg_tobin_7", "tobin", [
    s("You look at me as if I should be dead. I know. I dreamed it, a dozen times. I came anyway.",
      "Ты смотришь на меня так, будто я должен быть мёртв. Знаю. Мне это снилось, десятки раз. Я пришёл всё равно."),
    s("Do you know what saved me? Nobody. Nobody came to carry me. I just walked past forty.",
      "Знаешь, что меня спасло? Никто. Никто не пришёл меня нести. Я просто прошёл сороковой.", "happy"),
], [ch("Good.", "Хорошо.", "rel:tobin.trust+6, mem:tobin:survived_forty")])

# ---- Petra
rk("sg_petra_1", "petra", [
    s("Name, floor, rank. In that order. Then speak.", "Имя, этаж, ранг. В таком порядке. Потом говори.", "serious"),
    s("I have passed three people on the first try in my life. Their names are under the lid of my inkpot. Yours is not there.",
      "За всю жизнь я пропустила с первой попытки троих. Их имена под крышкой чернильницы. Твоего там нет."),
    s("The exam is every tenth floor. Ten, twenty, thirty. Bring a clean sword and an honest answer.",
      "Экзамен каждые десять этажей. Десятый, двадцатый, тридцатый. Принеси чистый меч и честный ответ."),
], [
    ch("Why does nobody pass?", "Почему никто не проходит?", nxt="sg_petra_why"),
    bye(),
])
rk("sg_petra_why", "petra", [
    s("Because a rank is a promise the Registry makes to the dead. I do not make promises lightly.",
      "Потому что ранг — это обещание, которое Реестр даёт мёртвым. Я не даю обещаний лёгкой рукой."),
], [ch("Understood.", "Понятно.", "rel:petra.respect+3, mem:petra:asked_why")])
rk("sg_petra_2", "petra", [
    s("Have you something for me. A clean sword and an honest answer.", "Есть что-нибудь для меня. Чистый меч и честный ответ."),
], [bye()])
rk("sg_petra_exam", "petra", [
    s("Your rank is second at least. You may sit the next exam. Sit. Do not talk.",
      "Твой ранг не ниже второго. Ты можешь сдавать следующий экзамен. Садись. Не разговаривай.", "serious"),
    s("Result: fail. Not because you were wrong. Because you answered quickly. I will see you at the next floor.",
      "Результат: не сдал. Не потому что ошибся. Потому что ответил быстро. Увидимся на следующем этаже."),
], [ch("Fair.", "Справедливо.", "rel:petra.respect+4, renown+5")])

# ---- Gideon
rk("sg_gideon_1", "gideon", [
    s("Thirty. That is where I stopped. The bell is not far. I heard it once, and now I smoke.",
      "Тридцатый. Здесь я остановился. Колокол недалеко. Я слышал его один раз, и теперь курю."),
    s("It rings at the tide. True tide. If it rings at any other time, do not go to it.",
      "Он звонит в прилив. Настоящий прилив. Если звонит в другое время, не иди на звук.", "serious"),
], [
    ch("How do you tell a false one?", "Как отличить ложный?", nxt="sg_gideon_false"),
    bye(),
])
rk("sg_gideon_false", "gideon", [
    s("The false one is too clean. A true bell has a crack in it. You hear the crack and your back goes cold.",
      "Ложный слишком чистый. В настоящем есть трещина. Ты слышишь трещину, и спина холодеет."),
], [ch("Thank you.", "Спасибо.", "rel:gideon.trust+3, mem:gideon:told_crack, knowledge_add_3")])
rk("sg_gideon_2", "gideon", [
    s("Smoke. Stay. The tide is not yet.", "Дым. Постой. Прилив ещё не пришёл."),
], [bye()])
rk("sg_gideon_7", "gideon", [
    s("There. The bell. Too clean. It is a lie. Do not run to it.", "Вот. Колокол. Слишком чистый. Это ложь. Не беги к нему.", "angry"),
    s("Wait for the crack. When you hear it, I will tell you.", "Дождись трещины. Когда услышишь, я скажу."),
], [ch("I'll wait.", "Подожду.", "rel:gideon.trust+5, flag:gideon_warned_bell")])

# ---- Wen
rk("sg_wen_1", "wen", [
    s("Forgive me for stopping you. I am Wen. My mother is a Warden. She is called Sorrow, because that is what she gave up her name for.",
      "Простите, что останавливаю. Я Вэн. Моя мать — Страж. Её зовут Скорбь, потому что ради этого она отказалась от имени."),
    s("I write her every year. The letters come back. It is a courtesy, I suppose.", "Я пишу ей каждый год. Письма возвращаются. Видимо, это такая вежливость."),
], [
    ch("I'll carry a letter.", "Я отнесу письмо.", "rel:wen.trust+4, flag:wen_letter, mem:wen:gave_letter"),
    bye(),
])
rk("sg_wen_2", "wen", [
    s("Forgive me. I am still climbing.", "Простите. Я всё ещё поднимаюсь."),
], [bye()])
rk("sg_wen_90", "wen", [
    s("Floor ninety. She is up there. I know her step. It is quieter than I remember.",
      "Девяностый этаж. Она там. Я знаю её шаг. Он тише, чем я помню.", "sad"),
    s("If she does not know me, I beg you not to tell me so.", "Если она меня не узнает, прошу вас, не говорите мне об этом."),
], [ch("I won't.", "Не скажу.", "rel:wen.trust+5, mem:wen:promised")])

# ---- Ilsabet
rk("sg_ilsabet_kain", "ilsabet", [
    s("Ha! Look at him. Climbing straight at Kain, with that face. Do you know how many people have laughed at him before you? One. Me.",
      "Ха! Смотрите-ка. Лезешь прямо к Каину, с таким лицом. Знаешь, сколько людей смеялись над ним до тебя? Один. Я.", "happy"),
    s("I laugh first. If you laugh first, it cannot laugh at you. That is the whole of the secret.",
      "Я смеюсь первой. Если смеёшься первой, оно не может засмеяться над тобой. В этом весь секрет."),
], [
    ch("Teach me to laugh.", "Научи смеяться.", "rel:ilsabet.trust+3, mem:ilsabet:laughed_together"),
    ch("Not funny.", "Не смешно.", "rel:ilsabet.trust-1"),
])
rk("sg_ilsabet_1", "ilsabet", [
    s("Sing? Me? Never again. Hum, yes. In my sleep. Sorry, I am not supposed to say that.",
      "Петь? Мне? Никогда больше. Напевать — да. Во сне. Ой, простите, это я зря.", "happy"),
    s("Look at my lips. One note did that. One. Imagine what a hundred do.",
      "Посмотри на мои губы. Одна нота сделала это. Одна. Представь, что делают сто."),
], [bye()])
rk("sg_ilsabet_2", "ilsabet", [
    s("Back again. Good. Someone to laugh with.", "Опять ты. Хорошо. Есть с кем посмеяться."),
], [bye()])

# ---- Oswin
rk("sg_oswin_1", "oswin", [
    s("I'm Oswin. S-rank by twenty. Mark it down. I'm nineteen now, but I'm quick!",
      "Я Освин. S-ранг до двадцати. Запиши. Мне сейчас девятнадцать, но я быстрый!", "happy"),
    s("My dad carried bodies down. I'll make sure nobody carries mine.", "Мой отец носил тела вниз. Я позабочусь, чтобы моё никто не нёс."),
    s("Floor twelve is next. It is nothing. Walk, wait, hit the thing, walk on.",
      "Двенадцатый этаж следующий. Ерунда. Идёшь, ждёшь, бьёшь, идёшь дальше.", c="cycle < 7"),
], [
    ch("Be careful on twelve.", "Береги себя на двенадцатом.", "rel:oswin.trust+3, mem:oswin:warned"),
    ch("Good luck.", "Удачи.", "rel:oswin.trust+1"),
])
rk("sg_oswin_2", "oswin", [
    s("Still here! Not dead! Told you!", "Всё ещё здесь! Не умер! Говорил же!", "happy"),
], [bye()])
rk("sg_oswin_7", "oswin", [
    s("You were beside me on twelve. I saw it. Something would have got me. You stood in front.",
      "Ты был рядом на двенадцатом. Я видел. Что-то бы меня взяло. Ты встал впереди.", "surprised"),
    s("I owe you. I do not forget a debt. My father taught me. I will carry you up, if it ever comes to that.",
      "Я твой должник. Долгов не забываю. Отец научил. Если дойдёт до дела, я тебя вынесу.", "happy"),
], [ch("Keep climbing, Oswin.", "Поднимайся дальше, Освин.", "rel:oswin.trust+8, flag:oswin_saved, mem:oswin:saved_on_twelve")])

# ---- Juno
rk("sg_juno_1", "juno", [
    s("Don't tie me. No rope. The clans cut it, I jumped before they could. Want to hear the wind?",
      "Не привязывай меня. Верёвки нет. Кланы её перерезали, я прыгнула раньше. Хочешь послушать ветер?", "happy"),
    s("It has no name. Everything has a name except the wind that carries me. I am looking.",
      "У него нет имени. У всего есть имя, кроме ветра, который меня несёт. Я ищу."),
], [
    ch("I'll listen.", "Я послушаю.", "rel:juno.trust+3, mem:juno:listened_to_wind"),
    bye(),
])
rk("sg_juno_2", "juno", [
    s("Wind from the north. Not yet. Soon.", "Ветер с севера. Ещё нет. Скоро."),
], [bye()])
rk("sg_juno_3", "juno", [
    nar("Juno drops from a rope before you can call out. She lands on the stone without sound and pulls her goggles up.",
        "Юно соскальзывает с верёвки, прежде чем ты успеваешь позвать. Приземляется без звука и поднимает очки."),
    s("The spool! You have it! Is the name inside the bow? I looked for it at seventeen, I could not read the marks.",
      "Катушка! У тебя есть! Имя внутри дужки? Я искала его с семнадцати, не могла прочесть знаки.", "happy"),
    s("The clans said the wind has no name. The wind knows otherwise. It has been carrying me and I do not know what to call it.",
      "Кланы говорили, у ветра нет имени. Ветер знает иначе. Он несёт меня, а я не знаю, как его называть.", "serious"),
    s("Do you know the name?",
      "Ты знаешь имя?"),
    nar("She holds out her hand, palm up. She is not asking for the spool. She is asking for the word.",
        "Она протягивает ладонь вверх. Она просит не катушку. Она просит слово."),
], [
    ch("Tamar.", "Тамар.", "flag:wind_named, rel:juno.trust+8, mem:juno:told_the_name"),
    ch("Read it yourself.", "Прочти сама.", "rel:juno.trust+5, mem:juno:told_to_read"),
])

rk("sg_juno_7", "juno", [
    s("Tamar! That's what he's called! Tamar, tamar, say it to the wind and it answers!",
      "Тамар! Вот как его зовут! Тамар, тамар, скажи ветру, и он отзовётся!", "happy"),
    s("I found it on sixty. You were there when I stopped being afraid. Thank you.",
      "Нашла на шестидесятом. Ты был рядом, когда я перестала бояться. Спасибо."),
], [ch("Tamar.", "Тамар.", "rel:juno.trust+8, flag:juno_named_wind, mem:juno:named_the_wind")])

# ---- Twins of Kest
rk("sg_twins_1", "twins_kest", [
    s("We are looking for one man.", "Мы ищем одного человека.", "serious"),
    s("We found him. Do not worry, we are not working today.", "Мы его нашли. Не волнуйся, сегодня мы не работаем."),
    s("A contract is a sentence.", "Контракт — это фраза."),
    s("We finish it together.", "Мы договариваем её вместе."),
], [
    ch("Who is the contract from?", "От кого контракт?", nxt="sg_twins_who"),
    bye(),
])
rk("sg_twins_who", "twins_kest", [
    s("A hand.", "Рука."),
    s("A different hand. Two hands. We never say which.", "Другая рука. Две руки. Мы никогда не говорим, какая."),
], [ch("Understood.", "Понятно.", "rel:twins_kest.rivalry+3, mem:twins_kest:asked_contract")])
rk("sg_twins_2", "twins_kest", [
    s("We are polite until the price is agreed.", "Мы вежливы, пока не договорились о цене."),
], [bye()])
rk("sg_twins_5", "twins_kest", [
    s("A contract. The Hand's.", "Контракт. Рука.", "serious"),
    s("A second contract. The Registry's. On the same name.", "Второй контракт. Реестр. На то же имя."),
    s("We take both. The first payment is at the gate. The second is later.",
      "Берём оба. Первая плата у ворот. Вторая потом."),
], [
    ch("You'll fail.", "Не выйдет.", "rel:twins_kest.rivalry+10, mem:twins_kest:threatened"),
    ch("Name your price.", "Назови цену.", "rel:twins_kest.rivalry+3"),
])
rk("sg_twins_7", "twins_kest", [
    nar("Two figures with grey eyes step out of the shadow. A third, with a blade drawn, steps in front of them.",
        "Из тени выходят двое с серыми глазами. Третья, с обнажённым клинком, встаёт перед ними."),
    s("Dara.", "Дара.", "surprised"),
    s("She is stopping us.", "Она нас останавливает."),
    s("We'll be back when she's tired.", "Мы вернёмся, когда она устанет."),
    who("dara", "Not tonight. And not on this floor. Go.", "Не сегодня. И не на этом этаже. Идите.", "serious"),
], [ch("Thank you, Dara.", "Спасибо, Дара.", "rel:dara.trust+5, mem:twins_kest:stopped_by_dara, flag:twins_stopped")])


# =========================================================================== OUTPUT
def build_characters():
    base = json.load(open(os.path.join(ROOT, "data", "characters.json"), encoding="utf-8"))["characters"]
    chars = {}
    for cid, extra in RANKERS.items():
        entry = copy.deepcopy(base[cid])  # every existing field and value stays
        for key, value in extra.items():
            old = entry.get(key)
            if key in ("age", "origin", "appearance", "personality", "goal", "fear", "secret", "philosophy", "speech"):
                entry[key] = value  # these held "—" / null placeholders
            elif old in (None, [], {}, "") or key not in entry:
                entry[key] = value
        chars[cid] = entry
    chars.update(copy.deepcopy(NEW_CHARS))
    return chars


def main():
    write("saga/world.json", {"npcs": NEW_NPCS, "placements": PLACEMENTS})
    write("saga/characters.json", {"characters": build_characters()})
    ids = [d["dialogue_id"] for d in DIALOGUES]
    assert len(ids) == len(set(ids)), "duplicate dialogue ids"
    write("saga/dialogues.json", {"dialogues": DIALOGUES})
    write("saga/quests.json", {"quests": QUESTS})
    lines = sum(len(d["lines"]) for d in DIALOGUES)
    n_scenes = sum(len(c["scenes"]) for c in build_characters().values())
    print(f"npcs {len(NEW_NPCS)}, quests {len(QUESTS)}, dialogues {len(DIALOGUES)}, scenes {n_scenes}, lines {lines}")


if __name__ == "__main__":
    main()

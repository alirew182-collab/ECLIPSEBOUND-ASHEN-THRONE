"""Writes data/characters.json, data/tower/events.json (memories of the last cycle, floor events)
and data/tower/character_dialogues.json (masters, rivals, romance).

Run: python tools/content/build_people.py

Romance is never explicit and every romanceable character is an adult. Each has a stance on sharing
the hero (progression/relations.py): Lira and Saelis want him alone, Dara and Nadira do not mind
others, Elena accepts others only while she trusts him.
"""

from common import L, write

CHARS = {}


def char(cid, name, role, age, origin, faction, appearance, personality, goal, fear, secret, history,
         philosophy, speech, schedule=(), master=None, romance=None, scenes=(), dialogue=None, portrait=None,
         relations=None):
    rec = {"name": name, "role": role, "age": age, "origin": origin, "faction": faction, "appearance": appearance,
           "personality": personality, "goal": goal, "fear": fear, "secret": secret, "history": history,
           "philosophy": philosophy, "speech": speech, "schedule": list(schedule), "relations": relations or {},
           "scenes": [{"id": sid, "if": cond} for sid, cond in scenes]}
    for key, val in (("master", master), ("romance", romance), ("dialogue", dialogue), ("portrait", portrait)):
        if val:
            rec[key] = val
    if dialogue:
        rec["dialogue_after"] = dialogue
    CHARS[cid] = rec


def master(teaches, minigame, access="", need=None, refuses_if=None, refusal=None, variant=None, howto=None):
    m = {"teaches": teaches, "minigame": minigame, "access": access}
    for key, val in (("need", need), ("refuses_if", refuses_if), ("refusal", refusal), ("variant", variant), ("howto", howto)):
        if val:
            m[key] = val
    return m


DIALOGUES = []
EVENTS = []


def line(speaker, en, ru, cond=None, emotion=None):
    rec = {"speaker": speaker, "text": L(en, ru), "conditions": [cond] if cond else []}
    if emotion:
        rec["emotion"] = emotion
    return rec


def choice(en, ru, result="", nxt=None, cond=None, lock=None):
    rec = {"text": L(en, ru), "result": result, "next": nxt, "conditions": [cond] if cond else []}
    if lock:
        rec["lock_hint"] = lock
    return rec


def dlg(target, did, npc, lines, choices=()):
    target.append({"dialogue_id": did, "npc": npc, "lines": lines, "choices": list(choices)})


M = "memory"  # narrator of the hero's own memories

# ================================================================ characters
char("memory", L("Memory", "Память"), L("What the Tower gives back", "То, что возвращает Башня"), None, None, None,
     L("A voice that sounds like your own.", "Голос, похожий на твой собственный."), L("—", "—"), L("—", "—"), L("—", "—"),
     L("—", "—"), L("—", "—"), L("—", "—"), L("Second person, past tense.", "Второе лицо, прошедшее время."))

char("odran", L("Odran", "Одран"), L("Keeper of First Landing, teacher of Flow", "Смотритель Первой площадки, учитель Течения"), 71,
     L("Born on the Threshold floors", "Родился на этажах Порога"), "registry",
     L("Bald, heavy, a Registry coat gone grey at the seams.", "Лысый, грузный, плащ Реестра посерел по швам."),
     L("Patient, dry, never raises his voice.", "Терпелив, сух, никогда не повышает голос."),
     L("Send climbers up who come back down.", "Отправлять наверх тех, кто потом спускается."),
     L("That he taught the man who broke the seal last time.", "Что он учил того, кто в прошлый раз сломал печать."),
     L("He kept the Tower's keys for the Registry for forty years and lost one of them.", "Сорок лет хранил для Реестра ключи Башни и один потерял."),
     L("A climber who stopped at floor five and never left it.", "Восходящий, остановившийся на пятом этаже и не ушедший с него."),
     L("Breath first. Everything else follows the breath.", "Сначала дыхание. Всё остальное идёт за ним."),
     L("Short sentences. Counts aloud.", "Короткие фразы. Считает вслух."),
     master=master(["steady_breath", "river_palm"], "energy_hold"), dialogue="d_master_odran")
char("brannoch", L("Brannoch 'Iron Teeth'", "Браннох «Железные зубы»"), L("Sword teacher", "Учитель меча"), 58,
     L("Kest, a mining town", "Кест, шахтёрский город"), "registry",
     L("Iron caps on three front teeth, a missing ear.", "Железные коронки на трёх передних зубах, нет одного уха."),
     L("Strict, unfair on purpose, laughs only at real progress.", "Строг, нарочно несправедлив, смеётся только над настоящими успехами."),
     L("One student who outlives him.", "Один ученик, который его переживёт."),
     L("Teaching someone who then kills with his cut.", "Научить кого-то, кто потом будет убивать его ударом."),
     L("He taught Corvin Vale.", "Он учил Корвина Вейла."),
     L("Fought the Twins of Kest for his town and lost the ear.", "Дрался с Близнецами из Кеста за свой город и потерял ухо."),
     L("A thousand cuts on a post, then one on a man.", "Тысяча ударов по столбу, потом один по человеку."),
     L("Shouts the count. Calls everyone 'post'.", "Выкрикивает счёт. Всех зовёт «столб»."),
     master=master(["iron_line", "three_count_cut"], "sword_rhythm", refuses_if="rel:brannoch.respect <= -20",
                   refusal=L("'You quit my yard twice. Posts don't quit. Get out.'", "«Ты дважды бросал мой двор. Столбы не бросают. Вон».")),
     dialogue="d_master_brannoch")
char("tamsin", L("Old Tamsin", "Старая Тамсин"), L("Seedwarden elder, teacher of Ward and Bond", "Старейшина Хранителей, учитель Оберега и Уз"), 84,
     L("The Grey Orchard", "Серый сад"), "seedwardens",
     L("Bent, bark-brown hands, a basket that never leaves her arm.", "Сгорбленная, руки цвета коры, корзинка всегда на локте."),
     L("Suspicious, then fiercely loyal.", "Подозрительна, потом яростно верна."),
     L("Keep the orchard alive one more century.", "Сохранить сад ещё на столетие."),
     L("Fire.", "Огня."), L("She planted the first grey seed herself and knows it was stolen from the Loom.", "Она сама посадила первое серое семя и знает, что его украли у Стана."),
     L("Has not left the orchard in sixty years.", "Шестьдесят лет не выходила из сада."),
     L("Stand still and let things grow around you.", "Стой спокойно и дай вещам расти вокруг тебя."),
     L("Talks to trees in front of people.", "При людях разговаривает с деревьями."),
     master=master(["root_stance", "grafted_ward"], "meditation", access="flag:orchard_spared | rel:tamsin.trust >= 10",
                   need=L("The grove does not teach strangers. Someone is cutting the grey branches on floor 16: find out who.",
                          "Роща не учит чужих. Кто-то режет серые ветви на 16-м этаже: узнай кто.")), dialogue="d_master_tamsin")
char("hollin", L("Mother Hollin", "Матушка Холлин"), L("Head of the Brine Compact, teacher of Blood and Ward", "Глава Солёного договора, учитель Крови и Оберега"), 62,
     L("The Drowned Stair", "Затопленная лестница"), "brine_compact",
     L("Salt-white hair in a net, a boat hook for a walking stick.", "Белые от соли волосы в сетке, багор вместо трости."),
     L("Practical, counts debts, keeps her word.", "Практична, считает долги, держит слово."),
     L("Get the Compact's children out of the water.", "Вывести детей договора из воды."),
     L("The Cult of the Deep.", "Культа Глубин."), L("Her son drowned at the Tide-Bell in the cycle you remember. In this one he is still alive.", "Её сын утонул у Колокола в том цикле, который ты помнишь. В этом он ещё жив."),
     L("Took over the Compact when the old ferryman walked into the water.", "Возглавила договор, когда старый перевозчик ушёл в воду."),
     L("Everything is paid for. Better to pay in salt.", "За всё платят. Лучше платить солью."),
     L("Speaks in prices.", "Говорит ценами."),
     master=master(["tide_of_blood", "salt_seal"], "meditation", access="floor >= 25", refuses_if="member:cult_of_deep",
                   refusal=L("'You swore to the Deep. Drown on your own time.'", "«Ты присягнул Глубинам. Тони в своё время».")),
     dialogue="d_master_hollin")
char("kain", L("Kain", "Каин"), L("Teacher of Veil and Hour, former Choir singer", "Учитель Пелены и Часа, бывший певец хора"), 45,
     L("The Clockless City", "Город без часов"), "hour_choir",
     L("Thin, smiling, wears a stopped watch on each wrist.", "Худой, улыбается, на каждом запястье по остановленным часам."),
     L("Charming and wrong on purpose. His lessons are traps you must see through.", "Обаятелен и нарочно неправ. Его уроки — ловушки, которые надо разгадать."),
     L("Find a student who stops believing him.", "Найти ученика, который перестанет ему верить."),
     L("That the Choir is right and time should stop.", "Что хор прав и время надо остановить."),
     L("He is the Choir's informer's master, and lets it happen so the climbers learn to doubt.", "Он хозяин осведомителя хора и позволяет ему работать, чтобы восходящие учились сомневаться."),
     L("Left the Choir after the held note took his voice for a year.", "Ушёл из хора, когда тянущаяся нота на год отняла у него голос."),
     L("A lesson you believe is a lesson you have not learned.", "Урок, в который ты веришь, — урок, который ты не выучил."),
     L("Sweet, polite, gives instructions with total confidence.", "Мягко, вежливо, даёт указания с полной уверенностью."),
     master=master(["false_hour", "quiet_step"], "meditation", variant="kain",
                   howto=L("Kain: 'Answer every bell, as quickly as you can. Trust me.'", "Каин: «Отвечай на каждый колокол как можно быстрее. Доверься мне».")),
     dialogue="d_master_kain", portrait="kain")
char("saelis", L("Saelis Wren", "Саэлис Рен"), L("Glasswright rune-mistress", "Рунная мастерица стеклодувов"), 29,
     L("Ember Reach", "Тлеющий предел"), "glasswrights",
     L("Burn scars on both forearms, red hair cut short against the heat.", "Ожоги на обоих предплечьях, рыжие волосы коротко острижены от жара."),
     L("Arrogant, precise, honest to the point of cruelty, secretly kind.", "Высокомерна, точна, честна до жестокости, втайне добра."),
     L("Bring Aurel back.", "Вернуть Аурела."), L("Being ordinary.", "Быть обычной."),
     L("She is Aurel's granddaughter.", "Она внучка Аурела."),
     L("Youngest rune-mistress of the guild; teaches only ranked climbers because the others die.", "Самая молодая рунная мастерица гильдии; учит только ранкеров, потому что остальные гибнут."),
     L("A rune drawn badly kills the one who draws it.", "Плохо начерченная руна убивает того, кто её чертит."),
     L("Corrects grammar. Never says 'please'.", "Поправляет речь. Никогда не говорит «пожалуйста»."),
     master=master(["kiln_spark", "arc_lattice"], "rune_circuit", access="rank >= 2",
                   need=L("Saelis teaches Bronze rank and higher. Pass the exam of the 20th floor and earn the renown.",
                          "Саэлис учит с бронзового ранга. Сдай экзамен 20-го этажа и набери славу.")),
     romance={"stance": "exclusive"},
     scenes=[("r_saelis_1", "romance:saelis == 0 & rel:saelis.respect >= 6"),
             ("r_saelis_2", "romance:saelis >= 1 & floor >= 50"),
             ("r_saelis_3", "romance:saelis >= 3 & floor >= 60 & rel:saelis.trust >= 10"),
             ("r_saelis_4", "romance:saelis >= 4 & floor >= 75")],
     dialogue="d_master_saelis")
char("aurel", L("Aurel, the Kiln Saint", "Аурел, Святой Печи"), L("Former guardian of floor 50, teacher of Ember", "Бывший страж 50-го этажа, учитель Тлен-огня"), 97,
     L("Ember Reach", "Тлеющий предел"), "glasswrights",
     L("Glass-smooth skin, eyes like coals, a candle in his hand.", "Кожа гладкая, как стекло, глаза как угли, в руке свеча."),
     L("Gentle, slow, sometimes forgets which century it is.", "Мягок, медлителен, иногда забывает, какой сейчас век."),
     L("Heal one person before he goes out.", "Вылечить одного человека, прежде чем погаснуть."),
     L("Burning anyone again.", "Снова кого-нибудь сжечь."),
     L("He was an anchor for three cycles before the Tower made him a guardian.", "Три цикла он был якорем, прежде чем Башня сделала его стражем."),
     L("Founder of the Glasswrights; guardian of the fiftieth floor for two hundred years.", "Основатель стеклодувов; двести лет страж пятидесятого этажа."),
     L("Keep the fire small.", "Держи огонь маленьким."),
     L("Long pauses. Calls you 'child'.", "Долгие паузы. Зовёт тебя «дитя»."),
     schedule=[{"until_floor": 999, "where": "floor:45", "if": "flag:guardian_spared_50"}],
     master=master(["slow_fire", "glass_heart"], "energy_hold", access="flag:guardian_spared_50",
                   need=L("Aurel is the guardian of floor 50. Only someone who did not burn him can find him here.",
                          "Аурел — страж 50-го этажа. Найти его здесь может только тот, кто его не сжёг.")),
     dialogue="d_master_aurel")
char("dara", L("Dara Quill", "Дара Квилл"), L("Sapphire ranker, former Hand of Ashar knife, teacher of Step and Void", "Сапфировый ранкер, бывший нож Руки Ашара, учитель Шага и Пустоты"), 31,
     L("The Hanging Isles", "Висячие острова"), "kite_clans",
     L("Grey leathers, a scar through one eyebrow, laughs with her whole face.", "Серая кожа, шрам через бровь, смеётся всем лицом."),
     L("Competitive, loud, loyal once beaten.", "Азартна, громка, верна тому, кто её победил."),
     L("Be the first ranker to beat Corvin Vale.", "Стать первым ранкером, победившим Корвина Вейла."),
     L("Being owned again.", "Снова кому-то принадлежать."),
     L("She killed an anchor for the Hand eight years ago. She has not told anyone.", "Восемь лет назад она убила якоря по приказу Руки. Никому не рассказывала."),
     L("Left the Hand, joined the Kite Clans, climbed to Sapphire in four years.", "Ушла из Руки, пришла в Воздушные кланы, за четыре года поднялась до сапфира."),
     L("Fight first. Talk once somebody is on the floor.", "Сначала драка. Разговор — когда кто-то уже на полу."),
     L("Teasing. Bets on everything.", "Дразнит. Спорит на всё."),
     schedule=[{"until_floor": 18, "where": "floor:18"}, {"until_floor": 999, "where": "floor:55"}],
     master=master(["knife_between_breaths", "vanishing_line"], "reaction_dodge", access="rel:dara.respect >= 5 | flag:scene_ev_dara_rival",
                   refuses_if="rel:dara.rivalry >= 60",
                   refusal=L("'Teach my rival? Beat me first. Properly.'", "«Учить соперника? Сначала победи меня. По-настоящему».")),
     romance={"stance": "shared"},
     scenes=[("r_dara_1", "romance:dara == 0 & floor >= 55"),
             ("r_dara_2", "romance:dara >= 1 & floor >= 60 & rel:dara.affection >= 10"),
             ("r_dara_3", "romance:dara >= 3 & floor >= 65"),
             ("r_dara_4", "romance:dara >= 4 & floor >= 80")],
     dialogue="d_master_dara")
char("vey", L("Vey, the Last Scribe", "Вей, Последний писец"), L("Copyist of the Index, teacher of Hour", "Переписчик Указателя, учитель Часа"), None,
     L("The Archive of Ash", "Пепельный архив"), "quiet_order",
     L("Ink to the elbows, eyes white with age, writes without looking.", "В чернилах по локоть, глаза белые от старости, пишет не глядя."),
     L("Kind, exact, unbearably calm.", "Добр, точен, невыносимо спокоен."),
     L("Finish one copy of the Index without a forged line.", "Закончить одну копию Указателя без поддельной строки."),
     L("That the Index is the Loom, and copying it feeds it.", "Что Указатель — это Стан и что переписывая его, он его кормит."),
     L("He is one of the Ten founders.", "Он один из Десяти основателей."),
     L("Has copied the Index three hundred times, once per cycle.", "Переписал Указатель триста раз, по разу за цикл."),
     L("Time is ink. Spend it carefully.", "Время — чернила. Трать бережно."),
     L("Quotes the Index.", "Цитирует Указатель."),
     master=master(["rewound_wound", "unwritten_minute"], "meditation", access="flag:index_read", variant="twofold",
                   need=L("Vey teaches only those who have read their own name in the Index (floor 63).",
                          "Вей учит только тех, кто прочёл своё имя в Указателе (63-й этаж).")), dialogue="d_master_vey")
char("ysolde", L("Ysolde the Cartographer", "Изольда-картограф"), L("Mapmaker of the Tower, teacher of Void and tactics", "Картограф Башни, учитель Пустоты и тактики"), 44,
     L("The capital", "Столица"), "quiet_order",
     L("Ink-stained, a dozen pockets, a brass eyepiece.", "В чернильных пятнах, дюжина карманов, латунный окуляр."),
     L("Dry humour, thinks in diagrams.", "Сухой юмор, мыслит схемами."),
     L("Map floor 100.", "Нанести на карту сотый этаж."), L("A blank map.", "Пустой карты."),
     L("Her maps of floors 91-99 were drawn from memories of cycles she should not remember.", "Её карты этажей 91–99 нарисованы по воспоминаниям о циклах, которых она не должна помнить."),
     L("Mapped the Tower to floor 90 alone.", "В одиночку нанесла Башню на карту до девяностого этажа."),
     L("Count the exits before the enemies.", "Считай выходы раньше врагов."),
     L("Talks in coordinates.", "Говорит координатами."),
     master=master(["map_of_absence", "read_the_field"], "tactics", access="rank >= 3",
                   need=L("Ysolde teaches from Silver rank: she says lower ranks cannot read a map.", "Изольда учит с серебряного ранга: говорит, что младшие не умеют читать карту.")),
     dialogue="d_master_ysolde")

# ---------------------------------------------------------------- rankers and people of the Tower
char("corvin", L("Corvin Vale", "Корвин Вейл"), L("S-rank, the Registry's champion; secretly the Hand of Ashar", "Ранг S, чемпион Реестра; тайно — Рука Ашара"), 52,
     L("Kest", "Кест"), "hand_of_ashar",
     L("Tall, grey at the temples, the gentlest smile in the Registry.", "Высокий, седые виски, самая мягкая улыбка в Реестре."),
     L("Warm, patient, completely sure.", "Тёпл, терпелив, полностью уверен."),
     L("Keep the cycle turning so the world never ends.", "Чтобы цикл продолжался и мир никогда не кончился."),
     L("An ending.", "Конца."), L("He has killed you at the gate in seven cycles. He was an anchor himself once.", "Он убивал тебя у ворот в семи циклах. Когда-то он сам был якорем."),
     L("Your mentor in the last cycle. Brannoch's best student.", "Твой наставник в прошлом цикле. Лучший ученик Бранноха."),
     L("A loop is a mercy. Ask anyone who has seen an ending.", "Петля — это милость. Спроси любого, кто видел конец."),
     L("Calls you 'friend'. Means it.", "Зовёт тебя «друг». Говорит искренне."),
     schedule=[{"until_floor": 39, "where": "floor:10", "if": "!flag:corvin_exposed"},
               {"until_floor": 999, "where": "floor:99", "if": "flag:corvin_at_loom"}],
     dialogue="d_corvin")
char("ivo", L("Ivo", "Иво"), L("Lira's brother, diver of the Cult of the Deep", "Брат Лиры, ныряльщик Культа Глубин"), 22,
     L("The capital", "Столица"), "cult_of_deep",
     L("Thin, sunburnt, the Cult's mark burned into his left hand.", "Худой, обгоревший на солнце, знак Культа выжжен на левой руке."),
     L("Angry, ashamed, desperate to be forgiven.", "Зол, стыдится, отчаянно хочет прощения."),
     L("Make the Tower pay for what it took.", "Заставить Башню заплатить за то, что она отняла."),
     L("That Lira will see what he became.", "Что Лира увидит, кем он стал."),
     L("He dreams of the last cycle and thinks it is a prophecy.", "Ему снится прошлый цикл, и он думает, что это пророчество."),
     L("Climbed with you and Corvin last time; joined the Cult after Lira died.", "В прошлый раз поднимался с тобой и Корвином; ушёл в Культ после смерти Лиры."),
     L("The water keeps what the Tower takes.", "Вода хранит то, что забирает Башня."),
     L("Quick, bitter, swallows the ends of sentences.", "Быстро, горько, глотает концы фраз."),
     schedule=[{"until_floor": 32, "where": "floor:27"}, {"until_floor": 999, "where": "floor:75", "if": "flag:ivo_saved"}],
     dialogue="d_ivo")
char("nadira", L("Nadira Sel", "Надира Сель"), L("Sapphire ranker, contract hunter", "Сапфировый ранкер, охотница за контрактами"), 28,
     L("Scar Desert", "Шрамовая пустыня"), "registry",
     L("Desert veil worn loose, gold rings in her ears, two short spears.", "Пустынная вуаль свободно, золотые кольца в ушах, два коротких копья."),
     L("Easygoing, generous, impossible to shock.", "Лёгкая, щедрая, её невозможно смутить."),
     L("Retire rich at floor 85 and open a teahouse at the top of the world.", "Уйти на покой богатой на 85-м этаже и открыть чайную на вершине мира."),
     L("Dying in a hole where nobody will find her.", "Умереть в дыре, где её никто не найдёт."),
     L("She owes the Brine Compact a debt she can never pay.", "Она должна Солёному договору долг, который никогда не выплатит."),
     L("Took every contract on the Drowned Stair until the Compact took her boat.", "Брала каждый контракт на Затопленной лестнице, пока договор не забрал её лодку."),
     L("Share the fire and nobody freezes.", "Поделись огнём — и никто не замёрзнет."),
     L("Laughs at her own jokes first.", "Первой смеётся над своими шутками."),
     schedule=[{"until_floor": 40, "where": "floor:25"}, {"until_floor": 70, "where": "floor:55"},
               {"until_floor": 999, "where": "floor:85"}],
     romance={"stance": "shared"},
     scenes=[("r_nadira_1", "romance:nadira == 0"),
             ("r_nadira_2", "romance:nadira >= 1 & floor >= 50"),
             ("r_nadira_3", "romance:nadira >= 3 & floor >= 60"),
             ("r_nadira_4", "romance:nadira >= 4 & floor >= 85")],
     dialogue="d_nadira")
char("hask", L("Hask the Unbowed", "Хаск Несгибаемый"), L("Ruby ranker who holds a rock on the Isles", "Рубиновый ранкер, держащий скалу на Островах"), 49,
     L("Iron Peak", "Железный пик"), "registry",
     L("A wall of a man in stone-grey plate.", "Стена, а не человек, в доспехе цвета камня."),
     L("Proud, simple, keeps every promise.", "Горд, прост, держит каждое обещание."),
     L("Hold his rock until someone worthy takes it.", "Держать скалу, пока её не возьмёт достойный."),
     L("Being moved.", "Сдвинуться с места."), L("He cannot climb any higher: his knees are gone.", "Он не может подняться выше: колени отказали."),
     L("Has held the same rock for eleven years.", "Одиннадцать лет держит одну скалу."),
     L("Don't move.", "Не двигайся."), L("Few words.", "Мало слов."), schedule=[{"until_floor": 999, "where": "floor:56"}],
     dialogue="d_hask")
char("mirela", L("Mirela Vost", "Мирела Вост"), L("Registrar of the Registry", "Регистратор Реестра"), 60, L("The capital", "Столица"), "registry",
     L("Iron-grey bun, ink on one cheek.", "Серый пучок, чернила на щеке."), L("Cold, fair, overworked.", "Холодна, справедлива, перегружена."),
     L("A Registry without the Hand inside it.", "Реестр без Руки внутри."), L("That Corvin is right.", "Что Корвин прав."),
     L("She has suspected Corvin for ten years.", "Десять лет подозревает Корвина."),
     L("Ranked Diamond before she took the desk.", "Была алмазным ранкером, прежде чем села за стол."),
     L("Write it down or it didn't happen.", "Запиши — иначе этого не было."), L("Official.", "Официально."), dialogue="d_mirela")
for cid, nm, role, fac, line_en, line_ru in [
    ("tobin", L("Tobin Ashgrove", "Тобин Эшгроув"), L("Gold ranker, Seedwarden-born", "Золотой ранкер, сын Хранителей"), "seedwardens",
     "Tobin climbs for the orchard's sake and dies on floor 40 in every cycle you remember.", "Тобин поднимается ради сада и в каждом цикле, который ты помнишь, гибнет на 40-м этаже."),
    ("petra", L("Petra Linn", "Петра Линн"), L("Gold ranker, Registry examiner", "Золотой ранкер, экзаменатор Реестра"), "registry",
     "Petra grades the rank exams and has never passed anyone on the first try.", "Петра принимает экзамены на ранг и ни разу никого не пропустила с первой попытки."),
    ("gideon", L("Gideon Marr", "Гидеон Марр"), L("Diamond ranker, retired at floor 30", "Алмазный ранкер, ушедший на покой на 30-м"), "brine_compact",
     "Gideon stopped climbing when he saw the Tide-Bell. He will not say what he saw.", "Гидеон бросил подъём, когда увидел Колокол Прилива. Что он увидел, не говорит."),
    ("wen", L("Wen Sorrow", "Вэн Скорбный"), L("Sapphire ranker, Warden's son", "Сапфировый ранкер, сын Стража"), "wardens_of_loom",
     "Wen is the son of the Warden called Sorrow. He climbs to reach his mother.", "Вэн — сын Стража по имени Скорбь. Он поднимается, чтобы дойти до матери."),
    ("ilsabet", L("Ilsabet Crane", "Ильзабет Крейн"), L("Silver ranker, Choir defector", "Серебряный ранкер, беглянка из хора"), "hour_choir",
     "Ilsabet sang in the held note for a year and escaped. She still hums it in her sleep.", "Ильзабет год пела тянущуюся ноту и сбежала. Во сне до сих пор её напевает."),
    ("oswin", L("Oswin Hale", "Освин Хейл"), L("Bronze ranker, porter's son", "Бронзовый ранкер, сын носильщика"), "registry",
     "Oswin is nineteen and sure he will be S-rank. In your last life he died on floor 12.", "Освину девятнадцать, и он уверен, что станет S-рангом. В прошлой жизни он погиб на 12-м."),
    ("juno", L("Juno Var", "Юно Вар"), L("Silver ranker, Kite Clan flyer", "Серебряный ранкер, лётчица Воздушных кланов"), "kite_clans",
     "Juno flies between the isles without a rope. The clans think she is mad.", "Юно летает между островами без верёвки. Кланы считают её сумасшедшей."),
    ("twins_kest", L("The Twins of Kest", "Близнецы из Кеста"), L("Ruby rankers, contract killers", "Рубиновые ранкеры, наёмные убийцы"), "hand_of_ashar",
     "The Twins took Brannoch's ear. They take Hand contracts and Registry contracts in the same week.",
     "Близнецы отняли у Бранноха ухо. Берут контракты Руки и Реестра в одну и ту же неделю."),
]:
    char(cid, nm, role, None, L("—", "—"), fac, L("—", "—"), L("—", "—"), L("—", "—"), L("—", "—"), L("—", "—"),
         L(line_en, line_ru), L("—", "—"), L("—", "—"))

# capital heroines: profiles and romance (their field dialogues stay in data/world.json)
char("lira", L("Lira", "Лира"), L("Huntress of the capital", "Охотница столицы"), 24, L("The capital", "Столица"), None,
     L("Braid, bow, a hunter's coat too big for her.", "Коса, лук, охотничий плащ ей не по размеру."),
     L("Brave, stubborn, says what she thinks.", "Смелая, упрямая, говорит, что думает."),
     L("Find her brother Ivo.", "Найти брата Иво."), L("Water.", "Воды."),
     L("She dreams of drowning and does not know why.", "Ей снится, что она тонет, и она не знает почему."),
     L("Climbed with you and Ivo in the last cycle and died at the Tide-Bell.", "В прошлом цикле поднималась с тобой и Иво и погибла у Колокола Прилива."),
     L("If it's worth doing, do it before breakfast.", "Если дело стоящее — сделай до завтрака."), L("Direct.", "Прямо."),
     romance={"stance": "exclusive"},
     scenes=[("r_lira_1", "romance:lira == 0 & flag:talked_lira & alive:lira"),
             ("r_lira_2", "romance:lira >= 1 & floor >= 10 & alive:lira"),
             ("r_lira_3", "romance:lira >= 3 & floor >= 20 & alive:lira"),
             ("r_lira_4", "romance:lira >= 4 & floor >= 31 & alive:lira")])
char("merchant_elena", L("Elena", "Елена"), L("Merchant of the capital", "Торговка столицы"), 33, L("The capital", "Столица"), "registry",
     L("Ledger under one arm, spectacles on a chain.", "Книга учёта под мышкой, очки на цепочке."),
     L("Shrewd, warm under the shrewdness, keeps accounts of feelings too.", "Расчётлива, под расчётом — тепло, ведёт учёт и чувствам."),
     L("Outlive the seal and the Registry's taxes.", "Пережить печать и налоги Реестра."), L("Being lied to.", "Лжи."),
     L("She sold supplies to the Hand of Ashar without knowing who they were.", "Она продавала припасы Руке Ашара, не зная, кто это."),
     L("Took over her father's stall at fifteen.", "В пятнадцать лет приняла отцовский прилавок."),
     L("Everything has a price, except what you share.", "У всего есть цена, кроме того, чем делишься."), L("Bargaining.", "Торгуется."),
     romance={"stance": "shared_if_trust", "trust_needed": 30},
     scenes=[("r_merchant_elena_1", "romance:merchant_elena == 0 & flag:talked_merchant_elena"),
             ("r_merchant_elena_2", "romance:merchant_elena >= 1 & floor >= 15"),
             ("r_merchant_elena_3", "romance:merchant_elena >= 3 & floor >= 30"),
             ("r_merchant_elena_4", "romance:merchant_elena >= 4 & floor >= 50")])

# ================================================================ master dialogues
def master_talk(cid, first_en, first_ru, story_en, story_ru, extra=()):
    dlg(DIALOGUES, f"d_master_{cid}", cid, [line(cid, first_en, first_ru)] + list(extra),
        [choice("Tell me about yourself.", "Расскажи о себе.", f"rel:{cid}.trust+2", f"d_master_{cid}_story"),
         choice("Later.", "Позже.")])
    dlg(DIALOGUES, f"d_master_{cid}_story", cid, [line(cid, story_en, story_ru)],
        [choice("Thank you for telling me.", "Спасибо, что рассказал.", f"rel:{cid}.trust+3, mem:{cid}:told_story")])


master_talk("odran", "Breathe out before you speak. There. Now you're listening.", "Выдохни, прежде чем говорить. Вот. Теперь ты слушаешь.",
            "I stopped here forty years ago. Every climber who came back down passed through my hands. Fewer every year.",
            "Я остановился здесь сорок лет назад. Каждый, кто спускался, проходил через мои руки. С каждым годом их меньше.")
master_talk("brannoch", "Another post. Stand there. Don't talk.", "Ещё один столб. Встань туда. Не разговаривай.",
            "I had a student once who could cut a falling hair. He works for the Registry now. Smiles a lot. I don't like how he smiles.",
            "Был у меня ученик, разрезал падающий волос. Теперь работает на Реестр. Много улыбается. Мне не нравится, как он улыбается.")
master_talk("tamsin", "Mind the roots. They mind you.", "Осторожно с корнями. Они осторожны с тобой.",
            "The first grey seed came from the top of this Tower. I carried it down in my mouth. I was nine.",
            "Первое серое семя пришло с вершины этой Башни. Я снесла его вниз во рту. Мне было девять.")
master_talk("hollin", "Passage is eight silver. Lessons are dearer.", "Переправа — восемь серебра. Уроки дороже.",
            "My boy rings the bell on Tide Day. Every year I tell him not to. Every year he does.",
            "Мой сын бьёт в колокол в День прилива. Каждый год я говорю ему не делать этого. Каждый год он делает.")
master_talk("kain", "Ah. A student. Sit, sit. Everything I tell you will be true.", "А. Ученик. Садись, садись. Всё, что я скажу, будет правдой.",
            "The Choir held one note for three hundred years. I held it for one. That year I learned that people believe a confident voice. Don't.",
            "Хор тянул одну ноту триста лет. Я тянул её год. За этот год я понял, что люди верят уверенному голосу. Не верь.")
master_talk("saelis", "You are standing in my light. And you're Bronze at best. Prove otherwise or move.",
            "Ты стоишь в моём свете. И ты в лучшем случае бронза. Докажи обратное или отойди.",
            "My grandfather is the thing burning on the fiftieth floor. Everyone here knows. Nobody says it.",
            "Мой дед — то, что горит на пятидесятом этаже. Все здесь знают. Никто не говорит.")
master_talk("aurel", "Child. You let me stop. Sit by the candle.", "Дитя. Ты дал мне остановиться. Сядь у свечи.",
            "I was like you. Three times. The third time I asked the Tower to let me guard something instead of climbing it. It agreed too fast.",
            "Я был как ты. Трижды. В третий раз я попросил Башню дать мне что-то стеречь вместо того, чтобы восходить. Она согласилась слишком быстро.")
master_talk("dara", "Look who climbed. Want a lesson, or a rematch?", "Смотри-ка, кто поднялся. Урок или реванш?",
            "I used to work for the Hand. I quit. You don't quit the Hand, so I jumped off an isle and the Kite Clans caught me.",
            "Я работала на Руку. Ушла. От Руки не уходят, поэтому я прыгнула с острова, и меня поймали Воздушные кланы.")
master_talk("vey", "You read it. Your own name. Most cannot.", "Ты прочёл. Своё имя. Большинство не может.",
            "I am one of the Ten. We built the Loom so the world would not end. We did not think about what it would cost the one who holds the knot.",
            "Я один из Десяти. Мы построили Стан, чтобы мир не кончился. Мы не подумали, во что это обойдётся тому, кто держит узел.")
master_talk("ysolde", "Floor 65, haven, east corner. You're on my map now.", "Этаж 65, приют, восточный угол. Теперь ты на моей карте.",
            "I drew floors 91 to 99 from memory. I've never been there. I'd like to know whose memory it is.",
            "Этажи с 91-го по 99-й я нарисовала по памяти. Я там никогда не была. Хотела бы знать, чья это память.")

dlg(DIALOGUES, "d_corvin", "corvin", [line("corvin", "Friend. The Registry is proud of you. I am too.", "Друг. Реестр тобой гордится. И я тоже.", emotion="happy"),
                                      line("corvin", "Climb carefully. Some of us remember how it ends.", "Поднимайся осторожно. Кое-кто из нас помнит, чем это кончается.")],
    [choice("How does it end, Corvin?", "Чем это кончается, Корвин?", "rel:corvin.trust+3, mem:corvin:asked_end"),
     choice("I remember the gate.", "Я помню ворота.", "rel:corvin.rivalry+20, mem:corvin:remembered_gate", cond="flag:index_read",
            lock=L("Read the Index first.", "Сначала прочти Указатель."))])
dlg(DIALOGUES, "d_ivo", "ivo", [line("ivo", "You're still climbing. Good. Somebody should.", "Ты всё ещё поднимаешься. Хорошо. Кто-то же должен.")],
    [choice("Lira is waiting for you.", "Лира тебя ждёт.", "rel:ivo.trust+5")])
dlg(DIALOGUES, "d_nadira", "nadira", [line("nadira", "Tea? It's terrible. It's the only tea on this floor.", "Чаю? Он ужасный. Другого на этом этаже нет.")],
    [choice("Gladly.", "С радостью.", "rel:nadira.trust+3, rel:nadira.affection+3"), choice("No time.", "Некогда.")])
dlg(DIALOGUES, "d_hask", "hask", [line("hask", "This is my rock.", "Это моя скала.")], [choice("I know.", "Знаю.", "rel:hask.respect+2")])
dlg(DIALOGUES, "d_mirela", "mirela", [line("mirela", "Name, floor, rank. Then talk.", "Имя, этаж, ранг. Потом говори.")],
    [choice("Corvin Vale is Hand of Ashar.", "Корвин Вейл — Рука Ашара.", "faction:registry+5, mem:mirela:corvin_reported", cond="relic:corvin_seal",
            lock=L("You need proof.", "Нужны доказательства.")),
     choice("Nothing to report.", "Докладывать нечего.")])

# ================================================================ romance scenes
def romance(cid, scenes):
    for i, (lines_, choices_) in enumerate(scenes, start=1):
        dlg(DIALOGUES, f"r_{cid}_{i}", cid, lines_, choices_)


def partner_choices(cid, en, ru):
    return [choice(en, ru, f"romance:{cid}:partner", cond="partners == 0"),
            choice("There is someone else. I won't hide it from you.", "У меня есть другая. Я не стану это скрывать.",
                   f"romance:{cid}:partner, rel:{cid}.trust+5", cond="partners >= 1"),
            choice("(Say nothing about the others.)", "(Промолчать о других.)", f"romance:{cid}:partner:hide", cond="partners >= 1"),
            choice("Not yet.", "Пока нет.", f"rel:{cid}.affection-5")]


romance("lira", [
    ([line("lira", "You look at me like you've seen me die. Stop it, it's creepy.", "Ты смотришь на меня так, будто видел, как я умираю. Перестань, это жутко."),
      line("lira", "...Unless you're going to tell me why.", "...Если только не расскажешь почему.")],
     [choice("I'm just glad you're here.", "Я просто рад, что ты здесь.", "romance:lira:interest, rel:lira.affection+10"),
      choice("A bad dream. Forget it.", "Дурной сон. Забудь.", "rel:lira.trust+5")]),
    ([line("lira", "Elena says you came down from the tenth floor with a gatekeeper's ledger page. Show me?", "Елена говорит, ты спустился с десятого этажа со страницей из книги Привратника. Покажешь?")],
     [choice("Walk with me and I'll tell you the whole climb.", "Пройдись со мной, и я расскажу весь подъём.", "romance:lira:courting, rel:lira.trust+10"),
      choice("Maybe later.", "Может, позже.")]),
    ([line("lira", "I'm not good at this. I want you to come back. Every time. And I want it to be me you come back to.",
           "Я в этом не сильна. Я хочу, чтобы ты возвращался. Каждый раз. И чтобы возвращался ко мне.")],
     partner_choices("lira", "It will be you.", "Это будешь ты.")),
    ([line("lira", "The thirtieth floor is behind you. I keep thinking: what if we didn't wait for the end of the world?",
           "Тридцатый этаж позади. Я всё думаю: а что, если не ждать конца света?")],
     [choice("Marry me. Here, in the capital, in front of Marcus.", "Выходи за меня. Здесь, в столице, при Маркусе.", "romance:lira:married, mem:lira:married"),
      choice("After the Tower.", "После Башни.", "rel:lira.affection-3")]),
])
romance("merchant_elena", [
    ([line("merchant_elena", "You keep coming back to my stall without buying anything. I'm starting to think it isn't the potions.",
           "Ты всё ходишь к моему прилавку и ничего не покупаешь. Я начинаю думать, что дело не в зельях.")],
     [choice("It isn't the potions.", "Дело не в зельях.", "romance:merchant_elena:interest, rel:merchant_elena.affection+10"),
      choice("I was comparing prices.", "Я сравнивал цены.", "rel:merchant_elena.trust+3")]),
    ([line("merchant_elena", "Dinner. My house. You bring nothing, I'll know if you paid for it.", "Ужин. У меня. Ничего не приноси, я узнаю, если ты за это заплатил.")],
     [choice("I'll be there.", "Я приду.", "romance:merchant_elena:courting, rel:merchant_elena.trust+10"), choice("I can't.", "Не могу.")]),
    ([line("merchant_elena", "Let's be honest, I keep books. If there's anyone else in yours, I want it written down. I can live with a lot. Not with a lie.",
           "Давай честно, я веду книги. Если в твоих есть ещё кто-то, я хочу, чтобы это было записано. Я многое могу принять. Но не ложь.")],
     partner_choices("merchant_elena", "There's only you in my books.", "В моих книгах только ты.")),
    ([line("merchant_elena", "I've drawn up a contract. It has one clause.", "Я составила договор. В нём один пункт.")],
     [choice("I'll sign it.", "Я подпишу.", "romance:merchant_elena:married, mem:merchant_elena:married"), choice("Let me read it first.", "Дай сначала прочитать.")]),
])
romance("dara", [
    ([line("dara", "You fight like someone who's done this before. A lot. Buy me a drink and lie about where you learned.",
           "Ты дерёшься как тот, кто делал это раньше. Много раз. Угости меня и соври, где научился.")],
     [choice("Deal.", "Договорились.", "romance:dara:interest, rel:dara.affection+10"), choice("I don't drink.", "Я не пью.", "rel:dara.rivalry+5")]),
    ([line("dara", "Rematch on the rope bridge. Loser carries the winner's kite for a week. Or, you know. Something else.",
           "Реванш на верёвочном мосту. Проигравший неделю носит змея победителя. Или, знаешь. Что-нибудь другое.")],
     [choice("Something else.", "Что-нибудь другое.", "romance:dara:courting, rel:dara.trust+8"), choice("The kite.", "Змея.", "rel:dara.respect+3")]),
    ([line("dara", "I'm not jealous. I'm not built that way. If there are others, there are others. I just want to be one of the ones you come back to.",
           "Я не ревнивая. Не так устроена. Есть другие — значит, есть. Я просто хочу быть одной из тех, к кому ты возвращаешься.")],
     partner_choices("dara", "You will be.", "Будешь.")),
    ([line("dara", "Kite Clan weddings happen in the air. You up for that?", "Свадьбы Воздушных кланов играют в воздухе. Готов?")],
     [choice("Tie the rope.", "Вяжи верёвку.", "romance:dara:married, mem:dara:married"), choice("I'm scared of heights.", "Я боюсь высоты.", "rel:dara.affection-2")]),
])
romance("saelis", [
    ([line("saelis", "Your circuit was clean. I hate that. Sit down, I want to see you do it again.",
           "Твоя схема была чистой. Терпеть этого не могу. Садись, хочу посмотреть ещё раз.")],
     [choice("For you, again.", "Для тебя — ещё раз.", "romance:saelis:interest, rel:saelis.affection+10"), choice("I'm busy.", "Я занят.", "rel:saelis.respect-2")]),
    ([line("saelis", "You didn't burn him. My grandfather. Everyone else wanted to.", "Ты его не сжёг. Моего деда. Все остальные хотели.")],
     [choice("I wanted to know who he was.", "Я хотел знать, кем он был.", "romance:saelis:courting, rel:saelis.trust+12")]),
    ([line("saelis", "I don't share my furnace, my notes or my people. If you're mine, you're mine. Say it straight.",
           "Я не делюсь печью, записями и своими людьми. Если ты мой, то мой. Скажи прямо.")],
     partner_choices("saelis", "Only yours.", "Только твой.")),
    ([line("saelis", "Glasswrights marry by blowing one glass together. If it cracks, it was a bad idea.",
           "Стеклодувы женятся, выдувая одно стекло вдвоём. Если треснет — идея была плохая.")],
     [choice("It won't crack.", "Не треснет.", "romance:saelis:married, mem:saelis:married"), choice("Not yet.", "Пока нет.")]),
])
romance("nadira", [
    ([line("nadira", "Sit. Terrible tea, good company. I'm the good company.", "Садись. Чай ужасный, компания хорошая. Хорошая компания — это я.")],
     [choice("I can see that.", "Это видно.", "romance:nadira:interest, rel:nadira.affection+10"), choice("Just the tea.", "Только чай.", "rel:nadira.trust+3")]),
    ([line("nadira", "Fifty floors. Let's celebrate. I've been saving a bottle for someone who wasn't boring.",
           "Пятьдесят этажей. Отпразднуем. Я берегла бутылку для кого-нибудь не скучного.")],
     [choice("I'm honoured.", "Почту за честь.", "romance:nadira:courting, rel:nadira.trust+8")]),
    ([line("nadira", "In the desert a tent holds everyone who needs it. I'm not asking you to be only mine. I'm asking you to come in out of the cold.",
           "В пустыне шатёр вмещает всех, кому нужно. Я не прошу, чтобы ты был только моим. Я прошу войти с холода.")],
     partner_choices("nadira", "I'm coming in.", "Я вхожу.")),
    ([line("nadira", "Floor eighty-five. I said I'd open a teahouse here. I want your name on the sign next to mine.",
           "Восемьдесят пятый этаж. Я говорила, что открою здесь чайную. Хочу твоё имя на вывеске рядом со своим.")],
     [choice("Paint it.", "Пиши.", "romance:nadira:married, mem:nadira:married"), choice("Not yet.", "Пока нет.")]),
])

# ================================================================ floor events
dlg(EVENTS, "ev_dara_rival", "dara",
    [line("dara", "The Registry says you climbed eighteen floors in nine days. Nobody does that. Show me how.", "Реестр говорит, ты прошёл восемнадцать этажей за девять дней. Так никто не может. Покажи как.")],
    [choice("I've done it before.", "Я уже это делал.", "rel:dara.rivalry+10, rel:dara.respect+5, mem:dara:boasted"),
     choice("I got lucky.", "Повезло.", "rel:dara.trust+5"),
     choice("Get out of my way.", "Уйди с дороги.", "rel:dara.rivalry+20")])
dlg(EVENTS, "ev_ivo_stair", "ivo",
    [line(M, "The last time you saw Ivo, he was shouting at you over Lira's body.", "В последний раз ты видел Иво, когда он кричал на тебя над телом Лиры."),
     line("ivo", "Do I know you? I dreamed of you. You were standing in water up to your neck.", "Я тебя знаю? Ты мне снился. Ты стоял в воде по шею.")],
    [choice("Lira is alive. She is waiting for you in the capital. Go home.", "Лира жива. Она ждёт тебя в столице. Иди домой.",
            "flag:ivo_spared, rel:ivo.trust+15, mem:ivo:told_lira_alive", cond="quest_done:q_lira | rel:lira.trust >= 10",
            lock=L("Ivo will only listen if you know Lira well (her quest, or her trust).", "Иво послушает, только если ты хорошо знаешь Лиру (её задание или доверие).")),
     choice("Leave the Cult.", "Уходи из Культа.", "rel:ivo.trust+5"),
     choice("Your Cult will drown the city.", "Твой Культ утопит город.", "rel:ivo.rivalry+15, faction:cult_of_deep-5"),
     choice("(Let him go.)", "(Отпустить его.)")])
dlg(EVENTS, "ev_ivo_after", M,
    [line(M, "Ivo is gone from the stair. He left the Cult's mark carved on the step, crossed out.", "Иво ушёл с лестницы. Знак Культа он вырезал на ступени — и перечеркнул.", cond="flag:ivo_spared"),
     line(M, "Ivo is gone from the stair. The water where he sat is very still.", "Иво ушёл с лестницы. Вода там, где он сидел, совсем неподвижна.", cond="!flag:ivo_spared")])
dlg(EVENTS, "ev_bell_after", M,
    [line(M, "The water lies flat. For the first time in a hundred cycles, nobody drowned on the thirtieth floor.", "Вода лежит ровно. Впервые за сто циклов на тридцатом этаже никто не утонул.", cond="flag:tide_bell_silenced"),
     line(M, "The bell's note stays in your ears for a long time.", "Нота колокола ещё долго стоит в ушах.", cond="!flag:tide_bell_silenced")])
dlg(EVENTS, "ev_hask", "hask",
    [line("hask", "Eleven years. Nobody moved me. You won't either.", "Одиннадцать лет. Никто меня не сдвинул. И ты не сдвинешь.")],
    [choice("I don't want your rock. I want the stair behind it.", "Мне не нужна твоя скала. Мне нужна лестница за ней.", "rel:hask.respect+5"),
     choice("Then I'll go through you.", "Тогда пройду сквозь тебя.", "rel:hask.rivalry+10")])
dlg(EVENTS, "ev_index", M,
    [line(M, "The Index opens at your name. It is there ninety-nine times, each in a different hand.", "Указатель открывается на твоём имени. Оно здесь девяносто девять раз, каждый раз другим почерком."),
     line(M, "Beside each entry: the floor where you died. Ten, thirty, forty, sixty-three, sixty-three, sixty-three...", "Рядом с каждой записью — этаж, где ты умер. Десятый, тридцатый, сороковой, шестьдесят третий, шестьдесят третий, шестьдесят третий..."),
     line(M, "Under the last entry, in a neat hand: 'Ended at the gate. C.V.'", "Под последней записью, аккуратным почерком: «Окончен у ворот. К. В.»")],
    [choice("Read on.", "Читать дальше.", "flag:index_read, ancient_truth_add_15, knowledge_add_10", "ev_index_2"),
     choice("Close the book.", "Закрыть книгу.", "forgotten_memories_add_5")])
dlg(EVENTS, "ev_index_2", M,
    [line(M, "Older names. Ashar, three hundred and forty times. Merel. Aurel. A woman's name scratched out and written over: Sorrow.",
          "Более старые имена. Ашар — триста сорок раз. Мерел. Аурел. Женское имя, зачёркнутое и написанное поверх: Скорбь."),
     line(M, "Every anchor. The Tower has been holding the seal on Ashron with people, one at a time.",
          "Каждый якорь. Башня держит печать на Ашроне людьми, по одному.")],
    [choice("Remember all of it.", "Запомнить всё.", "mem:vey:read_index")])
dlg(EVENTS, "ev_index_after", M,
    [line(M, "You know now who wrote 'C.V.'", "Теперь ты знаешь, кто написал «К. В.»", cond="flag:index_read"),
     line(M, "You leave the Index closed. Some things you are not ready to know.", "Ты оставляешь Указатель закрытым. Есть вещи, к которым ты не готов.", cond="!flag:index_read")])
dlg(EVENTS, "ev_loom_after", M,
    [line(M, "The Loom has stopped. Below, the Oracle is waiting to hear how you want this to end.", "Стан остановился. Внизу Оракул ждёт, как ты хочешь, чтобы это кончилось.", cond="flag:loom_unknotted"),
     line(M, "The knot holds. You have reached the top, and the Tower is still turning. The Oracle is waiting below.", "Узел держит. Ты дошёл до вершины, а Башня всё ещё вращается. Оракул ждёт внизу.", cond="!flag:loom_unknotted")])

# ================================================================ memories of the last cycle (every fifth floor)
MEMORIES = {
    5: ("At First Landing, last time, Corvin bought you a drink and told you his rule: never trust a Gatekeeper's count.",
        "На Первой площадке, в прошлый раз, Корвин угостил тебя и сказал своё правило: никогда не верь счёту Привратника.",
        "When you passed the gate last time, the Gatekeeper counted you as 'one' twice. You were the only one who heard.",
        "Когда ты прошёл ворота в прошлый раз, Привратник дважды посчитал тебя как «один». Услышал только ты.",
        ("Remember the double count.", "Запомнить двойной счёт.", "flag:knows_gate_count")),
    10: ("Lira climbed with you from the tenth floor. She said she was looking for Ivo. She was looking for you too.",
         "С десятого этажа Лира поднималась с тобой. Говорила, что ищет Иво. Искала и тебя."),
    15: ("Old Tamsin chased you out of the grove with a broom. Someone had cut the grey branches and she blamed the climbers.",
         "Старая Тамсин выгнала тебя из рощи метлой. Кто-то срезал серые ветви, и она винила восходящих."),
    20: ("You killed the Pruner. The orchard went grey for good after that. You did not know it was sick only because someone poisoned it.",
         "Ты убил Обрезчика. После этого сад посерел навсегда. Ты не знал, что он болел только потому, что его отравили."),
    25: ("Ivo told you the drowned keep the bell's tongue at the bottom of Black Water. You went down for it and got hit, and it sank.",
         "Иво сказал, что утопленники хранят язык колокола на дне Чёрной воды. Ты спустился за ним, получил удар, и он утонул.",
         "If you had reached it untouched...", "Если бы ты дошёл до него без единого удара...",
         ("Remember: Black Water, untouched.", "Запомнить: Чёрная вода, без ударов.", "flag:knows_bell_tongue")),
    30: ("The bell rang at the first mark. Too early. Lira was on the stair. You could not reach her.",
         "Колокол ударил на первой отметке. Слишком рано. Лира была на лестнице. Ты не успел."),
    35: ("Kain told you to answer every bell. You did, for a month, and learned nothing. Ilsabet laughed at you.",
         "Каин велел отвечать на каждый колокол. Ты отвечал месяц и ничему не научился. Ильзабет над тобой смеялась."),
    40: ("Tobin Ashgrove died on the fortieth floor. Corvin carried his body down himself, and wept, and you believed him.",
         "Тобин Эшгроув погиб на сороковом этаже. Корвин сам снёс тело вниз и плакал, и ты ему верил.",
         "In the city archive on floor 37 a statue stood in the corner. Corvin hurried you past it.",
         "В городском архиве на 37-м этаже в углу стояла статуя. Корвин торопил тебя мимо неё.",
         ("Remember the statue on floor 37.", "Запомнить статую на 37-м.", "flag:knows_corvin_statue")),
    45: ("Saelis would not teach you; you were not ranked. You climbed past her without a word.",
         "Саэлис не стала тебя учить: у тебя не было ранга. Ты прошёл мимо неё молча.",
         "Aurel's cell on floor 47 had marks on the walls. Someone who stood still long enough could read them.",
         "В келье Аурела на 47-м этаже на стенах были знаки. Тот, кто простоял бы там достаточно долго, прочёл бы их.",
         ("Remember Aurel's cell.", "Запомнить келью Аурела.", "flag:knows_aurel_cell")),
    50: ("You burned the Kiln Saint. The Glasswrights broke every lens they had made for the Registry.",
         "Ты сжёг Святого Печи. Стеклодувы разбили все линзы, сделанные для Реестра."),
    55: ("Dara Quill beat you on the rope bridge and laughed. You never asked her to teach you.",
         "Дара Квилл победила тебя на верёвочном мосту и смеялась. Ты так и не попросил её учить тебя."),
    60: ("The nameless wind threw Juno Var off the isles. The clans said she was looking for its name on a spool.",
         "Безымянный ветер сбросил Юно Вар с островов. Кланы говорили, она искала его имя на катушке."),
    65: ("Vey looked at you and said: 'Again.' You did not understand him then.", "Вей посмотрел на тебя и сказал: «Снова». Тогда ты его не понял."),
    70: ("The Censor struck out your name. For a week nobody in the Tower remembered you, not even Corvin. Or he pretended.",
         "Цензор вычеркнул твоё имя. Неделю тебя никто в Башне не помнил, даже Корвин. Или он притворялся."),
    75: ("In the Exiles' Cellar you found Ivo's letter. Ivo was not there.", "В Подвале изгнанников ты нашёл письмо Иво. Самого Иво там не было."),
    80: ("You put on the crown. For three days you ruled an upside-down kingdom. Then the seal broke.",
         "Ты надел корону. Три дня ты правил перевёрнутым королевством. Потом печать пала."),
    85: ("The Wardens asked why you climbed. You said 'to win'. They sent you down, and Corvin was waiting at the gate.",
         "Стражи спросили, зачем ты поднимаешься. Ты сказал: «Чтобы победить». Тебя отправили вниз, а у ворот ждал Корвин."),
    90: ("Last time you never saw this floor.", "В прошлый раз ты не видел этого этажа."),
    95: ("Nexus says: none of your lives got this far. From here on you remember nothing, because nothing has happened yet.",
         "Нексус говорит: ни одна из твоих жизней не дошла сюда. Дальше ты ничего не помнишь, потому что ничего ещё не было."),
    100: ("This is the knot. You have been it for a hundred cycles. Ashar was it for three hundred and forty before you.",
          "Вот узел. Ты был им сто циклов. До тебя Ашар был им триста сорок."),
}
MEM = []
for n, data in MEMORIES.items():
    lines_ = [line(M, data[0], data[1])]
    choices_ = []
    if len(data) >= 4:
        lines_.append(line(M, data[2], data[3]))
    if len(data) == 5:
        en, ru, res = data[4]
        choices_.append(choice(en, ru, res + ", knowledge_add_3"))
    dlg(MEM, f"mem_{n:03d}", M, lines_, choices_)


# Expressions for lines of the Tower people (0.13: their own portraits have a second emotion).
# dialogue id -> emotion of that speaker's lines; chosen per line's meaning, not at random.
EMOTIONS = {
    "d_master_odran_story": "serious", "d_master_brannoch": "angry", "d_master_tamsin_story": "happy",
    "d_master_hollin_story": "serious", "d_master_saelis_story": "happy", "d_master_aurel_story": "sad",
    "d_master_dara": "happy", "d_master_dara_story": "serious", "d_master_vey_story": "serious",
    "d_master_ysolde": "happy", "d_master_kain_story": "serious",
    "d_corvin": "happy", "d_ivo": "sad", "d_nadira": "happy", "d_hask": "serious", "d_mirela": "angry",
    "r_dara_1": "happy", "r_dara_2": "happy", "r_dara_4": "happy", "r_saelis_1": "happy", "r_saelis_4": "happy",
    "r_nadira_1": "happy", "r_nadira_2": "happy", "r_nadira_4": "happy", "ev_dara_rival": "serious",
    "ev_ivo_stair": "sad", "ev_hask": "serious",
}


def apply_emotions(dialogue_lists):
    for dialogues in dialogue_lists:
        for d in dialogues:
            emo = EMOTIONS.get(d["dialogue_id"])
            if not emo:
                continue
            for ln in d["lines"]:
                if ln["speaker"] == d.get("npc") or ln["speaker"] in d["dialogue_id"]:
                    ln.setdefault("emotion", emo)


def main():
    apply_emotions([EVENTS, DIALOGUES])
    write("characters.json", {"characters": CHARS})
    write("tower/events.json", {"dialogues": EVENTS + MEM})
    write("tower/character_dialogues.json", {"dialogues": DIALOGUES})
    romanceable = [c for c, d in CHARS.items() if d.get("romance")]
    print(len(CHARS), "characters,", sum(1 for d in CHARS.values() if d.get("master")), "masters,", len(romanceable),
          "romanceable;", len(EVENTS), "events,", len(MEM), "memories,", len(DIALOGUES), "character dialogues")


if __name__ == "__main__":
    main()

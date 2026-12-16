"""Writes data/tower/factions.json, rankers.json, timeline.json and secret_items.json.

Run: python tools/content/build_world.py
"""

from common import L, write

# ---------------------------------------------------------------- factions
FACTIONS = {
    "registry": dict(
        name=L("Registry of Climbers", "Реестр восходящих"), leader="mirela",
        description=L("Writes down every climber, ranks them, sells contracts.", "Записывает каждого восходящего, присваивает ранги, продаёт контракты."),
        history=L("Founded by the Ten after the Eclipse to count who went up and who came down. Now it counts money too.",
                  "Основан Десятью после Затмения, чтобы считать, кто ушёл наверх и кто спустился. Теперь считает и деньги."),
        goal=L("Keep the Tower open and the climbers paying.", "Держать Башню открытой, а восходящих — платящими."),
        enemies=["hand_of_ashar", "cult_of_deep"], join="rank >= 1", join_standing=15),
    "hand_of_ashar": dict(
        name=L("The Hand of Ashar", "Рука Ашара"), leader="corvin",
        description=L("The Registry's secret enforcers. They kill anchors who get too close to the Loom.",
                      "Тайные исполнители Реестра. Убивают якорей, которые подходят слишком близко к Стану."),
        history=L("Formed when the first anchor, Ashar, went mad. They swore no anchor would reach the top again.",
                  "Созданы, когда первый якорь, Ашар, сошёл с ума. Они поклялись, что ни один якорь больше не дойдёт до вершины."),
        goal=L("Keep the cycle turning. A loop is safer than an ending.", "Чтобы цикл продолжался. Петля безопаснее конца."),
        enemies=["registry", "wardens_of_loom"], join="flag:index_read & !flag:corvin_exposed", join_standing=30),
    "cult_of_deep": dict(
        name=L("Cult of the Deep", "Культ Глубин"), leader="ivo",
        description=L("They pray to the water under the Tower and want the seal on Ashron broken.",
                      "Молятся воде под Башней и хотят, чтобы печать на Ашроне пала."),
        history=L("Drowned climbers' families who decided the Tower owed them. Ivo joined them after his sister died.",
                  "Семьи утонувших восходящих, решившие, что Башня им должна. Иво пришёл к ним после смерти сестры."),
        goal=L("Let the ash take everything, so nobody climbs again.", "Чтобы пепел забрал всё и больше никто не поднимался."),
        enemies=["registry", "brine_compact"], join="flag:ivo_cult", join_standing=25),
    "brine_compact": dict(
        name=L("Brine Compact", "Солёный договор"), leader="hollin",
        description=L("Boat people of the Drowned Stair. They sell passage and remember every debt.",
                      "Лодочники Затопленной лестницы. Продают переправу и помнят каждый долг."),
        history=L("Climbers who got stuck on the flooded floors and stayed. Third generation now.",
                  "Восходящие, застрявшие на затопленных этажах и оставшиеся там. Уже третье поколение."),
        goal=L("Keep the water calm and the toll paid.", "Чтобы вода была спокойной, а пошлина — уплаченной."),
        enemies=["cult_of_deep"], join="floor >= 25", join_standing=20),
    "seedwardens": dict(
        name=L("Seedwardens", "Хранители Семян"), leader="tamsin",
        description=L("Keepers of the Grey Orchard. Slow to trust, never forget a cut branch.",
                      "Хранители Серого сада. Медленно доверяют, не забывают ни одной срезанной ветки."),
        history=L("They planted the orchard from seeds carried out of the old sun's last summer.",
                  "Они вырастили сад из семян, вынесенных из последнего лета старого солнца."),
        goal=L("Keep the last living things of the old world alive.", "Сохранить последнее живое из старого мира."),
        enemies=[], join="flag:orchard_spared", join_standing=20),
    "hour_choir": dict(
        name=L("Hour Choir", "Часовой хор"), leader="kain",
        description=L("Singers who stopped every clock in the Clockless City.", "Певцы, остановившие все часы в Городе без часов."),
        history=L("They believe a stopped minute cannot end badly. Kain left them and still lives in their cellar.",
                  "Верят, что остановленная минута не может кончиться плохо. Каин ушёл от них и всё ещё живёт в их подвале."),
        goal=L("Hold the moment still forever.", "Держать мгновение неподвижным вечно."),
        enemies=["quiet_order"], join="flag:choir_released | rel:kain.trust >= 30", join_standing=20),
    "glasswrights": dict(
        name=L("Glasswrights", "Стеклодувы"), leader="saelis",
        description=L("Furnace guild of Ember Reach. Their lenses show lies as smoke.", "Печная гильдия Тлеющего предела. Их линзы показывают ложь дымом."),
        history=L("Aurel the healer founded them; the Tower made him their guardian and they never forgave it.",
                  "Их основал лекарь Аурел; Башня сделала его стражем, и они ей этого не простили."),
        goal=L("Get Aurel back.", "Вернуть Аурела."), enemies=["hand_of_ashar"], join="rank >= 2", join_standing=20),
    "kite_clans": dict(
        name=L("Kite Clans", "Воздушные кланы"), leader="dara",
        description=L("Flyers of the Hanging Isles. Loyal to the rope, not to any lord.", "Лётчики Висячих островов. Верны верёвке, а не господам."),
        history=L("They lost the name of their wind a century ago and have been searching for it since.",
                  "Столетие назад потеряли имя своего ветра и с тех пор его ищут."),
        goal=L("Name the wind again.", "Снова назвать ветер."), enemies=[], join="floor >= 55", join_standing=20),
    "quiet_order": dict(
        name=L("Quiet Order", "Тихий орден"), leader="vey",
        description=L("Monks who copy what burns in the Archive of Ash.", "Монахи, переписывающие то, что горит в Пепельном архиве."),
        history=L("Vey is the last of the original scribes. He has copied the Index three hundred times.",
                  "Вей — последний из первых писцов. Он переписал Указатель триста раз."),
        goal=L("Keep the truth readable.", "Чтобы правду можно было прочесть."), enemies=["hour_choir", "hand_of_ashar"],
        join="flag:index_read", join_standing=20),
    "wardens_of_loom": dict(
        name=L("Wardens of the Loom", "Стражи Стана"), leader="sorrow",
        description=L("They keep the last stair and decide who reaches the Loom.", "Держат последнюю лестницу и решают, кто дойдёт до Стана."),
        history=L("The Ten's own guards. Few are left; one has been bought.", "Собственная стража Десяти. Осталось немного; одного купили."),
        goal=L("Let only someone who wants to end the cycle reach the top.", "Пропустить наверх только того, кто хочет закончить цикл."),
        enemies=["hand_of_ashar"], join="floor >= 85", join_standing=25),
}

# ---------------------------------------------------------------- ranks, rankers, contracts, titles, ledger
RANKS = [(L("Unranked", "Без ранга"), 0, None), (L("Iron", "Железо"), 25, 10), (L("Bronze", "Бронза"), 80, 20),
         (L("Silver", "Серебро"), 170, 30), (L("Gold", "Золото"), 300, 40), (L("Sapphire", "Сапфир"), 450, 50),
         (L("Ruby", "Рубин"), 650, 60), (L("Diamond", "Алмаз"), 900, 70), (L("Sun (S)", "Солнце (S)"), 1200, 80)]
HIDDEN_RANK = {"name": L("Anchor", "Якорь"), "renown": 1600, "exam_floor": 100, "hidden": True, "condition": "flag:index_read"}

RANKERS = {
    "corvin": (L("Corvin Vale", "Корвин Вейл"), 2400, 6, 90, L("Sun (S)", "Солнце (S)"), False, False),
    "mirela": (L("Mirela Vost", "Мирела Вост"), 1900, 3, 70, L("Diamond", "Алмаз"), False, False),
    "hask": (L("Hask the Unbowed", "Хаск Несгибаемый"), 1100, 5, 60, L("Ruby", "Рубин"), False, True),
    "dara": (L("Dara Quill", "Дара Квилл"), 700, 9, 80, L("Sapphire", "Сапфир"), False, True),
    "nadira": (L("Nadira Sel", "Надира Сель"), 650, 8, 85, L("Sapphire", "Сапфир"), False, True),
    "twins_kest": (L("The Twins of Kest", "Близнецы из Кеста"), 820, 4, 50, L("Ruby", "Рубин"), False, False),
    "tobin": (L("Tobin Ashgrove", "Тобин Эшгроув"), 300, 7, 40, L("Gold", "Золото"), False, True),
    "petra": (L("Petra Linn", "Петра Линн"), 420, 5, 45, L("Gold", "Золото"), False, False),
    "gideon": (L("Gideon Marr", "Гидеон Марр"), 1300, 2, 30, L("Diamond", "Алмаз"), False, False),
    "wen": (L("Wen Sorrow", "Вэн Скорбный"), 520, 6, 65, L("Sapphire", "Сапфир"), False, False),
    "ilsabet": (L("Ilsabet Crane", "Ильзабет Крейн"), 260, 8, 35, L("Silver", "Серебро"), False, False),
    "oswin": (L("Oswin Hale", "Освин Хейл"), 150, 6, 25, L("Bronze", "Бронза"), False, True),
    "juno": (L("Juno Var", "Юно Вар"), 90, 9, 60, L("Silver", "Серебро"), False, False),
    "ivo": (L("Ivo", "Иво"), 400, 3, 27, L("Struck off", "Вычеркнут"), True, False),
}

CONTRACTS = {
    "c_census": dict(name=L("Census Escort", "Сопровождение переписи"), floor=8, condition="no_mistakes",
                     description=L("Find the Hand's scout among the waiting climbers without a wrong accusation.",
                                   "Найти разведчика Руки среди ждущих, ни разу не обвинив невиновного."),
                     renown=15, gold=120, factions={"registry": 10}, requires=""),
    "c_clean_hands": dict(name=L("Clean Hands", "Чистые руки"), floor=19, condition="untouched",
                          description=L("Clear Pruning Season without being hit once.", "Пройти Пору обрезки, ни разу не получив удара."),
                          renown=20, gold=150, factions={"seedwardens": 10}, requires="rank >= 1"),
    "c_bell": dict(name=L("Silence the Bell", "Заглушить колокол"), floor=30, condition="spare",
                   description=L("End the Tide-Bell without breaking it.", "Остановить Колокол Прилива, не разбив его."),
                   renown=40, gold=300, factions={"brine_compact": 20}, requires="floor >= 21"),
    "c_informer": dict(name=L("The Choir's Ears", "Уши хора"), floor=39, condition="no_mistakes",
                       description=L("Unmask the Choir's informer on the first try.", "Раскрыть осведомителя хора с первой попытки."),
                       renown=25, gold=200, factions={"quiet_order": 10}, requires="rank >= 2"),
    "c_kiln": dict(name=L("Bring Aurel Home", "Вернуть Аурела"), floor=50, condition="spare",
                   description=L("The Glasswrights pay for their founder alive.", "Стеклодувы платят за своего основателя живым."),
                   renown=60, gold=500, factions={"glasswrights": 30}, requires="floor >= 41"),
    "c_secret_isles": dict(name=L("Clan Cartography", "Картография кланов"), floor=53, condition="secret",
                           description=L("Find the clan mark nobody has found.", "Найти знак клана, который никто не нашёл."),
                           renown=30, gold=250, factions={"kite_clans": 15}, requires="rank >= 3"),
    "c_wind": dict(name=L("Name the Wind", "Назвать ветер"), floor=60, condition="spare",
                   description=L("Give the wind its name back.", "Вернуть ветру его имя."),
                   renown=60, gold=400, factions={"kite_clans": 30}, requires="floor >= 51"),
    "c_forger": dict(name=L("The Brown Ink", "Коричневые чернила"), floor=69, condition="no_mistakes",
                     description=L("Catch the Index forger.", "Поймать подделывателя Указателя."),
                     renown=35, gold=300, factions={"quiet_order": 20}, requires="flag:index_read"),
    "c_crown": dict(name=L("Refuse the Crown", "Отказаться от короны"), floor=80, condition="spare",
                    description=L("Leave the throne empty.", "Оставить трон пустым."),
                    renown=80, gold=600, factions={"registry": 10}, requires="rank >= 5"),
    "c_faithless": dict(name=L("The Bought Warden", "Купленный страж"), floor=87, condition="no_mistakes",
                        description=L("Find which Warden sold the stair.", "Найти, какой страж продал лестницу."),
                        renown=50, gold=500, factions={"wardens_of_loom": 25}, requires="rank >= 6"),
    "c_untouched_guard": dict(name=L("Royal Rules", "Королевские правила"), floor=74, condition="untouched",
                              description=L("Win the guards' duel untouched.", "Выиграть поединок стражи без единого касания."),
                              renown=45, gold=350, factions={}, requires="rank >= 4"),
}

TITLES = {
    "t_honest": dict(name=L("The Honest Question", "Честный вопрос"), condition="flag:tower_secret_7"),
    "t_bellbreaker": dict(name=L("Who Silenced the Bell", "Заглушивший колокол"), condition="flag:tide_bell_silenced"),
    "t_mercy": dict(name=L("Merciful Climber", "Милосердный восходящий"), condition="flag:guardian_spared_50 & flag:pruner_spared"),
    "t_reader": dict(name=L("Reader of the Index", "Читавший Указатель"), condition="flag:index_read"),
    "t_flawless_logic": dict(name=L("Cold Head", "Холодная голова"), condition="", flawless=["logic", 8]),
    "t_flawless_social": dict(name=L("The Listener", "Слушающий"), condition="", flawless=["social", 6]),
    "t_flawless_any": dict(name=L("Without a Mistake", "Без ошибок"), condition="", flawless=["any", 40]),
    "t_secret_hunter": dict(name=L("Secret Hunter", "Охотник за тайнами"), condition="relic:grey_seed & relic:kite_spool & relic:glasswright_lens"),
    "t_crownless": dict(name=L("Crownless", "Без короны"), condition="flag:crown_refused"),
    "t_unknotted": dict(name=L("Who Untied the Knot", "Развязавший узел"), condition="flag:loom_unknotted"),
}

LEDGER = {
    "ashar": (L("Ashar, the first anchor", "Ашар, первый якорь"), 340),
    "merel": (L("Merel the Weaver", "Мерел-ткачиха"), 12),
    "aurel_anchor": (L("Aurel (before he was a saint)", "Аурел (до того, как стал святым)"), 3),
    "sorrow": (L("The woman now called Sorrow", "Женщина, которую теперь зовут Скорбь"), 41),
    "corvin_anchor": (L("Corvin Vale", "Корвин Вейл"), 7),
}

# ---------------------------------------------------------------- the world's own clock
EVENTS = [
    ("census", 12, [
        ("caught", "flag:hand_scout_caught", ["faction:registry+10", "faction:hand_of_ashar-10"],
         L("The Registry hanged a Hand scout at First Landing. Climbers are talking about who found him.",
           "Реестр повесил разведчика Руки на Первой площадке. Восходящие спорят, кто его нашёл.")),
        ("missed", "", ["flag:hand_watching"],
         L("A Hand scout walked out of First Landing with the Registry's list of new climbers. Your name is on it.",
           "Разведчик Руки вышел с Первой площадки со списком новых восходящих. Твоё имя в нём."))]),
    ("orchard", 21, [
        ("saved", "flag:orchard_spared", ["faction:seedwardens+15"],
         L("The grey branches grew back. The Seedwardens have started saying your name at the harvest.",
           "Серые ветви отросли. Хранители Семян стали произносить твоё имя на сборе урожая.")),
        ("lost", "", ["faction:seedwardens-10"],
         L("Two rows of the Grey Orchard died. The Seedwardens closed the grove to strangers.",
           "Два ряда Серого сада погибли. Хранители закрыли рощу для чужих."))]),
    ("lira_follows", 28, [
        ("follows", "quest_done:q_lira | rel:lira.trust >= 20", ["flag:lira_in_tower", "mem:lira:followed_into_tower"],
         L("Lira did not stay in the capital. She is two floors behind you, climbing alone.",
           "Лира не осталась в столице. Она идёт за тобой, двумя этажами ниже, одна.")),
        ("stays", "", [],
         L("Lira stayed in the capital. Elena says she asks about you every day.", "Лира осталась в столице. Елена говорит, она спрашивает о тебе каждый день."))]),
    ("tide_bell", 30, [
        ("saved", "flag:lira_in_tower & flag:tide_bell_silenced", ["rel:lira.trust+25", "mem:lira:saved_at_bell", "flag:lira_saved"],
         L("The bell did not ring. Lira walked across the water where she died last time and did not know why you were crying.",
           "Колокол не зазвонил. Лира прошла по воде там, где погибла в прошлый раз, и не поняла, почему ты плачешь.")),
        ("died", "flag:lira_in_tower", ["fate:lira:dead", "flag:lira_died_again"],
         L("The Tide-Bell rang. Lira was on the stair when the water came. It happened again.",
           "Колокол Прилива зазвонил. Лира была на лестнице, когда пришла вода. Это случилось снова.")),
        ("empty", "", [], L("The Tide-Bell rang over empty water. Nobody you know was on the stair this time.",
                            "Колокол Прилива зазвонил над пустой водой. На лестнице в этот раз не было никого из твоих."))]),
    ("ivo", 33, [
        ("left", "flag:ivo_spared", ["faction:cult_of_deep-15", "rel:ivo.trust+15"],
         L("Ivo left the Cult of the Deep. They are looking for him on every flooded floor.",
           "Иво ушёл из Культа Глубин. Его ищут на каждом затопленном этаже.")),
        ("deeper", "", ["flag:ivo_cult", "faction:cult_of_deep+5"],
         L("Ivo took the Cult's second oath. He leads their divers now.", "Иво принёс вторую клятву Культа. Теперь он ведёт их ныряльщиков."))]),
    ("corvin", 40, [
        ("exposed", "relic:corvin_seal", ["fate:corvin:missing", "flag:corvin_exposed", "faction:registry+15", "faction:hand_of_ashar-25"],
         L("The Registry read the seal you found. Corvin Vale, S-rank, is a Hand of Ashar. He was gone before they came for him.",
           "Реестр прочёл найденную тобой печать. Корвин Вейл, ранг S, — Рука Ашара. Когда за ним пришли, его уже не было.")),
        ("trusted", "", ["flag:corvin_trusted", "rel:corvin.trust+10"],
         L("Corvin Vale sent you a letter of congratulation for the fortieth floor. He offers to climb the rest with you.",
           "Корвин Вейл прислал письмо с поздравлением за сороковой этаж. Предлагает пройти остаток вместе."))]),
    ("glass_war", 47, [
        ("aurel", "flag:kiln_truth", ["faction:glasswrights+10"],
         L("The Glasswrights heard that someone read Aurel's marks. They stopped working and lit candles.",
           "Стеклодувы узнали, что кто-то прочёл знаки Аурела. Они бросили работу и зажгли свечи.")),
        ("war", "", ["faction:glasswrights-5"],
         L("The Hand of Ashar burned a Glasswright workshop. Nobody knows why.", "Рука Ашара сожгла мастерскую стеклодувов. Никто не знает зачем."))]),
    ("clans", 58, [
        ("caught", "flag:isle_saboteur_caught", ["faction:kite_clans+15"],
         L("The Kite Clans exiled the rigger who cut the rope. They tied a red thread to your wrist: friend of the rope.",
           "Воздушные кланы изгнали такелажника, перерезавшего верёвку. Тебе повязали на запястье красную нить: друг верёвки.")),
        ("fled", "", ["faction:kite_clans-5"],
         L("The rope cutter cut two more ropes and vanished.", "Резчик верёвок перерезал ещё две и исчез."))]),
    ("index", 64, [
        ("hunted", "flag:index_read & flag:corvin_trusted", ["flag:corvin_knows"],
         L("Corvin asked, very kindly, what you read in the Index.", "Корвин очень мягко спросил, что ты прочёл в Указателе.")),
        ("quiet", "flag:index_read", ["faction:quiet_order+10"],
         L("The Quiet Order added a line to the Index: 'read by its subject'. It has never been written before.",
           "Тихий орден добавил в Указатель строку: «прочитано тем, о ком написано». Такую ещё никогда не писали.")),
        ("none", "", [], L("Someone else read the Index this week. The Archive will not say who.",
                           "На этой неделе кто-то ещё читал Указатель. Архив не говорит кто."))]),
    ("ivo_exiles", 75, [
        ("alive", "flag:ivo_spared", ["flag:ivo_saved", "mem:ivo:reached_exiles"],
         L("Ivo reached the Exiles' Cellar alive. He sleeps by the stove and asks about Lira.",
           "Иво добрался до Подвала изгнанников живым. Спит у печки и спрашивает о Лире.")),
        ("dead", "", ["fate:ivo:dead"],
         L("The Cult's divers found Ivo's body on the Drowned Stair. He was holding a letter addressed to you.",
           "Ныряльщики Культа нашли тело Иво на Затопленной лестнице. В руке у него было письмо тебе."))]),
    ("hand_moves", 86, [
        ("repelled", "faction:registry >= 25", ["faction:registry+10", "faction:hand_of_ashar-10"],
         L("The Hand of Ashar marched on the capital. The Registry met them at the gate, with your contracts' money.",
           "Рука Ашара двинулась на столицу. Реестр встретил их у ворот — на деньги твоих контрактов.")),
        ("burned", "", ["world_corruption_add_10", "flag:capital_burned"],
         L("The Hand of Ashar burned the lower city. The Registry did not have the people to stop them.",
           "Рука Ашара сожгла нижний город. У Реестра не хватило людей, чтобы их остановить."))]),
    ("corvin_return", 96, [
        ("waits", "flag:corvin_trusted", ["flag:corvin_at_loom"],
         L("Corvin Vale is waiting at the top of the Tower. He says he has been waiting for seven cycles.",
           "Корвин Вейл ждёт на вершине Башни. Говорит, что ждёт уже семь циклов.")),
        ("gone", "", [], L("Nobody has seen Corvin Vale since the fortieth floor.", "Корвина Вейла никто не видел с сорокового этажа."))]),
]

# ---------------------------------------------------------------- relics
def item(name, rarity, desc, stats=None, effects=None, carry=False, auto=False, condition=None, lore=None):
    rec = {"name": name, "rarity": rarity, "description": desc, "stats": stats or {}, "effects": effects or [],
           "carry": carry, "auto": auto}
    if condition:
        rec["condition"] = condition
    if lore:
        rec["lore"] = lore
    return rec


ITEMS = {
    "porters_token": item(L("Porter's Token", "Жетон носильщика"), "common",
                          L("Porters give it to climbers who carried their own load. +10 HP.", "Носильщики дают его тем, кто нёс свой груз сам. +10 ОЗ."), {"HP": 10}),
    "first_honest_coin": item(L("First Honest Coin", "Первая честная монета"), "rare",
                              L("Minted for those who answered the Three Doors without a mistake. +2 LUCK.",
                                "Чеканится для тех, кто ответил Трём дверям без ошибки. +2 УДЧ."), {"LUCK": 2}),
    "lamplighters_wick": item(L("Lamplighter's Wick", "Фитиль фонарщика"), "rare",
                              L("Burns without oil. Dark floors give you a little more light. +3 WIS.",
                                "Горит без масла. +3 МУД."), {"WIS": 3}),
    "grey_seed": item(L("Grey Seed", "Серое семя"), "epic",
                      L("A seed from the old sun's last summer. +20 HP, +2 VIT.", "Семя последнего лета старого солнца. +20 ОЗ, +2 ЖИВ."),
                      {"HP": 20, "VIT": 2}, ["faction:seedwardens+5"], lore="old_sun"),
    "pruning_hook": item(L("Pruning Hook", "Садовый крюк"), "rare",
                         L("Cuts only what is sick. +3% critical chance.", "Режет только больное. +3% к шансу крита."), {"CRIT": 3}),
    "drowned_lantern": item(L("Drowned Lantern", "Утонувший фонарь"), "epic",
                            L("Still lit under water. +20 MP. Needed for the unique form of River Palm.",
                              "Горит и под водой. +20 маны. Нужен для особой формы Ладони реки."), {"MP": 20}),
    "bell_tongue": item(L("The Bell's Tongue", "Язык колокола"), "legendary",
                        L("The clapper of the Tide-Bell, taken off in the dark. Teaches Bell Hum. Lets you end the Tide-Bell without a fight.",
                          "Било Колокола Прилива, снятое в темноте. Учит Гулу колокола. Позволяет остановить Колокол без боя."),
                        {}, ["learn:bell_hum"]),
    "corvin_seal": item(L("Corvin's Seal", "Печать Корвина"), "legendary",
                        L("A Hand of Ashar seal with Corvin Vale's mark. Proof, if you give it to the Registry before the fortieth floor.",
                          "Печать Руки Ашара со знаком Корвина Вейла. Доказательство, если отдать её Реестру до сорокового этажа."),
                        {}, ["mem:corvin:seal_taken"]),
    "glasswright_lens": item(L("Glasswright Lens", "Линза стеклодува"), "epic",
                             L("Lies look like smoke through it. +4 INT.", "Ложь сквозь неё выглядит как дым. +4 ИНТ."), {"INT": 4}),
    "ember_glass_shard": item(L("Ember Glass Shard", "Осколок тлеющего стекла"), "rare",
                              L("Warm to the touch forever. +4 resistances.", "Всегда тёплый. +4 к сопротивлениям."), {"RESIST_ALL": 4}),
    "kite_spool": item(L("Clan Spool", "Клановая катушка"), "legendary",
                       L("A kite spool with a name written on the inside: Tamar. Teaches Kite Cut.",
                         "Катушка змея с именем внутри: Тамар. Учит Разрезу змея."), {}, ["learn:kite_cut"]),
    "sky_compass": item(L("Sky Compass", "Небесный компас"), "epic",
                        L("Points to the nearest stair. +4 AGI.", "Указывает на ближайшую лестницу. +4 ЛОВ."), {"AGI": 4}),
    "index_shard": item(L("Index Shard", "Осколок Указателя"), "mythic",
                        L("A page of the Index with your name on it ninety-nine times. Truth fragment.",
                          "Страница Указателя, на которой твоё имя написано девяносто девять раз. Фрагмент правды."),
                        {"WIS": 4}, ["flag:index_read", "ancient_truth_add_10"], lore="the_anchor"),
    "inverted_crown_pin": item(L("Inverted Crown Pin", "Булавка перевёрнутой короны"), "epic",
                               L("The kingdom pins it on the untouched. +4 DEFENSE.", "Королевство прикалывает её неприкасаемым. +4 к защите."), {"DEFENSE": 4}),
    "hollow_reed": item(L("Hollow Reed", "Полая тростинка"), "legendary",
                        L("Plays the note of the Hollow Choir. +6 to resistances, +30 MP.", "Играет ноту Полого хора. +6 к сопротивлениям, +30 маны."),
                        {"RESIST_ALL": 6, "MP": 30}),
    "anchor_splinter": item(L("Anchor Splinter", "Щепка якоря"), "ancient",
                            L("A splinter of the first anchor's knot. Truth fragment. +5 to all damage.",
                              "Щепка узла первого якоря. Фрагмент правды. +5 ко всему урону."),
                            {"ALL_DMG": 5}, ["ancient_truth_add_15"], lore="ashar"),
    "last_thread": item(L("The Last Thread", "Последняя нить"), "unique",
                        L("The end of the thread that ties you to the Loom. Without it the knot cannot be untied.",
                          "Конец нити, которая привязывает тебя к Стану. Без неё узел не развязать."),
                        {}, ["flag:true_thread"], lore="the_loom"),
    # ---------------------------------------------------------------- earned by deeds, or across cycles
    "gatekeeper_page": item(L("Struck-out Page", "Вычеркнутая страница"), "rare",
                            L("The Gatekeeper's page with your second count struck out. +3 VIT.", "Страница Привратника, где вычеркнут твой второй счёт. +3 ЖИВ."),
                            {"VIT": 3}, auto=True, condition="flag:gatekeeper_recounted"),
    "aurel_candle": item(L("Aurel's Candle", "Свеча Аурела"), "legendary",
                         L("The Kiln Saint's fire, kept small. +5 INT, +5 WIS. Returns in every cycle.",
                           "Огонь Святого Печи, удержанный маленьким. +5 ИНТ, +5 МУД. Возвращается в каждом цикле."),
                         {"INT": 5, "WIS": 5}, carry=True, auto=True, condition="flag:guardian_spared_50"),
    "tamar_feather": item(L("Tamar's Feather", "Перо Тамара"), "epic",
                          L("The named wind left it in your hand. +5 AGI.", "Названный ветер оставил его в твоей руке. +5 ЛОВ."),
                          {"AGI": 5}, auto=True, condition="flag:wind_named"),
    "censor_pen": item(L("The Censor's Pen", "Перо Цензора"), "mythic",
                       L("It cannot strike out a name. +6 WIS. Truth fragment.", "Им нельзя вычеркнуть имя. +6 МУД. Фрагмент правды."),
                       {"WIS": 6}, auto=True, condition="flag:censor_stopped", lore="the_censor"),
    "ivo_letter": item(L("Ivo's Letter", "Письмо Иво"), "unique",
                       L("'If you are reading this, one of us lived. Tell Lira.' Returns in every cycle.",
                         "«Если ты это читаешь, один из нас выжил. Скажи Лире». Возвращается в каждом цикле."),
                       {"LUCK": 3}, carry=True, auto=True, condition="flag:ivo_saved"),
    "lira_ribbon": item(L("Lira's Ribbon", "Лента Лиры"), "unique",
                        L("She tied it to your sword on the thirtieth floor. Returns in every cycle. +4 to all attributes.",
                          "Она повязала её на твой меч на тридцатом этаже. Возвращается в каждом цикле. +4 ко всем характеристикам."),
                        {"ALL_ATTR": 4}, carry=True, auto=True, condition="flag:lira_saved"),
    "returned_mark": item(L("Mark of the Returned", "Знак Возвращённого"), "sealed",
                          L("A burn on the wrist that appears after your first ending. +40 HP. Returns in every cycle.",
                            "Ожог на запястье, появляющийся после первой концовки. +40 ОЗ. Возвращается в каждом цикле."),
                          {"HP": 40}, carry=True, auto=True, condition="endings_seen >= 1"),
    "echo_of_lira": item(L("Echo of the Bell", "Эхо колокола"), "sealed",
                         L("In the second cycle you remember the bell before you hear it. Truth fragment.",
                           "Во втором цикле ты помнишь колокол раньше, чем слышишь его. Фрагмент правды."),
                         {}, ["flag:knows_bell"], carry=True, auto=True, condition="cycle >= 2", lore="the_bell"),
    "oracle_tear": item(L("The Oracle's Tear", "Слеза Оракула"), "ancient",
                        L("She cried once, when you had seen every ending. Truth fragment. +10 to all damage.",
                          "Она заплакала один раз, когда ты увидел все концовки. Фрагмент правды. +10 ко всему урону."),
                        {"ALL_DMG": 10}, carry=True, auto=True, condition="endings_seen >= 6", lore="the_oracle"),
    "crown_ash": item(L("Ash of a Crown", "Пепел короны"), "epic",
                      L("What is left of the crown you refused. +5 STR.", "То, что осталось от короны, которую ты не взял. +5 СИЛ."),
                      {"STR": 5}, auto=True, condition="flag:crown_refused"),
    "sorrow_veil": item(L("Sorrow's Veil", "Вуаль Скорби"), "legendary",
                        L("She gave it to you dry. +6 resistances, +3 WIS.", "Она отдала её тебе сухой. +6 к сопротивлениям, +3 МУД."),
                        {"RESIST_ALL": 6, "WIS": 3}, auto=True, condition="flag:sorrow_comforted"),
}


def main():
    from numbers_data import SEALS
    ITEMS.update(SEALS)
    write("tower/factions.json", {"factions": FACTIONS})
    ranks = [{"name": n, "renown": r, "exam_floor": e} for n, r, e in RANKS] + [HIDDEN_RANK]
    rankers = {rid: {"name": n, "score": sc, "growth": g, "stops_at": st, "rank": rk, "hidden_only": h, "listed_dead": dead}
               for rid, (n, sc, g, st, rk, h, dead) in RANKERS.items()}
    ledger = {k: {"name": n, "cycles": c} for k, (n, c) in LEDGER.items()}
    write("tower/rankers.json", {"ranks": ranks, "rankers": rankers, "contracts": CONTRACTS, "titles": TITLES,
                                 "ledger": ledger})
    events = [{"id": eid, "at_floor": at, "outcomes": [{"id": oid, "if": cond, "effects": eff, "news": news}
                                                        for oid, cond, eff, news in outs]} for eid, at, outs in EVENTS]
    write("tower/timeline.json", {"events": events})
    write("tower/secret_items.json", {"items": ITEMS})
    print(len(FACTIONS), "factions,", len(ranks), "ranks,", len(rankers), "rankers,", len(CONTRACTS), "contracts,",
          len(TITLES), "titles,", len(events), "world events,", len(ITEMS), "relics")


if __name__ == "__main__":
    main()

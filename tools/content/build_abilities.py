"""Writes data/abilities/disciplines.json, techniques.json and fusions.json.

Run: python tools/content/build_abilities.py

A technique record (see progression/techniques.py and progression/skills_tree.py):
name, description, discipline, rank (E..S), type (active/passive), combat values (cost,
cooldown, damage_multiplier, damage_type, aoe, range, status, crit_bonus, execute_bonus, stagger,
stats), source (who or what teaches it), requires (conditions), learn (the exercise: minigame,
variant, threshold, howto), hidden (the hidden property, revealed at stage 7) with ``adapted``
(what it changes), evolve (condition + effect + evolved_name, stage 8), unique (condition,
stage 9), compatible / incompatible techniques, branches (fusions it is part of).
"""

from common import L, write

DISCIPLINES = {
    "number": (L("Numbers", "Числа"), L("Ten arts forged with the Stratum Seals. Each opens another class's skills.",
                                         "Десять искусств, выкованных с Печатями ярусов. Каждое открывает умения другого класса."), []),
    "blade": (L("Blade", "Клинок"), L("Cuts that are counted, not swung.", "Удары, которые считают, а не машут."), ["void"]),
    "flow": (L("Flow", "Течение"), L("Breath moved through the body like water through a sluice.",
                                      "Дыхание, проведённое через тело, как вода через шлюз."), ["blood"]),
    "ember": (L("Ember", "Тлен-огонь"), L("Fire kept small and patient until it is needed.",
                                          "Огонь, который держат маленьким, пока он не понадобится."), ["flow", "gale"]),
    "gale": (L("Gale", "Порыв"), L("Range, wind and the patience of kite-flyers.", "Дальность, ветер и терпение воздушных змеев."), ["ember"]),
    "ward": (L("Ward", "Оберег"), L("Standing where the blow lands and staying there.", "Стоять там, куда падает удар, и не сходить с места."), ["void"]),
    "void": (L("Void", "Пустота"), L("Bending the space between things.", "Сгибать пространство между вещами."), ["ward", "blade"]),
    "hour": (L("Hour", "Час"), L("A second taken from one place and spent in another.", "Секунда, взятая в одном месте и потраченная в другом."), ["veil"]),
    "blood": (L("Blood", "Кровь"), L("Paying with your own life and taking back more.", "Платить своей жизнью и забирать больше."), ["flow"]),
    "veil": (L("Veil", "Пелена"), L("Being where the enemy is not looking.", "Быть там, куда враг не смотрит."), ["hour"]),
    "bond": (L("Bond", "Узы"), L("Strength borrowed from what grows and what is owed.", "Сила, взятая в долг у того, что растёт."), []),
    "storm": (L("Storm", "Гроза"), L("Steel and lightning in one motion.", "Сталь и молния в одном движении."), []),
    "step": (L("Step", "Шаг"), L("Footwork that ends fights before they start.", "Работа ног, которая кончает бой до его начала."), []),
}


def tech(tid, name, desc, disc, rank, kind, source, requires, learn, hidden, adapted, evolve, unique,
         combat, compatible=(), incompatible=()):
    rec = {"name": name, "description": desc, "discipline": disc, "rank": rank, "type": kind, "source": source,
           "requires": list(requires), "learn": learn, "hidden": hidden, "adapted": {"effect": adapted},
           "evolve": evolve, "unique": unique, "combat": combat, "compatible": list(compatible),
           "incompatible": list(incompatible), "tier": {"E": 1, "D": 1, "C": 2, "B": 2, "A": 3, "S": 3}[rank]}
    if evolve.get("name"):
        rec["evolved_name"] = evolve["name"]
    return tid, rec


def ex(minigame, threshold, howto=None, variant=None):
    out = {"minigame": minigame, "threshold": threshold}
    if variant:
        out["variant"] = variant
    if howto:
        out["howto"] = howto
    return out


def act(cost, cd, mult, dtype="physical", aoe=False, rng=None, status=None, crit=0.0, execute=0.0, stagger=0.0):
    c = {"type": "active", "cost": cost, "cooldown": cd, "damage_multiplier": mult, "damage_type": dtype, "aoe": aoe}
    if rng:
        c["range"] = rng
    for key, val in (("status", status), ("crit_bonus", crit), ("execute_bonus", execute), ("stagger", stagger)):
        if val:
            c[key] = val
    return c


def passive(**stats):
    return {"type": "passive", "stats": stats}


TECHNIQUES = dict([
    # ---------------------------------------------------------------- Odran, floor 5 (flow)
    tech("steady_breath", L("Steady Breath", "Ровное дыхание"),
         L("Odran's first lesson: breathe in four, hold four, out four. +4 WIS, +3 VIT.",
           "Первый урок Одрана: вдох на четыре, задержка на четыре, выдох на четыре. +4 МУД, +3 ЖИВ."),
         "flow", "E", "passive", "master:odran", [], ex("energy_hold", 50),
         L("Held breath steadies the hands: +3% critical chance.", "Задержанное дыхание успокаивает руки: +3% к шансу крита."),
         {"stats": {"CRIT": 3}},
         {"condition": "floor >= 30", "name": L("Tidal Breath", "Приливное дыхание"), "effect": {"stats": {"MP": 25}}},
         {"condition": "cycle >= 2"}, passive(WIS=4, VIT=3), compatible=["river_palm"]),
    tech("river_palm", L("River Palm", "Ладонь реки"),
         L("A palm strike that pushes the breath out through the hand and staggers the target.",
           "Удар ладонью: дыхание выходит через руку и сбивает цель с ног."),
         "flow", "D", "active", "master:odran", ["mastery:steady_breath >= 2"], ex("energy_hold", 60, variant="heat"),
         L("Pushed at the right moment it carries through: the stagger lasts twice as long.",
           "Если толкнуть вовремя, удар проходит насквозь: оглушение вдвое дольше."),
         {"stagger": 0.5},
         {"condition": "rel:odran.respect >= 25", "name": L("Sluice Palm", "Шлюзовая ладонь"), "effect": {"aoe": True}},
         {"condition": "cycle >= 2 & relic:drowned_lantern"}, act(12, 3.0, 1.7, stagger=0.5),
         compatible=["iron_line", "kiln_spark"]),
    # ---------------------------------------------------------------- Brannoch, floor 5 (blade)
    tech("iron_line", L("Iron Line", "Железная линия"),
         L("One straight cut, taught on a wooden post a thousand times. Cheap and fast.",
           "Один прямой разрез, отработанный на деревянном столбе тысячу раз. Дешёвый и быстрый."),
         "blade", "E", "active", "master:brannoch", [], ex("sword_rhythm", 55),
         L("A line drawn twice in the same place bites deeper: +10% execute damage.",
           "Линия, проведённая дважды по одному месту, режет глубже: +10% к добиванию."),
         {"execute_bonus": 0.1},
         {"condition": "floor >= 20", "name": L("Plumb Line", "Отвес"), "effect": {"crit_bonus": 0.1}},
         {"condition": "cycle >= 2 & rel:brannoch.respect >= 40"}, act(6, 1.6, 1.5), compatible=["river_palm", "tide_of_blood"]),
    tech("three_count_cut", L("Three-Count Cut", "Разрез на три счёта"),
         L("Feint on one, step on two, cut on three. Lands as a critical more often.",
           "Финт на раз, шаг на два, разрез на три. Чаще проходит критом."),
         "blade", "C", "active", "master:brannoch", ["mastery:iron_line >= 3", "rel:brannoch.respect >= 10"],
         ex("sword_rhythm", 65, variant="feint"),
         L("If the count is perfect the third cut cannot be blocked: +15% critical chance.",
           "Если счёт точен, третий разрез не заблокировать: +15% к шансу крита."),
         {"crit_bonus": 0.15},
         {"condition": "floor >= 40", "name": L("Count of Seven", "Счёт до семи"), "effect": {"aoe": True}},
         {"condition": "cycle >= 2"}, act(18, 4.0, 2.1, crit=0.2), compatible=["knife_between_breaths"]),
    # ---------------------------------------------------------------- Tamsin, floor 15 (bond / ward)
    tech("root_stance", L("Root Stance", "Стойка корня"),
         L("Stand like the orchard's old trees. +6 VIT.", "Стоять, как старые деревья сада. +6 ЖИВ."),
         "ward", "E", "passive", "master:tamsin", [], ex("meditation", 50),
         L("Roots hold what falls on them: +4 to all resistances.", "Корни держат то, что на них падает: +4 ко всем сопротивлениям."),
         {"stats": {"RESIST_ALL": 4}},
         {"condition": "flag:orchard_spared", "name": L("Heartwood Stance", "Стойка сердцевины"), "effect": {"stats": {"HP": 60}}},
         {"condition": "cycle >= 2"}, passive(VIT=6), compatible=["grafted_ward"]),
    tech("grafted_ward", L("Grafted Ward", "Привитый оберег"),
         L("Bark grows over the arm for a moment; the next strike from it stuns.",
           "На миг рука покрывается корой; следующий удар ею оглушает."),
         "bond", "D", "active", "master:tamsin", ["mastery:root_stance >= 2"], ex("meditation", 60),
         L("The graft takes: the blow also strikes everything near.", "Прививка приживается: удар задевает всех рядом."),
         {"aoe": True},
         {"condition": "floor >= 30", "name": L("Living Bulwark", "Живой бастион"), "effect": {"stagger": 0.6}},
         {"condition": "cycle >= 2"}, act(16, 6.0, 1.5, stagger=0.9), compatible=["salt_seal"]),
    # ---------------------------------------------------------------- Hollin, floor 25 (blood / ward)
    tech("tide_of_blood", L("Tide of Blood", "Кровяной прилив"),
         L("A cut that opens the enemy and pulls some of it back into you. Brine Compact technique.",
           "Разрез, который открывает врага и тянет часть его крови в тебя. Техника Солёного договора."),
         "blood", "C", "active", "master:hollin", ["floor >= 21"], ex("meditation", 60, variant="twofold"),
         L("When the tide turns it drags: the wound bleeds like poison.", "Когда прилив поворачивает, он тянет: рана кровоточит, как от яда."),
         {"status": "poison"},
         {"condition": "flag:tide_bell_silenced", "name": L("Neap Tide", "Квадратурный прилив"), "effect": {"execute_bonus": 0.3}},
         {"condition": "cycle >= 2 & alive:lira"}, act(14, 4.0, 1.8, execute=0.2), compatible=["iron_line"]),
    tech("salt_seal", L("Salt Seal", "Соляная печать"),
         L("Salt rubbed into the old wounds. +5 VIT, +3 WIS.", "Соль, втёртая в старые раны. +5 ЖИВ, +3 МУД."),
         "ward", "D", "passive", "master:hollin", [], ex("meditation", 55),
         L("Salt keeps: 3% of damage dealt returns as health.", "Соль сохраняет: 3% нанесённого урона возвращается здоровьем."),
         {"stats": {"LIFESTEAL": 3}},
         {"condition": "floor >= 40", "name": L("Brine Seal", "Рассольная печать"), "effect": {"stats": {"RESIST_ALL": 6}}},
         {"condition": "cycle >= 2"}, passive(VIT=5, WIS=3), compatible=["grafted_ward"]),
    # ---------------------------------------------------------------- Kain, floor 35 (veil / hour)
    tech("false_hour", L("False Hour", "Ложный час"),
         L("Kain shows a minute that did not happen. The enemy reacts to it and freezes.",
           "Каин показывает минуту, которой не было. Враг реагирует на неё и застывает."),
         "veil", "C", "active", "master:kain", ["floor >= 31"], ex("meditation", 60, variant="kain"),
         L("Learned the wrong way round it works the right way: the frozen enemy takes critical hits.",
           "Выученная наоборот, она работает как надо: застывший враг получает криты."),
         {"crit_bonus": 0.15},
         {"condition": "flag:kain_unmasked", "name": L("Honest Hour", "Честный час"), "effect": {"aoe": True}},
         {"condition": "cycle >= 3"}, act(20, 7.0, 1.4, dtype="shadow", stagger=1.2), compatible=["rewound_wound"],
         incompatible=["steady_breath"]),
    tech("quiet_step", L("Quiet Step", "Тихий шаг"),
         L("Walk on the outside edge of the foot. +6 AGI.", "Ходить на внешней стороне стопы. +6 ЛОВ."),
         "veil", "D", "passive", "master:kain", [], ex("reaction_dodge", 55),
         L("Quiet feet, quiet blade: +5% critical chance.", "Тихие ноги, тихий клинок: +5% к шансу крита."),
         {"stats": {"CRIT": 5}},
         {"condition": "floor >= 50", "name": L("Absent Step", "Отсутствующий шаг"), "effect": {"stats": {"AGI": 4}}},
         {"condition": "cycle >= 2"}, passive(AGI=6)),
    # ---------------------------------------------------------------- Saelis, floor 45 (ember / storm)
    tech("kiln_spark", L("Kiln Spark", "Искра печи"),
         L("A coal thrown from the palm. Small, hot, sets the target burning.",
           "Уголь, брошенный с ладони. Маленький, горячий, поджигает цель."),
         "ember", "C", "active", "master:saelis", ["rank >= 2"], ex("rune_circuit", 60),
         L("A coal that hits twice in one place cracks it: +15% execute.", "Уголь, дважды попавший в одно место, раскалывает его: +15% к добиванию."),
         {"execute_bonus": 0.15},
         {"condition": "floor >= 50", "name": L("Kiln Mouth", "Устье печи"), "effect": {"aoe": True}},
         {"condition": "cycle >= 2"}, act(14, 2.2, 1.7, dtype="fire", rng=330, status="burn"), compatible=["arc_lattice"]),
    tech("arc_lattice", L("Arc Lattice", "Решётка дуг"),
         L("A net of lightning drawn like a rune circuit. Hits everything near.",
           "Сеть молний, начерченная как рунная схема. Бьёт всех рядом."),
         "storm", "B", "active", "master:saelis", ["mastery:kiln_spark >= 3", "rank >= 2"],
         ex("rune_circuit", 70, variant="unstable"),
         L("A closed circuit holds its charge: targets are stunned.", "Замкнутая схема держит заряд: цели оглушены."),
         {"stagger": 0.7},
         {"condition": "floor >= 60", "name": L("Storm Lattice", "Грозовая решётка"), "effect": {"crit_bonus": 0.1}},
         {"condition": "cycle >= 2"}, act(30, 8.0, 1.6, dtype="lightning", aoe=True), compatible=["kiln_spark"]),
    # ---------------------------------------------------------------- Aurel, floor 45 after floor 50 is spared (ember)
    tech("slow_fire", L("Slow Fire", "Медленный огонь"),
         L("The Kiln Saint's discipline: never let the flame go higher than needed. +5 INT, +5 WIS.",
           "Дисциплина Святого Печи: не давать огню подниматься выше нужного. +5 ИНТ, +5 МУД."),
         "ember", "B", "passive", "master:aurel", ["flag:guardian_spared_50"], ex("energy_hold", 70, variant="heat"),
         L("Patience is fuel: +40 MP.", "Терпение — это топливо: +40 маны."),
         {"stats": {"MP": 40}},
         {"condition": "floor >= 70", "name": L("Banked Fire", "Присыпанный огонь"), "effect": {"stats": {"INT": 4}}},
         {"condition": "cycle >= 2"}, passive(INT=5, WIS=5), compatible=["glass_heart"]),
    tech("glass_heart", L("Glass Heart", "Стеклянное сердце"),
         L("All the heat at once, in one blow. Glasswrights use it to crack a furnace that will not open.",
           "Весь жар сразу, одним ударом. Стеклодувы так раскалывают печь, которая не открывается."),
         "ember", "A", "active", "master:aurel", ["mastery:slow_fire >= 3"], ex("rune_circuit", 75, variant="growth"),
         L("Glass breaks cleanly: +25% execute.", "Стекло ломается чисто: +25% к добиванию."),
         {"execute_bonus": 0.25},
         {"condition": "floor >= 80", "name": L("Annealed Heart", "Отожжённое сердце"), "effect": {"aoe": True}},
         {"condition": "cycle >= 2 & ending_seen:end_good"}, act(42, 12.0, 3.0, dtype="fire", rng=300, status="burn"),
         compatible=["slow_fire"]),
    # ---------------------------------------------------------------- Dara, floor 55 (step / void)
    tech("knife_between_breaths", L("Knife Between Breaths", "Нож между вдохами"),
         L("Dara's trade: the cut lands in the half-second the enemy breathes in.",
           "Ремесло Дары: удар приходит в те полсекунды, когда враг вдыхает."),
         "step", "B", "active", "master:dara", ["rel:dara.respect >= 10"], ex("reaction_dodge", 65, variant="shadow"),
         L("A breath held too long betrays: +20% critical chance.", "Слишком долго задержанный вдох выдаёт: +20% к шансу крита."),
         {"crit_bonus": 0.2},
         {"condition": "romance:dara >= 3", "name": L("Shared Breath", "Общее дыхание"), "effect": {"execute_bonus": 0.3}},
         {"condition": "cycle >= 2"}, act(20, 4.5, 2.3, crit=0.25), compatible=["three_count_cut", "vanishing_line"]),
    tech("vanishing_line", L("Vanishing Line", "Исчезающая линия"),
         L("Cross the room in a step that is not quite there and cut everything on the way.",
           "Пересечь зал шагом, которого почти нет, и разрезать всё по пути."),
         "void", "B", "active", "master:dara", ["mastery:knife_between_breaths >= 3"], ex("reaction_dodge", 70),
         L("The space closes behind you: enemies on the line are stunned.", "Пространство смыкается за тобой: враги на линии оглушены."),
         {"stagger": 0.6},
         {"condition": "floor >= 70", "name": L("Unmade Line", "Отменённая линия"), "effect": {"crit_bonus": 0.1}},
         {"condition": "cycle >= 2"}, act(28, 9.0, 1.7, dtype="shadow", aoe=True), compatible=["map_of_absence"]),
    # ---------------------------------------------------------------- Vey, floor 65 (hour)
    tech("rewound_wound", L("Rewound Wound", "Отмотанная рана"),
         L("Vey reads a wound back to the moment before it closed, and opens it again.",
           "Вей перечитывает рану до мига, когда она ещё не закрылась, и открывает её снова."),
         "hour", "A", "active", "master:vey", ["flag:index_read"], ex("meditation", 70, variant="twofold"),
         L("The older the wound, the deeper: +30% execute.", "Чем старше рана, тем глубже: +30% к добиванию."),
         {"execute_bonus": 0.3},
         {"condition": "floor >= 90", "name": L("Unwritten Wound", "Ненаписанная рана"), "effect": {"aoe": True}},
         {"condition": "cycle >= 3"}, act(32, 9.0, 2.4, dtype="holy", execute=0.4), compatible=["false_hour"]),
    tech("unwritten_minute", L("The Unwritten Minute", "Ненаписанная минута"),
         L("A minute the Loom has not recorded yet. +8 WIS, +4 LUCK.", "Минута, которую Ткацкий стан ещё не записал. +8 МУД, +4 УДЧ."),
         "hour", "B", "passive", "master:vey", [], ex("meditation", 60),
         L("Unrecorded moments cannot be taken: +6 to all resistances.", "Незаписанные мгновения нельзя отнять: +6 ко всем сопротивлениям."),
         {"stats": {"RESIST_ALL": 6}},
         {"condition": "floor >= 95", "name": L("Blank Page", "Чистая страница"), "effect": {"stats": {"WIS": 6}}},
         {"condition": "cycle >= 2"}, passive(WIS=8, LUCK=4)),
    # ---------------------------------------------------------------- Ysolde, floor 65 (void / tactics)
    tech("map_of_absence", L("Map of Absence", "Карта отсутствия"),
         L("Ysolde draws where things are not, and the floor folds there. Pulls enemies together.",
           "Изольда рисует, где вещей нет, и пол складывается там. Стягивает врагов вместе."),
         "void", "A", "active", "master:ysolde", ["rank >= 4"], ex("tactics", 70),
         L("Folded ground holds: the pulled enemies stay stunned.", "Сложенная земля держит: стянутые враги остаются оглушены."),
         {"stagger": 0.8},
         {"condition": "floor >= 85", "name": L("Atlas of Absence", "Атлас отсутствия"), "effect": {"crit_bonus": 0.1}},
         {"condition": "cycle >= 2"}, act(34, 10.0, 1.8, dtype="shadow", aoe=True, rng=340, stagger=0.4),
         compatible=["vanishing_line"]),
    tech("read_the_field", L("Read the Field", "Читать поле"),
         L("Count exits, enemies and seconds before moving. +6 LUCK, +3 INT.",
           "Сосчитать выходы, врагов и секунды прежде, чем двигаться. +6 УДЧ, +3 ИНТ."),
         "void", "C", "passive", "master:ysolde", [], ex("tactics", 60),
         L("Nothing surprises a reader: +5% critical chance.", "Читающего ничем не удивить: +5% к шансу крита."),
         {"stats": {"CRIT": 5}},
         {"condition": "rank >= 6", "name": L("Read the War", "Читать войну"), "effect": {"stats": {"LUCK": 6}}},
         {"condition": "cycle >= 2"}, passive(LUCK=6, INT=3)),
    # ---------------------------------------------------------------- found, not taught
    tech("kite_cut", L("Kite Cut", "Разрез змея"),
         L("A Kite Clan arc thrown from a thread: reaches far, strikes twice in the air.",
           "Дуга Воздушных кланов, брошенная с нити: летит далеко, бьёт дважды в воздухе."),
         "gale", "C", "active", "relic:kite_spool", [], ex("sword_rhythm", 60, variant="mirror"),
         L("Wind remembers the throw: +10% critical chance.", "Ветер помнит бросок: +10% к шансу крита."),
         {"crit_bonus": 0.1},
         {"condition": "floor >= 60", "name": L("Storm Kite", "Грозовой змей"), "effect": {"aoe": True}},
         {"condition": "cycle >= 2"}, act(16, 3.0, 1.8, rng=380), compatible=["iron_line"]),
    tech("bell_hum", L("Bell Hum", "Гул колокола"),
         L("The note of the Tide-Bell, hummed low. Everything near loses its footing.",
           "Нота Колокола Прилива, взятая низко. Всё рядом теряет опору."),
         "hour", "B", "active", "relic:bell_tongue", [], ex("sword_rhythm", 65),
         L("A bell heard twice is a warning: stunned enemies take critical hits.", "Колокол, услышанный дважды, — предупреждение: оглушённые получают криты."),
         {"crit_bonus": 0.1},
         {"condition": "alive:lira & floor >= 40", "name": L("Lira's Bell", "Колокол Лиры"), "effect": {"stagger": 0.6}},
         {"condition": "cycle >= 2"}, act(26, 9.0, 1.3, dtype="holy", aoe=True, stagger=1.0)),
])

# ---------------------------------------------------------------- fusion results
FUSED = dict([
    tech("current_blade", L("Current Blade", "Клинок течения"),
         L("Iron Line carried on River Palm's breath: the cut pushes and staggers.",
           "Железная линия на дыхании Ладони реки: разрез толкает и сбивает с ног."),
         "blade", "B", "active", "fusion", [], ex("sword_rhythm", 65),
         L("The current keeps going: the cut hits everything in front.", "Течение не останавливается: разрез задевает всех впереди."),
         {"aoe": True},
         {"condition": "floor >= 60", "name": L("Floodgate Blade", "Клинок-шлюз"), "effect": {"execute_bonus": 0.2}},
         {"condition": "cycle >= 2"}, act(16, 2.6, 2.1, stagger=0.6)),
    tech("seven_count", L("Seven Count", "Семь счетов"),
         L("Brannoch's count and Dara's breath: seven cuts in the time of three.",
           "Счёт Бранноха и дыхание Дары: семь разрезов за время трёх."),
         "blade", "A", "active", "fusion", [], ex("sword_rhythm", 75, variant="feint"),
         L("At seven the enemy stops counting: +20% critical chance.", "На семи враг перестаёт считать: +20% к шансу крита."),
         {"crit_bonus": 0.2},
         {"condition": "rel:brannoch.respect >= 30 & rel:dara.respect >= 30", "name": L("Teachers' Count", "Счёт учителей"),
          "effect": {"aoe": True}},
         {"condition": "cycle >= 2"}, act(30, 7.0, 2.9, crit=0.25)),
    tech("storm_kiln", L("Storm Kiln", "Грозовая печь"),
         L("A kiln spark fed with lightning until it bursts.", "Искра печи, накормленная молнией, пока не лопнет."),
         "storm", "A", "active", "fusion", [], ex("rune_circuit", 72),
         L("The burst leaves embers: burning targets are stunned.", "Взрыв оставляет угли: горящие цели оглушены."),
         {"stagger": 0.6},
         {"condition": "floor >= 80", "name": L("Thunder Kiln", "Громовая печь"), "effect": {"execute_bonus": 0.2}},
         {"condition": "cycle >= 2"}, act(36, 9.0, 2.4, dtype="lightning", aoe=True, status="burn")),
    tech("scalding_mist", L("Scalding Mist", "Обжигающий туман"),
         L("Water and fire should cancel. Held in the breath they do not: a cloud of steam that burns.",
           "Вода и огонь должны гасить друг друга. Удержанные в дыхании, они не гасят: облако пара, которое жжёт."),
         "flow", "A", "active", "fusion", [], ex("energy_hold", 75, variant="twin"),
         L("Steam gets into armour: +20% execute.", "Пар проходит под доспех: +20% к добиванию."),
         {"execute_bonus": 0.2},
         {"condition": "floor >= 70", "name": L("Geyser", "Гейзер"), "effect": {"stagger": 0.8}},
         {"condition": "cycle >= 2"}, act(30, 8.0, 2.0, dtype="fire", aoe=True, status="burn")),
    tech("tidewall", L("Tidewall", "Стена прилива"),
         L("Bark and salt together: a strike from behind a living wall.", "Кора и соль вместе: удар из-за живой стены."),
         "ward", "B", "active", "fusion", [], ex("meditation", 65),
         L("The wall drinks: the strike heals you a little.", "Стена пьёт: удар немного лечит тебя."),
         {"stats": {"LIFESTEAL": 4}},
         {"condition": "floor >= 50", "name": L("Seawall", "Мол"), "effect": {"aoe": True}},
         {"condition": "cycle >= 2"}, act(20, 6.0, 1.9, stagger=1.0)),
    tech("stopped_second", L("Stopped Second", "Остановленная секунда"),
         L("Kain's false hour and Vey's rewound wound: one second is taken out of the enemy's life.",
           "Ложный час Каина и отмотанная рана Вея: из жизни врага вынимают одну секунду."),
         "hour", "S", "active", "fusion", [], ex("meditation", 80, variant="kain"),
         L("A second taken is a second owed: +30% critical chance.", "Взятая секунда — секунда в долг: +30% к шансу крита."),
         {"crit_bonus": 0.3},
         {"condition": "flag:index_read & cycle >= 2", "name": L("The Anchor's Second", "Секунда якоря"), "effect": {"aoe": True}},
         {"condition": "cycle >= 3"}, act(40, 14.0, 3.2, dtype="shadow", stagger=1.5, execute=0.3)),
    tech("door_in_the_air", L("Door in the Air", "Дверь в воздухе"),
         L("Map and line together: open a door where there was a wall, step through, cut.",
           "Карта и линия вместе: открыть дверь там, где была стена, шагнуть, ударить."),
         "void", "S", "active", "fusion", [], ex("tactics", 75),
         L("The door stays open a moment: everything that passes is stunned.", "Дверь стоит открытой миг: всё, что проходит, оглушено."),
         {"stagger": 0.8},
         {"condition": "floor >= 95", "name": L("Door of the Loom", "Дверь Стана"), "effect": {"execute_bonus": 0.3}},
         {"condition": "cycle >= 2"}, act(38, 11.0, 2.6, dtype="shadow", aoe=True, rng=360)),
    tech("red_edge", L("Red Edge", "Красная кромка"),
         L("Iron Line wet with Tide of Blood: every cut drinks.", "Железная линия, смоченная Кровяным приливом: каждый разрез пьёт."),
         "blood", "B", "active", "fusion", [], ex("sword_rhythm", 65),
         L("The edge remembers whom it cut: poisoned wounds.", "Кромка помнит, кого резала: раны отравлены."),
         {"status": "poison"},
         {"condition": "floor >= 60", "name": L("Black Edge", "Чёрная кромка"), "effect": {"execute_bonus": 0.25}},
         {"condition": "cycle >= 2"}, act(14, 2.4, 2.0, execute=0.25)),
    tech("kiln_saint_form", L("Kiln Saint Form", "Облик Святого Печи"),
         L("What Aurel was before the Tower made a guardian of him. A fire that refuses to burn more than it must.",
           "Тем, кем Аурел был, прежде чем Башня сделала его стражем. Огонь, который отказывается жечь больше нужного."),
         "ember", "S", "active", "fusion", [], ex("energy_hold", 85, variant="heat"),
         L("Mercy in fire: the strike leaves the weakest standing and burns the strongest.",
           "Милость в огне: удар оставляет слабых стоять и сжигает сильных."),
         {"execute_bonus": 0.4},
         {"condition": "rel:aurel.trust >= 40", "name": L("Saint Unburnt", "Несгоревший святой"), "effect": {"aoe": True}},
         {"condition": "cycle >= 2 & ending_seen:end_good"}, act(50, 15.0, 3.6, dtype="fire", aoe=True, status="burn")),
    tech("falling_line", L("Falling Line", "Падающая линия"),
         L("A kite cut dropped straight down along an iron line.", "Разрез змея, опущенный вниз по железной линии."),
         "gale", "B", "active", "fusion", [], ex("sword_rhythm", 65, variant="mirror"),
         L("Falling from height it splits armour: +15% critical chance.", "Падая с высоты, рассекает доспех: +15% к шансу крита."),
         {"crit_bonus": 0.15},
         {"condition": "floor >= 70", "name": L("Plummet", "Отвесное падение"), "effect": {"aoe": True}},
         {"condition": "cycle >= 2"}, act(18, 3.5, 2.2, rng=360)),
])

FUSIONS = {
    "f_current_blade": {"parts": ["iron_line", "river_palm"], "result": "current_blade", "hidden": False},
    "f_seven_count": {"parts": ["three_count_cut", "knife_between_breaths"], "result": "seven_count", "hidden": True,
                      "hint": L("Two teachers count differently. Put their counts together.",
                                "Два учителя считают по-разному. Сложи их счёт.")},
    "f_storm_kiln": {"parts": ["kiln_spark", "arc_lattice"], "result": "storm_kiln", "hidden": False},
    "f_scalding_mist": {"parts": ["river_palm", "kiln_spark"], "result": "scalding_mist", "hidden": True,
                        "hint": L("Fire and water tear each other apart, unless the breath holds both.",
                                  "Огонь и вода рвут друг друга, если только дыхание не держит обоих.")},
    "f_tidewall": {"parts": ["grafted_ward", "salt_seal"], "result": "tidewall", "hidden": False},
    "f_stopped_second": {"parts": ["false_hour", "rewound_wound"], "result": "stopped_second", "hidden": True,
                         "hint": L("A false hour and a true wound. Kain lies, Vey does not. Which one is the key?",
                                   "Ложный час и настоящая рана. Каин лжёт, Вей нет. Что из них ключ?")},
    "f_door_in_the_air": {"parts": ["map_of_absence", "vanishing_line"], "result": "door_in_the_air", "hidden": False},
    "f_red_edge": {"parts": ["iron_line", "tide_of_blood"], "result": "red_edge", "hidden": False},
    "f_kiln_saint_form": {"parts": ["slow_fire", "glass_heart"], "result": "kiln_saint_form", "hidden": True,
                          "hint": L("Only the one who did not burn the Kiln Saint can learn what he was.",
                                    "Узнать, кем был Святой Печи, может только тот, кто его не сжёг.")},
    "f_falling_line": {"parts": ["kite_cut", "iron_line"], "result": "falling_line", "hidden": False},
}


def main():
    discs = {}
    for did, (name, desc, opposes) in DISCIPLINES.items():
        discs[did] = {"name": name, "description": desc, "opposes": opposes}
    techs = dict(TECHNIQUES)
    for tid, rec in FUSED.items():
        rec["source"] = "fusion"
        techs[tid] = rec
    from numbers_data import EXTRA_FUSIONS, METHOD_STAGE, NUMBER_EXERCISE, NUMBERS, ROMAN
    for f in FUSIONS.values():
        f.setdefault("method", "pair")
    for i, (parts, classes, name, desc, combat) in enumerate(NUMBERS):
        tid = f"number_{i + 1}"
        mg, variant = NUMBER_EXERCISE[i]
        combat = dict({"type": "active", "damage_type": "physical", "aoe": False}, **combat)
        techs[tid] = {
            "name": name, "description": desc, "discipline": "number", "rank": "S", "type": "active",
            "source": f"seal:seal_{i + 1}", "requires": [], "learn": ex(mg, 75 + i, variant=variant),
            "hidden": L(f"Number {ROMAN[i]} remembers who forged it: +{5 + i}% critical chance.",
                        f"Число {ROMAN[i]} помнит, кто его выковал: +{5 + i}% к шансу крита."),
            "adapted": {"effect": {"crit_bonus": 0.05 + 0.01 * i}},
            "evolve": {"condition": f"cycle >= 2 & floor >= {10 * (i + 1)}",
                       "name": L(f"Number {ROMAN[i]}, Unbound", f"Число {ROMAN[i]}, Освобождённое"),
                       "effect": {"aoe": True}},
            "unique": {"condition": "cycle >= 3"}, "combat": combat, "compatible": [], "incompatible": [],
            "tier": 3, "number": i + 1, "grants_classes": classes,
        }
        FUSIONS[f"f_number_{i + 1}"] = {
            "parts": parts, "result": tid, "method": "seal", "catalyst": f"seal_{i + 1}", "hidden": i >= 5,
            "hint": L(f"Number {ROMAN[i]} is forged from {' and '.join(techs[p]['name']['en'] for p in parts)} "
                      f"with the Seal of floor {10 * (i + 1)}.",
                      f"Число {ROMAN[i]} куётся из техник {' и '.join(techs[p]['name']['ru'] for p in parts)} "
                      f"с Печатью {10 * (i + 1)}-го этажа."),
            **({"requires": "numbers >= 9"} if i == 9 else {}),
        }
    for rid, method, parts, name, desc, disc, rank, combat, extra in EXTRA_FUSIONS:
        kind = combat.get("type", "active")
        if kind == "active":
            combat = dict({"type": "active", "damage_type": "physical", "aoe": False}, **combat)
        techs[rid] = {"name": name, "description": desc, "discipline": disc, "rank": rank, "type": kind,
                      "source": "fusion", "requires": [], "learn": ex("rune_circuit" if method == "braid" else "tactics", 72),
                      "hidden": L("Its parts still answer each other: +8% critical chance.",
                                  "Части ещё отвечают друг другу: +8% к шансу крита."),
                      "adapted": {"effect": {"crit_bonus": 0.08}},
                      "evolve": {"condition": "floor >= 70", "name": name, "effect": {"aoe": True}},
                      "unique": {"condition": "cycle >= 2"}, "combat": combat, "compatible": [], "incompatible": [],
                      "tier": 3}
        FUSIONS[f"f_{rid}"] = dict({"parts": parts, "result": rid, "method": method, "hidden": method != "braid",
                                    "hint": L(f"{', '.join(techs[p]['name']['en'] for p in parts)}.",
                                              f"{', '.join(techs[p]['name']['ru'] for p in parts)}.")}, **extra)
    for f in FUSIONS.values():
        f["min_stage"] = METHOD_STAGE[f["method"]]
    for fid, f in FUSIONS.items():
        for part in f["parts"]:
            techs[part].setdefault("branches", []).append(fid)
        f["minigame"] = techs[f["result"]]["learn"]
    write("abilities/disciplines.json", {"disciplines": discs})
    write("abilities/techniques.json", {"techniques": techs})
    write("abilities/fusions.json", {"fusions": FUSIONS})
    methods = {}
    for f in FUSIONS.values():
        methods[f["method"]] = methods.get(f["method"], 0) + 1
    print(len(discs), "disciplines,", len(TECHNIQUES), "taught/found techniques,", len(techs) - len(TECHNIQUES),
          "fusion results (incl. 10 Numbers),", len(FUSIONS), "recipes:", methods)


if __name__ == "__main__":
    main()

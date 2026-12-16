"""0.12 content shared by the builders: the ten Stratum Seals, the ten Numbers and the new ways to fuse.

* A **Stratum Seal** hides on every tenth floor, behind a condition the guardian's floor never states
  (build_tower attaches SEAL_SECRETS; build_world adds SEALS to the relics).
* A **Number** is a technique forged from two techniques and a Seal ("seal" fusion). Each Number opens the
  skill tree of other classes: a swordsman with Number I can learn the Mage's spells with skill points.
* Fusion methods: pair (0.11), braid (three techniques), seal (two techniques + a Seal), resonance (two
  related techniques, both adapted, with a master's trust), echo (a technique you knew in an
  earlier cycle + one you know now).
"""
from common import L

ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]

# floor -> (secret type, extra params, hint shown by the floor's own text nowhere: masters and rumours give it)
SEAL_SECRETS = {
    10: ("quick", {"seconds": 100}),
    20: ("no_potion", {}),
    30: ("spared", {}),
    40: ("quick", {"seconds": 140}),
    50: ("spared", {}),
    60: ("no_potion", {}),
    70: ("few_hits", {"max_hits": 4}),
    80: ("spared", {}),
    90: ("few_hits", {"max_hits": 5}),
    100: ("no_potion", {}),
}

_SEAL_NAMES = [
    (L("Seal of the Count", "Печать Счёта"), L("The Gatekeeper counts every second you take. Be quick.",
                                              "Привратник считает каждую секунду. Будь быстрым.")),
    (L("Seal of the Graft", "Печать Привоя"), L("The Pruner respects those who heal by themselves.",
                                               "Обрезчик уважает тех, кто лечится сам.")),
    (L("Seal of the Tide", "Печать Прилива"), L("Nobody ever silenced the bell with a blade.",
                                               "Колокол ещё никто не заставил замолчать клинком.")),
    (L("Seal of the Stopped Hour", "Печать Остановленного часа"), L("The Choir stops time. Do not give it time.",
                                                                  "Хор останавливает время. Не давай ему времени.")),
    (L("Seal of the Kiln", "Печать Печи"), L("The Kiln Saint gives his seal to those who do not burn him.",
                                            "Святой Печи отдаёт печать тем, кто его не сжёг.")),
    (L("Seal of the Name", "Печать Имени"), L("The Wind takes from those who drink. Fight it dry.",
                                             "Ветер отнимает у пьющих. Бейся без зелий.")),
    (L("Seal of the Blank Page", "Печать Чистого листа"), L("The Censor erases every blow it lands. Let it land few.",
                                                           "Цензор стирает каждый удар, что попадёт. Пусть попадёт мало.")),
    (L("Seal of the Mirror", "Печать Зеркала"), L("A reflection cannot be killed. It can be answered.",
                                                 "Отражение нельзя убить. Ему можно ответить.")),
    (L("Seal of Sorrow", "Печать Скорби"), L("Sorrow strikes the careless. Be careful.",
                                            "Скорбь бьёт неосторожных. Будь осторожен.")),
    (L("Seal of the Knot", "Печать Узла"), L("The Knot was tied by someone who drank. Untie it without.",
                                            "Узел завязал тот, кто пил. Развяжи его без зелий.")),
]

SEALS = {
    f"seal_{i + 1}": {
        "name": name, "rarity": "unique" if i < 9 else "ancient",
        "description": L(f"Kept by the guardian of floor {10 * (i + 1)}. The catalyst of Number {ROMAN[i]}. +2 to all attributes.",
                         f"Хранится у стража {10 * (i + 1)}-го этажа. Катализатор Числа {ROMAN[i]}. +2 ко всем характеристикам."),
        "stats": {"ALL_ATTR": 2}, "effects": [], "carry": False, "auto": False, "hint": hint,
        "source": f"floor {10 * (i + 1)}",
    }
    for i, (name, hint) in enumerate(_SEAL_NAMES)
}

# ------------------------------------------------------------------ the Numbers
# (parts, borrowed classes, name, description, combat)
NUMBERS = [
    (["iron_line", "kiln_spark"], ["Mage"], L("Number I: The Spark in the Blade", "Число I: Искра в клинке"),
     L("A sword cut that leaves a firebolt in the air. Opens the Mage's arts to you.",
       "Разрез мечом, после которого в воздухе остаётся огненный снаряд. Открывает тебе искусство Мага."),
     {"cost": 24, "cooldown": 4.0, "damage_multiplier": 2.6, "damage_type": "fire", "status": "burn", "range": 420}),
    (["root_stance", "glass_heart"], ["Knight", "Paladin"], L("Number II: The Oath Without a Lord", "Число II: Клятва без господина"),
     L("You swear to no one and stand anyway. A shield-blow that heals you. Opens the Knight's and the Paladin's arts.",
       "Ты никому не клянёшься и всё равно стоишь. Удар щитом, который лечит тебя. Открывает искусство Рыцаря и Паладина."),
     {"cost": 22, "cooldown": 5.0, "damage_multiplier": 2.0, "damage_type": "holy", "stagger": 0.8}),
    (["knife_between_breaths", "quiet_step"], ["Assassin"], L("Number III: The Second Shadow", "Число III: Вторая тень"),
     L("Your shadow strikes a heartbeat after you do. Opens the Assassin's arts.",
       "Твоя тень бьёт на удар сердца позже тебя. Открывает искусство Убийцы."),
     {"cost": 18, "cooldown": 3.0, "damage_multiplier": 2.4, "crit_bonus": 0.25, "damage_type": "shadow"}),
    (["tide_of_blood", "rewound_wound"], ["Necromancer"], L("Number IV: The Debt of the Dead", "Число IV: Долг мёртвых"),
     L("The dead pay what they owe in blood. Opens the Necromancer's arts.",
       "Мёртвые платят долг кровью. Открывает искусство Некроманта."),
     {"cost": 26, "cooldown": 6.0, "damage_multiplier": 2.5, "damage_type": "shadow", "status": "shadow_blight", "aoe": True}),
    (["grafted_ward", "bell_hum"], ["Summoner"], L("Number V: The Called Name", "Число V: Названное имя"),
     L("Say a name the Tower knows and something answers. Opens the Summoner's arts.",
       "Произнеси имя, которое знает Башня, и что-то отзовётся. Открывает искусство Призывателя."),
     {"cost": 28, "cooldown": 7.0, "damage_multiplier": 2.2, "damage_type": "lightning", "aoe": True, "stagger": 0.5}),
    (["kite_cut", "read_the_field"], ["Ranger"], L("Number VI: The Far Thread", "Число VI: Дальняя нить"),
     L("A thread from your hand to anything you can see. Opens the Ranger's arts.",
       "Нить из твоей руки ко всему, что видишь. Открывает искусство Следопыта."),
     {"cost": 20, "cooldown": 3.5, "damage_multiplier": 2.3, "range": 560, "crit_bonus": 0.15}),
    (["three_count_cut", "red_edge"], ["Warrior", "Berserker"], L("Number VII: The Unbroken Count", "Число VII: Непрерванный счёт"),
     L("You keep counting while you bleed. Opens the Warrior's and the Berserker's arts.",
       "Ты продолжаешь считать, пока истекаешь кровью. Открывает искусство Воина и Берсерка."),
     {"cost": 24, "cooldown": 4.5, "damage_multiplier": 3.0, "execute_bonus": 0.3, "stagger": 0.6}),
    (["current_blade", "arc_lattice"], ["Spellblade"], L("Number VIII: The Edge That Speaks", "Число VIII: Говорящее лезвие"),
     L("Every cut finishes a spell. Opens the Spellblade's arts.",
       "Каждый разрез завершает заклинание. Открывает искусство Клинка чар."),
     {"cost": 26, "cooldown": 4.0, "damage_multiplier": 2.7, "damage_type": "lightning", "aoe": True}),
    (["door_in_the_air", "knife_between_breaths"], ["Shadow Hunter"], L("Number IX: The Unseen Hunt", "Число IX: Невидимая охота"),
     L("You are where the map has no one. Opens the Shadow Hunter's arts.",
       "Ты там, где на карте никого нет. Открывает искусство Теневого охотника."),
     {"cost": 22, "cooldown": 4.0, "damage_multiplier": 2.6, "damage_type": "shadow", "crit_bonus": 0.3, "range": 380}),
    (["stopped_second", "unwritten_minute"], ["Arcane Sovereign"], L("Number X: The Unwritten Crown", "Число X: Ненаписанная корона"),
     L("The last Number. Time stops for everyone but you. Opens the Arcane Sovereign's arts. Needs the nine other Numbers.",
       "Последнее Число. Время стоит для всех, кроме тебя. Открывает искусство Тайного владыки. Нужны девять других Чисел."),
     {"cost": 40, "cooldown": 12.0, "damage_multiplier": 4.0, "damage_type": "holy", "aoe": True, "stagger": 1.0}),
]

# minigame of each seal fusion (every Number is forged differently)
NUMBER_EXERCISE = [("sword_rhythm", "feint"), ("energy_hold", "heat"), ("reaction_dodge", "shadow"),
                   ("meditation", "twofold"), ("rune_circuit", "growth"), ("sword_rhythm", "mirror"),
                   ("tactics", None), ("rune_circuit", "unstable"), ("reaction_dodge", "shadow"), ("tactics", "siege")]

# ------------------------------------------------------------------ braid, resonance and echo results
# (id, method, parts, name, description, discipline, rank, combat, extra recipe fields)
EXTRA_FUSIONS = [
    ("braid_tempest", "braid", ["kiln_spark", "arc_lattice", "kite_cut"],
     L("Braided Tempest", "Сплетённая буря"),
     L("Fire, lightning and wind braided into one throw.", "Огонь, молния и ветер, сплетённые в один бросок."),
     "storm", "A", {"cost": 34, "cooldown": 8.0, "damage_multiplier": 3.0, "damage_type": "lightning", "aoe": True,
                    "status": "burn", "range": 460}, {}),
    ("braid_still_water", "braid", ["steady_breath", "river_palm", "salt_seal"],
     L("Still Water", "Стоячая вода"),
     L("Three of Odran's and Hollin's lessons at once: you stop bleeding while you breathe. +8 VIT, +6 WIS.",
       "Три урока Одрана и Холлина разом: пока дышишь, кровь не идёт. +8 ЖИВ, +6 МУД."),
     "flow", "A", {"type": "passive", "stats": {"VIT": 8, "WIS": 6}}, {}),
    ("braid_three_hours", "braid", ["false_hour", "unwritten_minute", "quiet_step"],
     L("Three Hours", "Три часа"),
     L("Past, false and unwritten: the blow lands in all three.", "Прошлый, ложный и ненаписанный: удар приходит во все три."),
     "hour", "S", {"cost": 30, "cooldown": 7.0, "damage_multiplier": 3.2, "damage_type": "shadow", "crit_bonus": 0.2}, {}),
    ("braid_root_and_iron", "braid", ["root_stance", "iron_line", "grafted_ward"],
     L("Root and Iron", "Корень и железо"),
     L("You do not move. They break on you. +10 defence, +6 STR.", "Ты не двигаешься. Они ломаются об тебя. +10 к защите, +6 СИЛ."),
     "ward", "A", {"type": "passive", "stats": {"DEFENSE": 10, "STR": 6}}, {}),
    ("resonance_blade", "resonance", ["iron_line", "three_count_cut"],
     L("Resonant Line", "Резонирующая линия"),
     L("Two blade lessons ring at the same pitch. Brannoch has to trust you.",
       "Два урока клинка звучат в одном тоне. Браннох должен тебе доверять."),
     "blade", "A", {"cost": 20, "cooldown": 3.0, "damage_multiplier": 2.8, "stagger": 0.7}, {"requires": "rel:brannoch.trust >= 30"}),
    ("resonance_ember", "resonance", ["kiln_spark", "slow_fire"],
     L("Ember Choir", "Хор углей"),
     L("Saelis's spark and Aurel's slow fire burn as one. Aurel has to trust you.",
       "Искра Саэлис и медленный огонь Аурела горят как один. Аурел должен тебе доверять."),
     "ember", "A", {"cost": 26, "cooldown": 5.0, "damage_multiplier": 2.6, "damage_type": "fire", "aoe": True,
                    "status": "burn"}, {"requires": "rel:aurel.trust >= 30"}),
    ("resonance_veil", "resonance", ["knife_between_breaths", "vanishing_line"],
     L("Veil Resonance", "Резонанс пелены"),
     L("Dara's two cuts become one you do not see. Dara has to trust you.",
       "Два разреза Дары становятся одним, которого не видно. Дара должна тебе доверять."),
     "veil", "A", {"cost": 18, "cooldown": 2.5, "damage_multiplier": 2.5, "damage_type": "shadow", "crit_bonus": 0.3},
     {"requires": "rel:dara.trust >= 30"}),
    ("echo_returning_cut", "echo", ["iron_line", "rewound_wound"],
     L("Returning Cut", "Возвращённый разрез"),
     L("A cut you made in another life lands again. Only for a hero who knew Rewound Wound in an earlier cycle.",
       "Разрез, сделанный в другой жизни, приходит снова. Только для героя, знавшего Перемотанную рану в прошлом цикле."),
     "hour", "S", {"cost": 24, "cooldown": 5.0, "damage_multiplier": 3.4, "execute_bonus": 0.25},
     {"requires": "cycle >= 2", "echo": "rewound_wound"}),
    ("echo_bell_memory", "echo", ["bell_hum", "steady_breath"],
     L("Bell Memory", "Память колокола"),
     L("You hear the bell before it rings. Only for a hero who knew Bell Hum in an earlier cycle. +10 WIS, +5 AGI.",
       "Слышишь колокол раньше, чем он звонит. Только для героя, знавшего Гул колокола в прошлом цикле. +10 МУД, +5 ЛОВ."),
     "hour", "A", {"type": "passive", "stats": {"WIS": 10, "AGI": 5}}, {"requires": "cycle >= 2", "echo": "bell_hum"}),
]

METHOD_STAGE = {"pair": 4, "braid": 5, "seal": 5, "resonance": 6, "echo": 4}

# hidden property of each extra fusion result: (en, ru, effect applied at stage 7)
EXTRA_HIDDEN = {
    "braid_tempest": (L("The three elements keep spinning after the throw: the burn spreads to everyone hit.",
                        "Три стихии крутятся и после броска: ожог переходит на всех задетых."), {"aoe": True}),
    "braid_still_water": (L("Water that does not move cannot be stirred: +6 to all resistances.",
                            "Неподвижную воду не взбаламутить: +6 ко всем сопротивлениям."), {"stats": {"RESIST_ALL": 6}}),
    "braid_three_hours": (L("One of the three hours is always the last one: finishes enemies below 25% health.",
                            "Один из трёх часов всегда последний: добивает врагов, у которых меньше 25% здоровья."),
                          {"execute_bonus": 0.25}),
    "braid_root_and_iron": (L("Roots grow through the iron: +4 VIT, +4 STR more.",
                              "Корни прорастают сквозь железо: ещё +4 ЖИВ и +4 СИЛ."), {"stats": {"VIT": 4, "STR": 4}}),
    "resonance_blade": (L("The second line rings after the first: the target staggers longer.",
                          "Вторая линия звенит после первой: цель дольше теряет равновесие."), {"stagger": 0.5}),
    "resonance_ember": (L("Two fires find the gaps in armour: +12% critical chance.",
                          "Два огня находят щели в доспехе: +12% к шансу крита."), {"crit_bonus": 0.12}),
    "resonance_veil": (L("A cut nobody sees cannot be parried: +15% critical chance.",
                         "Разрез, которого никто не видит, не отбить: +15% к шансу крита."), {"crit_bonus": 0.15}),
    "echo_returning_cut": (L("The other life's cut already knew where the wound was: finishes enemies below 30%.",
                             "Разрез из другой жизни уже знал, где рана: добивает врагов, у которых меньше 30%."),
                           {"execute_bonus": 0.3}),
    "echo_bell_memory": (L("You remember which blow came next: +6 AGI.",
                           "Ты помнишь, какой удар был следующим: +6 ЛОВ."), {"stats": {"AGI": 6}}),
}

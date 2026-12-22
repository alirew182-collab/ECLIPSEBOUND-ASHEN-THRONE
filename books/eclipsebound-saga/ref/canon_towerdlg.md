# TOWER DIALOGUES & MEMORIES

## ev_dara_rival (npc dara)
dara: Реестр говорит, ты прошёл восемнадцать этажей за девять дней. Так никто не может. Покажи как.
  > Я уже это делал. => rel:dara.rivalry+10, rel:dara.respect+5, mem:dara:boasted -> 
  > Повезло. => rel:dara.trust+5 -> 
  > Уйди с дороги. => rel:dara.rivalry+20 -> 

## ev_ivo_stair (npc ivo)
memory: В последний раз ты видел Иво, когда он кричал на тебя над телом Лиры.
ivo: Я тебя знаю? Ты мне снился. Ты стоял в воде по шею.
  > Лира жива. Она ждёт тебя в столице. Иди домой. => flag:ivo_spared, rel:ivo.trust+15, mem:ivo:told_lira_alive ->  if quest_done:q_lira | rel:lira.trust >= 10
  > Уходи из Культа. => rel:ivo.trust+5 -> 
  > Твой Культ утопит город. => rel:ivo.rivalry+15, faction:cult_of_deep-5 -> 
  > (Отпустить его.) =>  -> 

## ev_ivo_after (npc memory)
memory: Иво ушёл с лестницы. Знак Культа он вырезал на ступени — и перечеркнул.
memory: Иво ушёл с лестницы. Вода там, где он сидел, совсем неподвижна.

## ev_bell_after (npc memory)
memory: Вода лежит ровно. Впервые за сто циклов на тридцатом этаже никто не утонул.
memory: Нота колокола ещё долго стоит в ушах.

## ev_hask (npc hask)
hask: Одиннадцать лет. Никто меня не сдвинул. И ты не сдвинешь.
  > Мне не нужна твоя скала. Мне нужна лестница за ней. => rel:hask.respect+5 -> 
  > Тогда пройду сквозь тебя. => rel:hask.rivalry+10 -> 

## ev_index (npc memory)
memory: Указатель открывается на твоём имени. Оно здесь девяносто девять раз, каждый раз другим почерком.
memory: Рядом с каждой записью — этаж, где ты умер. Десятый, тридцатый, сороковой, шестьдесят третий, шестьдесят третий, шестьдесят третий...
memory: Под последней записью, аккуратным почерком: «Окончен у ворот. К. В.»
  > Читать дальше. => flag:index_read, ancient_truth_add_15, knowledge_add_10 -> ev_index_2
  > Закрыть книгу. => forgotten_memories_add_5 -> 

## ev_index_2 (npc memory)
memory: Более старые имена. Ашар — триста сорок раз. Мерел. Аурел. Женское имя, зачёркнутое и написанное поверх: Скорбь.
memory: Каждый якорь. Башня держит печать на Ашроне людьми, по одному.
  > Запомнить всё. => mem:vey:read_index -> 

## ev_index_after (npc memory)
memory: Теперь ты знаешь, кто написал «К. В.»
memory: Ты оставляешь Указатель закрытым. Есть вещи, к которым ты не готов.

## ev_loom_after (npc memory)
memory: Стан остановился. Внизу Оракул ждёт, как ты хочешь, чтобы это кончилось.
memory: Узел держит. Ты дошёл до вершины, а Башня всё ещё вращается. Оракул ждёт внизу.

## mem_005 (npc memory)
memory: На Первой площадке, в прошлый раз, Корвин угостил тебя и сказал своё правило: никогда не верь счёту Привратника.
memory: Когда ты прошёл ворота в прошлый раз, Привратник дважды посчитал тебя как «один». Услышал только ты.
  > Запомнить двойной счёт. => flag:knows_gate_count, knowledge_add_3 -> 

## mem_010 (npc memory)
memory: С десятого этажа Лира поднималась с тобой. Говорила, что ищет Иво. Искала и тебя.

## mem_015 (npc memory)
memory: Старая Тамсин выгнала тебя из рощи метлой. Кто-то срезал серые ветви, и она винила восходящих.

## mem_020 (npc memory)
memory: Ты убил Обрезчика. После этого сад посерел навсегда. Ты не знал, что он болел только потому, что его отравили.

## mem_025 (npc memory)
memory: Иво сказал, что утопленники хранят язык колокола на дне Чёрной воды. Ты спустился за ним, получил удар, и он утонул.
memory: Если бы ты дошёл до него без единого удара...
  > Запомнить: Чёрная вода, без ударов. => flag:knows_bell_tongue, knowledge_add_3 -> 

## mem_030 (npc memory)
memory: Колокол ударил на первой отметке. Слишком рано. Лира была на лестнице. Ты не успел.

## mem_035 (npc memory)
memory: Каин велел отвечать на каждый колокол. Ты отвечал месяц и ничему не научился. Ильзабет над тобой смеялась.

## mem_040 (npc memory)
memory: Тобин Эшгроув погиб на сороковом этаже. Корвин сам снёс тело вниз и плакал, и ты ему верил.
memory: В городском архиве на 37-м этаже в углу стояла статуя. Корвин торопил тебя мимо неё.
  > Запомнить статую на 37-м. => flag:knows_corvin_statue, knowledge_add_3 -> 

## mem_045 (npc memory)
memory: Саэлис не стала тебя учить: у тебя не было ранга. Ты прошёл мимо неё молча.
memory: В келье Аурела на 47-м этаже на стенах были знаки. Тот, кто простоял бы там достаточно долго, прочёл бы их.
  > Запомнить келью Аурела. => flag:knows_aurel_cell, knowledge_add_3 -> 

## mem_050 (npc memory)
memory: Ты сжёг Святого Печи. Стеклодувы разбили все линзы, сделанные для Реестра.

## mem_055 (npc memory)
memory: Дара Квилл победила тебя на верёвочном мосту и смеялась. Ты так и не попросил её учить тебя.

## mem_060 (npc memory)
memory: Безымянный ветер сбросил Юно Вар с островов. Кланы говорили, она искала его имя на катушке.

## mem_065 (npc memory)
memory: Вей посмотрел на тебя и сказал: «Снова». Тогда ты его не понял.

## mem_070 (npc memory)
memory: Цензор вычеркнул твоё имя. Неделю тебя никто в Башне не помнил, даже Корвин. Или он притворялся.

## mem_075 (npc memory)
memory: В Подвале изгнанников ты нашёл письмо Иво. Самого Иво там не было.

## mem_080 (npc memory)
memory: Ты надел корону. Три дня ты правил перевёрнутым королевством. Потом печать пала.

## mem_085 (npc memory)
memory: Стражи спросили, зачем ты поднимаешься. Ты сказал: «Чтобы победить». Тебя отправили вниз, а у ворот ждал Корвин.

## mem_090 (npc memory)
memory: В прошлый раз ты не видел этого этажа.

## mem_095 (npc memory)
memory: Нексус говорит: ни одна из твоих жизней не дошла сюда. Дальше ты ничего не помнишь, потому что ничего ещё не было.

## mem_100 (npc memory)
memory: Вот узел. Ты был им сто циклов. До тебя Ашар был им триста сорок.

## d_master_odran (npc odran)
odran: Выдохни, прежде чем говорить. Вот. Теперь ты слушаешь.
  > Расскажи о себе. => rel:odran.trust+2 -> d_master_odran_story
  > Позже. =>  -> 

## d_master_odran_story (npc odran)
odran: Я остановился здесь сорок лет назад. Каждый, кто спускался, проходил через мои руки. С каждым годом их меньше.
  > Спасибо, что рассказал. => rel:odran.trust+3, mem:odran:told_story -> 

## d_master_brannoch (npc brannoch)
brannoch: Ещё один столб. Встань туда. Не разговаривай.
  > Расскажи о себе. => rel:brannoch.trust+2 -> d_master_brannoch_story
  > Позже. =>  -> 

## d_master_brannoch_story (npc brannoch)
brannoch: Был у меня ученик, разрезал падающий волос. Теперь работает на Реестр. Много улыбается. Мне не нравится, как он улыбается.
  > Спасибо, что рассказал. => rel:brannoch.trust+3, mem:brannoch:told_story -> 

## d_master_tamsin (npc tamsin)
tamsin: Осторожно с корнями. Они осторожны с тобой.
  > Расскажи о себе. => rel:tamsin.trust+2 -> d_master_tamsin_story
  > Позже. =>  -> 

## d_master_tamsin_story (npc tamsin)
tamsin: Первое серое семя пришло с вершины этой Башни. Я снесла его вниз во рту. Мне было девять.
  > Спасибо, что рассказал. => rel:tamsin.trust+3, mem:tamsin:told_story -> 

## d_master_hollin (npc hollin)
hollin: Переправа — восемь серебра. Уроки дороже.
  > Расскажи о себе. => rel:hollin.trust+2 -> d_master_hollin_story
  > Позже. =>  -> 

## d_master_hollin_story (npc hollin)
hollin: Мой сын бьёт в колокол в День прилива. Каждый год я говорю ему не делать этого. Каждый год он делает.
  > Спасибо, что рассказал. => rel:hollin.trust+3, mem:hollin:told_story -> 

## d_master_kain (npc kain)
kain: А. Ученик. Садись, садись. Всё, что я скажу, будет правдой.
  > Расскажи о себе. => rel:kain.trust+2 -> d_master_kain_story
  > Позже. =>  -> 

## d_master_kain_story (npc kain)
kain: Хор тянул одну ноту триста лет. Я тянул её год. За этот год я понял, что люди верят уверенному голосу. Не верь.
  > Спасибо, что рассказал. => rel:kain.trust+3, mem:kain:told_story -> 

## d_master_saelis (npc saelis)
saelis: Ты стоишь в моём свете. И ты в лучшем случае бронза. Докажи обратное или отойди.
  > Расскажи о себе. => rel:saelis.trust+2 -> d_master_saelis_story
  > Позже. =>  -> 

## d_master_saelis_story (npc saelis)
saelis: Мой дед — то, что горит на пятидесятом этаже. Все здесь знают. Никто не говорит.
  > Спасибо, что рассказал. => rel:saelis.trust+3, mem:saelis:told_story -> 

## d_master_aurel (npc aurel)
aurel: Дитя. Ты дал мне остановиться. Сядь у свечи.
  > Расскажи о себе. => rel:aurel.trust+2 -> d_master_aurel_story
  > Позже. =>  -> 

## d_master_aurel_story (npc aurel)
aurel: Я был как ты. Трижды. В третий раз я попросил Башню дать мне что-то стеречь вместо того, чтобы восходить. Она согласилась слишком быстро.
  > Спасибо, что рассказал. => rel:aurel.trust+3, mem:aurel:told_story -> 

## d_master_dara (npc dara)
dara: Смотри-ка, кто поднялся. Урок или реванш?
  > Расскажи о себе. => rel:dara.trust+2 -> d_master_dara_story
  > Позже. =>  -> 

## d_master_dara_story (npc dara)
dara: Я работала на Руку. Ушла. От Руки не уходят, поэтому я прыгнула с острова, и меня поймали Воздушные кланы.
  > Спасибо, что рассказал. => rel:dara.trust+3, mem:dara:told_story -> 

## d_master_vey (npc vey)
vey: Ты прочёл. Своё имя. Большинство не может.
  > Расскажи о себе. => rel:vey.trust+2 -> d_master_vey_story
  > Позже. =>  -> 

## d_master_vey_story (npc vey)
vey: Я один из Десяти. Мы построили Стан, чтобы мир не кончился. Мы не подумали, во что это обойдётся тому, кто держит узел.
  > Спасибо, что рассказал. => rel:vey.trust+3, mem:vey:told_story -> 

## d_master_ysolde (npc ysolde)
ysolde: Этаж 65, приют, восточный угол. Теперь ты на моей карте.
  > Расскажи о себе. => rel:ysolde.trust+2 -> d_master_ysolde_story
  > Позже. =>  -> 

## d_master_ysolde_story (npc ysolde)
ysolde: Этажи с 91-го по 99-й я нарисовала по памяти. Я там никогда не была. Хотела бы знать, чья это память.
  > Спасибо, что рассказал. => rel:ysolde.trust+3, mem:ysolde:told_story -> 

## d_corvin (npc corvin)
corvin: Друг. Реестр тобой гордится. И я тоже.
corvin: Поднимайся осторожно. Кое-кто из нас помнит, чем это кончается.
  > Чем это кончается, Корвин? => rel:corvin.trust+3, mem:corvin:asked_end -> 
  > Я помню ворота. => rel:corvin.rivalry+20, mem:corvin:remembered_gate ->  if flag:index_read

## d_ivo (npc ivo)
ivo: Ты всё ещё поднимаешься. Хорошо. Кто-то же должен.
  > Лира тебя ждёт. => rel:ivo.trust+5 -> 

## d_nadira (npc nadira)
nadira: Чаю? Он ужасный. Другого на этом этаже нет.
  > С радостью. => rel:nadira.trust+3, rel:nadira.affection+3 -> 
  > Некогда. =>  -> 

## d_hask (npc hask)
hask: Это моя скала.
  > Знаю. => rel:hask.respect+2 -> 

## d_mirela (npc mirela)
mirela: Имя, этаж, ранг. Потом говори.
  > Корвин Вейл — Рука Ашара. => faction:registry+5, mem:mirela:corvin_reported ->  if relic:corvin_seal
  > Докладывать нечего. =>  -> 

## r_lira_1 (npc lira)
lira: Ты смотришь на меня так, будто видел, как я умираю. Перестань, это жутко.
lira: ...Если только не расскажешь почему.
  > Я просто рад, что ты здесь. => romance:lira:interest, rel:lira.affection+10 -> 
  > Дурной сон. Забудь. => rel:lira.trust+5 -> 

## r_lira_2 (npc lira)
lira: Елена говорит, ты спустился с десятого этажа со страницей из книги Привратника. Покажешь?
  > Пройдись со мной, и я расскажу весь подъём. => romance:lira:courting, rel:lira.trust+10 -> 
  > Может, позже. =>  -> 

## r_lira_3 (npc lira)
lira: Я в этом не сильна. Я хочу, чтобы ты возвращался. Каждый раз. И чтобы возвращался ко мне.
  > Это будешь ты. => romance:lira:partner ->  if partners == 0
  > У меня есть другая. Я не стану это скрывать. => romance:lira:partner, rel:lira.trust+5 ->  if partners >= 1
  > (Промолчать о других.) => romance:lira:partner:hide ->  if partners >= 1
  > Пока нет. => rel:lira.affection-5 -> 

## r_lira_4 (npc lira)
lira: Тридцатый этаж позади. Я всё думаю: а что, если не ждать конца света?
  > Выходи за меня. Здесь, в столице, при Маркусе. => romance:lira:married, mem:lira:married -> 
  > После Башни. => rel:lira.affection-3 -> 

## r_merchant_elena_1 (npc merchant_elena)
merchant_elena: Ты всё ходишь к моему прилавку и ничего не покупаешь. Я начинаю думать, что дело не в зельях.
  > Дело не в зельях. => romance:merchant_elena:interest, rel:merchant_elena.affection+10 -> 
  > Я сравнивал цены. => rel:merchant_elena.trust+3 -> 

## r_merchant_elena_2 (npc merchant_elena)
merchant_elena: Ужин. У меня. Ничего не приноси, я узнаю, если ты за это заплатил.
  > Я приду. => romance:merchant_elena:courting, rel:merchant_elena.trust+10 -> 
  > Не могу. =>  -> 

## r_merchant_elena_3 (npc merchant_elena)
merchant_elena: Давай честно, я веду книги. Если в твоих есть ещё кто-то, я хочу, чтобы это было записано. Я многое могу принять. Но не ложь.
  > В моих книгах только ты. => romance:merchant_elena:partner ->  if partners == 0
  > У меня есть другая. Я не стану это скрывать. => romance:merchant_elena:partner, rel:merchant_elena.trust+5 ->  if partners >= 1
  > (Промолчать о других.) => romance:merchant_elena:partner:hide ->  if partners >= 1
  > Пока нет. => rel:merchant_elena.affection-5 -> 

## r_merchant_elena_4 (npc merchant_elena)
merchant_elena: Я составила договор. В нём один пункт.
  > Я подпишу. => romance:merchant_elena:married, mem:merchant_elena:married -> 
  > Дай сначала прочитать. =>  -> 

## r_dara_1 (npc dara)
dara: Ты дерёшься как тот, кто делал это раньше. Много раз. Угости меня и соври, где научился.
  > Договорились. => romance:dara:interest, rel:dara.affection+10 -> 
  > Я не пью. => rel:dara.rivalry+5 -> 

## r_dara_2 (npc dara)
dara: Реванш на верёвочном мосту. Проигравший неделю носит змея победителя. Или, знаешь. Что-нибудь другое.
  > Что-нибудь другое. => romance:dara:courting, rel:dara.trust+8 -> 
  > Змея. => rel:dara.respect+3 -> 

## r_dara_3 (npc dara)
dara: Я не ревнивая. Не так устроена. Есть другие — значит, есть. Я просто хочу быть одной из тех, к кому ты возвращаешься.
  > Будешь. => romance:dara:partner ->  if partners == 0
  > У меня есть другая. Я не стану это скрывать. => romance:dara:partner, rel:dara.trust+5 ->  if partners >= 1
  > (Промолчать о других.) => romance:dara:partner:hide ->  if partners >= 1
  > Пока нет. => rel:dara.affection-5 -> 

## r_dara_4 (npc dara)
dara: Свадьбы Воздушных кланов играют в воздухе. Готов?
  > Вяжи верёвку. => romance:dara:married, mem:dara:married -> 
  > Я боюсь высоты. => rel:dara.affection-2 -> 

## r_saelis_1 (npc saelis)
saelis: Твоя схема была чистой. Терпеть этого не могу. Садись, хочу посмотреть ещё раз.
  > Для тебя — ещё раз. => romance:saelis:interest, rel:saelis.affection+10 -> 
  > Я занят. => rel:saelis.respect-2 -> 

## r_saelis_2 (npc saelis)
saelis: Ты его не сжёг. Моего деда. Все остальные хотели.
  > Я хотел знать, кем он был. => romance:saelis:courting, rel:saelis.trust+12 -> 

## r_saelis_3 (npc saelis)
saelis: Я не делюсь печью, записями и своими людьми. Если ты мой, то мой. Скажи прямо.
  > Только твой. => romance:saelis:partner ->  if partners == 0
  > У меня есть другая. Я не стану это скрывать. => romance:saelis:partner, rel:saelis.trust+5 ->  if partners >= 1
  > (Промолчать о других.) => romance:saelis:partner:hide ->  if partners >= 1
  > Пока нет. => rel:saelis.affection-5 -> 

## r_saelis_4 (npc saelis)
saelis: Стеклодувы женятся, выдувая одно стекло вдвоём. Если треснет — идея была плохая.
  > Не треснет. => romance:saelis:married, mem:saelis:married -> 
  > Пока нет. =>  -> 

## r_nadira_1 (npc nadira)
nadira: Садись. Чай ужасный, компания хорошая. Хорошая компания — это я.
  > Это видно. => romance:nadira:interest, rel:nadira.affection+10 -> 
  > Только чай. => rel:nadira.trust+3 -> 

## r_nadira_2 (npc nadira)
nadira: Пятьдесят этажей. Отпразднуем. Я берегла бутылку для кого-нибудь не скучного.
  > Почту за честь. => romance:nadira:courting, rel:nadira.trust+8 -> 

## r_nadira_3 (npc nadira)
nadira: В пустыне шатёр вмещает всех, кому нужно. Я не прошу, чтобы ты был только моим. Я прошу войти с холода.
  > Я вхожу. => romance:nadira:partner ->  if partners == 0
  > У меня есть другая. Я не стану это скрывать. => romance:nadira:partner, rel:nadira.trust+5 ->  if partners >= 1
  > (Промолчать о других.) => romance:nadira:partner:hide ->  if partners >= 1
  > Пока нет. => rel:nadira.affection-5 -> 

## r_nadira_4 (npc nadira)
nadira: Восемьдесят пятый этаж. Я говорила, что открою здесь чайную. Хочу твоё имя на вывеске рядом со своим.
  > Пиши. => romance:nadira:married, mem:nadira:married -> 
  > Пока нет. =>  -> 
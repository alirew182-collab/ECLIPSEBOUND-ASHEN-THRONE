# MAIN STORY DIALOGUES

## d_intro_marcus (npc elder_marcus)
elder_marcus: {player_name}. С возвращением, охотник.
elder_marcus: Три дня назад мы похоронили тебя у ворот. Сегодня утром ты вошёл в город сам. Ты — Возвращённый.
elder_marcus: Возвращённые приходят, только когда печать на Пепельном Короле слабеет. Если она падёт, пепел поглотит город. Поможешь?
  > Я готов. Расскажи, что делать. => quest_progress:talk:elder_marcus, trust_add_5, moral_alignment_add_5 -> d_intro_marcus_2
  > Я не помню, как здесь оказался. => quest_progress:talk:elder_marcus -> d_intro_marcus_3
  > Мне не нужна твоя помощь. => quest_progress:talk:elder_marcus -> d_intro_marcus_4

## d_intro_marcus_2 (npc elder_marcus)
elder_marcus: Печать держат два Сердца. Культ Глубины украл их и отдал своим стражам.
elder_marcus: Сердце Глубин — в Затонувших руинах, за Пепельным лесом. Сердце Горна — на Железных пиках.
elder_marcus: Принеси оба в Чёрный замок. Начни с лесной дороги: её держат гоблины. Карта (M) покажет, какие пути открыты.
  > Я пойду. => give_quest:q_forest, flag:goal_known -> 
  > А что за Башня Испытаний? =>  -> d_intro_marcus_tower

## d_intro_marcus_tower (npc elder_marcus)
elder_marcus: Башня хранит память всех, кто в ней пал. И твою тоже — из прошлых жизней.
elder_marcus: Каждый пятый этаж возвращает одно воспоминание. Поднимайся, когда окрепнешь. Это не дорога к Сердцам.
  > Я пойду. => give_quest:q_forest, flag:goal_known -> 

## d_intro_marcus_3 (npc elder_marcus)
elder_marcus: Возвращённые всегда забывают. То, что ты потерял, хранится в Башне Испытаний, этаж за этажом.
elder_marcus [knowledge >= 5]: Я видел такое только в старых хрониках. Возрождённые...
elder_marcus: Никому не говори. Рука Ашара охотится за такими, как ты.
  > Кто такие Возрождённые? =>  -> d_intro_marcus_3b if knowledge >= 5
  > Я просто хочу знать правду. => knowledge_add_5 -> d_intro_marcus_2

## d_intro_marcus_3b (npc elder_marcus)
elder_marcus: Охотники, которые умерли и вернулись с памятью о другой жизни.
elder_marcus: Хроники говорят, что они возвращаются всякий раз, когда печать слабеет.
  > Я — один из них? => knowledge_add_10, trust_add_10, flag:marcus_secret_told -> d_intro_marcus_2
  > Звучит как сказка. =>  -> d_intro_marcus_2

## d_intro_marcus_4 (npc elder_marcus)
elder_marcus: Гордыня убила охотников и получше тебя. Но городу нужен каждый клинок.
  > Ладно, помогу. => trust_add_5 -> d_intro_marcus_2
  > Я ухожу. => betrayal_add_5, world_corruption_add_5, moral_alignment_add_-5, give_quest:q_forest, flag:goal_known -> 

## d_marcus_repeat (npc elder_marcus)
elder_marcus: Печать слабеет с каждым днём, {player_name}. Не останавливайся.
  > Напомни, что мне делать. =>  -> d_marcus_plan
  > Расскажи о Затмении. => knowledge_add_3, flag:marcus_lore_1 ->  if !flag:marcus_lore_1
  > Прощай. =>  -> 

## d_marcus_plan (npc elder_marcus)
elder_marcus: Печать держат два Сердца. Культ Глубины украл их и отдал своим стражам.
elder_marcus: Сердце Глубин — в Затонувших руинах, за Пепельным лесом. Сердце Горна — на Железных пиках.
elder_marcus: Принеси оба в Чёрный замок. Начни с лесной дороги: её держат гоблины. Карта (M) покажет, какие пути открыты.
  > Прощай. =>  -> 

## d_elena (npc merchant_elena)
merchant_elena: Лучшие товары в столице. Зелья, сталь, руны — были бы монеты.
  > Покажи товары. => open_shop -> 
  > Не сейчас. =>  -> 

## d_lira_brother (npc lira)
lira: Ты тот самый Возрождённый? Значит, ты ходил там, где ходят мёртвые.
lira: Мой брат пошёл за Культом Глубины в Башню Испытаний и не вернулся. Помоги мне его найти.
  > Я помогу тебе. => lira_trust_add_15, moral_alignment_add_10, give_quest:q_lira -> 
  > Это слишком опасно. Возвращайся домой. => lira_trust_add_-10 -> 
  > Запретная магия может вернуть его... => flag:lira_forbidden_known, world_corruption_add_10, moral_alignment_add_-10, give_quest:q_lira ->  if knowledge >= 20

## d_lira_repeat (npc lira)
lira: Он поднялся выше пятого этажа. Если доберёшься туда, найдёшь то, что от него осталось.
  > Я продолжу. =>  -> 

## d_nexus_void (npc nexus)
nexus: Ты уже ходил по этой воде. Девяносто девять раз, а может, больше.
nexus [forgotten_memories >= 10]: Твои воспоминания просачиваются обратно. Я их вижу.
  > Мне снится Башня. => forgotten_memories_add_10, flag:nexus_met -> 
  > Ты ведь не человек? => flag:nexus_reveal, knowledge_add_10, ancient_truth_add_10 ->  if knowledge >= 40
  > Отстань от меня. => flag:nexus_met -> 

## d_nexus_repeat (npc nexus)
nexus: Цикл — это колесо. Ты — гвоздь, что держит его.
  > Покажи больше. => forgotten_memories_add_10, ancient_truth_add_5, flag:nexus_vision ->  if !flag:nexus_vision
  > Прощай. =>  -> 

## d_oracle_final (npc oracle)
oracle: Итак, ты снова поднялся, {player_name}. Как и всегда.
oracle: Каждый цикл заканчивается здесь. Печать, пепельный король и выбор.
oracle [endings_seen >= 6]: Ты стоял здесь шесть раз и помнишь каждый конец. Есть ещё одна дверь.
  > Я хочу укрепить печать. => end_good_unlock, moral_alignment_add_10, trust_add_10 -> 
  > Верну Сердца стихиям. Пусть никто не правит. => end_neutral_unlock, knowledge_add_5 -> 
  > Я ничего не выбираю. => end_bad_unlock, flag:oracle_refused, betrayal_add_30, moral_alignment_add_-20 -> 
  > Пусть мир сгорит. => end_worst_unlock, world_corruption_add_45, moral_alignment_add_-40 -> 
  > Дай мне всё забыть. Я хочу обычной жизни. => end_false_unlock, forgotten_memories_add_-20 -> 
  > Сначала выжгу Культ Глубины из каждого города. => end_eradicated_unlock, hidden_reputation_add_10 ->  if quest_done:q_cult
  > Отдам Сердца Лире. В ней кровь Первой Охотницы. => end_secret_lira_unlock, lira_trust_add_10 ->  if quest_done:q_lira
  > Я хочу разорвать цикл. => end_true_unlock, flag:oracle_truth_told, knowledge_add_10 ->  if endings_seen >= 6 & flag:loom_unknotted

## d_oracle_repeat (npc oracle)
oracle: Пепельный король ждёт за вратами. Твой выбор сделан.
  > Я хочу выбрать заново. =>  -> d_oracle_final
  > Я готов. =>  -> 
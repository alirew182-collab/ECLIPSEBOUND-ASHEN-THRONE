"""One-off data migration for 0.11.0: a clearer main story.

What it changes in data/*.json (run once; it is idempotent):

* the hero's goal is stated by Marcus: two Hearts hold the seal, bring both to the Black Castle;
* regions open in story order (no more walking into the level-20 desert at level 1);
* two NPCs go (Kain, the tower keeper; the tower gets its own gate in the capital);
* Lira's brother is in the Tower of Trials, so the tower has a reason to be climbed;
* the Oracle offers six endings as explicit choices; the true ending opens after all six.

Kept for the record of how the 0.11 data was produced. ``python tools/story_rework_0110.py``
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ["en", "ru", "kk", "de", "fr", "es", "pt", "it", "pl", "tr", "zh", "ja", "ko", "ar"]


def L(*texts):
    assert len(texts) == len(LANGS), texts[0]
    return dict(zip(LANGS, texts, strict=True))


def load(name):
    with open(os.path.join(ROOT, "data", f"{name}.json"), encoding="utf-8") as fh:
        return json.load(fh)


def dump(name, data):
    with open(os.path.join(ROOT, "data", f"{name}.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
        fh.write("\n")


# ---------------------------------------------------------------- texts
QUEST_DESC = {
    "q_intro": L(
        "You woke at the city gate three days after your death. Elder Marcus is waiting in the square.",
        "Вы очнулись у городских ворот через три дня после своей смерти. Старейшина Маркус ждёт на площади.",
        "Сіз өліп, үш күннен кейін қала қақпасының алдында ояндыңыз. Ақсақал Маркус алаңда күтіп тұр.",
        "Drei Tage nach deinem Tod bist du am Stadttor erwacht. Ältester Marcus wartet auf dem Platz.",
        "Vous vous êtes réveillé aux portes de la ville trois jours après votre mort. L'Ancien Marcus vous attend sur la place.",
        "Despertaste a las puertas de la ciudad tres días después de tu muerte. El anciano Marcus te espera en la plaza.",
        "Você acordou no portão da cidade três dias depois de morrer. O ancião Marcus espera na praça.",
        "Ti sei risvegliato alla porta della città tre giorni dopo la tua morte. L'Anziano Marcus ti aspetta in piazza.",
        "Obudziłeś się przy bramie miasta trzy dni po swojej śmierci. Starszy Marcus czeka na placu.",
        "Ölümünden üç gün sonra şehir kapısında uyandın. Yaşlı Marcus meydanda bekliyor.",
        "你在死后第三天于城门口醒来。马库斯长老正在广场等你。",
        "死から三日後、あなたは城門の前で目を覚ました。長老マーカスが広場で待っている。",
        "죽은 지 사흘 만에 당신은 성문 앞에서 깨어났다. 마커스 장로가 광장에서 기다리고 있다.",
        "استيقظتَ عند بوابة المدينة بعد ثلاثة أيام من موتك. الشيخ ماركوس ينتظرك في الساحة."),
    "q_forest": L(
        "The only road to the Sunken Ruins runs through the Ashen Forest, and goblin raiders hold it. Clear them out.",
        "Единственная дорога к Затонувшим руинам идёт через Пепельный лес, и её держат гоблины-налётчики. Прогоните их.",
        "Суға батқан қирандыларға апаратын жалғыз жол Күлді орман арқылы өтеді, оны гоблин тонаушылар ұстап тұр. Оларды қуып шығыңыз.",
        "Der einzige Weg zu den Versunkenen Ruinen führt durch den Aschenwald, und Goblin-Plünderer halten ihn. Vertreibe sie.",
        "La seule route vers les Ruines Englouties traverse la Forêt des Cendres, et des pillards gobelins la tiennent. Chassez-les.",
        "El único camino a las Ruinas Sumergidas cruza el Bosque de Ceniza, y lo controlan saqueadores goblin. Expúlsalos.",
        "A única estrada para as Ruínas Submersas atravessa a Floresta das Cinzas, e saqueadores goblins a dominam. Expulse-os.",
        "L'unica strada per le Rovine Sommerse attraversa la Foresta di Cenere, e la tengono predoni goblin. Scacciali.",
        "Jedyna droga do Zatopionych Ruin prowadzi przez Popielny Las, a trzymają ją gobliny rabusie. Przegoń je.",
        "Batık Harabeler'e giden tek yol Kül Ormanı'ndan geçiyor ve goblin yağmacılar onu tutuyor. Onları temizle.",
        "通往沉没遗迹的唯一道路穿过灰烬森林，而哥布林劫掠者占据了它。把它们清除掉。",
        "沈んだ遺跡へ続く唯一の道は灰の森を抜けており、ゴブリンの略奪者が塞いでいる。追い払え。",
        "가라앉은 폐허로 가는 유일한 길은 잿빛 숲을 지나는데, 고블린 약탈자들이 길을 막고 있다. 몰아내라.",
        "الطريق الوحيد إلى الأطلال الغارقة يمر عبر غابة الرماد، ويسيطر عليه غيلان ناهبون. اطردهم."),
    "q_ruins": L(
        "The Heart of the Deep, the first half of the seal, lies in the drowned city beyond the forest.",
        "Сердце Глубин, первая половина печати, лежит в затонувшем городе за лесом.",
        "Мөрдің бірінші жартысы — Тереңдік жүрегі орманның арғы жағындағы су басқан қалада жатыр.",
        "Das Herz der Tiefe, die erste Hälfte des Siegels, liegt in der versunkenen Stadt hinter dem Wald.",
        "Le Cœur des Profondeurs, première moitié du sceau, repose dans la cité noyée au-delà de la forêt.",
        "El Corazón de lo Profundo, la primera mitad del sello, yace en la ciudad ahogada más allá del bosque.",
        "O Coração das Profundezas, a primeira metade do selo, está na cidade afogada além da floresta.",
        "Il Cuore dell'Abisso, la prima metà del sigillo, giace nella città sommersa oltre la foresta.",
        "Serce Głębin, pierwsza połowa pieczęci, leży w zatopionym mieście za lasem.",
        "Mührün ilk yarısı olan Derinliğin Kalbi, ormanın ötesindeki batık şehirde.",
        "封印的前一半——深渊之心，沉睡在森林彼端的水没之城中。",
        "封印の片割れ「深淵の心臓」は、森の向こうの水没した都にある。",
        "봉인의 첫 번째 반쪽인 심연의 심장은 숲 너머 물에 잠긴 도시에 있다.",
        "قلب الأعماق، النصف الأول من الختم، يرقد في المدينة الغارقة خلف الغابة."),
    "q_warden": L(
        "The Drowned Warden guards the Heart of the Deep. Defeat it and take the Heart.",
        "Утонувший Страж охраняет Сердце Глубин. Победите его и заберите Сердце.",
        "Суға батқан күзетші Тереңдік жүрегін қорғайды. Оны жеңіп, Жүректі алыңыз.",
        "Der Ertrunkene Wächter bewacht das Herz der Tiefe. Besiege ihn und nimm das Herz.",
        "Le Gardien Noyé protège le Cœur des Profondeurs. Vainquez-le et prenez le Cœur.",
        "El Guardián Ahogado protege el Corazón de lo Profundo. Derrótalo y toma el Corazón.",
        "O Guardião Afogado protege o Coração das Profundezas. Derrote-o e pegue o Coração.",
        "Il Guardiano Annegato custodisce il Cuore dell'Abisso. Sconfiggilo e prendi il Cuore.",
        "Utopiony Strażnik strzeże Serca Głębin. Pokonaj go i zabierz Serce.",
        "Boğulmuş Muhafız Derinliğin Kalbi'ni koruyor. Onu yen ve Kalbi al.",
        "溺亡守卫守护着深渊之心。击败它，夺回心脏。",
        "溺れし番人が深淵の心臓を守っている。倒して心臓を手に入れろ。",
        "익사한 수문장이 심연의 심장을 지키고 있다. 쓰러뜨리고 심장을 손에 넣어라.",
        "الحارس الغريق يحرس قلب الأعماق. اهزمه وخذ القلب."),
    "q_desert": L(
        "The second Heart, the Heart of the Forge, is in the Iron Peaks. Cross the Scar Desert to reach them.",
        "Второе Сердце, Сердце Горна, находится на Железных пиках. Пересеките Пустыню Шрама, чтобы добраться до них.",
        "Екінші Жүрек — Ұста жүрегі Темір шыңдарда. Оларға жету үшін Тыртық шөлінен өтіңіз.",
        "Das zweite Herz, das Herz der Schmiede, liegt in den Eisengipfeln. Durchquere die Narbenwüste, um sie zu erreichen.",
        "Le second Cœur, le Cœur de la Forge, se trouve aux Pics de Fer. Traversez le Désert de la Cicatrice pour les atteindre.",
        "El segundo Corazón, el Corazón de la Forja, está en los Picos de Hierro. Cruza el Desierto de la Cicatriz para llegar.",
        "O segundo Coração, o Coração da Forja, está nos Picos de Ferro. Atravesse o Deserto da Cicatriz para chegar lá.",
        "Il secondo Cuore, il Cuore della Forgia, è nei Picchi di Ferro. Attraversa il Deserto della Cicatrice per raggiungerli.",
        "Drugie Serce, Serce Kuźni, jest na Żelaznych Szczytach. Przejdź przez Pustynię Blizny, by tam dotrzeć.",
        "İkinci Kalp, Demirhane Kalbi, Demir Zirveler'de. Oraya ulaşmak için Yara Çölü'nü geç.",
        "第二颗心脏——熔炉之心在钢铁群峰。穿过伤痕沙漠前往那里。",
        "二つ目の心臓「炉の心臓」は鉄の峰にある。傷痕の砂漠を越えて向かえ。",
        "두 번째 심장인 용광로의 심장은 강철 봉우리에 있다. 상흔의 사막을 건너 그곳으로 가라.",
        "القلب الثاني، قلب الكور، في القمم الحديدية. اعبر صحراء الندبة لتصل إليها."),
    "q_colossus": L(
        "The Iron Colossus carries the Heart of the Forge in its chest. Defeat it.",
        "Железный Колосс носит Сердце Горна в своей груди. Победите его.",
        "Темір алып Ұста жүрегін кеудесінде алып жүр. Оны жеңіңіз.",
        "Der Eiserne Koloss trägt das Herz der Schmiede in seiner Brust. Besiege ihn.",
        "Le Colosse de fer porte le Cœur de la Forge dans sa poitrine. Vainquez-le.",
        "El Coloso de Hierro lleva el Corazón de la Forja en el pecho. Derrótalo.",
        "O Colosso de Ferro carrega o Coração da Forja no peito. Derrote-o.",
        "Il Colosso di Ferro porta il Cuore della Forgia nel petto. Sconfiggilo.",
        "Żelazny Kolos nosi Serce Kuźni w piersi. Pokonaj go.",
        "Demir Dev, Demirhane Kalbi'ni göğsünde taşıyor. Onu yen.",
        "钢铁巨像胸中藏着熔炉之心。击败它。",
        "鋼鉄の巨像が胸に炉の心臓を抱えている。倒せ。",
        "강철 거상이 가슴에 용광로의 심장을 품고 있다. 쓰러뜨려라.",
        "يحمل العملاق الحديدي قلب الكور في صدره. اهزمه."),
    "q_castle": L(
        "With both Hearts you can pass the Black Castle gate. The Oracle waits inside and will ask what you mean to do with them.",
        "С двумя Сердцами вы пройдёте ворота Чёрного замка. Внутри ждёт Оракул: она спросит, что вы сделаете с ними.",
        "Екі Жүрекпен Қара қамалдың қақпасынан өте аласыз. Ішінде Әулие күтіп тұр: ол олармен не істейтініңізді сұрайды.",
        "Mit beiden Herzen kommst du durch das Tor der Schwarzen Burg. Drinnen wartet das Orakel und fragt, was du mit ihnen vorhast.",
        "Avec les deux Cœurs, vous franchirez la porte du Château Noir. L'Oracle attend à l'intérieur et vous demandera ce que vous comptez en faire.",
        "Con ambos Corazones podrás cruzar la puerta del Castillo Negro. Dentro espera el Oráculo, que te preguntará qué harás con ellos.",
        "Com os dois Corações você passa pelo portão do Castelo Negro. O Oráculo espera lá dentro e vai perguntar o que você pretende fazer com eles.",
        "Con entrambi i Cuori potrai varcare la porta del Castello Nero. Dentro ti attende l'Oracolo, che ti chiederà cosa intendi farne.",
        "Z oboma Sercami przejdziesz przez bramę Czarnego Zamku. W środku czeka Wyrocznia i zapyta, co zamierzasz z nimi zrobić.",
        "İki Kalp ile Kara Kale'nin kapısından geçebilirsin. İçeride Kâhin bekliyor ve onlarla ne yapacağını soracak.",
        "集齐两颗心脏就能通过黑色城堡的大门。神谕者在里面等候，她会问你打算如何使用它们。",
        "二つの心臓があれば黒の城の門を通れる。中で待つ神託者が、それをどうするつもりかと問うだろう。",
        "두 심장이 있으면 검은 성의 문을 지날 수 있다. 안에서 신탁자가 기다리며 심장으로 무엇을 할지 물을 것이다.",
        "بالقلبين معًا تعبر بوابة القلعة السوداء. العرّافة تنتظر في الداخل وستسألك ماذا تنوي أن تفعل بهما."),
    "q_ashron": L(
        "Face Ashron. What happens after the battle depends on the choice you gave the Oracle.",
        "Сразитесь с Ашроном. Что будет после битвы, зависит от выбора, который вы сделали у Оракула.",
        "Ашронмен шайқасыңыз. Шайқастан кейін не болатыны Әулиеге берген таңдауыңызға байланысты.",
        "Stelle dich Ashron. Was nach dem Kampf geschieht, hängt von deiner Wahl beim Orakel ab.",
        "Affrontez Ashron. La suite du combat dépend du choix que vous avez donné à l'Oracle.",
        "Enfréntate a Ashron. Lo que ocurra tras la batalla depende de lo que elegiste ante el Oráculo.",
        "Enfrente Ashron. O que acontece depois da batalha depende da escolha que você deu ao Oráculo.",
        "Affronta Ashron. Ciò che accade dopo la battaglia dipende dalla scelta fatta davanti all'Oracolo.",
        "Zmierz się z Ashronem. To, co stanie się po bitwie, zależy od wyboru, który dałeś Wyroczni.",
        "Ashron ile yüzleş. Savaştan sonra olacaklar Kâhin'e verdiğin karara bağlı.",
        "直面阿什隆。战斗之后会发生什么，取决于你对神谕者做出的选择。",
        "アシュロンに挑め。戦いの後に何が起きるかは、神託者に告げた選択で決まる。",
        "아쉬론과 맞서라. 전투 이후의 일은 신탁자에게 한 선택에 달려 있다.",
        "واجه آشرون. ما يحدث بعد المعركة يعتمد على الخيار الذي أعطيته للعرّافة."),
    "q_lira": L(
        "The Cult of the Deep dragged Lira's brother into the Tower of Trials. Climb five floors, find what happened to him and tell Lira.",
        "Культ Глубины утащил брата Лиры в Башню Испытаний. Поднимитесь на пять этажей, узнайте, что с ним стало, и расскажите Лире.",
        "Тереңдік культі Лираның ағасын Сынақтар мұнарасына сүйреп әкетті. Бес қабатқа көтеріліп, оған не болғанын біліп, Лираға айтыңыз.",
        "Der Kult der Tiefe hat Liras Bruder in den Turm der Prüfungen verschleppt. Steige fünf Ebenen hinauf, finde heraus, was mit ihm geschah, und sag es Lira.",
        "Le Culte des Profondeurs a traîné le frère de Lira dans la Tour des Épreuves. Gravissez cinq étages, découvrez ce qu'il est devenu et dites-le à Lira.",
        "El Culto de lo Profundo arrastró al hermano de Lira a la Torre de las Pruebas. Sube cinco pisos, averigua qué le pasó y cuéntaselo a Lira.",
        "O Culto das Profundezas arrastou o irmão de Lira para a Torre das Provações. Suba cinco andares, descubra o que houve com ele e conte a Lira.",
        "Il Culto dell'Abisso ha trascinato il fratello di Lira nella Torre delle Prove. Sali cinque piani, scopri cosa gli è successo e dillo a Lira.",
        "Kult Głębin zaciągnął brata Liry do Wieży Prób. Wejdź na pięć pięter, dowiedz się, co się z nim stało, i powiedz Lirze.",
        "Derinlik Tarikatı Lira'nın kardeşini Sınavlar Kulesi'ne sürükledi. Beş kat çık, ona ne olduğunu öğren ve Lira'ya anlat.",
        "深渊教团把莉拉的哥哥拖进了试炼之塔。登上五层，查明他的遭遇，然后告诉莉拉。",
        "深淵の教団がリラの兄を試練の塔へ連れ去った。五階まで登り、彼に何があったのかを突き止めてリラに伝えろ。",
        "심연의 교단이 리라의 오빠를 시련의 탑으로 끌고 갔다. 다섯 층을 올라 그에게 무슨 일이 있었는지 알아내고 리라에게 전하라.",
        "جرّت طائفة الأعماق شقيق ليرا إلى برج الاختبارات. اصعد خمسة طوابق واعرف ما حلّ به وأخبر ليرا."),
}

LIRA_TOWER_OBJ = L(
    "Climb to floor 5 of the Tower of Trials",
    "Подняться на 5-й этаж Башни Испытаний",
    "Сынақтар мұнарасының 5-қабатына көтерілу",
    "Ebene 5 des Turms der Prüfungen erreichen",
    "Atteindre le 5e étage de la Tour des Épreuves",
    "Llegar al piso 5 de la Torre de las Pruebas",
    "Chegar ao 5º andar da Torre das Provações",
    "Raggiungere il 5º piano della Torre delle Prove",
    "Dotrzyj na 5. piętro Wieży Prób",
    "Sınavlar Kulesi'nin 5. katına çık",
    "登上试炼之塔第5层",
    "試練の塔の5階に到達する",
    "시련의 탑 5층에 도달",
    "اصعد إلى الطابق الخامس من برج الاختبارات")

UNLOCK_HINT = {
    "sunken_ruins": L(
        "Opens after the forest road is cleared.",
        "Откроется, когда лесная дорога будет очищена.",
        "Орман жолы тазартылғанда ашылады.",
        "Öffnet sich, sobald die Waldstraße frei ist.",
        "S'ouvre une fois la route de la forêt dégagée.",
        "Se abre cuando el camino del bosque quede despejado.",
        "Abre quando a estrada da floresta estiver livre.",
        "Si apre quando la strada della foresta è libera.",
        "Otworzy się po oczyszczeniu leśnej drogi.",
        "Orman yolu temizlenince açılır.",
        "清理森林道路后开放。",
        "森の街道を切り開くと開放される。",
        "숲길을 정리하면 열린다.",
        "يُفتح بعد تطهير طريق الغابة."),
    "scar_desert": L(
        "Opens after the Drowned Warden falls.",
        "Откроется после победы над Утонувшим Стражем.",
        "Суға батқан күзетші жеңілгеннен кейін ашылады.",
        "Öffnet sich, wenn der Ertrunkene Wächter gefallen ist.",
        "S'ouvre après la chute du Gardien Noyé.",
        "Se abre tras la caída del Guardián Ahogado.",
        "Abre depois que o Guardião Afogado cair.",
        "Si apre dopo la caduta del Guardiano Annegato.",
        "Otworzy się po pokonaniu Utopionego Strażnika.",
        "Boğulmuş Muhafız düşünce açılır.",
        "击败溺亡守卫后开放。",
        "溺れし番人を倒すと開放される。",
        "익사한 수문장을 쓰러뜨리면 열린다.",
        "يُفتح بعد سقوط الحارس الغريق."),
    "black_castle": L(
        "Opens when you hold both Hearts: defeat the Iron Colossus.",
        "Откроется, когда у вас будут оба Сердца: победите Железного Колосса.",
        "Екі Жүрек те қолыңызда болғанда ашылады: Темір алыпты жеңіңіз.",
        "Öffnet sich, wenn du beide Herzen hast: Besiege den Eisernen Koloss.",
        "S'ouvre quand vous détenez les deux Cœurs : vainquez le Colosse de fer.",
        "Se abre cuando tengas ambos Corazones: derrota al Coloso de Hierro.",
        "Abre quando você tiver os dois Corações: derrote o Colosso de Ferro.",
        "Si apre quando hai entrambi i Cuori: sconfiggi il Colosso di Ferro.",
        "Otworzy się, gdy zdobędziesz oba Serca: pokonaj Żelaznego Kolosa.",
        "İki Kalp de sendeyken açılır: Demir Dev'i yen.",
        "集齐两颗心脏后开放：击败钢铁巨像。",
        "二つの心臓が揃うと開放される：鋼鉄の巨像を倒せ。",
        "두 심장을 모두 얻으면 열린다: 강철 거상을 쓰러뜨려라.",
        "يُفتح عندما يكون القلبان معك: اهزم العملاق الحديدي."),
}

REGION_REQUIRES = {
    "sunken_ruins": "quest_done:q_forest",
    "scar_desert": "flag:first_artefact_found",
    "black_castle": "colossus_defeated",
}

# ---------------------------------------------------------------- dialogue
MARCUS_1B = L(
    "Three days ago we buried you at the gate. This morning you walked back in. You are a Returned.",
    "Три дня назад мы похоронили тебя у ворот. Сегодня утром ты вошёл в город сам. Ты — Возвращённый.",
    "Үш күн бұрын біз сені қақпа жанында жерледік. Бүгін таңертең сен қалаға өзің кірдің. Сен — Қайтып келген.",
    "Vor drei Tagen haben wir dich am Tor begraben. Heute Morgen bist du zurückgekommen. Du bist ein Wiederkehrer.",
    "Il y a trois jours, nous t'avons enterré près de la porte. Ce matin, tu es revenu. Tu es un Revenant.",
    "Hace tres días te enterramos junto a la puerta. Esta mañana volviste a entrar. Eres un Retornado.",
    "Há três dias nós te enterramos junto ao portão. Hoje de manhã você voltou. Você é um Retornado.",
    "Tre giorni fa ti abbiamo sepolto alla porta. Stamattina sei tornato. Sei un Ritornato.",
    "Trzy dni temu pochowaliśmy cię przy bramie. Dziś rano wróciłeś. Jesteś Powracającym.",
    "Üç gün önce seni kapının yanına gömdük. Bu sabah geri geldin. Sen bir Dönüşçüsün.",
    "三天前我们把你葬在城门边。今天早上你自己走了回来。你是归还者。",
    "三日前、我々はお前を門のそばに葬った。今朝、お前は自分の足で戻ってきた。お前は『還りし者』だ。",
    "사흘 전 우리는 너를 성문 옆에 묻었다. 오늘 아침 너는 걸어서 돌아왔다. 너는 귀환자다.",
    "قبل ثلاثة أيام دفنّاك عند البوابة. هذا الصباح عدتَ ماشيًا. أنت من العائدين.")
MARCUS_1C = L(
    "Returned come back only when the seal on the Ashen King is failing. If it breaks, the ash takes the city. Will you help?",
    "Возвращённые приходят, только когда печать на Пепельном Короле слабеет. Если она падёт, пепел поглотит город. Поможешь?",
    "Қайтып келгендер Күл патшасының мөрі әлсірегенде ғана оралады. Ол бұзылса, күл қаланы жұтады. Көмектесесің бе?",
    "Wiederkehrer kommen nur, wenn das Siegel des Aschenkönigs bricht. Fällt es, verschlingt die Asche die Stadt. Hilfst du?",
    "Les Revenants ne reviennent que lorsque le sceau du Roi des Cendres faiblit. S'il cède, la cendre engloutit la ville. Tu nous aides ?",
    "Los Retornados solo vuelven cuando el sello del Rey de Ceniza se debilita. Si cae, la ceniza devorará la ciudad. ¿Nos ayudarás?",
    "Os Retornados só voltam quando o selo do Rei das Cinzas enfraquece. Se ele cair, as cinzas tomam a cidade. Vai ajudar?",
    "I Ritornati tornano solo quando il sigillo del Re di Cenere cede. Se si spezza, la cenere inghiotte la città. Ci aiuterai?",
    "Powracający wracają tylko wtedy, gdy pieczęć Popielnego Króla słabnie. Jeśli pęknie, popiół pochłonie miasto. Pomożesz?",
    "Dönüşçüler yalnızca Kül Kralı'nın mührü zayıfladığında gelir. Mühür kırılırsa kül şehri yutar. Yardım edecek misin?",
    "只有当灰烬之王的封印衰弱时，归还者才会回来。封印一旦破碎，灰烬就会吞没城市。你愿意帮忙吗？",
    "還りし者が戻るのは、灰の王の封印が弱まった時だけだ。封印が破れれば、灰が街を呑み込む。力を貸すか？",
    "귀환자는 잿빛 왕의 봉인이 약해질 때만 돌아온다. 봉인이 깨지면 재가 도시를 삼킨다. 도와주겠나?",
    "العائدون لا يرجعون إلا حين يضعف ختم ملك الرماد. إن انكسر، ابتلع الرماد المدينة. هل ستساعد؟")
MARCUS_2 = [
    L("The seal is held by two Hearts. The Cult of the Deep stole them and gave them to their guardians.",
      "Печать держат два Сердца. Культ Глубины украл их и отдал своим стражам.",
      "Мөрді екі Жүрек ұстап тұр. Тереңдік культі оларды ұрлап, өз күзетшілеріне берді.",
      "Das Siegel wird von zwei Herzen gehalten. Der Kult der Tiefe hat sie gestohlen und seinen Wächtern gegeben.",
      "Le sceau tient grâce à deux Cœurs. Le Culte des Profondeurs les a volés et confiés à ses gardiens.",
      "Dos Corazones sostienen el sello. El Culto de lo Profundo los robó y se los dio a sus guardianes.",
      "Dois Corações sustentam o selo. O Culto das Profundezas os roubou e entregou aos seus guardiões.",
      "Il sigillo è retto da due Cuori. Il Culto dell'Abisso li ha rubati e affidati ai suoi guardiani.",
      "Pieczęć trzymają dwa Serca. Kult Głębin je ukradł i oddał swoim strażnikom.",
      "Mührü iki Kalp ayakta tutuyor. Derinlik Tarikatı onları çaldı ve muhafızlarına verdi.",
      "封印由两颗心脏维系。深渊教团偷走了它们，交给了自己的守卫。",
      "封印は二つの心臓が支えている。深淵の教団がそれを盗み、番人たちに預けた。",
      "봉인은 두 개의 심장이 지탱한다. 심연의 교단이 그것을 훔쳐 자기네 수호자들에게 맡겼다.",
      "يحمل الختمَ قلبان. سرقتهما طائفة الأعماق وأعطتهما لحرّاسها."),
    L("The Heart of the Deep is in the Sunken Ruins, past the Ashen Forest. The Heart of the Forge is in the Iron Peaks.",
      "Сердце Глубин — в Затонувших руинах, за Пепельным лесом. Сердце Горна — на Железных пиках.",
      "Тереңдік жүрегі — Күлді орманның арғы жағындағы Суға батқан қирандыларда. Ұста жүрегі — Темір шыңдарда.",
      "Das Herz der Tiefe liegt in den Versunkenen Ruinen hinter dem Aschenwald. Das Herz der Schmiede in den Eisengipfeln.",
      "Le Cœur des Profondeurs est dans les Ruines Englouties, après la Forêt des Cendres. Le Cœur de la Forge, aux Pics de Fer.",
      "El Corazón de lo Profundo está en las Ruinas Sumergidas, tras el Bosque de Ceniza. El de la Forja, en los Picos de Hierro.",
      "O Coração das Profundezas está nas Ruínas Submersas, depois da Floresta das Cinzas. O da Forja, nos Picos de Ferro.",
      "Il Cuore dell'Abisso è nelle Rovine Sommerse, oltre la Foresta di Cenere. Quello della Forgia, nei Picchi di Ferro.",
      "Serce Głębin jest w Zatopionych Ruinach, za Popielnym Lasem. Serce Kuźni — na Żelaznych Szczytach.",
      "Derinliğin Kalbi, Kül Ormanı'nın ötesindeki Batık Harabeler'de. Demirhane Kalbi, Demir Zirveler'de.",
      "深渊之心在灰烬森林另一头的沉没遗迹，熔炉之心在钢铁群峰。",
      "深淵の心臓は灰の森の先、沈んだ遺跡に。炉の心臓は鉄の峰にある。",
      "심연의 심장은 잿빛 숲 너머 가라앉은 폐허에, 용광로의 심장은 강철 봉우리에 있다.",
      "قلب الأعماق في الأطلال الغارقة خلف غابة الرماد، وقلب الكور في القمم الحديدية."),
    L("Bring both to the Black Castle. Start with the forest road: goblins hold it. The map (M) shows which roads are open.",
      "Принеси оба в Чёрный замок. Начни с лесной дороги: её держат гоблины. Карта (M) покажет, какие пути открыты.",
      "Екеуін де Қара қамалға әкел. Орман жолынан баста: оны гоблиндер ұстап тұр. Карта (M) қай жолдар ашық екенін көрсетеді.",
      "Bring beide zur Schwarzen Burg. Fang mit der Waldstraße an: Goblins halten sie. Die Karte (M) zeigt, welche Wege offen sind.",
      "Apporte-les tous deux au Château Noir. Commence par la route de la forêt : des gobelins la tiennent. La carte (M) montre les routes ouvertes.",
      "Lleva ambos al Castillo Negro. Empieza por el camino del bosque: lo tienen los goblins. El mapa (M) muestra qué caminos están abiertos.",
      "Leve os dois ao Castelo Negro. Comece pela estrada da floresta: goblins a dominam. O mapa (M) mostra quais caminhos estão abertos.",
      "Portali entrambi al Castello Nero. Comincia dalla strada della foresta: la tengono i goblin. La mappa (M) mostra le vie aperte.",
      "Zanieś oba do Czarnego Zamku. Zacznij od leśnej drogi: trzymają ją gobliny. Mapa (M) pokaże, które drogi są otwarte.",
      "İkisini de Kara Kale'ye getir. Orman yolundan başla: goblinler orayı tutuyor. Harita (M) hangi yolların açık olduğunu gösterir.",
      "把两颗心脏都带到黑色城堡。先从森林道路开始：那里被哥布林占据。地图（M）会显示哪些道路已开放。",
      "二つとも黒の城へ運べ。まずは森の街道からだ。ゴブリンが塞いでいる。地図（M）でどの道が開いているか分かる。",
      "두 심장을 모두 검은 성으로 가져가라. 먼저 숲길부터: 고블린이 막고 있다. 지도(M)에서 열린 길을 확인할 수 있다.",
      "أحضر القلبين إلى القلعة السوداء. ابدأ بطريق الغابة: الغيلان تسيطر عليه. الخريطة (M) تُظهر الطرق المفتوحة."),
]
ASK_TOWER = L(
    "What is the Tower of Trials?", "А что за Башня Испытаний?", "Сынақтар мұнарасы деген не?",
    "Was ist der Turm der Prüfungen?", "Qu'est-ce que la Tour des Épreuves ?", "¿Qué es la Torre de las Pruebas?",
    "O que é a Torre das Provações?", "Cos'è la Torre delle Prove?", "Czym jest Wieża Prób?",
    "Sınavlar Kulesi nedir?", "试炼之塔是什么？", "試練の塔とは何だ？", "시련의 탑이란 무엇인가?", "ما هو برج الاختبارات؟")
MARCUS_TOWER = [
    L("The Tower keeps the memories of everyone who fell inside it. Yours too, from your past lives.",
      "Башня хранит память всех, кто в ней пал. И твою тоже — из прошлых жизней.",
      "Мұнара ішінде қаза тапқандардың бәрінің жадын сақтайды. Сенің өткен өмірлеріңнің жадын да.",
      "Der Turm bewahrt die Erinnerungen aller, die in ihm fielen. Auch deine, aus früheren Leben.",
      "La Tour garde la mémoire de tous ceux qui y sont tombés. La tienne aussi, celle de tes vies passées.",
      "La Torre guarda la memoria de todos los que cayeron en ella. También la tuya, de tus vidas pasadas.",
      "A Torre guarda a memória de todos que caíram nela. A sua também, das suas vidas passadas.",
      "La Torre custodisce la memoria di chiunque vi sia caduto. Anche la tua, delle vite passate.",
      "Wieża przechowuje pamięć wszystkich, którzy w niej polegli. Twoją też, z poprzednich żyć.",
      "Kule, içinde düşen herkesin anısını saklar. Seninkini de, geçmiş hayatlarından.",
      "塔中保存着所有在其中倒下之人的记忆。也包括你前世的记忆。",
      "塔は、その中で倒れた者すべての記憶を抱えている。お前の前世の記憶もな。",
      "탑은 그 안에서 쓰러진 모든 이의 기억을 품고 있다. 네 전생의 기억도.",
      "يحفظ البرج ذكريات كل من سقط فيه. وذكرياتك أيضًا، من حيواتك السابقة."),
    L("Every fifth floor gives one memory back. Climb when you are strong enough. It is not the road to the Hearts.",
      "Каждый пятый этаж возвращает одно воспоминание. Поднимайся, когда окрепнешь. Это не дорога к Сердцам.",
      "Әр бесінші қабат бір естелікті қайтарады. Күшейгенде көтеріл. Бұл Жүректерге апаратын жол емес.",
      "Jede fünfte Ebene gibt eine Erinnerung zurück. Steig hinauf, wenn du stark genug bist. Zu den Herzen führt er nicht.",
      "Chaque cinquième étage rend un souvenir. Monte quand tu seras assez fort. Ce n'est pas le chemin des Cœurs.",
      "Cada quinto piso devuelve un recuerdo. Sube cuando seas lo bastante fuerte. No es el camino a los Corazones.",
      "Cada quinto andar devolve uma lembrança. Suba quando estiver forte. Não é o caminho para os Corações.",
      "Ogni quinto piano restituisce un ricordo. Sali quando sarai abbastanza forte. Non è la strada per i Cuori.",
      "Co piąte piętro oddaje jedno wspomnienie. Wspinaj się, gdy będziesz silny. To nie jest droga do Serc.",
      "Her beşinci kat bir anıyı geri verir. Yeterince güçlenince tırman. Kalplere giden yol bu değil.",
      "每第五层会还给你一段记忆。等你足够强大再去攀登。那不是通往心脏的路。",
      "五階ごとに記憶が一つ戻る。十分に強くなってから登れ。心臓への道ではない。",
      "다섯 층마다 기억 하나가 돌아온다. 충분히 강해지면 올라라. 심장으로 가는 길은 아니다.",
      "كل طابق خامس يعيد ذكرى واحدة. اصعد حين تصبح قويًا بما يكفي. ليس هذا طريق القلبين."),
]
MARCUS_3A = L(
    "The Returned always forget. What you lost is kept in the Tower of Trials, floor by floor.",
    "Возвращённые всегда забывают. То, что ты потерял, хранится в Башне Испытаний, этаж за этажом.",
    "Қайтып келгендер әрқашан ұмытады. Жоғалтқаның Сынақтар мұнарасында қабат-қабатымен сақталған.",
    "Wiederkehrer vergessen immer. Was du verloren hast, liegt im Turm der Prüfungen, Ebene für Ebene.",
    "Les Revenants oublient toujours. Ce que tu as perdu est gardé dans la Tour des Épreuves, étage après étage.",
    "Los Retornados siempre olvidan. Lo que perdiste se guarda en la Torre de las Pruebas, piso a piso.",
    "Os Retornados sempre esquecem. O que você perdeu está guardado na Torre das Provações, andar por andar.",
    "I Ritornati dimenticano sempre. Ciò che hai perso è custodito nella Torre delle Prove, piano dopo piano.",
    "Powracający zawsze zapominają. To, co straciłeś, leży w Wieży Prób, piętro po piętrze.",
    "Dönüşçüler hep unutur. Kaybettiklerin Sınavlar Kulesi'nde, kat kat saklanıyor.",
    "归还者总会遗忘。你失去的东西，一层一层地保存在试炼之塔里。",
    "還りし者は必ず忘れる。失ったものは試練の塔に、一階ずつ収められている。",
    "귀환자는 늘 잊는다. 네가 잃은 것은 시련의 탑에 한 층씩 보관되어 있다.",
    "العائدون ينسون دائمًا. ما فقدته محفوظ في برج الاختبارات، طابقًا بعد طابق.")
REMIND_PLAN = L(
    "Remind me of the plan.", "Напомни, что мне делать.", "Не істеу керегін еске салшы.",
    "Erinnere mich an den Plan.", "Rappelle-moi le plan.", "Recuérdame el plan.", "Me lembre do plano.",
    "Ricordami il piano.", "Przypomnij mi plan.", "Planı hatırlat.", "再跟我说一遍计划。", "計画をもう一度教えてくれ。",
    "계획을 다시 말해 줘.", "ذكّرني بالخطة.")
LIRA_2 = L(
    "My brother followed the Cult of the Deep into the Tower of Trials and never came down. Help me find him.",
    "Мой брат пошёл за Культом Глубины в Башню Испытаний и не вернулся. Помоги мне его найти.",
    "Ағам Тереңдік культінің соңынан Сынақтар мұнарасына кіріп, қайтып шықпады. Оны табуға көмектес.",
    "Mein Bruder folgte dem Kult der Tiefe in den Turm der Prüfungen und kam nie zurück. Hilf mir, ihn zu finden.",
    "Mon frère a suivi le Culte des Profondeurs dans la Tour des Épreuves et n'est jamais redescendu. Aide-moi à le retrouver.",
    "Mi hermano siguió al Culto de lo Profundo a la Torre de las Pruebas y nunca bajó. Ayúdame a encontrarlo.",
    "Meu irmão seguiu o Culto das Profundezas até a Torre das Provações e nunca desceu. Me ajude a encontrá-lo.",
    "Mio fratello ha seguito il Culto dell'Abisso nella Torre delle Prove e non è più sceso. Aiutami a trovarlo.",
    "Mój brat poszedł za Kultem Głębin do Wieży Prób i nigdy nie zszedł. Pomóż mi go odnaleźć.",
    "Kardeşim Derinlik Tarikatı'nın peşinden Sınavlar Kulesi'ne girdi ve hiç inmedi. Onu bulmama yardım et.",
    "我哥哥追着深渊教团进了试炼之塔，再也没有下来。帮我找到他。",
    "兄は深淵の教団を追って試練の塔に入り、二度と降りてこなかった。兄を探すのを手伝って。",
    "오빠는 심연의 교단을 쫓아 시련의 탑에 들어갔다가 다시는 내려오지 않았어. 오빠를 찾도록 도와줘.",
    "تبع أخي طائفة الأعماق إلى برج الاختبارات ولم ينزل أبدًا. ساعدني في العثور عليه.")
LIRA_REPEAT = L(
    "He went past the fifth floor. If you climb that high, you will find what is left of him.",
    "Он поднялся выше пятого этажа. Если доберёшься туда, найдёшь то, что от него осталось.",
    "Ол бесінші қабаттан жоғары көтерілді. Сонда жетсең, одан қалғанын табасың.",
    "Er ist über die fünfte Ebene hinausgegangen. Wenn du so hoch steigst, findest du, was von ihm übrig ist.",
    "Il est monté au-delà du cinquième étage. Si tu grimpes jusque-là, tu trouveras ce qu'il reste de lui.",
    "Subió más allá del quinto piso. Si llegas tan alto, encontrarás lo que queda de él.",
    "Ele passou do quinto andar. Se você subir até lá, vai encontrar o que restou dele.",
    "È salito oltre il quinto piano. Se arrivi fin lassù, troverai ciò che resta di lui.",
    "Poszedł wyżej niż piąte piętro. Jeśli tam dotrzesz, znajdziesz to, co z niego zostało.",
    "Beşinci katın ötesine geçti. O kadar yükseğe çıkarsan ondan geriye kalanı bulursun.",
    "他越过了第五层。如果你爬到那么高，就能找到他留下的东西。",
    "兄は五階より上へ行った。そこまで登れば、兄の残したものが見つかるはず。",
    "오빠는 5층보다 위로 갔어. 거기까지 오르면 오빠가 남긴 걸 찾을 수 있을 거야.",
    "صعد إلى ما بعد الطابق الخامس. إن بلغتَ ذلك الارتفاع، ستجد ما تبقّى منه.")
ORACLE_SIX = L(
    "You have stood here six times, and you remember every ending. There is one more door.",
    "Ты стоял здесь шесть раз и помнишь каждый конец. Есть ещё одна дверь.",
    "Сен мұнда алты рет тұрдың және әр соңын есіңде сақтадың. Тағы бір есік бар.",
    "Sechsmal hast du hier gestanden, und du erinnerst dich an jedes Ende. Es gibt noch eine Tür.",
    "Tu t'es tenu ici six fois, et tu te souviens de chaque fin. Il reste une porte.",
    "Has estado aquí seis veces y recuerdas cada final. Queda una puerta más.",
    "Você esteve aqui seis vezes e lembra de cada fim. Há mais uma porta.",
    "Sei stato qui sei volte e ricordi ogni finale. C'è ancora una porta.",
    "Stałeś tu sześć razy i pamiętasz każde zakończenie. Są jeszcze jedne drzwi.",
    "Burada altı kez durdun ve her sonu hatırlıyorsun. Bir kapı daha var.",
    "你已在这里站过六次，记得每一个结局。还有一扇门。",
    "お前はここに六度立ち、すべての結末を覚えている。扉はもう一つある。",
    "너는 이곳에 여섯 번 섰고, 모든 결말을 기억한다. 문이 하나 더 있다.",
    "وقفتَ هنا ست مرات، وتتذكر كل نهاية. هناك باب آخر.")
CH_NEUTRAL = L(
    "Return the Hearts to the elements. No one rules.", "Верну Сердца стихиям. Пусть никто не правит.",
    "Жүректерді стихияларға қайтарамын. Ешкім билемесін.", "Gib die Herzen den Elementen zurück. Niemand herrscht.",
    "Rendre les Cœurs aux éléments. Personne ne règne.", "Devolver los Corazones a los elementos. Que nadie gobierne.",
    "Devolver os Corações aos elementos. Ninguém governa.", "Restituire i Cuori agli elementi. Nessuno regna.",
    "Oddam Serca żywiołom. Niech nikt nie rządzi.", "Kalpleri elementlere geri ver. Kimse hükmetmesin.",
    "把心脏还给元素。谁也不要统治。", "心臓を元素に還す。誰も支配しない。", "심장을 원소에게 돌려준다. 아무도 다스리지 않는다.",
    "أعيد القلبين إلى العناصر. لا يحكم أحد.")
CH_CULT = L(
    "First burn the Cult of the Deep out of every city.", "Сначала выжгу Культ Глубины из каждого города.",
    "Алдымен Тереңдік культін әр қаладан өртеп шығарамын.", "Zuerst brenne ich den Kult der Tiefe aus jeder Stadt.",
    "D'abord, brûler le Culte des Profondeurs dans chaque ville.", "Primero, quemar al Culto de lo Profundo en cada ciudad.",
    "Primeiro, queimar o Culto das Profundezas de cada cidade.", "Prima estirpare col fuoco il Culto dell'Abisso da ogni città.",
    "Najpierw wypalę Kult Głębin z każdego miasta.", "Önce Derinlik Tarikatı'nı her şehirden yakıp silerim.",
    "先把深渊教团从每座城市里烧尽。", "まず深淵の教団を全ての街から焼き払う。", "먼저 모든 도시에서 심연의 교단을 불태워 없앤다.",
    "أولًا سأحرق طائفة الأعماق من كل مدينة.")
CH_LIRA = L(
    "Give the Hearts to Lira. She carries the first Hunter's blood.", "Отдам Сердца Лире. В ней кровь Первой Охотницы.",
    "Жүректерді Лираға беремін. Оның бойында Алғашқы аңшының қаны бар.", "Gib Lira die Herzen. In ihr fließt das Blut der ersten Jägerin.",
    "Donner les Cœurs à Lira. Elle porte le sang de la première Chasseuse.", "Dar los Corazones a Lira. Lleva la sangre de la primera Cazadora.",
    "Dar os Corações a Lira. Ela tem o sangue da primeira Caçadora.", "Dare i Cuori a Lira. Porta il sangue della prima Cacciatrice.",
    "Oddam Serca Lirze. Płynie w niej krew pierwszej Łowczyni.", "Kalpleri Lira'ya ver. Damarlarında ilk Avcı'nın kanı var.",
    "把心脏交给莉拉。她身上流着第一位猎人的血。", "心臓をリラに託す。彼女には最初の狩人の血が流れている。",
    "심장을 리라에게 준다. 그녀에게는 첫 사냥꾼의 피가 흐른다.", "أعطي القلبين لليرا. في عروقها دم الصيادة الأولى.")
CHOOSE_AGAIN = L(
    "I want to choose again.", "Я хочу выбрать заново.", "Қайта таңдағым келеді.", "Ich will neu wählen.",
    "Je veux choisir à nouveau.", "Quiero elegir de nuevo.", "Quero escolher de novo.", "Voglio scegliere di nuovo.",
    "Chcę wybrać jeszcze raz.", "Yeniden seçmek istiyorum.", "我想重新选择。", "選び直したい。", "다시 선택하고 싶다.",
    "أريد أن أختار من جديد.")

HINTS = {
    "end_good": L("At the Oracle, choose to seal Ashron again.", "У Оракула выберите снова запечатать Ашрона.",
                  "Әулиенің алдында Ашронды қайта мөрлеуді таңдаңыз.", "Wähle beim Orakel, Ashron erneut zu versiegeln.",
                  "Chez l'Oracle, choisissez de sceller Ashron à nouveau.", "Ante el Oráculo, elige volver a sellar a Ashron.",
                  "No Oráculo, escolha selar Ashron de novo.", "Dall'Oracolo, scegli di sigillare di nuovo Ashron.",
                  "U Wyroczni wybierz ponowne zapieczętowanie Ashrona.", "Kâhin'de Ashron'u yeniden mühürlemeyi seç.",
                  "在神谕者面前选择再次封印阿什隆。", "神託者の前で、アシュロンを再び封じることを選ぶ。",
                  "신탁자 앞에서 아쉬론을 다시 봉인하기를 선택한다.", "عند العرّافة، اختر ختم آشرون من جديد."),
    "end_neutral": L("At the Oracle, return the Hearts to the elements.", "У Оракула верните Сердца стихиям.",
                     "Әулиенің алдында Жүректерді стихияларға қайтарыңыз.", "Gib beim Orakel die Herzen den Elementen zurück.",
                     "Chez l'Oracle, rendez les Cœurs aux éléments.", "Ante el Oráculo, devuelve los Corazones a los elementos.",
                     "No Oráculo, devolva os Corações aos elementos.", "Dall'Oracolo, restituisci i Cuori agli elementi.",
                     "U Wyroczni oddaj Serca żywiołom.", "Kâhin'de Kalpleri elementlere geri ver.",
                     "在神谕者面前把心脏还给元素。", "神託者の前で、心臓を元素に還す。",
                     "신탁자 앞에서 심장을 원소에게 돌려준다.", "عند العرّافة، أعد القلبين إلى العناصر."),
    "end_bad": L("At the Oracle, refuse to choose.", "У Оракула откажитесь выбирать.", "Әулиенің алдында таңдаудан бас тартыңыз.",
                 "Verweigere beim Orakel die Wahl.", "Chez l'Oracle, refusez de choisir.", "Ante el Oráculo, niégate a elegir.",
                 "No Oráculo, recuse-se a escolher.", "Dall'Oracolo, rifiuta di scegliere.", "U Wyroczni odmów wyboru.",
                 "Kâhin'de seçim yapmayı reddet.", "在神谕者面前拒绝选择。", "神託者の前で、選ぶことを拒む。",
                 "신탁자 앞에서 선택을 거부한다.", "عند العرّافة، ارفض الاختيار."),
    "end_worst": L("At the Oracle, let the world burn.", "У Оракула позвольте миру сгореть.", "Әулиенің алдында әлемнің өртенуіне жол беріңіз.",
                   "Lass beim Orakel die Welt brennen.", "Chez l'Oracle, laissez le monde brûler.", "Ante el Oráculo, deja que el mundo arda.",
                   "No Oráculo, deixe o mundo queimar.", "Dall'Oracolo, lascia bruciare il mondo.", "U Wyroczni pozwól światu spłonąć.",
                   "Kâhin'de dünyanın yanmasına izin ver.", "在神谕者面前任由世界燃烧。", "神託者の前で、世界を燃やすに任せる。",
                   "신탁자 앞에서 세상이 불타도록 둔다.", "عند العرّافة، دع العالم يحترق."),
    "end_eradicated": L("Finish \"Roots of the Deep\" before the Black Castle, then choose it at the Oracle.",
                        "Завершите «Корни Глубины» до Чёрного замка, затем выберите это у Оракула.",
                        "Қара қамалға дейін «Тереңдіктің тамыры» тапсырмасын аяқтап, Әулиенің алдында соны таңдаңыз.",
                        "Schließe „Wurzeln der Tiefe“ vor der Schwarzen Burg ab und wähle es dann beim Orakel.",
                        "Terminez « Racines des Profondeurs » avant le Château Noir, puis choisissez-le chez l'Oracle.",
                        "Completa «Raíces de lo Profundo» antes del Castillo Negro y elígelo ante el Oráculo.",
                        "Conclua \"Raízes das Profundezas\" antes do Castelo Negro e escolha isso no Oráculo.",
                        "Completa «Radici dell'Abisso» prima del Castello Nero, poi sceglilo dall'Oracolo.",
                        "Ukończ „Korzenie Głębin” przed Czarnym Zamkiem, a potem wybierz to u Wyroczni.",
                        "Kara Kale'den önce \"Derinliğin kökleri\"ni bitir, sonra Kâhin'de bunu seç.",
                        "在前往黑色城堡前完成「深渊之根」，然后在神谕者面前选择它。",
                        "黒の城の前に「深淵の根」を終え、神託者の前でそれを選ぶ。",
                        "검은 성에 가기 전에 「심연의 뿌리」를 끝내고 신탁자 앞에서 그것을 선택한다.",
                        "أكمل «جذور الأعماق» قبل القلعة السوداء، ثم اختره عند العرّافة."),
    "end_secret_lira": L("Finish \"Lira's Brother\" before the Black Castle, then choose Lira at the Oracle.",
                         "Завершите «Брат Лиры» до Чёрного замка, затем выберите Лиру у Оракула.",
                         "Қара қамалға дейін «Лираның ағасы» тапсырмасын аяқтап, Әулиенің алдында Лираны таңдаңыз.",
                         "Schließe „Liras Bruder“ vor der Schwarzen Burg ab und wähle dann Lira beim Orakel.",
                         "Terminez « Le frère de Lira » avant le Château Noir, puis choisissez Lira chez l'Oracle.",
                         "Completa «El hermano de Lira» antes del Castillo Negro y elige a Lira ante el Oráculo.",
                         "Conclua \"O irmão de Lira\" antes do Castelo Negro e escolha Lira no Oráculo.",
                         "Completa «Il fratello di Lira» prima del Castello Nero, poi scegli Lira dall'Oracolo.",
                         "Ukończ „Brat Liry” przed Czarnym Zamkiem, a potem wybierz Lirę u Wyroczni.",
                         "Kara Kale'den önce \"Lira'nın kardeşi\"ni bitir, sonra Kâhin'de Lira'yı seç.",
                         "在前往黑色城堡前完成「莉拉的哥哥」，然后在神谕者面前选择莉拉。",
                         "黒の城の前に「リラの兄」を終え、神託者の前でリラを選ぶ。",
                         "검은 성에 가기 전에 「리라의 오빠」를 끝내고 신탁자 앞에서 리라를 선택한다.",
                         "أكمل «شقيق ليرا» قبل القلعة السوداء، ثم اختر ليرا عند العرّافة."),
    "end_true": L("See the six other endings, then return to the Oracle.", "Увидьте остальные шесть концовок и вернитесь к Оракулу.",
                  "Қалған алты соңды көріп, Әулиеге қайта оралыңыз.", "Sieh die sechs anderen Enden und kehre dann zum Orakel zurück.",
                  "Voyez les six autres fins, puis revenez à l'Oracle.", "Ve los otros seis finales y vuelve al Oráculo.",
                  "Veja os outros seis finais e volte ao Oráculo.", "Vedi gli altri sei finali, poi torna dall'Oracolo.",
                  "Zobacz pozostałe sześć zakończeń i wróć do Wyroczni.", "Diğer altı sonu gör, sonra Kâhin'e dön.",
                  "看过其余六个结局后，再回到神谕者面前。", "他の六つの結末を見届け、神託者のもとへ戻る。",
                  "나머지 여섯 결말을 본 뒤 신탁자에게 돌아간다.", "شاهد النهايات الست الأخرى، ثم عد إلى العرّافة."),
}

NORMAL_ENDINGS = ["end_good", "end_neutral", "end_bad", "end_worst", "end_eradicated", "end_secret_lira"]
REMOVED_ENDINGS = {"end_false", "end_secret_veil", "end_secret_guardian"}


def line(speaker, text, conditions=None):
    out = {"speaker": speaker, "text": text}
    if conditions:
        out["conditions"] = conditions
    return out


def choice(text, result=None, nxt=None, conditions=None, **extra):
    out = {"text": text, "result": result, "next": nxt}
    if conditions:
        out["conditions"] = conditions
    out.update(extra)
    return out


def rework_world():
    w = load("world")
    for r in w["world_regions"]:
        if r["id"] in REGION_REQUIRES:
            r["requires_flag"] = REGION_REQUIRES[r["id"]]
            r["unlock_hint"] = UNLOCK_HINT[r["id"]]
        r["npcs"] = [n for n in r.get("npcs", []) if n["id"] not in ("kain", "tower_keeper")]
        if r["id"] == "ashen_capital":
            r["tower_gate"] = True
    for gone in ("kain", "tower_keeper"):
        w["npcs"].pop(gone, None)
    dump("world", w)


def rework_quests():
    q = load("quests")
    qs = q["quests"]
    for qid, desc in QUEST_DESC.items():
        qs[qid]["description"] = desc
    qs["q_intro"]["next"] = []
    lira = qs["q_lira"]
    lira["level_req"] = 3
    lira["objectives"][0] = {"id": "o0", "type": "tower", "target": "5", "amount": 1, "description": LIRA_TOWER_OBJ}
    dump("quests", q)


def rework_dialogues():
    d = load("story_dialogues")
    by_id = {x["dialogue_id"]: x for x in d["dialogues"]}
    ill_go = by_id["d_intro_marcus_2"]["choices"][0]["text"]
    goodbye = by_id["d_marcus_repeat"]["choices"][-1]["text"]

    intro = by_id["d_intro_marcus"]
    intro["lines"] = [intro["lines"][0], line("elder_marcus", MARCUS_1B), line("elder_marcus", MARCUS_1C)]
    m2 = by_id["d_intro_marcus_2"]
    m2["lines"] = [line("elder_marcus", t) for t in MARCUS_2]
    m2["choices"] = [choice(ill_go, "give_quest:q_forest, flag:goal_known"),
                     choice(ASK_TOWER, None, "d_intro_marcus_tower")]
    tower = {"dialogue_id": "d_intro_marcus_tower", "npc": "elder_marcus",
             "lines": [line("elder_marcus", t) for t in MARCUS_TOWER],
             "choices": [choice(ill_go, "give_quest:q_forest, flag:goal_known")]}
    m3 = by_id["d_intro_marcus_3"]
    m3["lines"][0] = line("elder_marcus", MARCUS_3A)
    m4 = by_id["d_intro_marcus_4"]
    for c in m4["choices"]:  # "I'm leaving" used to hand out the first quest without the briefing
        if c.get("result") and "give_quest:q_forest" in c["result"] and "goal_known" not in c["result"]:
            c["result"] = c["result"] + ", flag:goal_known"
    plan = {"dialogue_id": "d_marcus_plan", "npc": "elder_marcus",
            "lines": [line("elder_marcus", t) for t in MARCUS_2], "choices": [choice(goodbye)]}
    rep = by_id["d_marcus_repeat"]
    if not any(c.get("next") == "d_marcus_plan" for c in rep["choices"]):
        rep["choices"].insert(0, choice(REMIND_PLAN, None, "d_marcus_plan"))

    lira = by_id["d_lira_brother"]
    lira["lines"][1] = line("lira", LIRA_2)
    by_id["d_lira_repeat"]["lines"] = [line("lira", LIRA_REPEAT)]

    oracle = by_id["d_oracle_final"]
    old = {c["result"].split(",")[0].strip(): c for c in oracle["choices"] if c.get("result")}
    true_c, good_c, worst_c = old["end_true_unlock"], old["end_good_unlock"], old["end_worst_unlock"]
    refuse_c = next(c for c in oracle["choices"] if "oracle_refused" in (c.get("result") or ""))
    oracle["lines"] = oracle["lines"][:2] + [line("oracle", ORACLE_SIX, ["endings_seen >= 6"])]
    oracle["choices"] = [
        choice(good_c["text"], "end_good_unlock, moral_alignment_add_10, trust_add_10"),
        choice(CH_NEUTRAL, "end_neutral_unlock, knowledge_add_5"),
        choice(refuse_c["text"], "end_bad_unlock, flag:oracle_refused, betrayal_add_30, moral_alignment_add_-20"),
        choice(worst_c["text"], "end_worst_unlock, world_corruption_add_45, moral_alignment_add_-40"),
        choice(CH_CULT, "end_eradicated_unlock, hidden_reputation_add_10", None, ["quest_done:q_cult"],
               locked_ending="end_eradicated"),
        choice(CH_LIRA, "end_secret_lira_unlock, lira_trust_add_10", None, ["quest_done:q_lira"],
               locked_ending="end_secret_lira"),
        choice(true_c["text"], "end_true_unlock, flag:oracle_truth_told, knowledge_add_10", None,
               ["endings_seen >= 6"], locked_ending="end_true"),
    ]
    rep = by_id["d_oracle_repeat"]
    if not any(c.get("next") == "d_oracle_final" for c in rep["choices"]):
        rep["choices"].insert(0, choice(CHOOSE_AGAIN, None, "d_oracle_final"))

    drop = {"d_kain_secret", "d_kain_repeat", "d_tower_keeper"}
    out = []
    for x in d["dialogues"]:
        if x["dialogue_id"] in drop:
            continue
        out.append(x)
        if x["dialogue_id"] == "d_intro_marcus_2" and "d_intro_marcus_tower" not in by_id:
            out.append(tower)
        if x["dialogue_id"] == "d_marcus_repeat" and "d_marcus_plan" not in by_id:
            out.append(plan)
    d["dialogues"] = out
    dump("story_dialogues", d)


def rework_endings():
    e = load("story_endings")
    out = []
    for x in e["endings"]:
        eid = x["ending_id"]
        if eid in REMOVED_ENDINGS:
            continue
        x["secret_hint"] = HINTS[eid]
        x["requires_ng_plus"] = False
        if eid == "end_true":
            x["unlock_conditions"] = {"ending_flags": ["end_true_unlock"], "endings_seen": len(NORMAL_ENDINGS)}
        else:
            x["unlock_conditions"] = {"ending_flags": [f"{eid}_unlock"]}
        out.append(x)
    e["endings"] = out
    dump("story_endings", e)


def rework_secrets():
    s = load("story_secrets")
    s["secrets"] = [x for x in s["secrets"] if x["entry_id"] != "secret_kain_cult"]
    dump("story_secrets", s)


if __name__ == "__main__":
    rework_world()
    rework_quests()
    rework_dialogues()
    rework_endings()
    rework_secrets()
    print("story data reworked")

"""0.11 endings: the true ending's gate and the epilogue codas.

* The true ending needs the six normal endings AND the Knot on floor 100 untied
  (flag ``loom_unknotted``: the Last Thread in hand and the Index read). The Oracle's choice
  stays visible, dimmed, with the hint.
* Conditions use director.check_condition: " | " binds loosest, then " & ", then "!".
* Every ending gets codas: extra epilogue paragraphs chosen by what this run did — who lived,
  who left, who the hero shares his life with. ``director.ending_text`` adds every coda whose
  condition holds and whose ``endings`` list (if any) has the ending.

Idempotent: run it again after editing.    python tools/content/build_endings.py
"""
import json
import os

from common import L, ROOT

TRUE_HINT = L("Six endings seen, and the Knot on floor 100 untied. The Knot listens only to someone holding the Last Thread "
              "who has read the Index.",
              "Шесть концовок увидены, и Узел на сотом этаже развязан. Узел слушает только того, кто держит Последнюю нить "
              "и прочёл Указатель.")

GOOD_SIDE = ["end_good", "end_neutral", "end_true", "end_secret_lira", "end_false"]
DARK_SIDE = ["end_bad", "end_worst", "end_eradicated"]

CODAS = [
    # ---- people
    dict(id="ivo_lived", cond="flag:ivo_spared | flag:ivo_saved", endings=GOOD_SIDE + ["end_bad"],
         text=L("Ivo kept the stair-house on the twenty-seventh floor. Climbers who could not go on slept there for "
                "free, and he never asked which of them had thought about pushing someone.",
                "Иво остался смотрителем дома на двадцать седьмом этаже. Те, кто не мог идти дальше, ночевали там "
                "бесплатно, и он никогда не спрашивал, кто из них думал столкнуть другого.")),
    dict(id="ivo_dead", cond="!alive:ivo", text=L(
        "Nobody keeps the stair-house any more. The door is open, and the climbers who pass it do not stop.",
        "Дом на лестнице больше некому держать. Дверь открыта, и те, кто проходит мимо, не останавливаются.")),
    dict(id="corvin_trusted", cond="flag:corvin_trusted & alive:corvin", text=L(
        "Corvin went back to the Registry and asked for the lowest post they had. He audits the ledgers now. "
        "Twice a year he finds an entry that should not be there, and crosses it out himself.",
        "Корвин вернулся в Реестр и попросил самую низкую должность. Теперь он сверяет книги. "
        "Дважды в год он находит запись, которой там быть не должно, и вычёркивает её сам.")),
    dict(id="corvin_missing", cond="!alive:corvin", text=L(
        "Corvin's name stayed on the public board for a season after he vanished. Then someone scraped it off, and "
        "the space was left blank.",
        "Имя Корвина ещё сезон висело на общей доске после того, как он исчез. Потом кто-то его соскоблил, "
        "и место осталось пустым.")),
    dict(id="lira_lived", cond="alive:lira & flag:lira_saved | alive:lira & !flag:lira_died_again",
         endings=["end_good", "end_neutral", "end_true", "end_false"],
         text=L("Lira went back to the forest road with a sword she had not had before. She does not talk about the Tower. "
                "When a traveller asks her the way to it, she gives the wrong one.",
                "Лира вернулась на лесную дорогу с мечом, которого у неё прежде не было. О Башне она не говорит. "
                "Когда путник спрашивает у неё дорогу туда, она показывает неверную.")),
    dict(id="lira_dead", cond="!alive:lira", text=L(
        "{player_name} carried a ribbon that was not his for the rest of that life. In the next one he would carry it again.",
        "{player_name} до конца той жизни носил ленту, которая ему не принадлежала. В следующей он понесёт её снова.")),
    dict(id="orchard", cond="flag:orchard_spared", text=L(
        "The grey orchard on the eleventh stratum fruited the next spring. Nobody has eaten the fruit yet. "
        "Everyone is waiting for someone else to try.",
        "Серый сад на одиннадцатом ярусе следующей весной дал плоды. Их ещё никто не ел: "
        "все ждут, когда попробует кто-то другой.")),
    dict(id="bell", cond="flag:tide_bell_silenced", text=L(
        "The Drowned Stair is quiet now. People who lived there say they sleep worse without the bell.",
        "На Затопленной лестнице теперь тихо. Те, кто там живёт, говорят, что без колокола спят хуже.")),
    # ---- romance (relations.outcome())
    dict(id="rom_alone", cond="partners == 0", endings=GOOD_SIDE, text=L(
        "{player_name} walked home alone. It was his choice, and on most evenings it still felt like one.",
        "{player_name} возвращался домой один. Он сам так решил, и почти каждый вечер это всё ещё казалось решением.")),
    dict(id="rom_partner", cond="partners == 1 & spouses == 0", text=L(
        "{partners} was waiting at the foot of the Tower. Neither of them said anything clever. They went to find "
        "somewhere to eat.",
        "У подножия Башни его ждала {partners}. Никто из них не сказал ничего умного. Они пошли искать, где поесть.")),
    dict(id="rom_married", cond="spouses == 1 & partners <= 2", text=L(
        "{player_name} and {partners} were married in the capital, in a small room, with more witnesses than chairs.",
        "{player_name} и {partners} поженились в столице, в маленькой комнате, где свидетелей было больше, чем стульев.")),
    dict(id="rom_two_wives", cond="spouses == 2 & partners == 2", text=L(
        "{partners} both married him, on the same day, after a long evening of terms he was not invited to. "
        "The house has two kitchens. He is allowed in neither without asking.",
        "{partners} вышли за него в один день, после долгого вечера переговоров, на которые его не позвали. "
        "В доме две кухни. Ни в одну он не входит без спроса.")),
    dict(id="rom_household", cond="partners >= 3", text=L(
        "The house that {partners} share with him is loud, and it is never empty. Each of them chose it, "
        "knowing about the others. He tries every day to deserve that.",
        "Дом, где с ним живут {partners}, шумный и никогда не пустует. Каждая выбрала его, зная о других. "
        "Он каждый день старается этого заслуживать.")),
    dict(id="rom_left", cond="romance_ended:lira | romance_ended:saelis | romance_ended:dara | romance_ended:nadira "
                             "| romance_ended:merchant_elena", text=L(
        "Not everyone who once waited for him stayed. He remembers which promises he broke, and to whom.",
        "Не все, кто когда-то его ждал, остались. Он помнит, какие обещания нарушил и кому.")),
    # ---- the Tower itself
    dict(id="knot", cond="flag:loom_unknotted", text=L(
        "On the hundredth floor the Knot hangs loose. The Tower still stands. It no longer starts the year over.",
        "На сотом этаже Узел висит развязанным. Башня по-прежнему стоит. Но год она больше не начинает заново.")),
    dict(id="index", cond="flag:index_read & !flag:loom_unknotted", text=L(
        "He knows what the Index said: how many times this has happened, and to whom. He has not told anyone. "
        "He is not sure who would believe it.",
        "Он знает, что сказано в Указателе: сколько раз это уже было и с кем. Он никому не рассказал. "
        "Он не уверен, что ему бы поверили.")),
]


def _load(rel):
    with open(os.path.join(ROOT, "data", rel), encoding="utf-8") as fh:
        return json.load(fh)


def _dump(rel, data):
    with open(os.path.join(ROOT, "data", rel), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)


def main():
    e = _load("story_endings.json")
    for x in e["endings"]:
        if x["ending_id"] == "end_true":
            x["unlock_conditions"] = {"ending_flags": ["end_true_unlock"], "endings_seen": 6, "flags": ["loom_unknotted"]}
            x["secret_hint"] = TRUE_HINT
    e["codas"] = [{"id": c["id"], "if": c["cond"], "endings": c.get("endings", []), "text": c["text"]} for c in CODAS]
    _dump("story_endings.json", e)

    d = _load("story_dialogues.json")
    for x in d["dialogues"]:
        if x["dialogue_id"] != "d_oracle_final":
            continue
        for c in x["choices"]:
            if "end_true_unlock" in (c.get("result") or ""):
                c["conditions"] = ["endings_seen >= 6", "flag:loom_unknotted"]
                c["lock_hint"] = TRUE_HINT
    _dump("story_dialogues.json", d)
    print(f"true ending gated on the Knot; {len(CODAS)} codas")


if __name__ == "__main__":
    main()

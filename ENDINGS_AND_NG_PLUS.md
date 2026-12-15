# ENDINGS_AND_NG_PLUS.md — Концовки и новые циклы

> Документ собран из данных игры скриптом `tools/content/build_docs.py`. Цифры посчитаны по файлам, а не вписаны вручную.

**Концовок:** 8 (6 обычных, тайная концовка Лиры, истинная) · **продолжений эпилога:** 16

## Концовки

| Концовка | Категория | Как открыть |
|---|---|---|
| Пересоздание / Re-creation | true | Шесть концовок увидены, и Узел на сотом этаже развязан. Узел слушает только того, кто держит Последнюю нить и прочёл Указатель. |
| Память Первого Охотника / Memory of the First Hunter | secret | Завершите «Брат Лиры» до Чёрного замка, затем выберите Лиру у Оракула. |
| Искоренение Культа / Eradication of the Cult | eradicated | Завершите «Корни Глубины» до Чёрного замка, затем выберите это у Оракула. |
| Падение Завес / Fall of the Veils | worst | У Оракула позвольте миру сгореть. |
| Раскол Федерации / Schism of the Federation | bad | У Оракула откажитесь выбирать. |
| Хранитель Печати / Keeper of the Seal | good | У Оракула выберите снова запечатать Ашрона. |
| Стихийное равновесие / Elemental Balance | neutral | У Оракула верните Сердца стихиям. |
| Ложный покой / False Peace | false | У Оракула попросите позволить вам забыть. |

Истинная концовка: все шесть обычных концовок увидены (в любых циклах) и Узел на 100-м этаже развязан (`flag:loom_unknotted`: нужна Последняя нить и прочитанный Указатель). Выбор у Оракула виден заранее, но затемнён и показывает подсказку.

## Эпилог по сценам

Эпилог показывается страницами: основной текст концовки, затем каждое продолжение, условие которого выполнено в этом прохождении.

| Продолжение | Условие | Только для |
|---|---|---|
| ivo_lived | `flag:ivo_spared | flag:ivo_saved` | end_good, end_neutral, end_true, end_secret_lira, end_false, end_bad |
| ivo_dead | `!alive:ivo` | все |
| corvin_trusted | `flag:corvin_trusted & alive:corvin` | все |
| corvin_missing | `!alive:corvin` | все |
| lira_lived | `alive:lira & flag:lira_saved | alive:lira & !flag:lira_died_again` | end_good, end_neutral, end_true, end_false |
| lira_dead | `!alive:lira` | все |
| orchard | `flag:orchard_spared` | все |
| bell | `flag:tide_bell_silenced` | все |
| rom_alone | `partners == 0` | end_good, end_neutral, end_true, end_secret_lira, end_false |
| rom_partner | `partners == 1 & spouses == 0` | все |
| rom_married | `spouses == 1 & partners <= 2` | все |
| rom_two_wives | `spouses == 2 & partners == 2` | все |
| rom_household | `partners >= 3` | все |
| rom_left | `romance_ended:lira | romance_ended:saelis | romance_ended:dara | romance_ended:nadira | romance_ended:merchant_elena` | все |
| knot | `flag:loom_unknotted` | все |
| index | `flag:index_read & !flag:loom_unknotted` | все |

## Между циклами

- Увиденные концовки, найденные реликвии и слияния, встреченные персонажи хранятся в профиле NG+.
- Реликвии с отметкой «между циклами» возвращаются в начале нового цикла.
- Воспоминания (`mem_NNN`) на каждом 5-м этаже: в первом цикле герой знает мало, позже — больше.
- Условие `cycle >= N` открывает часть разговоров и уникальные формы техник.

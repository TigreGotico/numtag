# Slavic languages

<!-- agent-hint
covers: What numtag reads in Russian, Ukrainian, Belarusian, Bulgarian, Macedonian, Polish, Czech, Slovak, Slovene, Croatian, Bosnian and Serbian.
source: numtag/lexicon/{ru,uk,be,bg,mk,pl,cs,sk,sl,hr,bs,sr}.json, the same names under tests/gold/*.jsonl
generated: no
verify: sed '/^\x60\x60\x60/d' docs/languages/slavic.md | python -m doctest -o NORMALIZE_WHITESPACE /dev/stdin && PYTHONPATH=tests python -c $'import re,sys\nfrom pathlib import Path\nfrom test_gold import score_file\nrows=re.findall(r"lexicon/([\\w-]+)\\.json\\x60 \\| \\w+ \\| (\\d+) \\| (\\d+) \\|",Path(sys.argv[1]).read_text())\ngot=[(r[0],str(s.rows),str(s.correct)) for r in rows for s in [score_file(Path("tests/gold/"+r[0]+".jsonl"))]]\nbad=[r for r,g in zip(rows,got) if r!=g]\nn=len(re.findall(r"^\\|.*lexicon/",Path(sys.argv[1]).read_text(),re.M))\nprint(len(rows),"rows",n,"table rows",len(bad),"wrong",bad)\nsys.exit(1 if bad or not rows or n!=len(rows) else 0)' docs/languages/slavic.md
see: ../rulings.md, ../adding-a-language.md
-->

numtag reads Russian, Ukrainian, Belarusian, Bulgarian, Macedonian, Polish, Czech, Slovak, Slovene, Croatian, Bosnian and Serbian. The number words decline, and each lexicon lists each case form as a word.

| Language | Tags | Lexicon | Default scale | Gold rows | Rows that pass |
|---|---|---|---|---|---|
| Russian | every `ru` tag | `numtag/lexicon/ru.json` | short | 229 | 228 |
| Ukrainian | every `uk` tag | `numtag/lexicon/uk.json` | short | 184 | 184 |
| Belarusian | every `be` tag | `numtag/lexicon/be.json` | short | 184 | 184 |
| Bulgarian | every `bg` tag | `numtag/lexicon/bg.json` | short | 163 | 163 |
| Macedonian | every `mk` tag | `numtag/lexicon/mk.json` | long | 163 | 163 |
| Polish | every `pl` tag | `numtag/lexicon/pl.json` | long | 167 | 167 |
| Czech | every `cs` tag | `numtag/lexicon/cs.json` | long | 185 | 184 |
| Slovak | every `sk` tag | `numtag/lexicon/sk.json` | long | 154 | 154 |
| Slovene | every `sl` tag | `numtag/lexicon/sl.json` | long | 166 | 166 |
| Croatian | every `hr` tag | `numtag/lexicon/hr.json` | long | 183 | 182 |
| Serbian | every `sr` tag | `numtag/lexicon/sr.json` | long | 149 | 149 |

The gold rows are in `tests/gold/<lexicon>.jsonl`. Each row holds a sentence, the numbers in it, and the source of its reading. Bosnian (every `bs` tag, long scale) has no gold rows: its lexicon extends the Croatian one, and `tests/test_lexicon_bs.py` tests the words that it adds. No native speaker has checked these lexicons or their gold rows.

## Tens and units

```python
>>> from numtag import tag_numbers
>>> def read(text, lang):
...     return [(m.text, m.value) for m in tag_numbers(text, lang)]
>>> read('двадцать пять', 'ru')
[('двадцать пять', '25')]
>>> read('dwadzieścia pięć', 'pl')
[('dwadzieścia pięć', '25')]
>>> read('dvacet pět', 'cs')
[('dvacet pět', '25')]
>>> read('pětadvacet', 'cs')
[('pětadvacet', '25')]
>>> read('petindvajset', 'sl')
[('petindvajset', '25')]
```

Every word of a Russian cardinal declines, so a ten in the genitive, dative or another oblique case takes a unit in the same case. "двадцати девяти" is 29. In the clock "без двадцати девять" (twenty to nine), the genitive "двадцати" and the nominative "девять" are two numbers. A ten in the nominative takes any unit after it.

```python
>>> read('двадцати девяти', 'ru')
[('двадцати девяти', '29')]
>>> read('без двадцати девять', 'ru')
[('двадцати', '20'), ('девять', '9')]
>>> read('без двадцати пяти девять', 'ru')
[('двадцати пяти', '25'), ('девять', '9')]
```

A unit ordinal joins a ten from twenty up, and never ten: the ordinals from 11th to 19th are words of their own ("одиннадцатый"). So "десять первых лет" is 10 and 1st, and "двадцать первых" is 21st. In Russian, ten and a part word are a fraction: "десять пятых" is 2.

```python
>>> read('десять первых лет', 'ru')
[('десять', '10'), ('первых', '1')]
>>> read('двадцать первых', 'ru')
[('двадцать первых', '21')]
>>> read('deset prvních let', 'cs')
[('deset', '10'), ('prvních', '1')]
```

## Examples from the gold rows

```python
>>> read('Ответ: три тысячи.', 'ru')
[('три тысячи', '3000')]
>>> read('Это пятый этаж.', 'ru')
[('пятый', '5')]
>>> read('Відповідь: три тисячі.', 'uk')
[('три тисячі', '3000')]
>>> read('Це сотий поверх.', 'uk')
[('сотий', '100')]
>>> read('Той плати хиляда лева.', 'bg')
[('хиляда', '1000')]
>>> read('Това е пети етаж.', 'bg')
[('пети', '5')]
>>> read('Wynik to tysiąc.', 'pl')
[('tysiąc', '1000')]
>>> read('To setna rocznica.', 'pl')
[('setna', '100')]
>>> read('Výsledek je tisíc.', 'cs')
[('tisíc', '1000')]
>>> read('Je to stý den.', 'cs')
[('stý', '100')]
>>> read('Bolo ich dvetisíc.', 'sk')
[('dvetisíc', '2000')]
>>> read('Je to stý deň.', 'sk')
[('stý', '100')]
>>> read('Rezultat je tisoč.', 'sl')
[('tisoč', '1000')]
>>> read('To je prvi dan.', 'sl')
[('prvi', '1')]
>>> read('Bilo ih je tisuća.', 'hr')
[('tisuća', '1000')]
>>> read('To je prvi dan.', 'hr')
[('prvi', '1')]
```

## Czech "jednou"

Czech "jednou" is the instrumental of "jedna" and also the adverb "once". Alone, it gets the low score 0.4 for a word with a second meaning.

```python
>>> from numtag import tag_numbers
>>> [(m.text, m.value, m.confidence) for m in tag_numbers('Ahoj ještě jednou.', 'cs')]
[('jednou', '1', 0.4)]
```

> SSJČ, "jednou": "jednou čísl. nás. příslovečná 1. k jeden; jedenkrát: j. dvě jsou dvě; j. za den"; "4. kdysi; někdy: byl j. jeden král"

## Counted hundreds nouns

A count and the noun for a group of a hundred write the hundreds of a cardinal, as "petsto" does. A scale word after them counts them. This holds for Croatian "stotina", Czech "stovka", Polish "setka", Russian "сотня", Ukrainian "сотня" and Serbian "stotina", in each case form that takes a count. Croatian "stotinu" is the hundred "sto". A half after the count adds half a hundred, so "pet i pol stotina" is 550. A count of a thousand or more takes no hundreds noun, so a year before "stotine ljudi" stays a year.

```python
>>> read('pet stotina tisuća', 'hr')
[('pet stotina tisuća', '500000')]
>>> read('stotinu tisuća ljudi', 'hr')
[('stotinu tisuća', '100000')]
>>> read('pet i pol stotina ljudi', 'hr')
[('pet i pol stotina', '550')]
>>> read('Godine 1995 stotine ljudi', 'hr')
[('1995', '1995')]
>>> read('pět stovek tisíc', 'cs')
[('pět stovek tisíc', '500000')]
>>> read('пять сотен тысяч', 'ru')
[('пять сотен тысяч', '500000')]
>>> read('pet stotina hiljada', 'sr')
[('pet stotina hiljada', '500000')]
```

> Hrvatski pravopis (Institut za hrvatski jezik i jezikoslovlje), 5.4.1. Jednorječnice: "glavni brojevi stotice do 1000: sto ili stotinu"; "Stotice do 1000 mogu se pisati i kao sveza glavnoga broja i imenice stotina: četiri stotine, devet stotina."

## Serbian in two scripts

The Serbian lexicon lists its words in the Latin script. Each Cyrillic letter reads as its Latin letter or digraph, so a text in either script reads. A date names its day with the genitive ordinal, and a year ends in an ordinal.

```python
>>> read('Видимо се двадесет петог маја.', 'sr')
[('двадесет петог', '25')]
>>> read('To se desilo dve hiljade dvadeset pete godine.', 'sr')
[('dve hiljade dvadeset pete', '2025')]
>>> read('Хиљаду и једна ноћ', 'sr')
[('Хиљаду и једна', '1001')]
>>> read('Rođen je 25. avgusta.', 'sr')
[('25', '25')]
```

> Vikipedija (sr), "Редни број": "Када се редни број пише цифрама тада се иза броја додаје тачка да би се разликовало од обичног броја: 13. страна, 25. август, 3. спрат."

## Bosnian and Croatian

The Bosnian lexicon extends the Croatian one. It reads every Croatian word and adds "hiljada", "milion", "bilion", their case forms and their ordinals. `spell` writes the Bosnian word of each pair below. A group with no count, or a part, takes the scale word after it into an amount with no value, so "desetine hiljada ljudi" and "četvrt miliona" hold no number.

```python
>>> from numtag import SpokenForm, spell
>>> read('dvije hiljade i petsto', 'bs')
[('dvije hiljade i petsto', '2500')]
>>> read('tisuću dvjesto osam', 'bs')
[('tisuću dvjesto osam', '1208')]
>>> spell('2500', 'bs')[0].text, spell('2500', 'hr')[0].text
('dvije hiljade petsto', 'dvije tisuće petsto')
>>> spell('1985', 'bs', form=SpokenForm.ORDINAL, gender='feminine')[0].text
'hiljadu devetsto osamdeset peta'
```

> Halilović, Pravopis bosanskoga jezika, § 333, gives hiljada beside tisuća and milion beside milijun.

## The scale

Each lexicon sets its default scale from these sources. Pass `scale="long"` or `scale="short"` to read the large scale words in the other scale. Read [../number-scale.md](../number-scale.md).

Russian, short scale:

> CLDR RBNF ru renders 10^9 as "один миллиард" and 10^12 as "один триллион": Russian names 10^9 "миллиард" and counts the -illions in the short scale. Wiktionary (en), "триллион": "trillion".

Ukrainian, short scale:

> Кравчук, Янченко, «Математика 5» (2022), p. 31: "1 000 000 000 000 — один трильйон", "1 000 000 000 000 000 — один квадрильйон", "1 000 000 000 000 000 000 — один квінтильйон"

> СУМ-11 (1970), p. 186, «більйон»: "Назва числа 1 000 000 000 і його цифрового позначення; тисяча мільйонів"

The word "більйон" is a second name of "мільярд", 10^9. This departs from CLDR RBNF uk, which gives it 10^12. The word "більярд" keeps the 10^15 of CLDR, although СУМ-20 has only the game ([#975](https://github.com/TigreGotico/numtag/issues/975)). `spell` writes "мільярд", "трильйон" and "квадрильйон".

```python
>>> read('два більйони', 'uk')
[('два більйони', '2000000000')]
>>> read('сім більярдів', 'uk')
[('сім більярдів', '7000000000000000')]
```

Belarusian, short scale:

> CLDR RBNF be has the rule words "one{мільярд}" for 10^9 and "one{трыльён}" for 10^12: Belarusian names 10^9 "мільярд" and counts the -illions in the short scale.

Bulgarian, short scale:

> CLDR RBNF bg renders 10^9 as "един милиард" and 10^12 as "един трилион": Bulgarian names 10^9 "милиард" and counts the -illions in the short scale.

Macedonian, long scale:

> Дигитален речник на македонскиот јазик, "билион": "Број што изразува вредност од милион милиони."

Polish, long scale:

> CLDR RBNF pl renders 10^9 as "miliard" and 10^12 as "bilion": Polish counts in the long scale. Wiktionary (en), "bilion": "trillion", 10^12.

Czech, long scale:

> CLDR RBNF cs renders 10^9 as "jedna miliarda" and 10^12 as "jeden bilión": Czech counts in the long scale. Internetová jazyková příručka (ÚJČ AV ČR), "bilion": "milion milionů".

Slovak, long scale:

> CLDR RBNF sk renders 10^9 as "jedna miliarda" and 10^12 as "jeden bilión": Slovak counts in the long scale.

Slovene, long scale:

> CLDR RBNF sl renders 10^9 as "ena milijarda" and 10^12 as "en bilijon": Slovene counts in the long scale.

Croatian, long scale:

> CLDR RBNF hr renders 10^9 as "jedna milijarda" and 10^12 as "jedan bilijun": Croatian counts in the long scale.

Serbian, long scale:

> Vikipedija (sr), "Билион": "Билион је назив за позитиван природан број који се записује као 1.000.000.000.000".
Ukrainian and Czech also name the higher powers. A name in "-ильйон" or "-ilion" counts in the chosen scale, as "трильйон" does. A name in "-ильярд" or "-iarda" exists only in the long scale, so it has one value under either scale.

```python
>>> from numtag import tag_numbers
>>> [(m.text, m.value) for m in tag_numbers('сім квадрильйонів', 'uk')]
[('сім квадрильйонів', '7000000000000000')]
>>> [(m.text, m.value) for m in tag_numbers('сім квадрильйонів', 'uk', scale='long')]
[('сім квадрильйонів', '7000000000000000000000000')]
>>> [(m.text, m.value) for m in tag_numbers('сім трильярдів', 'uk')]
[('сім трильярдів', '7000000000000000000000')]
>>> [(m.text, m.value) for m in tag_numbers('jeden trilion jedna', 'cs')]
[('jeden trilion jedna', '1000000000000000001')]
```

Each word and each setting in a lexicon carries the source of its rule. [../lexicon-format.md](../lexicon-format.md) describes the lexicon format.

## Belarusian: "другі" and "сарака"

"другі" is the ordinal of 2, and it is also the pronoun "another". Each of its forms has a low confidence. "сарака" is the genitive of "сорак" (40) and has one meaning: the bird is "сарока".

"трэці" is the ordinal of 3, and it is also the plural of "трэць" (a third). After "дзве", "тры" or "чатыры" it is the part: "дзве трэці" is 2/3. Each other count takes the genitive plural "трацей", so after it "трэці" is the ordinal: "чатырнаццаць трэці" is 14 and the third. "два" counts no feminine noun, so "дваццаць два трэці" is 22 and the third. After digits it is the ordinal too, as "треті" is in Ukrainian.

numtag reads the official spelling. It does not read the words of the older spelling, such as "дзьве" (2) and "дзьвесьце" (200): "дваццаць дзьве" gives 20 only.

```python
>>> [(m.text, m.value, m.confidence < 0.5) for m in tag_numbers('у другой палове дня', 'be')]
[('другой', '2', True), ('палове', '0.5', True)]
>>> read('Мы плацім гаспадару сарака.', 'be')
[('сарака', '40')]
>>> read('дзве трэці', 'be'), read('у дзве тысячы чатырнаццаць трэці раз', 'be')
([('дзве трэці', '2/3')], [('дзве тысячы чатырнаццаць', '2014'), ('трэці', '3')])
>>> read('у 2014 трэці раз', 'be')
[('2014', '2014'), ('трэці', '3')]
>>> read('дваццаць дзьве', 'be')
[('дваццаць', '20')]
```

## Macedonian: the joiner and the counting forms

"и" stands before the last part of a number: "триста дваесет и пет" is 325. Правопис на македонскиот јазик (2017), § 170, gives this rule. Printed text also leaves the "и" out, or repeats it, so the reader takes each form.

A count of men has its own forms, "двајца" and "петмина", and a number word takes the article: "двете", "вториот". An approximate count in "-ина", as "триесетина", names no exact number and gives none.

"шестото" is "the sixth", and it is also the neuter of "шестоти" (600th). The reader takes the sixth, so "илјада и шестото" is 1006 and never 1600.

```python
>>> read('триста дваесет и пет', 'mk')
[('триста дваесет и пет', '325')]
>>> read('сто дваесет и седуммина', 'mk')
[('сто дваесет и седуммина', '127')]
>>> read('вториот чин', 'mk')
[('вториот', '2')]
>>> read('пред триесетина минути', 'mk')
[]
>>> read('илјада и шестото', 'mk')
[('илјада и шестото', '1006')]
```

"четврт" is the ordinal "fourth", and it is also two nouns: a district of a town ("градска четврт") and a quarter ("четврт кило"). So the lone word reads as 4 with the confidence 0.4. The usual form of the ordinal, "четврти", is sure.

```python
>>> [(m.text, m.value, m.confidence) for m in tag_numbers('старата градска четврт', 'mk')]
[('четврт', '4', 0.4)]
>>> [(m.text, m.value, m.confidence) for m in tag_numbers('четврти кат', 'mk')]
[('четврти', '4', 1.0)]
```

## Bulgarian: the joiner of an ordinal

The plural part word has the form of the masculine ordinal: "пети" is "fifths" and also "fifth". An ordinal of several words has "и" before its last word, so "сто и пети" is the 105th. With no "и", and where the words end, the count is over the parts: "сто пети" is 100/5. The confidence is low, because people write the ordinal without the "и" too. "десет трети" is sure: 13th is one word. Before a word the ordinal stays, because a text can leave the "и" out: "сто пети ред" is the 105th. After a ten it stays where the words end too: "двайсет пети" is the 25th, as no text that was read has such a count of parts. A form that names no parts, as "сто пета", is an ordinal in each place.

```python
>>> read("хиляда и четвърти", "bg"), read("хиляда четвърти", "bg")
([('хиляда и четвърти', '1004')], [('хиляда четвърти', '250')])
>>> read("десет трети", "bg"), read("двайсет трети", "bg")
([('десет трети', '10/3')], [('двайсет трети', '23')])
```

> Georgiev, "За някои колебания при употребата на съставни числителни" (2024), after Nitsolova 2023, p. 132: "съюзът и се поставя само пред последната единица, напр. сто двайсет и три"; on the ordinals: "При редните числителни не се наблюдава такова колебание (двайсет и първият, двайсет и вторият)"

## Bulgarian numbers with no noun

The Bulgarian words for 1 and 2 change with the gender: "един", "една", "едно" and "два", "две", "две". With no `gender`, [`spell`](../writing-numbers.md) writes the neuter, the form of a number that counts nothing. For a number that counts something, pass the gender of the noun, also when the text leaves the noun out.

| The number | `gender` | 21 |
|---|---|---|
| stands alone, as the number of a menu item or in a sum | none | двайсет и едно |
| counts a masculine noun: "лева" | `"masculine"` | двайсет и един |
| counts a feminine noun: "минути", also in the time "шест и двайсет и една" | `"feminine"` | двайсет и една |
| counts a neuter noun: "евро" | `"neuter"` | двайсет и едно |

```python
>>> from numtag import spell
>>> [spell(n, "bg", first=True)[0].text for n in ("1", "2", "21")]
['едно', 'две', 'двайсет и едно']
>>> [spell("21", "bg", gender=gender, first=True)[0].text for gender in ("masculine", "feminine", "neuter")]
['двайсет и един', 'двайсет и една', 'двайсет и едно']
```

The words "хиляда" (thousand) and "милион" (million) set the gender of their own count: "две хиляди" and "два милиона", with any `gender`. The `gender` of the call changes only the last word: 2002 with `gender="masculine"` is "две хиляди и два".

Pass no `gender` for a value that reads with "цяло" (whole), also before a noun. The whole part counts the neuter "цяло", so the number of "2,5 лева", `"2.5"` for `spell`, is "две цяло и пет". A masculine or a feminine `gender` gives a wrong whole part, "два цяло и пет" for 2.5 and "една цяло и пет" for 1.5 ([#745](https://github.com/TigreGotico/numtag/issues/745)). A value such as `"2.00"` reads as the whole number 2, so it takes the gender of the noun.

```python
>>> spell("2.5", "bg", first=True)[0].text
'две цяло и пет'
```

Some of these forms follow only the CLDR rule, and the lexicon marks them SILVER. Above 99, the sources print the neuter of 1001 and 62 892, but not "сто и две" (102). They also do not print a last 1 or 2 in the decimals, as in "нула цяло и едно" (0.1).

> Ванина Сумрова, ИБЕ БАН, «Не една и две грешки» (в. «Аз-буки», бр. 2, 2025; https://ibl.bas.bg/pishi_pravilno/ne-edna-i-dve-greshki/): of "петдесет и едно" and "двайсет и едно", which it corrects where a noun is meant: "се изговаря просто названието на числото, вместо да се има предвид броят на предметите, и числителното да се съгласува с рода на съществителното, което ги назовава"

> CLDR RBNF bg (common/rbnf/bg.xml, unicode-org/cldr c0b65ae; scripts/cldr/bg.xml), %spellout-numbering "0: =%spellout-cardinal-neuter=;"

> P. Kancheva, «Числително име», Medical University Sofia, 2016 (https://deos.mu-sofia.bg/sector_bulgarian_programs/materiali/grammar/7%20numerale.pdf): "1001 хиляда и едно", "62 892 шестдесет и две хиляди осемстотин деветдесет и две", "1.25 - едно цяло и двадесет и пет", "2.365 - две цяло и триста шестдесет и пет"

## Croatian "jedna stotina"

Croatian "jedna stotina" is a homograph. The noun "stȍtina" is a group of a hundred, and "stotìna" is the hundredth part, so "jedna stotina" is 100 or 1/100. The phrase reads the frequent count 100 at the score of a homograph, as "A score" does in English. A count above one keeps the sure reading.

```python
>>> [(m.text, m.value, m.confidence) for m in tag_numbers("Na skupu je bila jedna stotina ljudi.", "hr")]
[('jedna stotina', '100', 0.4)]
>>> read("Na skupu je bilo pet stotina ljudi.", "hr")
[('pet stotina', '500')]
```

> Hrvatski jezični portal, "stȍtina": "100 izbrojanih jedinica čega uzetih kao cjelina"; "stotìna": "stoti dio jednog cijelog, ob. u zn. maleni dio čega". Hrvatski pravopis, 5.4.2. Višerječnice: "jedna stotina (1/100)".

## Decimal digits before a part word

Digits after a decimal marker are the decimal digits only when no part word follows them. Before a power of ten they are its numerator, as words are: Russian "2 целых 5 сотых", Czech "2 celé 5 setin", Slovene "2 celi 5 stotink" and Croatian "2 cijela 5 stotinki" are 2.05. Before any other part word they are no decimal digits, so "2 целых 3 пятых" is no 2.3.

```python
>>> read("Ответ: 2 целых 5 сотых.", "ru")
[('2 целых 5 сотых', '2.05')]
>>> read("Rezultat je dve celi pet stotink.", "sl")
[('dve celi pet stotink', '2.05')]
```

> Slovar slovenskega knjižnega jezika (SSKJ², Fran), "stotinka" (knowledge/wiki/audits/numtag/follow-up-prs/sources/sl/fran-stotinka.txt): "del na sto enakih delov razdeljene merske enote", "mat. ena cela, pet stotink 1,05"

Words follow the same rule. A count before a part word that is no power of ten is the numerator of that part, never a decimal digit. In Russian, Ukrainian and Belarusian the whole part, "целых" and the fraction add, with or without "и": "две целых три пятых" is 2 3/5, and Ukrainian "дві цілих і п'ять десятих" is 2.5.

```python
>>> read("Ответ: две целых три пятых.", "ru")
[('две целых три пятых', '2.6')]
>>> read("Відповідь: дві цілих три п'ятих.", "uk")
[("дві цілих три п'ятих", '2.6')]
>>> read("дві цілих і п'ять десятих", "uk"), read("сем цэлых і пяць дзясятых", "be")
([("дві цілих і п'ять десятих", '2.5')], [('сем цэлых і пяць дзясятых', '7.5')])
```

> Д. Э. Розенталь, "Справочник по правописанию и литературной правке", 4th edition (1985), § 45, item 3: "три целых и шесть седьмых"
>
> Г. М. Колісник, І. В. Смаглій, Числівник (ДВНЗ УДХТУ, 2013), p. 22: "Змішані дроби можна читати як дві цілих і одна третя або дві цілих одна третя"

## Case endings after digits

Polish texts add the end of the number word to digits: "30-stu" is "trzydziestu", and "16-sto" is the first part of "szesnastoletni". The ending changes no value, also where it is a number word elsewhere. A scale word after it still multiplies. A longer word after the hyphen keeps its value: "40-tysięczny" is the ordinal of 40000.

```python
>>> read("Ali Baba i 40-stu rozbójników", "pl"), read("dla stu osób", "pl")
([('40', '40')], [('stu', '100')])
>>> read("ponad 30-stu tysięcy ludzi", "pl"), read("40-tysięczny tłum", "pl")
([('30-stu tysięcy', '30000')], [('40-tysięczny', '40000')])
```

> Poradnia Językowa PWN, M. Bańko: "Czy można napisać 20-stu lub 20-tu?", "Tak pisano przed wojną, obecne przepisy jednak tego nie akceptują."

Russian, Ukrainian and Czech texts write the endings of cardinals in the same way. The norms call the endings wrong, but texts have them.

```python
>>> read("около 5-ти тысяч человек", "ru"), read("більше 10-ти мільйонів", "uk")
([('5-ти тысяч', '5000')], [('10-ти мільйонів', '10000000')])
>>> read("před 50-ti miliony lety", "cs")
[('50-ti miliony', '50000000')]
```

An ending that is also the ending of an ordinal has its own rule: [Counts with the ending of an ordinal](#counts-with-the-ending-of-an-ordinal).

> Грамота.ру: "Количественные числительные пишутся без наращений"

## Plural part words that are also ordinals

In Russian, Ukrainian, Belarusian and Polish the plural part word has the form of the plural ordinal: "пятых" is "fifths" and also "fifth". A fraction in digits is written with a slash, so digits before such a word count things and the word is the ordinal: "3 пятых класса" is three fifth-grade classes. A count in words keeps the fraction, and a part word that is no ordinal form, as "четверти", keeps the fraction after digits too.

```python
>>> read("В школе 3 пятых класса.", "ru")
[('3', '3'), ('пятых', '5')]
>>> read("W szkole 3 piąte klasy.", "pl")
[('3', '3'), ('piąte', '5')]
>>> read("7 дзясятых", "be")
[('7', '7'), ('дзясятых', '10')]
>>> read("три пятых", "ru")
[('три пятых', '0.6')]
>>> read("3 четверти", "ru")
[('3 четверти', '0.75')]
```

> Д. Э. Розенталь, "Справочник по правописанию и литературной правке", 4th edition (1985), § 45, item 3: "Дробные числительные пишутся раздельно, например: две пятых (2/5)".

The plural of Ukrainian "другий" also means "other". After a count in words it names halves only where the words end, and never after a count of two. Before a word, the count and the ordinal are two numbers.

```python
>>> read("десять других", "uk"), read("десять других місць", "uk")
([('десять других', '5')], [('десять', '10'), ('других', '2')])
>>> read("дві другі книги", "uk")
[('дві', '2'), ('другі', '2')]
```

> Горох, Тлумачення, «другий» (Papers/Languages/Slavic/Ukrainian/goroh_druhyi.html): "тільки мн. Інші з числа однорідних"

## Counts with the ending of an ordinal

Russian "2-х" can be "двух" (two) and "вторых" (second). Before a plural scale word that needs a count, it is the count, and the scale word multiplies. The same holds for "-ю" and "-ми", and for Ukrainian "-х", "-ма" and "-ми". The ending "-х" belongs to a count only after a 2, 3 or 4, and "-ми" only after a 7, an 8 or a full hundred, so "90-х" and "90-ми" stay the decade.

```python
>>> read("около 2-х миллионов человек", "ru"), read("ризикнути 10-ма мільйонами", "uk")
([('2-х миллионов', '2000000')], [('10-ма мільйонами', '10000000')])
>>> read("в 90-х миллионы людей", "ru"), read("5-ю тысячу", "ru")
([('90-х', '90')], [('5-ю', '5'), ('тысячу', '1000')])
```

An adjective after such an ending does not multiply: "2-х тысячный отряд" gives 2 and 1000.

Bulgarian "-те" is the article of a count and of a decade. A scale word right after it multiplies. An ordinal or a half after "и" does not join a decade.

```python
>>> read("да изхарча 10-те хиляди", "bg")
[('10-те хиляди', '10000')]
>>> read("В края на 1970-те и първата половина на 1980-те", "bg")
[('1970', '1970'), ('първата', '1'), ('половина', '0.5'), ('1980', '1980')]
```

> Грамота.ру: "Количественные числительные пишутся без наращений"

The rule calls these Russian spellings wrong, but texts have them. The Bulgarian spelling is correct.

> ИБЕ, «Мониторинг на въпросите в онлайн справочника»: "В Официалния правописен речник има пример за записване на числително бройно с цифри и букви: 90-те (деветдесетте)"

## Croatian vague quantities before a scale word

A word of vague quantity right before a scale word takes the place of its count. In Croatian, "nekoliko", "puno", "više" and "mnogo" govern the genitive plural, so "nekoliko milijuna" is no number. After "oko" or "više od", "milijuna" is the genitive singular and counts one. The `vague_quantifier` entries of the lexicon hold these words.

```python
>>> read("Prije nekoliko milijuna godina.", "hr")
[]
>>> read("Bilo ih je nekoliko stotina.", "hr")
[]
>>> read("Bilo ih je oko milijuna.", "hr")
[('milijuna', '1000000')]
>>> read("Bilo ih je više od milijuna.", "hr")
[('milijuna', '1000000')]
>>> read("Bilo ih je pet milijuna.", "hr")
[('pet milijuna', '5000000')]
```

> Hrvatski jezični portal, "više": "6. (čega) neodređena količina a. ob. veća od četiri, a manja od desetak; nekoliko [više milijuna ljudi]".

A word of the `vague_hundred_counter` list counts the hundred after it, so "nekoliko sto tisuća" is no number. "puno je sto tisuća" says that 100000 is much, so it keeps the number. "desetak" (about ten) is a vague word too.

```python
>>> read("Došlo je nekoliko sto tisuća ljudi.", "hr")
[]
>>> read("Treba desetak milijuna.", "hr")
[]
>>> read("Došlo je sto tisuća ljudi.", "hr")
[('sto tisuća', '100000')]
```

A clitic of the `vague_clitic` list may stand between the vague word and the scale word: "nekoliko je tisuća puta dalje" holds no number. The reading follows the vague word and ignores the case of the scale word. So "Puno je milijun eura" also reads no number, although "milijun" there is a singular form that counts one million. This is a known trade-off.

```python
>>> read("Najbliža zvijezda nekoliko je tisuća puta dalje od posljednjeg planeta.", "hr")
[]
>>> read("Puno je milijun eura za taj projekt.", "hr")
[]
>>> read("Do 2030 nekoliko milijuna ljudi", "hr")
[('2030', '2030')]
```

A joiner and a number after the scale words of a vague amount keep those words in the number. This holds only where the lexicon requires the joiner before the last group. Portuguese requires "e" there, so "alguns mil e cinco" is 1005, as "mil e cinco" is. Croatian and English may leave the joiner out. So "i" and "and" there can join two phrases. The vague amount then names no number, and the number after the joiner reads alone.

```python
>>> read("alguns mil e cinco", "pt-PT")
[('mil e cinco', '1005')]
>>> read("nekoliko tisuća i pet", "hr")
[('pet', '5')]
>>> read("nekoliko milijuna i pet", "hr")
[('pet', '5')]
>>> read("nekoliko stotina tisuća i pet", "hr")
[('pet', '5')]
>>> read("nekoliko tisuća i pet stotina", "hr")
[('pet stotina', '500')]
>>> read("nekoliko milijuna i dvjesto tisuća", "hr")
[('dvjesto tisuća', '200000')]
>>> read("nekoliko tisuća milijuna i pet", "hr")
[('pet', '5')]
>>> read("a few thousand and five", "en")
[('five', '5')]
```

Source: maintainer ruling.

[../known-defects.md](../known-defects.md) lists wrong readings and spellings of these languages, with their issues. The list is not complete.

---
[← Marwari](mwr.md) · [Home](../index.md) · [Chinese →](zh.md)

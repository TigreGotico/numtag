# Where a number starts and ends
<!-- agent-hint
covers: The rules that hold in more than one language: ranges, the tie-break between splits, the longest number, decimal marks and markers, the group mark, ordinal scale words, percent phrases, and counts, halves and fractions of a scale word.
source: numtag/grammar.py, numtag/tokenize.py, numtag/lexicon/*.json (the source fields)
generated: no
verify: sed '/^\x60\x60\x60/d' docs/reading-rules.md | python -m doctest -o NORMALIZE_WHITESPACE /dev/stdin
see: rulings.md, number-scale.md
-->

This page gives the reading rules that hold in more than one language: where a number ends, how a decimal reads, and which words are no number. Each rule has example sentences that run as tests, and the source of the rule. Each example names the lexicon that it runs in. A rule that depends on a lexicon setting names the setting. A source is a dictionary, a grammar, the CLDR spellout rules, a maintainer ruling, or "structural" where no outside source decides the reading. Each quote in a block quote is word for word in a source field of a lexicon file or a gold row.

```python
>>> from numtag import tag_numbers, tag_vague_quantities, spell
>>> def read(text, lang):
...     return [(m.text, m.value) for m in tag_numbers(text, lang)]
```

## Ranges after "entre" and "between"

After a range cue, the first number ends at a joiner that splits the words into two complete numbers, the first one smaller.

```python
>>> read("O prémio fica entre cem mil e um milhão de euros.", "pt-PT")
[('cem mil', '100000'), ('um milhão', '1000000')]
>>> read("O custo fica entre cinco mil e sessenta e sete milhões.", "pt-PT")
[('cinco mil', '5000'), ('sessenta e sete milhões', '67000000')]
>>> read("The prize is between five hundred thousand and two million dollars.", "en")
[('five hundred thousand', '500000'), ('two million', '2000000')]
```

A joiner inside a number below a thousand ("sessenta e sete") is no range joiner, except where the number after it reaches past the longest reading. "cem e um milhão" is no number, because a singular scale noun takes only the count one. So after "entre", "cem e um milhão" is 100 and a million, not 101 and a bare "milhão".

```python
>>> read("O evento juntou entre cem e um milhão de pessoas.", "pt-PT")
[('cem', '100'), ('um milhão', '1000000')]
>>> read("Il y avait entre cent et un million de personnes.", "fr")
[('cent', '100'), ('un million', '1000000')]
```

With no cue, the same words can read as one number.

```python
>>> read("O custo foi de cinco mil e sessenta e sete milhões.", "pt-PT")
[('cinco mil e sessenta e sete milhões', '5067000000')]
```

> Priberam, "entre", sense 3: "Indica situação entre duas ou mais coisas, duas ou mais ideias, dois ou mais conceitos, etc."

> Wiktionary, "between", sense 1: "In the position or interval that separates (two things), or intermediate in quantity or degree".

## The tie-break between splits

Where the same words split into two numbers at more than one joiner, the split with the fewest significant digits wins. When two splits tie, the longer first number wins. A split inside a number below a thousand wins only with fewer digits. The same rule picks the split after a range cue, and a range cue never reads worse than the same words with no cue. This rule is structural, with no outside source: the limits of a range are most often round numbers.

```python
>>> read("Foram mil milhões e mil e quinhentos milhões.", "pt-PT")
[('mil milhões', '1000000000'), ('mil e quinhentos milhões', '1500000000')]
>>> read("Gastou dois milhões e mil e três milhões.", "pt-PT")
[('dois milhões e mil', '2001000'), ('três milhões', '3000000')]
>>> read("O valor fica entre dois milhões e quinhentos mil e três milhões.", "pt-PT")
[('dois milhões e quinhentos mil', '2500000'), ('três milhões', '3000000')]
>>> read("The fee is between two thousand and one hundred and fifty thousand dollars.", "en")
[('two thousand', '2000'), ('one hundred and fifty thousand', '150000')]
```

In the first example, 1 + 2 significant digits beat the split 1000001000 and 500000000, with 7 + 1. In the second, both splits have 5 significant digits, so the longer first number wins.

## The leftmost longest number

At each position numtag takes the longest number. Where a number can still grow by a plain group, it takes the group, and a later count starts the next number. With nothing before it, a compound count reads as one number. A number ends where no rule takes the next word.

```python
>>> read("Foram um milhão e quinhentos mil e dois milhões.", "pt-PT")
[('um milhão e quinhentos mil', '1500000'), ('dois milhões', '2000000')]
>>> read("Foram duzentos mil e dois milhões.", "pt-PT")
[('duzentos mil e dois milhões', '200002000000')]
>>> read("twenty one twenty", "en")
[('twenty one', '21'), ('twenty', '20')]
>>> read("um um um", "pt-PT")
[('um', '1'), ('um', '1'), ('um', '1')]
```

No rule joins "um" to "um", so each word is a number. This rule is structural, with no outside source.

## Decimal markers

A decimal marker ("vírgula", "point") or a decimal mark in digits ("2,5", "2.5") starts the fraction part. Each word after the marker gives its own digits. Where the words split in more than one way, the reading with the fewest parts wins.

```python
>>> read("O bebé pesa dois vírgula cinco quilos.", "pt-PT")
[('dois vírgula cinco', '2.5')]
>>> read("O valor de pi é três vírgula um quatro.", "pt-PT")
[('três vírgula um quatro', '3.14')]
>>> read("The rate is three point twenty five.", "en")
[('three point twenty five', '3.25')]
```

> CLDR 49 RBNF pt_PT and pt %spellout-cardinal-masculine: "x.x: << vírgula >>;"; Priberam, "vírgula", sense 2: "[Matemática] Sinal gráfico (,) que serve para separar os números inteiros das fracções decimais."

> Wiktionary, "point", noun sense 1.3: "A decimal point".

A marker word with no number before it starts no fraction part: it is a noun. So digits after it keep their count of parts. With a number before the marker, the digits are decimal digits and count no parts.

```python
>>> read("At that point 3 quarters of the votes were counted.", "en")
[('3 quarters', '0.75')]
>>> read("two point 5 quarters", "en")
[('two', '2'), ('5', '5')]
```

Where the comma marks decimals, the word for the point is no decimal marker. So "o artigo 5 ponto 3" is two numbers. So are "cinco ponto três", Galician "5 punto 3", Mirandese "5 ponto 3", Asturian "5 puntu 3" and German "Artikel 5 Punkt 3". English writes decimals with a point, so "2 point 5" stays one decimal.

```python
>>> read("Leia o artigo 5 ponto 3 e o artigo cinco ponto três.", "pt-PT")
[('5', '5'), ('3', '3'), ('cinco', '5'), ('três', '3')]
>>> read("Turn it up 2 point 5.", "en")
[('2 point 5', '2.5')]
```

> Manual de Comunicação do Senado Federal, "Números": "Use vírgula para o decimal."

## A point between digits

Where the group mark of the lexicon (`group_mark`) is the point, a point between digits groups thousands. A point that cannot group digits marks decimals: the group after it does not have three digits, or the number before it is 0. In every lexicon whose decimal mark is the comma, a time of day also takes a point. So an hour from 0 to 23 with minutes from 00 to 59 reads no number, and "24.00" reads none either. Three cases read as decimals instead. In Spanish the point is an accepted decimal mark, so "cuesta 3.50 pesos" reads 3.5. In every locale an hour written as a bare "0" is a decimal: "0.25" reads 0.25. In every locale a scale word or a percent phrase right after the digits makes them an amount: "1.25 Millionen" reads 1250000.

These cases fall back to a time when a clock word of the locale stands beside the digits. The clock word can come before them ("a las", "a la", "um", "gegen", "às", "alle", "kl") or after them ("h", "Uhr", "uur"). It can also touch them ("11.30h", "14.30Uhr"). So "a las 11.30" and "um 0.30 Uhr" read no number. A percent phrase after the digits, or a sign that belongs to them, makes them an amount, also after a clock word: "um 1.25 %" and "um 1.25 Prozent" read 1.25, and "€3.50" reads 3.5. A percent or currency sign belongs to one number. It belongs to the number that it touches, so "um 11.30 $5" reads only 5 and tr "11.30 %50" only 50. With a space on both sides it belongs to the number in front: "5 € 20.00 Uhr" reads only 5, and "3.50 € 2 Stück" reads 3.5 and 2. For digits right after a clock word, a currency sign with spaces belongs to the next number: "um 11.30 € 5" reads only 5. A range has no rule of its own: "1.25-1.50 %" reads only 1.5, and "um 14.30-16.30 € 5" reads 16.3 and 5, because the clock word stands before the first time only. Other locales read a price with a point ("kostet 3.50 Euro") as no number, because they write the decimal comma. A day and a month with a period after them are a date ("24.12."), and they read no number. A decimal with that shape at the end of a sentence ("Es sind 2.5.") reads no number for the same reason.

Where the group mark is a space or a no-break space, a point before three digits reads no number: "1.500" in `fr-FR` or `fi` gives no mention. Where the decimal mark (`decimal_mark`) is the point, "1.500" reads 1.5.

In every language a single space between groups of three digits makes one number when the last group is "000", because "000" alone is no number: it "27 000 abitanti" is 27000. A telephone number is no such number: digits after "+" ("+351 210 000 000"), digits with another number right before them, or a first group of three digits before another group than "000" with plain spaces ("800 123 000"). Any other group ("4 949") needs the setting `space_groups`, because the two numbers can be a type or a table: nl "BMW R 63 250 cc". In a lexicon whose setting `space_groups` is true, a space group before a point and digits is one number, as in SI Brochure 5.4.4 ("43 279.168 29"): "1 234.5" reads 1234.5, "1 234.567" reads 1234.567 and "-1 234.5" reads -1234.5. Two group marks cannot both group thousands, so the point is the decimal. A locale's own group mark before a point decimal reads the same way, whether the mark is a space, a no-break space or an apostrophe: "1 234.5" in Finnish (a plain space, the Finnish lexicon mark) reads 1234.5. "10 123.5" in Russian (a no-break space) reads 10123.5. "1'234.5" in Swiss French reads 1234.5. Where a point is the group mark (Portuguese, German), a second point is no decimal mark, so "1.234.5" reads no number. Where the point is the group mark and no space group stands before it, a point and three digits stay a thousands mark: "1.500" reads 1500. A space group is one to three digits and a single space before the next group. In a lexicon with `space_groups` false, the space ends the number: "1 234.5" in `it` reads 1 and 234.5. So "em 2024 123.45 euros" reads 123.45, and "entre 10-123.5 kg" reads 123.5. A sign before the first group keeps the group, and a signed number continues no group ("12 -123.5" reads 12 and -123.5). A hyphen joins no group, so "120-160" reads 120 and 160.

```python
>>> read("Custa 1.5 milhões, e pi é 3.14159.", "pt-PT")
[('1.5 milhões', '1500000'), ('3.14159', '3.14159')]
>>> read("Pesa 0.500 kg e custa 1.500 euros.", "pt-PT")
[('0.500', '0.5'), ('1.500', '1500')]
>>> read("Gegen 11.29 Uhr zog der Protest los.", "de")
[]
>>> read("Cuesta 3.50 pesos, y llega a las 11.30.", "es")
[('3.50', '3.5')]
>>> read("Faktor 0.25, aber um 0.30 Uhr.", "de")
[('0.25', '0.25')]
>>> read("Es kostet 1.25 Millionen Euro.", "de"), read("4.29 milyon", "tr")
([('1.25 Millionen', '1250000')], [('4.29 milyon', '4290000')])
>>> read("alle 11.30 mille persone", "it")
[('mille', '1000')]
>>> read("Am 24.12. ist Heiligabend.", "de")
[]
>>> read("Preis: 1'234.5 CHF", "fr-CH")
[("1'234.5", '1234.5')]
>>> read("1 234.5", "de"), read("1 234.5", "it")
([('1 234.5', '1234.5')], [('1', '1'), ('234.5', '234.5')])
>>> read("1.500", "fr-FR"), read("1.500", "en")
([], [('1.500', '1.5')])
```

> Unicode CLDR (cldr-json, cldr-numbers-full/main/<locale>/numbers.json, "symbols-numberSystem-latn"), "group": U+00A0 in bg, et, fi, hu, kab, nb, nn, pl, ru, sk, sv and uk; U+202F in fr and fr-BE; the apostrophe in fr-CH; the decimal symbol is a comma in each. BIPM, SI Brochure, 9th edition, 5.4.4: no dot or comma is ever inserted in the spaces between groups.

> BIPM, SI Brochure, 9th edition, 5.4.4: the decimal marker "shall be either the point on the line or the comma on the line." "The decimal marker chosen should be that which is customary in the language and context concerned." "If the number is between +1 and −1, then the decimal marker is always preceded by a zero."

> RAE and ASALE, Diccionario panhispánico de dudas, "números", 1.1d (https://www.rae.es/dpd/números): "De acuerdo con la normativa internacional, para separar la parte entera de la decimal son válidos tanto la coma como el punto, según las preferencias de cada zona o país: El valor de π es 3,1416… o El valor de π es 3.1416…" "hora", 4a (https://www.rae.es/dpd/hora): "Fuera de textos técnicos, es también válido el uso del punto […]: 13:30, 13.30"; 4c: "17:30 o 17.30 h". The same entry on the article of one o'clock: "el artículo debe ir en singular (la una". de.wikipedia, "Uhrzeit" (https://de.wikipedia.org/wiki/Uhrzeit): "Beispiele: 9 Uhr, 17:30 Uhr, 0.12 Uhr". de.wikipedia, "Dezimaltrennzeichen" (https://de.wikipedia.org/wiki/Dezimaltrennzeichen), quoting DIN EN ISO 80000-1: "Im deutschsprachigen Raum ist das Komma das Dezimalzeichen". Duden, "Komma" (https://www.duden.de/rechtschreibung/Komma), Bedeutung: "Zeichen in Form eines kleinen geschwungenen Strichs, mit dem Sätze oder Satzteile voneinander getrennt oder bei der Ziffernschreibung die Dezimalstellen abgetrennt werden".

> Wikipedia, "Date and time representation by country": "In Finland and Indonesia, the common separator between hours and minutes is a dot (18.45, for example)." de.wikipedia, "Uhrzeit": the Swiss Federal Chancellery says "zwischen den Stunden und den Minuten ein Punkt und kein Doppelpunkt verwendet werden". en.wikipedia, "Date and time notation in Finland": "When the year is not specified, a trailing full stop is used", "20.10 represents 8:10 pm and 20.10. represents 20 October."

## The fraction part

The fraction part follows the grammar of the whole part. A hundreds word never follows another part, as "cem" never follows units in a cardinal. So the decimal ends before it. This rule is structural, with no outside source.

```python
>>> read("zero vírgula vinte e cinco cem", "pt-PT")
[('zero vírgula vinte e cinco', '0.25'), ('cem', '100')]
>>> read("zero vírgula dois cinco", "pt-PT")
[('zero vírgula dois cinco', '0.25')]
```

A multiplier after a decimal multiplies it, as a scale word does. A decimal in digits, with a marker word or a decimal mark, takes it the same way. So "2 point 5 hundred" and "2.5 hundred" are 250.

```python
>>> read("one point two hundred", "en")
[('one point two hundred', '120')]
>>> read("2 point 5 hundred", "en")
[('2 point 5 hundred', '250')]
>>> read("Sales hit one point two million units.", "en")
[('one point two million', '1200000')]
>>> read("um vírgula dois mil", "pt-PT")
[('um vírgula dois mil', '1200')]
```

> Wikipedia, "English numerals": a decimal is read "as a cardinal number, followed by", then "point", "and then by the digits of the fractional part". 1.2 million is "one point two million".

A mark of the lexicon setting `lone_decimal_mark` right before the first digit is a decimal mark, because a group mark stands only between digits. A currency sign can stand before a point: "$.50" is 0.5. After a price the point does not start a number: "5€.50" is 5 and 50. A comma after a currency sign starts none, because it can stand between two prices: de "5 €,6 €". An ellipsis is not a decimal mark. A lexicon whose list is empty or lacks the mark reads the digits alone: ",5" in `el` and ".5" in `de` read 5.

```python
>>> read("A taxa é de ,5 por cento e o resto ...5.", "pt-PT")
[(',5', '0.5'), ('5', '5')]
>>> read("The rate is .5 percent.", "en")
[('.5', '0.5')]
>>> read("In 2020 it cost $.50.", "en")
[('2020', '2020'), ('.50', '0.5')]
>>> read(",5", "el"), read(".5", "de")
([('5', '5')], [('5', '5')])
```

## Plural ordinals after a count

The plural-ordinal rule holds in every language whose lexicon has `fraction_agreement`. A count above one and a plural ordinal of several words above ten name the parts of that ordinal. A count of a thousand or more counts the parts too, but the words also read as one plural ordinal ("les mille vingt-cinquièmes" are the 1025th ones), so that reading has the confidence 0.4. A count that ends in a round group also has the confidence 0.4: "trois cents vingt-cinquièmes" is 300/25 or 3/125. A count never ends inside a word, so "tremilacento ventunesimi" is 3100/21.

```python
>>> read("mille vingt-cinquièmes", "fr-FR")
[('mille vingt-cinquièmes', '40')]
>>> read("tremilacento ventunesimi", "it")
[('tremilacento ventunesimi', '3100/21')]
```

## Digits before an ordinal word

A count in digits joins no ordinal word after it. "In 2020 first place went to Ann" has the numbers 2020 and 1st, and no language here writes 2021st in that form. The same words in letters are one ordinal: "twenty first" is 21st. This ruling is structural.

A joiner between the two changes nothing: "number 20 and first in the list" is 20 and 1st.

Two forms stay one ordinal. Digits are the count of an ordinal scale word: "the 100 thousandth visitor". In Dutch and West Frisian, digits after an article join an ordinal that is also a part word ("de 100 derde klant"), because the other reading there is the fraction 100/3. "De 20 eerste deelnemers" is 20 and 1st.

An ordinal that is also a part word can make a fraction with the digits: Bulgarian "20 трети" is 20/3, also where the text means page 20 and the third line.

After a joiner, a word with the form of an ordinal is the ordinal, also after a number in words: Russian "20 и вторая половина" is 20 and 2nd, not 20.5. A part needs its own count ("пять и одна вторая") or a word that is no ordinal ("20 и четверть"). Spanish "y cuarto" is a quarter, and the `part_after_joiner` list of a lexicon holds such words. After digits that look like a year, the listed word is the ordinal too.

```python
>>> read("In 2020 first place went to Ann.", "en")
[('2020', '2020'), ('first', '1')]
>>> read("The twenty first of May.", "en")
[('twenty first', '21')]
>>> read("Seite 20 dritte Zeile", "de")
[('20', '20'), ('dritte', '3')]
>>> read("the 100 and first day", "en")
[('100', '100'), ('first', '1')]
>>> read("после 20 и вторая половина", "ru"), read("пять и одна вторая", "ru")
([('20', '20'), ('вторая', '2'), ('половина', '0.5')], [('пять и одна вторая', '5.5')])
>>> read("a las cuatro y cuarto", "es"), read("sexto en 1990 y séptimo en 1991", "es")
([('cuatro y cuarto', '4.25')], [('sexto', '6'), ('1990', '1990'), ('séptimo', '7'), ('1991', '1991')])
>>> read("the 100 thousandth visitor", "en")
[('100 thousandth', '100000')]
```

## Ordinal scale words

An ordinal scale word multiplies only the last group of the number before it. The larger groups before that add. Where the product does not fit after the groups before it, the ordinal starts another number.

```python
>>> read("He was the two million three hundred thousandth customer.", "en")
[('two million three hundred thousandth', '2300000')]
>>> read("six thousand two hundredth", "en")
[('six thousand two hundredth', '6200')]
>>> read("one thousand two thousandth", "en")
[('one thousand two', '1002'), ('thousandth', '1000')]
>>> read("dois milhões e trezentos milésimo", "pt-PT")
[('dois milhões e trezentos milésimo', '2300000')]
```

> CLDR 49 RBNF en %spellout-ordinal: "100: <%spellout-numbering< hundred[ >>|th];", "1000: <%spellout-numbering< thousand[ >>|th];".

## The group mark follows CLDR, with four exceptions

A lexicon's `group_mark` is the CLDR group symbol of its language, and `tests/test_group_marks.py` checks every language against it. Estonian, Finnish, Hungarian, Norwegian and Swedish write a no-break space (U+00A0), and a plain space also reads through `space_groups`.

Czech, Galician, Occitan and European Portuguese keep the dot, although CLDR gives U+00A0 for all four. In each of them the comma marks decimals. So a dot before exactly three digits has no decimal reading and groups digits ("1.500" is 1500). A space between groups reads through `space_groups`, so "1 500" is 1500 as well. Brazilian Portuguese needs no exception: CLDR "pt" gives the dot.

The four sources differ in strength. European Portuguese rests on Wikipedia, "Decimal separator", which lists Portugal among the countries that write "1.234.567,89". Galician rests on the reading of ovos-number-parser and on the dot of Spanish and Portuguese. The Czech reference grammar allows the dot only for money amounts in administrative text. The lexicon reads it in every Czech text, because the comma is the only decimal mark. A section number such as "1.500" reads as 1500 for that reason. Occitan rests on the reading of ovos-number-parser alone, and no Occitan grammar in the sources names the dot. A source for the Occitan dot is open.

> CLDR 48 numbers, gl (latn): decimal ",", group " "; the dot groups digits as in es and pt-PT ("1.000.000"), as ovos-number-parser reads gl.

## Percent phrases

The hundred of a percent phrase is the percent sign, not a number. The phrases are ca "per cent", fr "pour cent", it "per cento", oc "per cent", tr "yüzde", el "τοις εκατό", pt "por cento", de "Prozent", nl, da and sv "procent", and the forms of pl and cs "procent", ru and bg "процент". The hundred is the sign after a number, after a `{slot}` that holds a number, and when the phrase stands alone. In tr the percent word comes before the number: "yüzde elli sekiz" is 58 %. The number after "yüzde" is the amount even when its word is also a noun: "yüzde yüz" is 100 at full confidence, and a lone "yüz" (also "face") keeps the homograph score. With no number before it, "per" can mean "for", and the hundred counts: "Ho he venut per cent euros."

The phrase can also be the percent sign with its number missing. This holds at the end of the text or before "de", as in "Tant per cent." The word "de" may join its article ("dels", "du", "degli"). There the hundred counts with `Reason.HOMOGRAPH` and the confidence 0.4. Spanish differs: a hundred is "cien" there, and "ciento" stays in percentages and idioms only, so "por ciento" has no "for a hundred" reading. With no number before it, the phrase holds no number.

```python
>>> read("Posa el volum al cinquanta per cent.", "ca")
[('cinquanta', '50')]
>>> read("Ho he venut per cent euros.", "ca")
[('cent', '100')]
>>> read("Augmentation de six pour cent.", "fr-FR")
[('six', '6')]
>>> read("Katılım yüzde elli sekiz oldu.", "tr")
[('elli sekiz', '58')]
```

```python
>>> [(m.text, m.value, m.confidence) for m in tag_numbers("Calcula el tant per cent de descompte.", "ca")]
[('cent', '100', 0.4)]
>>> read("Calcula el tanto por ciento de descuento.", "es")
[]
>>> read("La humedad está al cien por cien.", "es")
[('cien', '100')]
```

> DPD "ciento" §2: "en la lengua actual se prefiere claramente la forma apocopada cien"

> TDK Güncel Türkçe Sözlük, "yüzde" 2: "Herhangi bir sayı ile kullanıldığında yüze bölünen bir şeyin o kadarlık parçasını belirten bir söz"

The word for one before a percent phrase counts the hundredths, so it is never the article. "un pour cent" is 1 %, and the mention has no reason.

```python
>>> [(m.text, m.value, m.reasons) for m in tag_numbers("Mets le volume à un pour cent.", "fr-FR")]
[('un', '1', frozenset())]
```

> DIEC2, "per" 2, prep.: "Indica: [...] b) Proporció. El deu per cent dels guanys."

> DIEC2 "per" 2 1 f): "Allò en lloc de què, en comptes de què, en bescanvi de què, al preu de què, en nom de què."

> DIEC2 "percentatge": "Tant per cent."

> TLFi, "cent": "Pour cent unités. Abrév. % (cf. pourcentage). Augmentation de six pour cent; taux d'intérêt de trois pour cent par an."

## Number words that are also nouns

Some number words are also a noun that a count takes. Right after a sure cardinal, such a word is that noun: Hungarian "öt hét" is five weeks, and French "dix secondes" is ten seconds. The language lists these words. French "premier" and "second" are never the last word of a longer ordinal, so "dix premiers" is 10 and 1st, not 11th.

```python
>>> read("Öt hét múlva jövök vissza.", "hu")
[('Öt', '5')]
>>> read("Attendez dix secondes avant de recommencer.", "fr")
[('dix', '10')]
>>> read("Les dix premiers arrivés gagnent un prix.", "fr")
[('dix', '10'), ('premiers', '1'), ('un', '1')]
```

> Wikipedia, "Hungarian noun phrase": "Therefore, the plural is not used with numerals or quantity expressions." TLFi (CNRTL), "second": "Second et deuxième peuvent être empl. l'un à la place de l'autre, sauf dans les syntagmes figés, les loc. et les adj. numéraux ordinaux comp. (où second n'est jamais empl.)".

## A count before a larger scale noun

Only "mil" or "thousand" counts a larger scale noun: "mil milhões" is 10^9. A count with "e" after "mil" counts the noun only when the count is well formed. In Portuguese the last group after "mil e" is below a hundred or a round hundred. In English the last group after "thousand and" is below a hundred.

```python
>>> read("O estádio custou mil e quinhentos milhões de euros.", "pt-PT")
[('mil e quinhentos milhões', '1500000000')]
>>> read("O país deve dois mil e trezentos milhões.", "pt-PT")
[('dois mil e trezentos milhões', '2300000000')]
>>> read("Escreveu mil e cento e vinte milhões.", "pt-PT")
[('mil', '1000'), ('cento e vinte milhões', '120000000')]
>>> read("The debt is two thousand five hundred million.", "en")
[('two thousand five hundred million', '2500000000')]
>>> read("The debt is two thousand and five hundred million.", "en")
[('two thousand', '2000'), ('five hundred million', '500000000')]
```

A scale noun closes its group, so "milhão" counts no larger noun.

```python
>>> read("Gastou um milhão e dois bilhões.", "pt-BR")
[('um milhão', '1000000'), ('dois bilhões', '2000000000')]
```

> Gramática do Português (Fundação Calouste Gulbenkian, 2013-2020, p. 932/933), as quoted for joiner_before_last_group: "e" joins the two rightmost classes "quando a segunda termina em dois zeros [...] ou quando começa por zero".

> CLDR 49 RBNF en: "%%and: 1: ' and =%spellout-cardinal-verbose=; 100: ' =%spellout-cardinal-verbose=;"

## A scale noun agrees with its count

In Portuguese, a scale noun agrees in number with its count. A singular "milhão", "bilião" or "bilhão" takes only the count one, so a larger count before it is a separate number. A plural noun takes no count of one or of a half in words. So "meio milhões" and "um milhões" are not one number. A lone "meio" keeps its own reading, a fraction with `Reason.HOMOGRAPH`. "um milhões" gives no mention. Digits do not agree, so "1 milhões" stays one million. English keeps the singular after any count.

Thousands, a joiner and a word for one to nine before a scale word are two numbers where the language writes its own word for a thousand times the noun. English has "billion", so "five hundred thousand and two million" is 500000 and 2000000. Portuguese of Portugal has no such word for "milhão", so "duzentos mil e dois milhões" is one number.

```python
>>> read("Doaram cem mil e um milhão de euros.", "pt-PT")
[('cem mil', '100000'), ('um milhão', '1000000')]
>>> read("Contaram mil e um milhões de estrelas.", "pt-PT")
[('mil e um milhões', '1001000000')]
>>> [(m.text, m.value, m.confidence) for m in tag_numbers("meio milhões de pessoas", "pt-PT")]
[('meio', '0.5', 0.4)]
>>> read("um milhões de pessoas", "pt-PT")
[]
>>> read("The town got two million dollars.", "en")
[('two million', '2000000')]
```

> Squarisi, "Milhão, milhar e mil — concordância", Blog da Dad, Correio Braziliense: "Milhão é substantivo masculino. O numeral ou o adjetivo que o modifica deve concordar com ele: dois milhões de pessoas, duzentos milhões de estrelas, o milhão de dólares".

> Wiktionary, "million", usage notes: "Until the early 20th century, million behaved much like an ordinary quantificational noun".

## Collectives

A collective noun ("dúzia", "dezena", "centena", "dozen", "score") takes a count and ends its number. Its count is the whole cardinal before it, so "mil e duas dúzias" is 1002 × 12. After a scale noun, the collective counts only its own group, because the noun closes the group before it.

```python
>>> read("Encomendámos mil e duas dúzias de ovos.", "pt-PT")
[('mil e duas dúzias', '12024')]
>>> read("Vendeu um milhão e duas dúzias de rosas.", "pt-PT")
[('um milhão e duas dúzias', '1000024')]
>>> read("Pediu uma dúzia e duas mil dúzias de pastéis.", "pt-PT")
[('uma dúzia', '12'), ('duas mil dúzias', '24000')]
```

A collective of a place value ("dezena", "centena") after "mil e" counts only the group after the joiner. Without the joiner, a count and a collective after a scale numeral start another number.

```python
>>> read("Vieram treze mil e duas centenas de pessoas.", "pt-PT")
[('treze mil e duas centenas', '13200')]
>>> read("Vieram treze mil duas centenas de pessoas.", "pt-PT")
[('treze mil', '13000'), ('duas centenas', '200')]
>>> read("Compraram mil duzentas dúzias de ovos.", "pt-PT")
[('mil', '1000'), ('duzentas dúzias', '2400')]
```

The count starts another number also where the joiner rule lets a group follow with no "e". "mil duzentas e três" is one number, 1203, but before a collective the count "duzentas e três" starts another number.

```python
>>> read("Compraram mil duzentas e três dúzias de ovos.", "pt-PT")
[('mil', '1000'), ('duzentas e três dúzias', '2436')]
```

The joiner rule decides where the number ends before a collective. A round last class such as "duzentos mil" needs "e" after "um milhão". Without the "e", the class and its collective start another number.

```python
>>> read("O armazém recebeu um milhão duzentos mil dúzias de ovos.", "pt-PT")
[('um milhão', '1000000'), ('duzentos mil dúzias', '2400000')]
>>> read("O armazém recebeu um milhão e duzentos mil dúzias de ovos.", "pt-PT")
[('um milhão e duzentos mil dúzias', '3400000')]
```

The pt test suite of ovos-number-parser expects 3400000 for "um milhão duzentos mil dúzias", with no "e". numtag gives the two numbers above.

Source: maintainer ruling.

"de" and a plural collective or scale noun multiply a collective. A singular class noun after "de" names that class.

```python
>>> read("Comprou uma dúzia de dúzias de ovos.", "pt-PT")
[('uma dúzia de dúzias', '144')]
>>> read("Chegaram duas dezenas de milhar de pessoas.", "pt-PT")
[('duas dezenas de milhar', '20000')]
>>> read("Comeu um terço de dúzia de ovos.", "pt-PT")
[('um terço de dúzia', '4')]
```

> Priberam, "milhar", sense 3: "Ordem ou grupo de algarismos intermédio às unidades e aos milhões."

> Priberam, "dúzia", sense 1: "Conjunto de doze."

English joins classes with no "and", so a count and a collective after "thousand" belong to the number: the collective counts the whole cardinal. After "million" and larger the collective counts only the class after the noun, as after "milhão".

```python
>>> read("They packed one thousand twenty-four dozen eggs.", "en")
[('one thousand twenty-four dozen', '12288')]
>>> read("They packed one million three hundred thousand dozen eggs.", "en")
[('one million three hundred thousand dozen', '4600000')]
```

> CLDR 49 RBNF en %spellout-cardinal: "1000: << thousand[ >>];", "1000000: << million[ >>];"

In English, "score" takes a cardinal after "and".

```python
>>> read("Four score and seven years ago our fathers brought forth a nation.", "en")
[('Four score and seven', '87')]
```

> Wiktionary, "dozen", noun: "A set of twelve"; "score", noun: "Twenty (20)".

## Halves of a scale noun

"e meio" after a scale noun adds half of that noun. After a collective it adds half of the collective. After a small number it adds a half of one.

```python
>>> read("Venderam um milhão e meio de bilhetes.", "pt-PT")
[('um milhão e meio', '1500000')]
>>> read("Comprei dúzia e meia de ovos.", "pt-PT")
[('dúzia e meia', '18')]
>>> read("A medição deu mil e meio.", "pt-PT")
[('mil e meio', '1000.5')]
>>> read("Juntou cem e meia dúzia de cromos.", "pt-PT")
[('cem e meia dúzia', '106')]
>>> read("Two and a half million people voted.", "en")
[('Two and a half million', '2500000')]
>>> read("The deal was worth 2 and a half million dollars.", "en")
[('2 and a half million', '2500000')]
```

After a scale numeral the half is half of one, as in "mil e meio" and hu "egymillió és fél". With `half_of_scale` it is half of that word: sl "dva milijona in pol" is 2500000, and hr "tisuću i pol" is 1500. The languages are bg, cs, hr, kab, lt, mt, pl, sl, sr and uk, with ar, he, sw and vi.

Some languages add the half with a fixed phrase (`and_a_half`): lt "su puse" and sr "i po". Before a scale word the count includes the half: "tri i po hiljade" is 3500. In sr "po" is also a preposition, so digits take "i po" up to 99 only: "3 i po sata" is 3.5 and "Фаренхајт 451 и по збиркама" is 451 (`and_a_half_digit_limit`). In id and ms the half stands right after the count with no joiner. Before a scale word digits take it up to 999, so "2003 setengah juta" is two numbers. lt "2003 su puse milijono" is two numbers too, with the limit of three digits.

```python
>>> read("Kupna cena je milijon in pol dolarjev.", "sl")
[('milijon in pol', '1500000')]
>>> read("27 su puse milijono", "lt"), read("6 setengah juta orang", "id")
([('27 su puse milijono', '27500000')], [('6 setengah juta', '6500000')])
```

A half with its article is singular, so a singular scale noun can follow it, where that noun takes no other count above one: sv "två och en halv miljon", nb and da "to og en halv million", de "zwei und eine halbe Million". Digits take this half up to 999: "100 000 och en halv miljon" is two numbers.

```python
>>> read("två och en halv miljon nyheter per år", "sv"), read("två och en halv miljoner", "sv")
([('två och en halv miljon', '2500000')], [('två och en halv miljoner', '2500000')])
```

Source: maintainer ruling for the half of a scale noun, and Priberam for the half dozen:

> Priberam, "dúzia": "meia dúzia": "Conjunto de seis.".

## A short scale word after digits

A short scale word reads as the scale word that it names, and only right behind digits. It touches them or stands after one space. The span takes the period of the short word. "bn" in English and "Bln" in Italian follow the number scale, as their full words do.

```python
>>> read("Sales rose to $3bn.", "en")
[('3bn', '3000000000')]
>>> read("Es kostet 3,5 Mio. Euro.", "de")
[('3,5 Mio.', '3500000')]
>>> read("20 тыс. человек", "ru")
[('20 тыс.', '20000')]
```

A short word that is also a unit needs a currency sign beside it: "m" is the metre, "k" is a distance and "tn" is a ton. cs "mil." (also five miles in "5 mil.") needs no sign before a word in lower case, because its period then marks the abbreviation: "5 mil. lidí" is 5000000. A single letter after a sign must touch the digits, but for the capital "M": "$5 M" is 5000000 and "£3 m" is 3. A sign beside two numbers belongs to one: it belongs to the number that it touches, else to the number before it ("five € 3m cable" is 5 and 3).

The ISO 4217 code of a common currency, in capitals, counts as a sign: "USD 3m" and "3 M EUR". A code that is also a word in capitals ("TRY", "ALL", "ILS") is no sign. A name after the number counts too: "euro", "dollar", "pound", "dólares", "reais", "libras", "franc", "yen" and their plurals, "kr", "Kč" and "korun". "3.4m euros" is 3400000, and pt-BR "4,35 bi de euros" is 4350000000. A name such as "Euro title" or "euro area" names no money, so "the 100m Euro title" is 100 ([`name_with_currency`](lexicon-format.md#word-lists)). The crowns can touch the short word, and they stay outside the number: sv "2 tkr" is 2000 and its text is "2 t".

A price range takes one sign, before its first number, and its dash has no spaces. A dash with spaces, or a second number that is smaller, ends the price. The two numbers of the range stay two mentions, and the first one is not multiplied.

A hyphen and a word may follow the scale word of digits when it is a million or more, or a short word beside a currency: "a $3bn-plus deal" is 3000000000, and de "10 Millionen-Euro-Projekt" is 10000000. A year stays alone: "in 2008 million-dollar homes" is 2008.

Two short words that go down are one number, with or without a period after the first word: "3 Mio. 500 Tsd." is 3500000. This needs no currency: cs "3 mil. 200 tis." is 3200000.

```python
>>> read("USD 3m", "en")
[('3m', '3000000')]
>>> read("a raise of €3-5m", "en")
[('3', '3'), ('5m', '5000000')]
>>> read("€30 - 5m", "en")
[('30', '30'), ('5', '5')]
>>> read("3 Mio. 500 Tsd. Euro", "de")
[('3 Mio. 500 Tsd.', '3500000')]
```

Each short word reads in the case of its source. In another case it reads only beside a currency sign: "$3BN" is 3 billion, and "the 2 BN" is 2, a battalion. da "3 Mia" is 3 and a name. With no sign, the digits read alone and stay sure: "3 m" is 3, three metres.

```python
>>> read("The bridge cost £3m and is 30 m long.", "en")
[('3m', '3000000'), ('30', '30')]
>>> read("Cuesta 3 M€.", "es")
[('3 M', '3000000')]
```

Some forms of the source are not in the lexicon, because the text gives no sure reading: de "Bio" (also organic), el "εκ." (also centimetre) and "χιλ." (also millimetre), pt "tri" and tr "Tn" (also ton).

> Unicode CLDR 47, the short compact decimals: en "0B", de "0 Mio.", ru "0 тыс.", it "0 Mln", pl "0 mln". Each entry of a lexicon names its own source.

## A scale word that touches digits

A full scale word reads the same with and without the space between it and the digits. A longer word that starts with the scale word does not read, and neither does a word with digits behind it.

```python
>>> read("70mila miliardi di dollari", "it")
[('70mila miliardi', '70000000000000')]
>>> read("62مليار دولار", "ar")
[('62مليار', '62000000000')]
>>> read("5millimetri", "it")
[('5', '5')]
```

## A Turkish scale word with "-lik"

The Turkish suffix "-lik" ("-lık", "-luk") makes an adjective from a count and a scale word: "5 milyonluk satış" is a sale of 5 million. The adjective reads as its scale word, with the count before it. Alone it has a second meaning, such as a banknote, so it has a low score.

```python
>>> read("5 milyonluk satış rakamına ulaştı.", "tr")
[('5 milyonluk', '5000000')]
>>> read("Beş yüz milyarlık bütçe.", "tr")
[('Beş yüz milyarlık', '500000000000')]
```

> TDK Güncel Türkçe Sözlük, "milyarlık": "Niceliği milyarla ölçülen", with the example "Beş yüz milyarlık bütçe."

"yüzlük" is no such word here, because it is mostly a noun: a banknote, or a score of a hundred in snooker. The case forms ("yirmi binliği") are nouns too, and they do not read.

## A fraction of a scale word

A fraction word, "de" or "of", and a singular scale noun make that part of the scale noun. "um quarto de milhão" is a quarter of 1000000, so it is one number, 250000. The article of the scale word may stand before it. A part that is no whole number reads as a fraction. "um quarto" alone keeps the low score of a word with a second meaning (a room), but before "de milhão" it is sure.

A plural scale word gives no product. So does a scale numeral such as "mil", and so does a scale word that starts a longer number ("mil milhões", "milhar de milhões", "um milhão e meio"). A count after "de" gives none either: "um quarto de dois milhões" is two numbers.

```python
>>> read("Calcularam um quarto de milhão de euros.", "pt-PT")
[('um quarto de milhão', '250000')]
>>> read("Pagaram dois terços de um milhão de euros.", "pt-PT")
[('dois terços de um milhão', '2000000/3')]
>>> read("Perdeu um quarto de hora.", "pt-PT")
[('um quarto', '0.25')]
>>> read("He inherited a quarter of a million pounds.", "en")
[('a quarter of a million', '250000')]
>>> read("There were three quarters of a million votes.", "en")
[('three quarters of a million', '750000')]
```

> Priberam, "quarto", nome masculino: "Cada uma das quatro partes iguais em que se divide a unidade; quarta parte de um todo." Cambridge Dictionary, "quarter" (fourth part): "one of four equal or almost equal parts of something"; example: "He inherited a quarter of a million pounds on his mother's death".

A half before "de" is no part of the scale word: "no meio de um milhão de pessoas" says "in the middle", so "meio" stays a separate word. "half a million" and "meio milhão" have their own rule.

## A scale noun with no count

A scale noun alone, or a plural scale noun with no count, names no number. A singular scale noun before "de" counts one.

```python
>>> read("Ganhou o milhão.", "pt-PT")
[]
>>> read("Havia milhões de pessoas na rua.", "pt-PT")
[]
>>> read("Chegou um milhão de pessoas, quase milhão de votos.", "pt-PT")
[('um milhão', '1000000'), ('milhão', '1000000')]
>>> read("Millions of people watched.", "en")
[]
```

> Priberam, "milhão", sense 2: "[Informal, Figurado] Número ou quantidade muito grande".

---
[← API reference](api.md) · [Home](index.md) · [Rulings →](rulings.md)

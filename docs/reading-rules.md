# Where a number starts and ends
<!-- agent-hint
covers: The rules that hold in more than one language: ranges, the tie-break between splits, the longest number, decimal marks and markers, the group mark, ordinal scale words and percent phrases.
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

Where the group mark of the lexicon (`group_mark`) is the point, a point between digits groups thousands. A point that cannot group digits marks decimals: the group after it does not have three digits, or the number before it is 0. In every lexicon whose decimal mark is the comma, a time of day also takes a point. So an hour from 0 to 23 with minutes from 00 to 59 reads no number, and "24.00" reads none either. Two cases read as decimals instead. In Spanish the point is an accepted decimal mark, so "cuesta 3.50 pesos" reads 3.5. In every locale an hour written as a bare "0" is a decimal: "0.25" reads 0.25.

Both fall back to a time when a clock word of the locale stands beside the digits. The clock word can come before them ("a las", "a la", "um", "gegen", "às", "alle", "kl") or after them ("h", "Uhr", "uur"). It can also touch them ("11.30h", "14.30Uhr"). So "a las 11.30" and "um 0.30 Uhr" read no number. Other locales read a price with a point ("kostet 3.50 Euro") as no number, because they write the decimal comma. A day and a month with a period after them are a date ("24.12."), and they read no number. A decimal with that shape at the end of a sentence ("Es sind 2.5.") reads no number for the same reason.

Where the group mark is a space or a no-break space, a point before three digits reads no number: "1.500" in `fr-FR` or `fi` gives no mention. Where the decimal mark (`decimal_mark`) is the point, "1.500" reads 1.5.

In a lexicon whose setting `space_groups` is true, a space group before a point and digits is one number, as in SI Brochure 5.4.4 ("43 279.168 29"): "1 234.5" reads 1234.5, "1 234.567" reads 1234.567 and "-1 234.5" reads -1234.5. Two group marks cannot both group thousands, so the point is the decimal. A locale's own group mark before a point decimal reads the same way, whether the mark is a space, a no-break space or an apostrophe: "1 234.5" in Finnish (a plain space, the Finnish lexicon mark) reads 1234.5. "10 123.5" in Russian (a no-break space) reads 10123.5. "1'234.5" in Swiss French reads 1234.5. Where a point is the group mark (Portuguese, German), a second point is no decimal mark, so "1.234.5" reads no number. Where the point is the group mark and no space group stands before it, a point and three digits stay a thousands mark: "1.500" reads 1500. A space group is one to three digits and a single space before the next group. In a lexicon with `space_groups` false, the space ends the number: "1 234.5" in `it` reads 1 and 234.5. So "em 2024 123.45 euros" reads 123.45, and "entre 10-123.5 kg" reads 123.5. A sign before the first group keeps the group, and a signed number continues no group ("12 -123.5" reads 12 and -123.5). A hyphen joins no group, so "120-160" reads 120 and 160.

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

A mark of the lexicon setting `lone_decimal_mark` right before the first digit is a decimal mark, because a group mark stands only between digits. An ellipsis is not a decimal mark. A lexicon whose list is empty or lacks the mark reads the digits alone: ",5" in `el` and ".5" in `de` read 5.

```python
>>> read("A taxa é de ,5 por cento e o resto ...5.", "pt-PT")
[(',5', '0.5'), ('5', '5')]
>>> read("The rate is .5 percent.", "en")
[('.5', '0.5')]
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

Three forms stay one ordinal. A joiner between the two joins them: "100 and first" is 101st. Digits are the count of an ordinal scale word: "the 100 thousandth visitor". In Dutch and West Frisian, digits after an article join an ordinal that is also a part word ("de 100 derde klant"), because the other reading there is the fraction 100/3. "De 20 eerste deelnemers" is 20 and 1st.

An ordinal that is also a part word can make a fraction with the digits: Bulgarian "20 трети" is 20/3, also where the text means page 20 and the third line.

```python
>>> read("In 2020 first place went to Ann.", "en")
[('2020', '2020'), ('first', '1')]
>>> read("The twenty first of May.", "en")
[('twenty first', '21')]
>>> read("Seite 20 dritte Zeile", "de")
[('20', '20'), ('dritte', '3')]
>>> read("the 100 and first day", "en")
[('100 and first', '101')]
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

The hundred of a percent phrase is the percent sign, not a number. The phrases are ca "per cent", fr "pour cent", it "per cento", oc "per cent", tr "yüzde" and el "τοις εκατό". The hundred is the sign after a number, after a `{slot}` that holds a number, and when the phrase stands alone. In tr the percent word comes before the number: "yüzde elli sekiz" is 58 %. The number after "yüzde" is the amount even when its word is also a noun: "yüzde yüz" is 100 at full confidence, and a lone "yüz" (also "face") keeps the homograph score. With no number before it, "per" can mean "for", and the hundred counts: "Ho he venut per cent euros."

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

---
[← API reference](api.md) · [Home](index.md) · [Rulings →](rulings.md)

# Germanic languages

<!-- agent-hint
covers: What numtag reads in German, Dutch, West Frisian, Danish, Swedish, Norwegian Bokmål and Nynorsk.
source: numtag/lexicon/{de,nl,fy,da,sv,nb,nn}.json, the same names under tests/gold/*.jsonl
generated: no
verify: sed '/^\x60\x60\x60/d' docs/languages/germanic.md | python -m doctest -o NORMALIZE_WHITESPACE /dev/stdin && PYTHONPATH=tests python -c $'import re,sys\nfrom pathlib import Path\nfrom test_gold import score_file\nrows=re.findall(r"lexicon/([\\w-]+)\\.json\\x60 \\| \\w+ \\| (\\d+) \\| (\\d+) \\|",Path(sys.argv[1]).read_text())\ngot=[(r[0],str(s.rows),str(s.correct)) for r in rows for s in [score_file(Path("tests/gold/"+r[0]+".jsonl"))]]\nbad=[r for r,g in zip(rows,got) if r!=g]\nn=len(re.findall(r"^\\|.*lexicon/",Path(sys.argv[1]).read_text(),re.M))\nprint(len(rows),"rows",n,"table rows",len(bad),"wrong",bad)\nsys.exit(1 if bad or not rows or n!=len(rows) else 0)' docs/languages/germanic.md
see: ../rulings.md, ../adding-a-language.md
-->

numtag reads German, Dutch, West Frisian, Danish, Swedish and the two written forms of Norwegian. German, Dutch, West Frisian and Danish say the unit before the ten: German "einundzwanzig" is 21. Swedish says the ten first, and Norwegian has both orders. German writes a number below a million as one word.

| Language | Tags | Lexicon | Default scale | Gold rows | Rows that pass |
|---|---|---|---|---|---|
| German | every `de` tag but `de-CH` and `de-LI` | `numtag/lexicon/de.json` | long | 208 | 208 |
| Dutch | every `nl` tag | `numtag/lexicon/nl.json` | long | 187 | 187 |
| West Frisian | every `fy` tag | `numtag/lexicon/fy.json` | long | 156 | 156 |
| Danish | every `da` tag | `numtag/lexicon/da.json` | long | 181 | 181 |
| Swedish | every `sv` tag | `numtag/lexicon/sv.json` | long | 176 | 176 |
| Norwegian Bokmål | `nb`, `no` | `numtag/lexicon/nb.json` | long | 178 | 178 |
| Norwegian Nynorsk | every `nn` tag | `numtag/lexicon/nn.json` | long | 157 | 157 |

The tag `de-CH` has its own lexicon, `numtag/lexicon/de-CH.json`. It reads as `de` does. Its writer spells "ss" for each "ß", as the Amtliches Regelwerk (2024), § 25 E2, allows in Switzerland and Liechtenstein: `de` writes "dreißig" and `de-CH` writes "dreissig". The tag `de-LI` has its own lexicon, `numtag/lexicon/de-LI.json`, which extends `de-CH` and spells as Switzerland does. Every other `de` tag reads and writes the `de` lexicon.

The gold rows are in `tests/gold/<lexicon>.jsonl`. Each row holds a sentence, the numbers in it, and the source of its reading. No native speaker has checked these lexicons or their gold rows.

## Tens and units

```python
>>> from numtag import tag_numbers
>>> def read(text, lang):
...     return [(m.text, m.value) for m in tag_numbers(text, lang)]
>>> read('Er wurde einundzwanzig.', 'de')
[('einundzwanzig', '21')]
>>> read('Es kostet zweitausenddreihundertvierundfünfzig Euro.', 'de-AT')
[('zweitausenddreihundertvierundfünfzig', '2354')]
>>> read('Hij is eenentwintig jaar.', 'nl')
[('eenentwintig', '21')]
>>> read('Det kostar tjugoen kronor.', 'sv')
[('tjugoen', '21')]
>>> read('Hun er enogtyve år.', 'da')
[('enogtyve', '21')]
>>> read('Det kostet tusen og to kroner.', 'no')
[('tusen og to', '1002')]
```

## "und" glued before a one

German writes "und" inside one word between a hundred or a thousand and a one. Duden gives the digits of "hundertundein" and "tausendundein":

> "Schreibung in Ziffern 101"

> "Schreibung in Ziffern 1001"

The joiner and the one close the word, and the one takes the case ending of its noun. The lexicon setting `joiner_glued_one` turns this reading on, and only the German lexicon sets it. With spaces, "und" joins no part of the number, and "und" before another number is no part of the word.

```python
>>> read('Er las tausendundeine Nacht.', 'de')
[('tausendundeine', '1001')]
>>> read('Sie las hundertundeinen Krimi.', 'de')
[('hundertundeinen', '101')]
>>> read('Sie las hundert und einen Krimi.', 'de')
[('hundert', '100'), ('einen', '1')]
>>> read('Sie las hundertundzwei Krimis.', 'de')
[]
```

## A fraction in the same word as the whole

German writes a whole number and a quarter as one word. The fraction keeps its own count, so "zweieinviertel" is 2 + 1/4. Duden gives the digits of "eindreiviertel":

> "Schreibung in Ziffern 1 ¾"

A count and a part with no whole before them stay one fraction: "zweidrittel" is 2/3. The lexicon setting `part_glued_to_whole` turns this reading on, and only the German lexicon sets it.

```python
>>> read('Die Züge brausen in zweieinviertel Stunden von der Spree an die Elbe.', 'de')
[('zweieinviertel', '2.25')]
>>> read('In eindreiviertel Stunden dreht sich das Restaurant.', 'de')
[('eindreiviertel', '1.75')]
>>> read('Das Glas ist zweidrittel voll.', 'de')
[('zweidrittel', '2/3')]
```

## Umlauts written as ae, oe and ue

Text typed with no umlaut key writes "ä", "ö" and "ü" as "ae", "oe" and "ue". The German lexicon reads both spellings, so "fuenf" is 5. Wikipedia (de), "Umlaut":

> "Umschreibungen (ae, oe, ue)"

```python
>>> read('Der Zug braucht zwoelf Minuten bis Berlin.', 'de')
[('zwoelf', '12')]
>>> read('Im Saal sitzen sechsundfuenfzig Gaeste.', 'de')
[('sechsundfuenfzig', '56')]
```

## German grouped digit ordinals

A period after the digits marks an ordinal only with a cue, and a number of more than three digits needs a word before it. With space groups that word stands before the first group: "der 10 000. Besucher" is an ordinal, and "Es waren 10 000. Danach" ends a sentence.

```python
>>> read("der 10 000. Besucher", "de")
[('10 000', '10000')]
```

## Examples from the gold rows

```python
>>> read('Tausend Dank!', 'de')
[('Tausend', '1000')]
>>> read('Er zahlte 12,50 Euro.', 'de')
[('12,50', '12.5')]
>>> read('Duizend dank!', 'nl')
[('Duizend', '1000')]
>>> read('Het kost 3,99 euro.', 'nl')
[('3,99', '3.99')]
>>> read('Hy rint achttûzen meter.', 'fy')
[('achttûzen', '8000')]
>>> read('It is de twadde dei.', 'fy')
[('twadde', '2')]
>>> read('Tusind tak!', 'da')
[('Tusind', '1000')]
>>> read('Hun vandt 1. præmie.', 'da')
[('1', '1')]
>>> read('Tusen tack!', 'sv')
[('Tusen', '1000')]
>>> read('Hon kom 1:a i loppet.', 'sv')
[('1:a', '1')]
>>> read('Tusen takk!', 'nb')
[('Tusen', '1000')]
>>> read('Hun vant 1. premie.', 'nb')
[('1', '1')]
>>> read('Tusen takk!', 'nn')
[('Tusen', '1000')]
>>> read('Vi bur i tredje etasje.', 'nn')
[('tredje', '3')]
```

## German "halb" before an hour

German "halb" before an hour names the half hour before that hour, so "um halb drei" is 2:30. The hour is the number, and "halb" is no half of it. The `clock_half` setting holds this rule. A half with no number after it is still a weak half.

```python
>>> from numtag import tag_numbers
>>> [(m.text, m.value) for m in tag_numbers('weck mich um halb drei', 'de')]
[('drei', '3')]
>>> [(m.text, m.value, m.confidence) for m in tag_numbers('halb so viel', 'de')]
[('halb', '0.5', 0.4)]
```

> DWDS, "halb", 1c: "es ist halb zwölf Uhr (= elf Uhr dreißig)", "das Essen auf halb eins ansetzen"

## West Frisian clock hours

After "healwei" (half before), "kertier oer" (quarter past) and "kertier foar" (quarter to), West Frisian names the hour with an inflected form: "fiven" for 5, "tolven" for 12. Such a form reads as a sure number only after "healwei", "oer" or "foar". Elsewhere it may be a plural noun, so it gets the score of a homograph. The form ends the number, so it is never the first part of a compound word: "achtenfjirtich" stays 48.

```python
>>> read('Yn de Greidhoeke begûn men tusken 4 oere en healwei fiven.', 'fy')
[('4', '4'), ('fiven', '5')]
>>> read('Koelstra waard om kertier foar trijen moarns eksekutearre.', 'fy')
[('trijen', '3')]
>>> read('Hy wie achtenfjirtich jier.', 'fy')
[('achtenfjirtich', '48')]
>>> [m.confidence for m in tag_numbers('de achten', 'fy')]
[0.4]
```

> Wikipedia (fy), "Haadstjoertiid" (knowledge/wiki/audits/numtag/issue-fixes/fy-143/sources/Haadstjoertiid.wikitext): "fan healwei sânen oant sân oere jûns"

## German "Halbe" after a count

"Halbe" is the part word of 2, as "Drittel" is of 3, so "fünf Halbe" is 5/2. The same word is an adjective before a noun: "drei halbe Brote" are three pieces and not 1.5. So the count joins the word only at the end of the words: at the end of the text, or before a mark that ends a clause. Before a comma, a bracket or a quotation mark, the capital decides. "Drei Halbe, bitte!" names the noun, and "drei halbe, trockene Brote" has two adjectives. A slash does not end the words. In a longer sentence the two readings look the same, and numtag gives two numbers. "Halbe" is also half a litre of beer, so "Drei Halbe, bitte!" is 1.5 litres.

```python
>>> read("Das macht fünf Halbe.", "de")
[('fünf Halbe', '2.5')]
>>> read("drei halbe Brote", "de")
[('drei', '3'), ('halbe', '0.5')]
>>> read("fünf Halbe sind zweieinhalb", "de")
[('fünf', '5'), ('Halbe', '0.5'), ('zweieinhalb', '2.5')]
```

> Rat für deutsche Rechtschreibung, Amtliches Regelwerk (2024), § 56, writes the parts of a number with a capital letter: "ein Drittel", "neun Zehntel des Umsatzes". DWDS, "halb": "bezeichnet den einen von zwei gleichen Teilen eines Ganzen". Duden, "Halbe": "halber Liter".

## Halves after a decimal, and half of a part

A word for one before a half counts that half, so it is no decimal digit: "drei Komma fünf ein halb" is 3.5 and a half. A word for one before another part word stays a decimal digit, because the part word may be a period, as in "zero point one quarter on quarter". In the same way, a unit that a hyphen joins to a hundreds word counts the hundreds, and it is no decimal digit: Catalan "un coma vint i dos-cents" is 1.2 and 200.

A half before a part word halves that part. German "ein halbes Viertel" is a half of a quarter, so it reads 1/8. The rule follows Duden, "halb": "die Hälfte von etwas umfassend".

```python
>>> read('drei Komma fünf ein halb', 'de')
[('drei Komma fünf', '3.5'), ('ein halb', '0.5')]
>>> read('Er trank ein halbes Viertel Wein.', 'de')
[('ein halbes Viertel', '0.125')]
```

## West Frisian fractions and ordinals

West Frisian writes an ordinal as one word: "trijehûndertste" is the 300th. A count below a thousand that a space sets apart from a part word is its numerator, so "trije hûndertste" is 3/100. The rule holds for "nul" also. A hyphen does not set a count apart. A count of a thousand or more still composes, also as "alvehûndert": "alvehûndert fyfte" is the 1105th, and "tûzen fyfte" is the 1005th. A hundred, "en", a count and a part word are a mixed number: "hûndert en trije fjirde" is 100 3/4. After an article, a demonstrative or a possessive ("de", "dizze", "myn"), such words stay one ordinal: "de hûndert tredde rûnte" is the 103rd round. Digits count the parts up to one whole, as in Dutch: "2 tredde" is 2/3, and "100 tredde prizen" is a hundred third prizes. A word that names no part, such as "earste", keeps the ordinal. A whole value is a cardinal ([values.md](../values.md)).

```python
>>> read('trije hûndertste', 'fy'), read('trijehûndertste', 'fy')
([('trije hûndertste', '0.03')], [('trijehûndertste', '300')])
>>> read('tweintich tredde', 'fy'), read('tweintich earste', 'fy')
([('tweintich tredde', '20/3')], [('tweintich earste', '21')])
>>> read('nul fyfte', 'fy'), read('hûndert en earste', 'fy')
([('nul fyfte', '0')], [('hûndert en earste', '101')])
```

> Fryske Akademy, «Paadwizer Fryske stavering» (2015), 7.7: "Haadtelwurden wurde oant en mei it wurd tûzen oaninoar skreaun"

> Taalportaal, «Fractions»: "ien sânde one seventh 1/7 , twa sechsde two sixth 2/6 . In fractions, only one word order is possible, viz., cardinal before ordinal"

After a decimal marker, a count and a multiplier in one word are decimal digits. A multiplier word that stands apart multiplies the decimal number.

```python
>>> read('ien komma twahûndertien', 'fy'), read('one point two hundred', 'en')
([('ien komma twahûndertien', '1.201')], [('one point two hundred', '120')])
```

## Dutch fractions and ordinals

Dutch follows the same rule as West Frisian. An ordinal below a thousand is one word, and in a fraction a space sets the count apart from the part word. So "vijftien honderdste" is 15/100, and "vijftienhonderdste" is the 1500th. After an article or another determiner ("deze", "onze", "elke"), such words stay one ordinal: "de honderd derde dag" is the 103rd day. Digits count the parts of "derde" to "tiende" up to one whole ("2 derde" is 2/3). A larger number in digits stands apart: "in 2019 derde" is 2019 and 3rd, and "7 derde plaatsen" is seven third places. Hundredths go past one whole, so "125 honderdste" is 1.25. A count in words equal to the parts is a whole, 1, where the words end and before a word of the list `whole_fraction_before`: "drie derde van het land", "drie derde deel", "drie derde plus een derde". Before any other word it counts things: "drie derde landen" is three third countries. No digits count the longer part words: "artikel 5 twaalfde lid" is article 5, twelfth paragraph. "eerste" and "tweede" name no part, so "twintig eerste prijzen" keeps the ordinal. A count of a thousand or more still composes: "duizend en tiende" is the 1010th.

A whole, a count and a part word are a mixed number, and the joiner is optional: "honderd en twee derde" and "honderd twee derde" are 100 and 2/3. Before "een half" and "een kwart" the joiner is required, so "twaalf een kwart" is 12 and 1/4. Before "van" the fraction stands alone: "in groep acht twee derde van de leerlingen" is 8 and 2/3. A part word can also be a longer ordinal of one word: "vijf honderdenderde" is 5/103. The part words of 11 to 19 and of the tens from 30 take a count of two or more: "acht twaalfde" is 8/12, and "een vijftigste verjaardag" is a 50th birthday. In digits, "honderdste" and "duizendste" take a count too, so "30 honderdste van de seconde" is 0.3. That reading also takes "100 duizendste bezoeker" with no article before it, and a determiner keeps the ordinal: "de 100 duizendste bezoeker".

```python
>>> read('vijftien honderdste', 'nl'), read('vijftienhonderdste', 'nl')
([('vijftien honderdste', '0.15')], [('vijftienhonderdste', '1500')])
>>> read('twintig derde', 'nl'), read('de honderd derde dag', 'nl')
([('twintig derde', '20/3')], [('honderd derde', '103')])
>>> read('2 derde', 'nl'), read('artikel 5 twaalfde lid', 'nl')
([('2 derde', '2/3')], [('5', '5'), ('twaalfde', '12')])
>>> read('Hij werd in 2019 derde', 'nl')
[('2019', '2019'), ('derde', '3')]
>>> read('drie derde landen', 'nl'), read('drie derde deel', 'nl')
([('drie', '3'), ('derde', '3')], [('drie derde', '1')])
>>> read('drie derde plus een derde', 'nl')
[('drie derde', '1'), ('een derde', '1/3')]
>>> read('honderd en twee derde', 'nl'), read('acht twaalfde', 'nl')
([('honderd en twee derde', '302/3')], [('acht twaalfde', '2/3')])
>>> read('drieëntwintig drie tiende', 'nl'), read('vijf honderdenderde', 'nl')
([('drieëntwintig drie tiende', '23.3')], [('vijf honderdenderde', '5/103')])
>>> read('30 honderdste van de seconde', 'nl'), read('de 100 duizendste bezoeker', 'nl')
([('30 honderdste', '0.3')], [('100 duizendste', '100000')])
```

> e-ANS 7.3: "vijf honderdenderde (5/103)", "In combinaties van hele getallen met andere breukgetallen is en facultatief"

> e-ANS 7.2.1: "de honderdentiende verdieping", "zijn zevenhonderdelfde officiële wedstrijd", "duizend en tiende"

> Dutch OPUS corpora (Papers/Languages/Germanic/Dutch/opus_digits_before_an_ordinal_nl.txt): 59 passages have digits before an ordinal. None is a fraction above one whole.

## The scale

Each lexicon sets its default scale from these sources. Pass `scale="long"` or `scale="short"` to read the large scale words in the other scale. Read [../number-scale.md](../number-scale.md).

German, long scale:

> German uses the long scale: CLDR RBNF de (unicode-rbnf 2.4.1 data, de.xml), %spellout-numbering: "1000000000: eine Milliarde[ →→]", "1000000000000: eine Billion[ →→]", "1000000000000000: eine Billiarde[ →→]"

Dutch, long scale:

> Dutch uses the long scale: CLDR RBNF nl (unicode-rbnf 2.4.1 data, nl.xml), %spellout-cardinal: "1000000000: ←← miljard[ →→]", "1000000000000: ←← biljoen[ →→]", "1000000000000000: ←← biljard[ →→]"

West Frisian, long scale:

> West Frisian uses the long scale: "miljard" is 10^9 and "biljoen" 10^12 (ovos-number-parser numbers_fy.py (a lead; no Frisian dictionary entry was checked for this word))

Danish, long scale:

> Danish uses the long scale: CLDR RBNF da (unicode-rbnf 2.4.1 data, da.xml), %spellout-cardinal-common: "1000000000: milliard[ →→]", "1000000000000: billion[ →→]", "1000000000000000: billiard[ →→]"

Swedish, long scale:

> Swedish uses the long scale: CLDR RBNF sv (unicode-rbnf 2.4.1 data, sv.xml), %spellout-numbering: "1000000000: en miljard[ →→]", "1000000000000: en biljon[ →→]", "1000000000000000: en biljard[ →→]"

Norwegian Bokmål, long scale:

> Norwegian Bokmål uses the long scale: CLDR RBNF nb (unicode-rbnf 2.4.1 data, no.xml), %spellout-cardinal-reale: "1000000000: én milliard[ →→]", "1000000000000: én billion[ →→]"

Norwegian Nynorsk, long scale:

> Norwegian Nynorsk uses the long scale: CLDR RBNF nn (unicode-rbnf 2.4.1 data, nn.xml), %spellout-cardinal-reale: "1000000000: éin milliard[ →→]", "1000000000000: éin billion[ →→]"

Each word and each setting in a lexicon carries the source of its rule. [../lexicon-format.md](../lexicon-format.md) describes the lexicon format.

```python
>>> from numtag import tag_vague_quantities
```

## Danish «og» after a scale word

Danish writes «og» before a final group below 100 after «million», «milliard» and the larger scale words. A remainder of 100 or more takes no «og» after the scale word.

The sources give the cardinal. Dansk Sprognævn, svarbase SV00017853 ([source](https://sproget.dk/sprogviden/spoergsmaal-og-svar/dansk-sprognaevn/SV00017853/)), gives «en million og en». andlo confirmed on [TigreGotico/numtag#726](https://github.com/TigreGotico/numtag/issues/726) that the rule holds for any final group below 100.

The ordinal is inferred, and the lexicon marks it SILVER. It follows the cardinal and the «og» that an ordinal takes after «hundrede» and «tusind». No saved source prints an ordinal after a scale word. CLDR RBNF da disagrees: its ordinal rule for «million» has no «og».

```python
>>> from numtag import SpokenForm, spell
>>> [spell(n, "da")[0].text for n in ("1000001", "2000024", "1000000005")]
['en million og en', 'to millioner og fireogtyve', 'en milliard og fem']
>>> [spell(n, "da", form=SpokenForm.ORDINAL)[0].text for n in ("1000001", "2000024")]
['en million og første', 'to millioner og fireogtyvende']
>>> [spell(n, "da")[0].text for n in ("1000100", "1000101")]
['en million hundrede', 'en million hundrede og en']
```

## German part words with a glued count

In German a count written in one word with a part word is part of the denominator: "Zweihundertstel" is the 200th part, 1/200, as "zehntausendstel" is 1/10000. A count written apart is the numerator. So "zwei Hundertstel" is 2/100, and "drei Zweihundertstel" is 3/200. A value with no finite decimal form stays a fraction: "ein Dreitausendstel" is "1/3000". A number in digits is the numerator too, so "3 Zweihundertstel" is 3/200.

Three counts have no reading that folds them into the glued word: a decimal in words, "ein halbes" and a count of a thousand or more. The word stays unread.

A glued part word with no count before it can be a plural with no determiner, as in "wertvolle Hundertstel". So it scores as a homograph.

```python
>>> read("Aber der Grundstoff für Bier mache gerade mal ein Zweihundertstel des Endpreises aus.", "de")
[('ein Zweihundertstel', '0.005')]
>>> read("ein Dreitausendstel", "de")
[('ein Dreitausendstel', '1/3000')]
>>> read("zwei Hundertstel", "de")
[('zwei Hundertstel', '0.02')]
>>> read("3 Zweihundertstel", "de")
[('3 Zweihundertstel', '0.015')]
```

> Wiktionary de, "Zehntausendstel": "der zehntausendste Teil von etwas", "Als Bruchzahl ist ein ''Zehntausendstel'' <sup>1</sup>/<sub>10000</sub> und als Kommazahl 0,0001."; DWDS, "Zehntausendstel": "das sind fünf Zehntausendstel Millimeter".

## Norwegian part words after a cardinal

The last count of a cardinal counts the parts of a part word after it. So "ett tusen to hundredeler" is 1000 and 2/100, not 1002 and a part word with no number. A count never ends inside a word that is one compound denominator: in nb "trettifiredeler" is the part of 34, so "tre og trettifiredeler" has no mixed reading. This rule is structural, with no outside source.

```python
>>> read("ett tusen to hundredeler", "nb")
[('ett tusen', '1000'), ('to hundredeler', '0.02')]
>>> read("tre og trettifiredeler", "nb")
[('tre', '3')]
```

## A small count apart from the thousand

German, Swedish, Danish and Norwegian read a count of a thousand or more before a part word: Swedish "tusen tredjedelar" is 1000/3. German and Swedish write a small count and its thousand in one word, and Norwegian puts "og" between them. So a count below a hundred that stands apart from the thousand, with no "og", counts the parts alone. The lexicon setting `small_count_apart_counts_parts` turns this rule on. Danish can leave the "og" out of a cardinal, and "fire tusind treoghalvfems" is one number. Before a part word it follows the rule. Luxembourgish, Czech and Slovene follow the rule too. English does not read such a count: "two thousand quarters" is also 2000 coins.

A year before a part word stays apart when a word for the year is in the clause: "im Jahr zweitausend Drittel der Stimmen" has 2000. With no such word the two readings look the same, and "seit zweitausend Drittel der Stimmen" reads 2000/3.

```python
>>> read("tusen tredjedelar", "sv")
[('tusen tredjedelar', '1000/3')]
>>> read("tvåtusentre hundradelar", "sv")
[('tvåtusentre hundradelar', '20.03')]
>>> read("två tusen tre hundradelar", "sv")
[('två tusen', '2000'), ('tre hundradelar', '0.03')]
>>> read("eintausendzwei Drittel", "de")
[('eintausendzwei Drittel', '334')]
```

> Duden, Rechtschreibregeln, "Getrennt- und Zusammenschreibung", D 65: "In Buchstaben geschriebene Zahlen schreibt man zusammen, wenn sie kleiner als eine Million sind" ("neunzehnhundertneunundneunzig"). Isof, Frågelådan 27138: "Övriga tal skrivs ihop: tjugofem, femtusentrettio."

## A joiner before a part word

A joiner before a count and a part word has two readings: the mixed number "zwei und drei Viertel" is 2 and 3/4, and in "tusen og to halve" the "og" is inside the count 1002. The count after the joiner decides. When it is below the number of parts, the number is mixed. When it is not, the whole count is over the parts. Inside a written word, the whole count is over the parts where that count reads: "achthundertzweiundvierzig Siebtel" is 842/7. Where it does not read, the number is mixed: "zweiunddrei Viertel" is 2 and 3/4. The space matters in Norwegian: "tusen og to hundredeler" is 1000.02, and "tusenogto hundredeler" is 1002/100.

```python
>>> read("zwei und drei Viertel", "de")
[('zwei und drei Viertel', '2.75')]
>>> read("achthundertzweiundvierzig Siebtel", "de")
[('achthundertzweiundvierzig Siebtel', '842/7')]
>>> read("tusen og to hundredeler", "nb")
[('tusen og to hundredeler', '1000.02')]
>>> read("tusenogto hundredeler", "nb")
[('tusenogto hundredeler', '10.02')]
>>> read("tusen og to halve", "nb")
[('tusen og to halve', '501')]
```

This ruling is structural: a mixed number has a proper fraction after its whole part. For "og" inside a count, Språkrådet, "Tall, tid og dato": "totusenogfjorten"; Bokmålsordboka, article 24562: "hundre og én".

## English denominators of several words

An English denominator above twenty is an ordinal of several words, with a hyphen before its last word. After a count above one, the plural of that ordinal gives the parts: "twenty-one thirty-seconds" is 21/32. The plural reads only after a hyphen and never alone, so "twenty seconds" stays 20 and "fifths" alone is no number. After "one" or "a", the singular ordinal gives one part only when the words end there or punctuation follows, as "one hundredth" does. The count can also stand apart from the ordinal, so this reading has the confidence 0.4. Before a noun, or before "of" and a month, the ordinal stays: "a twenty-first birthday" is the 21st, and "one twenty-first of May" is the hour 1 and the 21st.

```python
>>> read("twenty-one thirty-seconds", "en")
[('twenty-one thirty-seconds', '0.65625')]
>>> read("one twenty-first", "en")
[('one twenty-first', '1/21')]
>>> read("a twenty-first birthday", "en")
[('twenty-first', '21')]
>>> read("one twenty-first of May", "en")
[('one', '1'), ('twenty-first', '21')]
```

> U.S. Government Publishing Office, Style Manual (2016) (Papers/Languages/Germanic/English/GPO-STYLEMANUAL-2016.pdf), 6.38: "twenty-three thirtieths", "twenty-one thirty-seconds"

## "een paar" and "ein paar"

In Dutch and German, "een paar" and "ein paar" are an amount with no value. The phrase is an indefinite numeral, as "enkele" and "einige" are, and it can name more than two. The article in the phrase is no count of one, so `tag_numbers` gives no number. `tag_vague_quantities` gives an amount at the low score with `Reason.HOMOGRAPH`, because the noun "paar" also names a pair. numtag folds case. So German "ein Paar Schuhe" (a pair of shoes) gives the same amount. That reading is wrong: the capital "Paar" is the noun, and the article counts one pair (issue #249). A count before "paar" keeps its number. Before a scale word the phrase gives a magnitude.

```python
>>> read("Foto in een paar seconden.", "nl")
[]
>>> [(q.text, q.kind.value, q.confidence) for q in tag_vague_quantities("Foto in een paar seconden.", "nl")]
[('een paar', 'amount', 0.4)]
>>> read("In ein paar Sekunden.", "de")
[]
>>> read("Twee paar schoenen.", "nl")
[('Twee', '2')]
>>> [(q.text, q.scale) for q in tag_vague_quantities("een paar honderd mensen", "nl")]
[('een paar honderd', '100')]
```

> Onze Taal 72 (2003), "De verandering van een telwoord": "Maar als een paar de betekenis heeft van ‘een klein aantal’ (een paar kinderen, een paar aardappels) krijgt de woordgroep de waarde van een onbepaald telwoord. De betekenis is dan vergelijkbaar met bijvoorbeeld veel en enkele." De Nieuwe Taalgids 57 (1964), "Twee en een paar": "dat het laatste ook wel meer dan twee kan zijn". DWDS, "ein paar": "bezeichnet eine unbestimmte Anzahl, eine Reihe von Personen oder Sachen einer Gattung".

[../known-defects.md](../known-defects.md) lists wrong readings and spellings of these languages, with their issues. The list is not complete.

---
[← Italian, Romanian, Basque, Indonesian and Malay](it-ro-eu-id.md) · [Home](../index.md) · [Greek, Arabic, Hebrew, Persian, Kabyle and Maltese →](el-ar-he-fa-kab.md)

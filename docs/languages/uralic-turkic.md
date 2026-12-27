# Uralic and Turkic languages

<!-- agent-hint
covers: What numtag reads in Finnish, Estonian, Hungarian, Turkish and Azerbaijani.
source: numtag/lexicon/{fi,et,hu,tr,az}.json, the same names under tests/gold/*.jsonl
generated: no
verify: sed '/^\x60\x60\x60/d' docs/languages/uralic-turkic.md | python -m doctest -o NORMALIZE_WHITESPACE /dev/stdin && PYTHONPATH=tests python -c $'import re,sys\nfrom pathlib import Path\nfrom test_gold import score_file\nrows=re.findall(r"lexicon/([\\w-]+)\\.json\\x60 \\| \\w+ \\| (\\d+) \\| (\\d+) \\|",Path(sys.argv[1]).read_text())\ngot=[(r[0],str(s.rows),str(s.correct)) for r in rows for s in [score_file(Path("tests/gold/"+r[0]+".jsonl"))]]\nbad=[r for r,g in zip(rows,got) if r!=g]\nn=len(re.findall(r"^\\|.*lexicon/",Path(sys.argv[1]).read_text(),re.M))\nprint(len(rows),"rows",n,"table rows",len(bad),"wrong",bad)\nsys.exit(1 if bad or not rows or n!=len(rows) else 0)' docs/languages/uralic-turkic.md
see: ../rulings.md, ../adding-a-language.md
-->

numtag reads Finnish, Estonian, Hungarian, Turkish and Azerbaijani. Finnish and Hungarian write a number below a thousand as one word. A period after digits can make an ordinal: "3." is "third".

| Language | Tags | Lexicon | Default scale | Gold rows | Rows that pass |
|---|---|---|---|---|---|
| Finnish | every `fi` tag | `numtag/lexicon/fi.json` | long | 181 | 181 |
| Estonian | every `et` tag | `numtag/lexicon/et.json` | short | 175 | 175 |
| Hungarian | every `hu` tag | `numtag/lexicon/hu.json` | long | 197 | 195 |
| Turkish | every `tr` tag | `numtag/lexicon/tr.json` | short | 192 | 192 |
| Azerbaijani | every `az` tag | `numtag/lexicon/az.json` | short | 176 | 176 |

The gold rows are in `tests/gold/<lexicon>.jsonl`. Each row holds a sentence, the numbers in it, and the source of its reading. No native speaker has checked these lexicons or their gold rows.

## Tens and units

```python
>>> from numtag import tag_numbers
>>> def read(text, lang):
...     return [(m.text, m.value) for m in tag_numbers(text, lang)]
>>> read('kaksikymmentäviisi', 'fi')
[('kaksikymmentäviisi', '25')]
>>> read('kakskümmend viis', 'et')
[('kakskümmend viis', '25')]
>>> read('huszonöt', 'hu')
[('huszonöt', '25')]
>>> read('yirmi beş', 'tr')
[('yirmi beş', '25')]
>>> read('iyirmi beş', 'az')
[('iyirmi beş', '25')]
```

## Examples from the gold rows

```python
>>> read('Oikea luku on tuhat.', 'fi')
[('tuhat', '1000')]
>>> read('Tämä on sadas kerta.', 'fi')
[('sadas', '100')]
>>> read('Vastus on kaks tuhat.', 'et')
[('kaks tuhat', '2000')]
>>> read('Sõin pool kooki.', 'et')
[('pool', '0.5')]
>>> read('A válasz ezeregy.', 'hu')
[('ezeregy', '1001')]
>>> read('A 3. sor üres.', 'hu')
[('3', '3')]
>>> read('Cevap bin bir.', 'tr')
[('bin bir', '1001')]
>>> read('Biz 5. kattayız.', 'tr')
[('5', '5')]
>>> read('Cavab iki min.', 'az')
[('iki min', '2000')]
>>> read('Bu mininci ildir.', 'az')
[('mininci', '1000')]
```

## The scale

Each lexicon sets its default scale from these sources. Pass `scale="long"` or `scale="short"` to read the large scale words in the other scale. Read [../number-scale.md](../number-scale.md).

Finnish, long scale:

> Wiktionary, "biljoona" (knowledge/wiki/audits/numtag/lang-ports/uralic-turkic/sources/wikt-fi-biljoona.wikitext): "[[trillion]] {{q|short scale}}, [[billion]] {{q|long scale}}, 10<sup>12</sup>" [...]

Estonian, short scale:

> EKI ühendsõnastik 2026 (Sõnaveeb, Papers/Languages/Uralic/Estonian/eki_sonaveeb_triljon.html), "triljon", sense 1: "tuhat miljardit (10 12 )", and its note: "Arv 10 12 on eesti keeles triljon"

> EKSS 2009 (Papers/Languages/Uralic/Estonian/eki_ekss_biljard.html), "biljard": "10 15 Soomes, Saksamaal ja Suurbritannias; Eestis kvadriljon"

`spell` writes "miljard" for 10^9, "triljon" for 10^12 and "kvadriljon" for 10^15. The spelling rules of CLDR disagree: they write "üks biljon" for 10^12.

"biljon" has two values, and the scale decides between them. "2 biljonit" is 2 × 10^9 by default, a sense that EKI gives for texts from the USA and England. With `scale="long"` it is 2 × 10^12, a sense that EKI marks as dated. The two differ by a factor of 1000. `number_scale` of the mention tells which one numtag used.

> EKI ühendsõnastik 2026 (Sõnaveeb, Papers/Languages/Uralic/Estonian/eki_sonaveeb_biljon.html), "biljon", sense 1: "(USA-s, Inglismaal:) tuhat miljonit (10 9 )", and sense 2: "vananenud (Inglismaal ja Mandri-Euroopas:) miljon miljonit (10 12 )"

```python
>>> from numtag import tag_numbers, spell
>>> [(m.value, m.number_scale.value) for scale in ("short", "long") for m in tag_numbers("2 biljonit", "et", scale=scale)]
[('2000000000', 'short'), ('2000000000000', 'long')]
>>> [spell(str(10 ** 12), "et", scale=scale)[0].text for scale in ("short", "long")]
['üks triljon', 'üks biljon']
```

numtag does not read "biljard". It is 10^15 in Finland and Germany, and no word of Estonian.

Hungarian, long scale:

> CLDR 48 RBNF hu %spellout-cardinal, ICU 78 rendering of 1000000000: "egymilliárd"; CLDR 48 RBNF hu %spellout-cardinal, ICU 78 rendering of 1000000000000: "egybillió"; CLDR 48 RBNF hu %spellout-cardinal, ICU 78 rendering of 1000000000000000: "egybilliárd": 'milliárd' is 10^9 and 'billió' 10^12, the long scale.

Turkish, short scale:

> CLDR 48 RBNF tr %spellout-cardinal, ICU 78 rendering of 1000000000: "bir milyar"; CLDR 48 RBNF tr %spellout-cardinal, ICU 78 rendering of 1000000000000: "bir trilyon": the word for 10^12 is the short-scale 'trilyon', and 10^9 has its own word.

Azerbaijani, short scale:

> CLDR 48 RBNF az %spellout-cardinal, ICU 78 rendering of 1000000000: "bir milyard"; CLDR 48 RBNF az %spellout-cardinal, ICU 78 rendering of 1000000000000: "bir trilyon": the word for 10^12 is the short-scale 'trilyon', and 10^9 has its own word.

## Hungarian part words of a hundred or more

A Hungarian part word of a hundred or more, written as one word with its count and with no count before it, is one part of the product. "háromszázad" is 1/300, as "háromszáz" is 300. The text "háromszázad része a klórénak" on hu.wikipedia uses it so.

By AkH 12 §293 the glued form is also a count of parts before a noun, so "háromszázad másodperc" can be 3/100. That reading is the documented alternative. The reader gives the frequent multiplier reading at the low score of a word with a second meaning. A number or "egész" before the word leaves the word to the readings that take that count. So "egy kétszázad" is 1/200, and "3 tízezred" is 3/10000, as "három tízezred" is. A hyphen before it ends a range.

```python
>>> read("A mennyisége körülbelül háromszázad része a klórénak.", "hu")
[('háromszázad', '1/300')]
>>> read("Az atommag az atom méretének tízezred része.", "hu")
[('tízezred', '0.0001')]
>>> read("Egy kétszázad milliméter vastag.", "hu")
[('Egy kétszázad', '0.005')]
```

> hu.wikipedia, Bróm: "háromszázad része a klórénak". hu.wikipedia, Oxigén: "kétezred részét". hu.wikipedia, Atommag: "tízezred része". hu.wikipedia, Izotópos összetétel: "százezred Å-nyi (1 fm)". hu.wikipedia, ETME: "háromezred részével". AkH 12 §293: "Ha azonban a tőszámnévi jelzős törtszámnév egészében jelzői szerepű, a két számnevet egybeírjuk, például: az ország kétharmad része, háromnegyed óra múlva".

## A count of zero or of a thousand before a part word

With the `whole_count_before_part` setting of the lexicon (ar and its lects, bg, cs, da, de, et, eu, fi, hr, hu, lb, nb, nn, sk, sl and sv), a count of zero, or a count of 1000 or more in words, can join the part word after it. This ruling is structural: a count before a part word counts the parts, as it does below 1000.

These counts stay apart:

- A count in digits.
- A zero right after a number word, which is a result ("tri nula").
- A last count below the parts after a joiner, which leaves the mixed number.
- A count before a part word that is also an ordinal form, except in Bulgarian, where the joiner shows the ordinal ([Bulgarian: the joiner of an ordinal](slavic.md#bulgarian-the-joiner-of-an-ordinal)). Finnish "tuhannesta neljännestä" is the elative of the 1004th.
- A count before a part word after punctuation.
- A count of 1000 or more before a part word that the lexicon marks as a common noun, as "század" (century) or "desetina". German "Viertel" is also a district and has no such mark, so "tausend Viertel" is 250. Arabic "ربع" has the mark: read [Arabic: a count of a thousand before a part word](el-ar-he-fa-kab.md#arabic-a-count-of-a-thousand-before-a-part-word).
- A count of 1000 or more after a word of the `partitive_cue` list in the same clause: the count is a year or the whole (fi "vuonna", "vuoden"; et "aastal", "aasta"; sk "roku", "rok"; hr "od", "u", "godine", "nakon", "iz", "oko"; de "Jahr" and "anno", sv, da, nb and nn "år", lb "Joer", cs "rok", sl "leto", each in all its forms; eu "urte", "urtea", "urtean" and "urteko"; ar "سنة", "عام" and "من" (of); bg "година", "през" and "от").
- A count of 1000 or more before a half that is an adjective before its noun. Swedish "tusen halva priser" has no 500 in it.
- With the setting `small_count_apart_counts_parts`, a count whose last word is a small count that stands apart ([Germanic languages](germanic.md#a-small-count-apart-from-the-thousand)). Estonian, Finnish, Croatian, Hungarian and Slovak do not have this setting, so there the last count is part of the numerator when no joiner is before it: Slovak "dva milióny tri štvrtiny" is 2000003/4.

Not all part words of a language join a count of zero. Hungarian "nulla tizenegyed", Finnish "nolla kahdeskymmenesosaa" and Croatian "nula desetina" read the zero alone.

The nominative of a part word can be the genitive plural too, so a text can have two readings. numtag reads Croatian "Bilo je tisuću trećina" as 1000/3.

```python
>>> read("nolla viidesosaa", "fi")
[('nolla viidesosaa', '0')]
>>> read("tuhat üks kolmandikku", "et")
[('tuhat üks kolmandikku', '1001/3')]
>>> read("miljoona kolmasosaa", "fi")
[('miljoona kolmasosaa', '1000000/3')]
>>> read("dva milióny tri štvrtiny", "sk"), read("dva milióny a tri štvrtiny", "sk")
([('dva milióny tri štvrtiny', '500000.75')], [('dva milióny a tri štvrtiny', '2000000.75')])
>>> read("ezeregy harmad", "hu")
[('ezeregy harmad', '1001/3')]
>>> read("ezer század", "hu")
[('ezer', '1000')]
>>> read("tuhannesta neljännestä", "fi")
[('tuhannesta neljännestä', '1004')]
>>> read("vuonna kaksituhatta kolmasosaa", "fi")
[('kaksituhatta', '2000')]
```

## Hungarian day of the month

The day of the month is the ordinal with the possessive ending "-a" or "-e", and "-án" or "-én" after it. The first day is "elseje".

```python
>>> read("május tizenötödikén", "hu")
[('tizenötödikén', '15')]
>>> read("elseje", "hu")
[('elseje', '1')]
```

> Wiktionary, "tizenötödike": "the [[fifteenth]] {{gloss|day of a month}}". Wiktionary, "elseje": "the [[first]] {{gloss|day of a month}}".

## Hungarian decimals with a hundred

A hundred in one word after "egész" gives three decimal digits.

```python
>>> read("egy egész ötszázhatvannyolc", "hu")
[('egy egész ötszázhatvannyolc', '1.568')]
```

## Turkish and Azerbaijani fractions

The number of parts stands first, in the locative, and the count follows: "yirmide on beş" is 15 of 20 parts. The count is the whole number after the locative. A count that is not below the parts leaves two numbers, and numtag never takes a piece of it: "on ikide on iki" is 12 and 12. Digits after a locative are no count of parts, because "saat onda 5 kişi" is a clock and five people. A case or possessive form ends the count, and so does "bir" before "yüz" or "bin", which need no one.

```python
>>> read("yirmide on beş", "tr")
[('yirmide on beş', '0.75')]
>>> read("on ikide on iki", "tr")
[('on ikide', '12'), ('on iki', '12')]
>>> read("saat onda 5 kişi", "tr")
[('onda', '10'), ('5', '5')]
>>> read("üçte ikisi yüz liradan az", "tr")
[('üçte ikisi', '2/3'), ('yüz', '100')]
>>> read("on ikidə on iki", "az")
[('on ikidə', '12'), ('on iki', '12')]
```

> TDK Güncel Türkçe Sözlük, "kesir": "Yarım, üçte bir, yüzde üç birer kesirdir."

## Turkish vague quantities

Turkish lists "birkaç", "birçok", "kaç", "onlarca", "yüzlerce", "binlerce" and "milyonlarca". Turkish writes the hundred as "yüz", a numeral that is one hundred alone, so "yüz" after a vague word also reads no number. "iki yüz" keeps its count.

```python
>>> read("Birkaç milyon kişi geldi.", "tr")
[]
>>> read("Birkaç yüz kişi geldi.", "tr")
[]
>>> read("Kaç bin kişi geldi?", "tr")
[]
>>> read("Onlarca milyon dolar harcandı.", "tr")
[]
>>> read("İki yüz kişi geldi.", "tr")
[('İki yüz', '200')]
```

> TDK Güncel Türkçe Sözlük, "birkaç": "Çok olmayan, az sayıda".

The Yazım Kılavuzu writes "birkaç" as one word. The split spelling "bir kaç" is a `number_name` and a vague phrase, so it also names no number.

"on" or "yüz", with no suffix, before "binlerce" or "milyonlarca" belongs to the vague quantity: "yüz binlerce" names no number. "on" or "yüz" after "birkaç", alone or with a scale word, belongs to it too: "birkaç on bin" names no number. Every other number beside these words keeps its reading.

```python
>>> read("yüz binlerce kişi", "tr")
[]
>>> read("birkaç 2020 model", "tr")
[('2020', '2020')]
>>> read("Saat beşte binlerce kişi toplandı.", "tr")
[('beşte', '5')]
>>> read("Birkaç beş yıldızlı otelde kaldık.", "tr")
[('beş', '5')]
```

```python
>>> read("Bir kaç milyon kişi geldi.", "tr")
[]
>>> read("Bir milyon kişi geldi.", "tr")
[('Bir milyon', '1000000')]
```

## Hungarian parts

Hungarian writes a decimal as a whole, "egész", and a count of parts: "három egész két tized" is 3.2. A count glued to the word for a hundredth or a thousandth multiplies it, as it multiplies the scale word: "tízezred" is a ten-thousandth, as "tízezer" is ten thousand. The parts go up to "kvadrilliárdod", 10^27.

```python
>>> read('három egész egy tízezred', 'hu')
[('három egész egy tízezred', '3.0001')]
>>> read('nulla egész kétezer-ötszáz milliomod', 'hu')
[('nulla egész kétezer-ötszáz milliomod', '0.0025')]
>>> read('egy kétszázad', 'hu')
[('egy kétszázad', '0.005')]
```

> Wiktionary, Module:number list/data/hu (knowledge/wiki/audits/numtag/follow-up-prs/hu-denominators/render/number-list-data-hu.lua): numbers[200] has "cardinal = {"kétszáz", "kettőszáz<tag:formal>"}" and "fractional = "kétszázad"", and numbers[10000] has "fractional = "tízezred""

> Wiktionary, "milliomod" (knowledge/wiki/audits/numtag/follow-up-prs/hu-denominators/render/milliomod.raw): "[[millionth]] {{gloss|one of a million equal parts of a whole}}"

Before a noun, the glued form can also be a count of parts: "háromszázad másodperc" can be 3/100 of a second.

A glued part word of a hundred or more with no count before it reads as one part of the product. This is the multiplier that hu.wikipedia writes. "háromszázad" is 1/300, at the low score of a word with a second meaning. The count of parts stays the alternative. After a hyphen, the glued count is the second member of a range, and it counts the parts: "egy-kétszázad milliméter" is one or two hundredths of a millimetre.

```python
>>> read('tízezred', 'hu')
[('tízezred', '0.0001')]
>>> read('egy-kétszázad milliméter', 'hu')
[('egy', '1'), ('kétszázad', '0.02')]
```

> AkH 12 §293 (knowledge/wiki/audits/numtag/follow-up-prs/hu-denominators/render/akh12-293.txt): "Ha azonban a tőszámnévi jelzős törtszámnév egészében jelzői szerepű, a két számnevet egybeírjuk, például: az ország kétharmad része, háromnegyed óra múlva"

Each word and each setting in a lexicon carries the source of its rule. [../lexicon-format.md](../lexicon-format.md) describes the lexicon format.

[../known-defects.md](../known-defects.md) lists wrong readings and spellings of these languages, with their issues. The list is not complete.

---
[← English](en.md) · [Home](../index.md) · [Baltic languages →](baltic.md)

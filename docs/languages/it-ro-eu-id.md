# Italian, Romanian, Basque, Indonesian and Malay

<!-- agent-hint
covers: What numtag reads in Italian, Romanian, Basque, Indonesian and Malay.
source: numtag/lexicon/{it,ro,eu,id,ms}.json, the same names under tests/gold/*.jsonl, numtag/writer.py (the Basque case forms of spell), open issue numtag#623 (tag_numbers does not read those forms)
generated: no
verify: sed '/^\x60\x60\x60/d' docs/languages/it-ro-eu-id.md | python -m doctest -o NORMALIZE_WHITESPACE /dev/stdin && PYTHONPATH=tests python -c $'import re,sys\nfrom pathlib import Path\nfrom test_gold import score_file\nrows=re.findall(r"lexicon/([\\w-]+)\\.json\\x60 \\| \\w+ \\| (\\d+) \\| (\\d+) \\|",Path(sys.argv[1]).read_text())\ngot=[(r[0],str(s.rows),str(s.correct)) for r in rows for s in [score_file(Path("tests/gold/"+r[0]+".jsonl"))]]\nbad=[r for r,g in zip(rows,got) if r!=g]\nn=len(re.findall(r"^\\|.*lexicon/",Path(sys.argv[1]).read_text(),re.M))\nprint(len(rows),"rows",n,"table rows",len(bad),"wrong",bad)\nsys.exit(1 if bad or not rows or n!=len(rows) else 0)' docs/languages/it-ro-eu-id.md
see: ../rulings.md, ../adding-a-language.md
-->

numtag reads Italian, Romanian, Basque, Indonesian and Malay. [fr.md](fr.md) gives French.

| Language | Tags | Lexicon | Default scale | Gold rows | Rows that pass |
|---|---|---|---|---|---|
| Italian | every `it` tag | `numtag/lexicon/it.json` | long | 194 | 192 |
| Romanian | every `ro` tag | `numtag/lexicon/ro.json` | long | 164 | 164 |
| Basque | every `eu` tag | `numtag/lexicon/eu.json` | long | 168 | 168 |
| Indonesian | every `id` tag | `numtag/lexicon/id.json` | short | 175 | 174 |
| Malay | every `ms` tag | `numtag/lexicon/ms.json` | short | 162 | 161 |

The gold rows are in `tests/gold/<lexicon>.jsonl`. Each row holds a sentence, the numbers in it, and the source of its reading. No native speaker has checked these lexicons or their gold rows.

## Tens and units

```python
>>> from numtag import tag_numbers
>>> def read(text, lang):
...     return [(m.text, m.value) for m in tag_numbers(text, lang)]
>>> read('ventitré', 'it')
[('ventitré', '23')]
>>> read('douăzeci și cinci', 'ro')
[('douăzeci și cinci', '25')]
>>> read('hogeita bost', 'eu')
[('hogeita bost', '25')]
>>> read('dua puluh lima', 'id')
[('dua puluh lima', '25')]
>>> read('lapan puluh lima', 'ms')
[('lapan puluh lima', '85')]
```

## Italian ordinals from primo to nono

A longer Italian ordinal is one word that ends in "-esimo" ("ventiduesimo", "centotreesimo"). "primo" to "nono" never end a longer ordinal. So a cardinal and one of these words are two numbers: "dieci secondi" is 10 and the time unit "secondi", never 12. After a cardinal, a cue of the lexicon reads the plural "secondi" as the time unit, so it gives no mention. "decimo" can end one ("centodecimo"), so "cento decimo" is 110.

```python
>>> from numtag import tag_numbers
>>> [(m.text, m.value, m.kind.value) for m in tag_numbers('tra dieci secondi', 'it')]
[('dieci', '10', 'cardinal')]
>>> [(m.text, m.value, m.kind.value) for m in tag_numbers('cento decimo', 'it')]
[('cento decimo', '110', 'ordinal')]
```

> CLDR 48 RBNF it: "2: secondo;", "11: undicesimo;". Treccani, "Ordinali": "I primi dieci ordinali presentano una forma propria derivata dal latino: primo, secondo, terzo, quarto, quinto, sesto, settimo, ottavo, nono, decimo."

## An Italian ordinal after "un"

After an article, a word that is both a part word and an ordinal takes its meaning from the word after it. Before its noun it is the ordinal: "un terzo mandato" is a third term. Before "di", a comparison or an article it is the fraction: "un terzo della popolazione", "un terzo più grande". The fraction also stays at the end of the clause. The setting `partitive` has the words that keep the fraction. An ordinal read this way has the score 0.4, so a verb that the list does not have, as in "un terzo emigrò", gives the ordinal at that score.

```python
>>> read('per un terzo mandato', 'it'), read('un terzo della popolazione', 'it')
([('un', '1'), ('terzo', '3')], [('un terzo', '1/3')])
```

> Treccani, Vocabolario, «tèrzo»: "Che, in una sequenza ordinata, occupa il posto corrispondente al numero tre"

## Examples from the gold rows

```python
>>> read('Ha letto tremila pagine.', 'it')
[('tremila', '3000')]
>>> read('Abita al primo piano.', 'it')
[('primo', '1')]
>>> read('Cartea costă o mie unu lei.', 'ro')
[('o mie unu', '1001')]
>>> read('Locul al 2-lea.', 'ro')
[('2-lea', '2')]
>>> read('Herriak mila biztanle ditu.', 'eu')
[('mila', '1000')]
>>> read('Prezioa 3,5 eurokoa da.', 'eu')
[('3,5', '3.5')]
>>> read('Seigarrena hartu du.', 'eu')
[('Seigarrena', '6')]
>>> read('Harga tiket seribu rupiah.', 'id')
[('seribu', '1000')]
>>> read('Panjangnya 12,5 m.', 'id')
[('12,5', '12.5')]
```

## Minus words that are no sign

Italian "quanto meno" means "at least", so the minus word in it is no sign. [fr.md](fr.md#minus-words-that-are-no-sign) gives the French cases.

```python
>>> read('Ci vogliono quanto meno tre ore.', 'it')
[('tre', '3')]
```

A point right before the first digit marks decimals, because a group mark stands only between digits. So "-.5" is -0.5 in Italian and Romanian, as ",5" is 0.5.

```python
>>> read('-.5', 'it'), read('-.5', 'ro')
([('-.5', '-0.5')], [('-.5', '-0.5')])
```

## Basque ordinals with the article

A Basque ordinal takes the article -a with no space, as any other word does. numtag reads "lehena" as 1 and "hirugarrena" as 3. Euskaltzaindia rule 203 gives the form as a pronoun:

> Izenordain ere izan daitezke: seigarrena hartu du.

```python
>>> read('Lasterketan hirugarrena izan zen.', 'eu')
[('hirugarrena', '3')]
>>> read('Maiatzaren Lehena kalean bizi da.', 'eu')
[('Lehena', '1')]
```

## Basque numerals in a case

`spell` writes a Basque cardinal from 1 to 999 999 in a case, with the article. The clock, the minutes, the day of the month and the year need these forms. The cases are `absolutive`, `inessive`, `ablative`, `allative`, `genitive` and `locative-genitive` (the ending -ko).

A case with no suffix is the definite singular. The minutes and the days take it. A case with the suffix `-plural` is the definite plural. The hours take it, so `absolutive-plural` is the hours form ("hirurak"). A number that the text names as a noun, as the figure 3, is "hiruak" (EBE «Orduak nola esan»). `spell` does not write that form. A bare "bat" stays singular in the plural ("ordu batean"). Rule 203 gives -r- to a bare "hiru" and "lau" in the plural ("hirurak", "hiruretan"). No other number takes it ("hogeita hiruak", "hamahiruetan"). A number outside 1 to 999 999 raises `ValueError`.

`tag_numbers` does not read these forms ([numtag#623](https://github.com/TigreGotico/numtag/issues/623)).

```python
>>> from numtag import spell
>>> def say(number, case):
...     return spell(number, 'eu', case=case)[0].text
>>> say('15', 'absolutive-plural'), say('3', 'inessive-plural'), say('8', 'ablative-plural')
('hamabostak', 'hiruretan', 'zortzietatik')
>>> say('5', 'inessive'), say('20', 'inessive'), say('3', 'absolutive-plural')
('bostean', 'hogeian', 'hirurak')
>>> say('11', 'inessive'), say('7', 'absolutive'), say('1983', 'locative-genitive')
('hamaikan', 'zazpia', 'mila bederatziehun eta laurogeita hiruko')
```

## Basque fractions with the article

"erdi" (half), "heren" (third) and "laurden" (quarter) take the article -a. The lexicon lists "erdia", "herena" and "laurdena" as words of their own. numtag reads them as 0.5, 1/3 and 0.25. Euskaltzaindia rule 203 says that the article joins the word with no space:

> artikulua eta kasu-marka zuzenean lotzen zaizkio zenbatzaileari, beste edozein hitzi bezala, bien artean ezer jarri gabe eta bien artean zuriunerik utzi gabe

The rule does not name these three words. The value comes from the noun, and the Euskaltzaindia dictionary gives the forms: "Bizitzaren erdia.", "Liburuaren laurdena ere ez du irakurri.", "Lehen herena." A noun before "erdia" is no part of the number. In "ordu erdia" (half an hour) the number is "erdia".

A lone article form is a weak number. "erdi" is also "middle" ("Erdiko bideari nagokio."), and "laurden" is also the quarter-final, so these words score 0.4, as "erdi" does. The bare nouns "laurden" and "heren" with no count also read one part at 0.4. So "ordu laurden" reads "laurden" as 0.25, as "ordu erdi" reads "erdi" as 0.5. A clock phrase such as "hirurak eta laurden" (Euskaltzaindia rule 35) reads no number, because the hour word before "eta" is no number word. A count of two or more takes the plural -ak in Basque ("Europaren bi herenak."). numtag does not read the plural forms of these nouns.

```python
>>> read('Biribilaren laurdena da.', 'eu')
[('laurdena', '0.25')]
>>> read('lehenengo ordu erdia', 'eu')
[('lehenengo', '1'), ('erdia', '0.5')]
>>> read('kilo bat eta erdia', 'eu')
[('bat eta erdia', '1.5')]
>>> read('ordu laurden', 'eu')
[('laurden', '0.25')]
>>> read('hirurak eta laurden', 'eu')
[]
```

## The scale

Each lexicon sets its default scale from these sources. Pass `scale="long"` or `scale="short"` to read the large scale words in the other scale. Read [../number-scale.md](../number-scale.md).

Italian, long scale:

> [...] Treccani, "bilione": "corrispondente a un milione di milioni, cioè a mille miliardi".

Romanian, long scale:

> [...] DEX '09, "bilion": "Număr egal cu o mie de miliarde sau (în unele țări) cu un miliard." [...]

The dictionaries disagree on "trilion". DEX '98 and DEX '09 define it as "Unitate formată dintr-un miliard de miliarde." (10^18). MDA2, NODEX, DN and MDN '00 have 10^12 as their first or only sense, and DOOM 3 gives both values and marks the word as rare. numtag reads and writes 10^18, as DEX '09 and the spelling rules of CLDR do. The number format of CLDR uses "trilioane" for 10^12, so "2 trilioane" from a program can mean 2 × 10^12. Pass `scale="short"` for such a text: "2 trilioane" is then 2 × 10^12.

Basque, long scale:

> Euskaltzaindia, 203. araua, EBO (VI), "Zenbakizko adierazpenak": "Euskaraz, eskala luzea erabiltzen da, gaztelaniaz eta frantsesez bezala."

Indonesian, short scale:

> KBBI VI Daring, "triliun": "12 nol (000.000.000.000) [...] (di Amerika Serikat dan Prancis, digunakan juga di Indonesia)". "miliar" is 10^9 and "triliun" 10^12 in Indonesia, so the scale changes no value.

Malay, short scale:

> Kamus Dewan Edisi Keempat, "bilion": "1. (di Britain) satu juta juta, ditulis sbg 1 000 000 000 000 atau 1012; 2. (di AS) satu ribu juta, ditulis sbg 1 000 000 000 atau 109"; [...]

Each word and each setting in a lexicon carries the source of its rule. [../lexicon-format.md](../lexicon-format.md) describes the lexicon format.

## Indonesian "titik"

Indonesian keeps "titik" for the same reason. CLDR spells a point decimal with it, and Indonesian text writes both marks. So "di 3 titik 5 orang" reads 3.5.

> CLDR 48 RBNF (ICU 78) id %spellout-cardinal: "x.x: << titik >>;"

## Indonesian and Malay mixed fractions

A teen is a unit and "belas", so "sepuluh satu" is not 11: "sepuluh" takes no unit. Before a fraction, "sepuluh" is the whole part. After a round thousand or a larger scale word, a half reads as half of that word: "seribu setengah" is 1500. The writer therefore spells 2001/2 with the part word. It gives no spelling for a fraction with the denominator 1, for example 3/1. Malay reads "koma" as a decimal mark, and the writer says "perpuluhan".

```python
>>> read('sepuluh satu pertiga', 'id'), read('seribu setengah', 'ms')
([('sepuluh satu pertiga', '31/3')], [('seribu setengah', '1500')])
>>> spell('2001/2', 'id')[0].text
'seribu satu perdua'
>>> read('dua koma lima', 'ms')
[('dua koma lima', '2.5')]
```

> ms.wikipedia, «All Nippon Airways»: "sembilan koma lima peratus"

## Basque part words

A Basque part word takes the ending -(r)en on the cardinal, so "hamarren" is a tenth and "milaren" a thousandth. "erdi", "heren" and "laurden" are the irregular forms for 2, 3 and 4. A count before the word gives the parts, and "bat" after it gives one part. "zati" between two cardinals reads "a/b" aloud. After "milioi", the part word makes one compound noun with it, so "milioi erdi" is half a million with or without "bat". The -(r)en word alone is also a genitive ("bosten artean", among five), so it reads no number with no count and no "bat". A denominator of several words takes the ending on its last word, so the words before it belong to the denominator: "hogeita hamarren bat" is 1/30 and "hamar milaren bat" is 1/10000 (Araua 203, table of fractions with the numerator 1). "-(r)en bat" is also "about N" ("ehunen bat film", about a hundred films). So the reading of an -(r)en word with "bat" has the confidence 0.4. "heren bat" and "laurden bat" have no such sense and stay sure. The formal decimal writes "unitate eta" after the whole part and a fraction after it: "hogeita lau unitate eta bost hamarren" is 24.5, and "zero unitate eta hogeita zazpi ehunen" is 0.27 (Araua 203). "unitate" is also a common noun, so "hiru unitate eta bi ordu" stays the numbers 3 and 2.

```python
>>> read("Zortzi hamarren falta dira.", "eu")
[('Zortzi hamarren', '0.8')]
>>> read("Hiru zati lau idatzi du.", "eu")
[('Hiru zati lau', '0.75')]
>>> read("Milioi erdi euro eman zituen.", "eu")
[('Milioi erdi', '500000')]
>>> read("Hogeita hamarren bat falta da.", "eu")
[('Hogeita hamarren bat', '1/30')]
>>> read("hogeita lau unitate eta bost hamarren", "eu")
[('hogeita lau unitate eta bost hamarren', '24.5')]
>>> read("zero unitate eta hogeita zazpi ehunen", "eu")
[('zero unitate eta hogeita zazpi ehunen', '0.27')]
>>> read("hiru unitate eta bi ordu", "eu")
[('hiru', '3'), ('bi', '2')]
```

> Euskaltzaindia, 203. araua, EBO (VI), "Zenbakizko adierazpenak", 6: "Zenbakitzailea bat zenbakia denean (a = 1 denean) eratzen diren zenbakiak izendatzeko, -(r)en eransten zaio zenbaki kardinalari"; "7/8: zazpi zortziren", "8/10: zortzi hamarren", "2/100: bi ehunen"; footnote 22: "3/2 = hiru erdi (hiru *biren)"; "(egokia) 3/4 hiru zati lau (edo hiru laurden)"; note 28: "Izendatzailea milioi bat denean, milioi izena erabiltzen da, ondoren bat erantsi gabe, eta izen-izen erako hitz-elkarte arrunta eratzen da (ordu(-)laurden, final(-)laurden hitzetan bezala)".

"laurden" and "heren" with no count, no article and no "bat" are one part, at the low score of a word with a second meaning. "final laurden" is the quarter-final, and "heren" is also the old ordinal "third". A noun before the word is no part of the number, as in "ordu laurden" (a quarter of an hour). After "eta" with no number before it, the word adds a quarter to an hour of the clock. That hour is no number word, so "hirurak eta laurden" reads no number.

```python
>>> read("Ordu laurden barru iritsiko da.", "eu")
[('laurden', '0.25')]
>>> read("Hirurak eta laurden dira.", "eu")
[]
```

> Euskaltzaindiaren Hiztegia, "laurden": "Lau zati berdinetan banatu den zerbaiten zati bakoitza."; "final laurden": "Finalerdien aurretik jokatzen diren lau partida edo norgehiagoketako bakoitza."; "heren": "Hiru zati berdinetan banatu den zerbaiten zati bakoitza.", "Hirugarrena. Heren egunean piztu zen".

A count of a thousand or more with "eta" in it counts the parts when its last count is not below the parts. "bi mila eta hiru heren" is 2003/3, and "bi mila eta bi heren" is 2000 and two thirds. Read [A count of zero or of a thousand before a part word](uralic-turkic.md#a-count-of-zero-or-of-a-thousand-before-a-part-word).

```python
>>> read("bi mila eta hiru heren", "eu"), read("bi mila eta bi heren", "eu")
([('bi mila eta hiru heren', '2003/3')], [('bi mila eta bi heren', '6002/3')])
```

## Basque denominators in the ablative

The denominator can also come first, in the ablative, with the count after it: "hamarretik zazpi" is 7/10 and "bostetik bi" is 2/5. The count is below the denominator. The same ablative with no count after it stands in clock phrases ("hirurak eta bostetik") and reads no number. A number before the word belongs to the denominator, so "hogeita bostetik bi" reads no 2/5. The -ko form reads no fraction, because before a count it mostly means "of five": "seiko bi taldetan" is "in two groups of six".

> Euskaltzaindia, 203. araua, EBO (VI), "Zenbakizko adierazpenak", 6: "7/10 zenbakia adierazteko zazpi hamarren da ohiko moldea, baina honela ere adieraz daiteke: hamarretik zazpi, hamarretatik zazpi, hamarretarik zazpi, hamarreko zazpi."

```python
>>> read("hamarretik zazpi", "eu")
[('hamarretik zazpi', '0.7')]
>>> read("hirurak eta bostetik", "eu")
[]
```

[../known-defects.md](../known-defects.md) lists wrong readings and spellings of these languages, with their issues. The list is not complete.

---
[← French](fr.md) · [Home](../index.md) · [Germanic languages →](germanic.md)

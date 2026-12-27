# Baltic languages

<!-- agent-hint
covers: What numtag reads in Lithuanian and Latvian.
source: numtag/lexicon/lt.json, numtag/lexicon/lv.json, tests/gold/lt.jsonl, tests/gold/lv.jsonl
generated: no
verify: sed '/^\x60\x60\x60/d' docs/languages/baltic.md | python -m doctest -o NORMALIZE_WHITESPACE /dev/stdin && PYTHONPATH=tests python -c $'import re,sys\nfrom pathlib import Path\nfrom test_gold import score_file\nrows=re.findall(r"lexicon/([\\w-]+)\\.json\\x60 \\| \\w+ \\| (\\d+) \\| (\\d+) \\|",Path(sys.argv[1]).read_text())\ngot=[(r[0],str(s.rows),str(s.correct)) for r in rows for s in [score_file(Path("tests/gold/"+r[0]+".jsonl"))]]\nbad=[r for r,g in zip(rows,got) if r!=g]\nn=len(re.findall(r"^\\|.*lexicon/",Path(sys.argv[1]).read_text(),re.M))\nprint(len(rows),"rows",n,"table rows",len(bad),"wrong",bad)\nsys.exit(1 if bad or not rows or n!=len(rows) else 0)' docs/languages/baltic.md
see: ../rulings.md, ../adding-a-language.md
-->

numtag reads Lithuanian and Latvian. Lithuanian declines its numbers. A cardinal takes the case and gender of the noun it counts. The hundreds and thousands are nouns with their own case forms. A date names its day with the pronominal ordinal, and a year ends in an ordinal.

| Language | Tags | Lexicon | Default scale | Gold rows | Rows that pass |
|---|---|---|---|---|---|
| Lithuanian | every `lt` tag | `numtag/lexicon/lt.json` | short | 167 | 167 |
| Latvian | every `lv` tag | `numtag/lexicon/lv.json` | short | 191 | 189 |

The gold rows are in `tests/gold/lt.jsonl` and `tests/gold/lv.jsonl`. Each row holds a sentence, the numbers in it, and the source of its reading. No native speaker has checked these lexicons or their gold rows.

## Cardinals in every case

```python
>>> from numtag import tag_numbers
>>> def read(text, lang):
...     return [(m.text, m.value) for m in tag_numbers(text, lang)]
>>> read('Grįšiu po penkių dienų.', 'lt')
[('penkių', '5')]
>>> read('Knyga turi du šimtus puslapių.', 'lt')
[('du šimtus', '200')]
>>> read('Žygyje dalyvavo dešimt tūkstančių žmonių.', 'lt')
[('dešimt tūkstančių', '10000')]
```

The ending "-ių" after digits is the end of the cardinal "penkių" and of an ordinal. Before a plural scale word that needs a count, it belongs to the count:

```python
>>> read('net 65-ių tūkstančių pėdų', 'lt'), read('65-ių metų', 'lt')
([('65-ių tūkstančių', '65000')], [('65-ių', '65')])
```

## Dates and years

```python
>>> read('Susitiksime birželio dvidešimt pirmąją.', 'lt')
[('dvidešimt pirmąją', '21')]
>>> read('Du tūkstančiai dvidešimt penktieji metai buvo šilti.', 'lt')
[('Du tūkstančiai dvidešimt penktieji', '2025')]
>>> read('Vasario 16-oji yra šventė.', 'lt')
[('16-oji', '16')]
```

> Visaginas municipality, "Skaičių rašymo atmintinė", "Parengta pagal www.vlkk.lt informaciją" (knowledge/wiki/audits/numtag/lexicons/lt/pages/visaginas-skaiciu-atmintine.txt): "Žymint eilę arabiškais skaitmenimis, prie jų po brūkšnelio gali būti pridedamos kelintinio skaitvardžio galūnės".

## Fractions

A fraction counts parts named by the pronominal feminine ordinal. "ir" joins a whole number to a fraction, and joins nothing else.

```python
>>> read('Trys penktosios mokinių išlaikė egzaminą.', 'lt')
[('Trys penktosios', '0.6')]
>>> read('Nupirkau tris ir pusę kilogramo obuolių.', 'lt')
[('tris ir pusę', '3.5')]
>>> read('Penki ir šeši yra skirtingi skaičiai.', 'lt')
[('Penki', '5'), ('šeši', '6')]
```

## The scale

Lithuanian counts in the short scale: "trilijonas" is 10^12. Pass `scale="long"` to read the large scale words in the long scale. Read [../number-scale.md](../number-scale.md).

> Vikipedija (lt), "Trilijonas" (knowledge/wiki/audits/numtag/lexicons/lt/pages/ltwp-trilijonas.txt): "Lietuvoje naudojama trumpoji skalė, todėl trilijono vertė laikoma" 10^12.

## Latvian

A Latvian cardinal from one to nine takes the gender and the case of its noun. The tens, the hundreds and the thousands are compounds of a unit stem and "desmit", "simt" or "tūkstoš". Only the last word of a longer number declines.

```python
>>> read('Ekskursijā devās divdesmit divi skolēni.', 'lv')
[('divdesmit divi', '22')]
>>> read('Ritai ir četrdesmit piecas balles kleitas.', 'lv')
[('četrdesmit piecas', '45')]
>>> read('divtūkstoš trīssimt četrdesmit pieci', 'lv')
[('divtūkstoš trīssimt četrdesmit pieci', '2345')]
>>> read('Ārzemēs dzīvo ap divsimt tūkstošiem latviešu.', 'lv')
[('divsimt tūkstošiem', '200000')]
```

The accusative singular "simtu" is 100. The same form is the genitive plural after a word of an unknown count, and it then gives no number. "miljonu" with no count gives no number.

```python
>>> read('Viņš samaksāja simtu eiro.', 'lv')
[('simtu', '100')]
>>> read('Tas maksā vairāku simtu eiro.', 'lv')
[]
```

"ar pus" and "ar pusi" add a half to the number before them, and so does the ending "-arpus" of a compound.

```python
>>> read('sešus ar pusi gadus ilgajā ceļojumā', 'lv')
[('sešus ar pusi', '6.5')]
>>> read('divarpus gadi', 'lv')
[('divarpus', '2.5')]
```

> Krauze-Krūze and Kacare 1999, «Morfoloģija», Latviešu valoda vidusskolai, page "Skaitļa vārdi": "divarpus, piecarpus", "divi ar pus, pieci ar pus".

An ordinal takes the endings of the definite adjective, and only the last word of an ordinal is ordinal. A period after digits makes an ordinal.

```python
>>> read('Ieviņa mācās otrajā klasē, bet Jancis skolā iet jau sesto gadu.', 'lv')
[('otrajā', '2'), ('sesto', '6')]
>>> read('trīsdesmit piektais', 'lv')
[('trīsdesmit piektais', '35')]
>>> read('3. klase, 16. janvāris', 'lv')
[('3', '3'), ('16', '16')]
```

> Krauze-Krūze and Kacare 1999, «Morfoloģija», Latviešu valoda vidusskolai, page "Skaitļa vārdi": "Apzīmējot kārtas skaitļa vārdu, aiz arābu cipara liekams punkts."

`spell` writes the masculine nominative, which is the form that counts with no noun. The feminine is a gender of the call. The writer has no ordinal form.

```python
>>> from numtag import spell
>>> [spell(str(n), 'lv', first=True)[0].text for n in (1, 2, 3, 21)]
['viens', 'divi', 'trīs', 'divdesmit viens']
>>> spell('21', 'lv', gender='feminine', first=True)[0].text
'divdesmit viena'
>>> spell('21000', 'lv', first=True)[0].text
'divdesmit viens tūkstotis'
```

Latvian counts in the short scale: "triljons" is 10^12 and "kvadriljons" is 10^15. "biljons" is a colloquial word with two values: it reads as 10^9, and as 10^12 with `scale="long"`.

> Tēzaurs.lv, "triljons": "Skaitlis, ciparu kopa 1 000 000 000 000."

## Lithuanian case endings after digits

A Lithuanian text can add the case ending of a cardinal to digits: "30-ies" is "trisdešimties". The ending changes no value, and a scale word after it multiplies.

```python
>>> read('30-ies tūkstančių', 'lt'), read('po 20-ties metų', 'lt')
([('30-ies tūkstančių', '30000')], [('20', '20')])
```

The source is OPUS text: "Na, tai 90-ties milijonų loterijos bilietas."

Each word and each setting in a lexicon carries the source of its rule. [../lexicon-format.md](../lexicon-format.md) describes the lexicon format.

[../known-defects.md](../known-defects.md) lists wrong Lithuanian and Latvian readings and spellings, with their issues. The list is not complete.

---
[← Uralic and Turkic languages](uralic-turkic.md) · [Home](../index.md) · [Nepali →](ne.md)

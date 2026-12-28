# Iberian languages and Occitan

<!-- agent-hint
covers: What numtag reads in Spanish, Galician, Catalan, Asturian, Aragonese, Occitan and Mirandese.
source: numtag/lexicon/{es,gl,ca,ast,an,oc,mwl}.json, the same names under tests/gold/*.jsonl
generated: no
verify: sed '/^\x60\x60\x60/d' docs/languages/ibero.md | python -m doctest -o NORMALIZE_WHITESPACE /dev/stdin && PYTHONPATH=tests python -c $'import re,sys\nfrom pathlib import Path\nfrom test_gold import score_file\nrows=re.findall(r"lexicon/([\\w-]+)\\.json\\x60 \\| \\w+ \\| (\\d+) \\| (\\d+) \\|",Path(sys.argv[1]).read_text())\ngot=[(r[0],str(s.rows),str(s.correct)) for r in rows for s in [score_file(Path("tests/gold/"+r[0]+".jsonl"))]]\nbad=[r for r,g in zip(rows,got) if r!=g]\nn=len(re.findall(r"^\\|.*lexicon/",Path(sys.argv[1]).read_text(),re.M))\nprint(len(rows),"rows",n,"table rows",len(bad),"wrong",bad)\nsys.exit(1 if bad or not rows or n!=len(rows) else 0)' docs/languages/ibero.md
see: ../rulings.md, ../adding-a-language.md
-->

numtag reads Spanish, Galician, Catalan, Asturian, Aragonese, Occitan and Mirandese. All of them count in the long scale: "billón" and its cognates are 10^12.

| Language | Tags | Lexicon | Default scale | Gold rows | Rows that pass |
|---|---|---|---|---|---|
| Spanish | every `es` tag | `numtag/lexicon/es.json` | long | 243 | 241 |
| Galician | every `gl` tag | `numtag/lexicon/gl.json` | long | 186 | 186 |
| Catalan | every `ca` tag except `ca-ES-valencia` | `numtag/lexicon/ca.json` | long | 232 | 230 |
| Asturian | every `ast` tag | `numtag/lexicon/ast.json` | long | 179 | 178 |
| Aragonese | every `an` tag | `numtag/lexicon/an.json` | long | 153 | 153 |
| Occitan | every `oc` tag | `numtag/lexicon/oc.json` | long | 174 | 174 |
| Mirandese | every `mwl` tag | `numtag/lexicon/mwl.json` | long | 173 | 173 |

`ca-ES-valencia.json` extends `ca.json` with the main forms of the AVL Diccionari normatiu valencià ("huit", "dèsset", "desseté", "un quint"). It has no gold file.

The gold rows are in `tests/gold/<lexicon>.jsonl`. Each row holds a sentence, the numbers in it, and the source of its reading. No native speaker has checked these lexicons or their gold rows.

## Tens and units

```python
>>> from numtag import tag_numbers
>>> def read(text, lang):
...     return [(m.text, m.value) for m in tag_numbers(text, lang)]
>>> read('veintitrés', 'es')
[('veintitrés', '23')]
>>> read('vinte e tres', 'gl')
[('vinte e tres', '23')]
>>> read('vint-i-tres', 'ca')
[('vint-i-tres', '23')]
>>> read('vint e tres', 'oc')
[('vint e tres', '23')]
```

## The Spanish joiner "y"

In Spanish, "y" joins a ten and a unit. Between "mil" and a one it also makes one number, as in the title "Las mil y una noches". Older texts also write "y" between the thousands and the hundreds, as in the inscription "mil y quinientos y cinco" (1505). After "entre", the "y" joins the two limits of a range. Other uses of "y" after "mil" stay two numbers, and no "y" joins a group after "millón".

```python
>>> read('Las mil y una noches', 'es')
[('mil y una', '1001')]
>>> read('dentro de mil y un días', 'es')
[('mil y un', '1001')]
>>> read('mil y quinientos y cinco', 'es')
[('mil y quinientos y cinco', '1505')]
>>> read('entre mil y quinientos', 'es')
[('mil', '1000'), ('quinientos', '500')]
>>> read('mil y veinte', 'es')
[('mil', '1000'), ('veinte', '20')]
>>> read('un millón y dos', 'es')
[('un millón', '1000000'), ('dos', '2')]
>>> read('uno y dos', 'es')
[('uno', '1'), ('dos', '2')]
```

The old spelling "diez y seis" is 16, and so are "diez y siete" to "diez y nueve" for 17 to 19. "diez y uno" to "diez y cinco" are two numbers.

```python
>>> read('diez y seis', 'es')
[('diez y seis', '16')]
>>> read('diez y cinco', 'es')
[('diez', '10'), ('cinco', '5')]
```

> DPD "cardinales" §2: "Las grafías pluriverbales" "diez y seis" "son anticuadas y deben evitarse"

Alone, "ciento" is the noun for a hundred, so it gets the homograph score. "un ciento" and "ciento por ciento" are 100. After a number, "por ciento" is the percent sign, and with no number before it ("tanto por ciento") it holds no number. "cien por cien" is also 100, because "por cien" is the percent sign after "cien". "100 por cien" is one 100 too. The words after a percent phrase start a new number: "diez por ciento y cinco por ciento" is 10 and 5.

```python
>>> [(m.text, m.value, m.confidence) for m in tag_numbers('Éramos ciento y la madre.', 'es')]
[('ciento', '100', 0.4)]
>>> read('un ciento de platos', 'es')
[('un ciento', '100')]
>>> read('el ciento por ciento', 'es')
[('ciento', '100')]
>>> read('cinco por ciento', 'es')
[('cinco', '5')]
>>> read('el tanto por ciento', 'es')
[]
>>> read('Al cien por cien.', 'es')
[('cien', '100')]
>>> read('el 100 por cien', 'es')
[('100', '100')]
>>> read('cien por cien y cinco por ciento', 'es')
[('cien', '100'), ('cinco', '5')]
```

> DPD "ciento" §2: "Quien hace un cesto hace ciento"

> DPD "ciento" §3: "Cuando el porcentaje expresa totalidad alternan en todo el ámbito hispánico ciento por ciento (preferida en América), cien por ciento y cien por cien (preferida en España)"

## Spanish ordinals in one word

A Spanish ordinal above the tenth is one word or two: "vigesimoprimero" and "vigésimo primero" are both 21. From the thirties, the two-word form is the usual one, and the DPD also accepts the one-word form:

> "se consideran también válidas las grafías unitarias por la tendencia de estos ordinales a la cohesión prosódica y morfológica: trigesimoprimero(s)"

The lexicon holds the one-word form of every ordinal from 11 to 99, in the masculine, the feminine, the plural and the apocope ("trigesimoprimer").

```python
>>> read('Boleros es el trigesimoprimer álbum de estudio del cantautor mexicano Juan Gabriel.', 'es')
[('trigesimoprimer', '31')]
>>> read('El corredor llegó en el puesto decimonono.', 'es')
[('decimonono', '19')]
```

## A decimal count of parts

A decimal before a plural part word counts its parts, as a whole count does: "dos punto cinco décimas" is 2.5 x 1/10 = 0.25. A product with no finite decimal form is a fraction, so "2,5 terços" is 5/6. A part word that the lexicon marks as a common noun takes no decimal ("2,5 quartos" are rooms), and neither does a word other than a tenth, a hundredth or a thousandth that is also a singular ordinal (nl "in 12,48 vierde" is a time and a rank). A word with no such mark does: en "2.5 quarters" is 0.625, as "2 quarters" is 0.5. No decimal counts parts in a language where a part word names the place of the decimals, after a marker that names the whole part (bg "цяло", sk "celé", hu "egész"), or after the comma word of bg ("запетая") and sk ("čiarka").

```python
>>> read('dos punto cinco décimas', 'es')
[('dos punto cinco décimas', '0.25')]
>>> read('2,5 terços', 'pt-PT')
[('2,5 terços', '5/6')]
>>> read('две цяло и пет десети', 'bg')
[('две цяло и пет десети', '2.5')]
```

## Examples from the gold rows

```python
>>> read('El tren lleva mil pasajeros.', 'es')
[('mil', '1000')]
>>> read('Costó 99,95 euros.', 'es')
[('99,95', '99.95')]
>>> read('O tren leva mil pasaxeiros.', 'gl')
[('mil', '1000')]
>>> read('É a 2.ª vez.', 'gl')
[('2.ª', '2')]
>>> read('Hi havia tres mil persones.', 'ca')
[('tres mil', '3000')]
>>> read('Va quedar 3r.', 'ca')
[('3r', '3')]
>>> read('Hai un millón llobos.', 'ast')
[('un millón', '1000000')]
>>> read('Ye la 2.ª vegada.', 'ast')
[('2.ª', '2')]
>>> read('Contemos dica mil.', 'an')
[('mil', '1000')]
>>> read('Costó 25,95 €.', 'an')
[('25,95', '25.95')]
>>> read('Cent mila personas.', 'oc')
[('Cent mila', '100000')]
>>> read('Es lo premièr.', 'oc')
[('premièr', '1')]
>>> read('Ganhou un bilion.', 'mwl')
[('un bilion', '1000000000000')]
>>> read('Chegou nono.', 'mwl')
[('nono', '9')]
```

## Catalan words with a second meaning

Catalan "nou" is nine and also "new", and "u" is one and also the name of a letter. Alone, each gets the low score 0.4 for a word with a second meaning. Between a singular determiner and a singular noun of the lexicon, "nou" is "new" and no number: "un nou correu". Inside a longer number the reading is clear, so "vint-i-nou" and "cent u" keep the full score.

```python
>>> from numtag import tag_numbers
>>> [(m.text, m.value, m.confidence) for m in tag_numbers('Crea un esdeveniment nou.', 'ca')]
[('un', '1', 0.3), ('nou', '9', 0.4)]
>>> [(m.text, m.value, m.confidence) for m in tag_numbers('Té vint-i-nou anys.', 'ca')]
[('vint-i-nou', '29', 1.0)]
```

> DIEC2 "nou" 2 1: "Vuit més un. Aviat farà nou anys."; DIEC2 "nou" 3 1 1: "Originat o ocorregut fa poc, aparegut de poc, que apareix per primera vegada. Una moda nova. Un règim nou."

## Longer ordinals and the time unit "segons"

A longer Catalan ordinal ends in "-unè", "-dosè", "-tresè" or "-quatrè", never in "primer", "segon", "tercer" or "quart". The Occitan ones end in "-unen" and "-dosen". So a cardinal and one of these words after a space are two numbers. "vint segons" is 20 and the time unit "segons", and "deu segons" is 10. After a cardinal, a cue of the lexicon reads the plural "segons" as the time unit, so it gives no mention. A hyphen still joins them, because ICU 78 wrote the Catalan 22nd "vint-i-segon".

```python
>>> from numtag import tag_numbers
>>> [(m.text, m.value, m.kind.value) for m in tag_numbers('Espera vint segons.', 'ca')]
[('vint', '20', 'cardinal')]
>>> [(m.text, m.value, m.kind.value) for m in tag_numbers('el vint-i-segon', 'ca')]
[('vint-i-segon', '22', 'ordinal')]
>>> [(m.text, m.value, m.kind.value) for m in tag_numbers('vint segondas', 'oc')]
[('vint', '20', 'cardinal'), ('segondas', '2', 'ordinal')]
```

> CLDR RBNF ca: "1: unè;", "2: dosè;". ca.wikipedia "Numerals en català": "presenten unes formes específiques per als quatre primers", "21è | vint-i-unè".

## The scale

Each lexicon sets its default scale from these sources. Pass `scale="long"` or `scale="short"` to read the large scale words in the other scale. Read [../number-scale.md](../number-scale.md).

Spanish, long scale:

> DPD "billón": "'un millón de millones (10 12)' [...] no se recomienda su empleo en español con el sentido de 'mil millones'" [...]

Galician, long scale:

> Dicionario da Real Academia Galega, "billón": "Un millón de millóns."

Catalan, long scale:

> en.wiktionary (Catalan; refs IEC DIEC2, GDLC): "milió: million 10^6", "miliard: billion 10^9", "bilió: trillion 10^12", "trilió (10^18)" [...]

Asturian, long scale:

> en.wiktionary, Asturian "millón": "million [...] 1,000,000" [...] "billón": "trillion [...] 10^12"

Aragonese, long scale:

> [...] "Lo numero mil y los substantivos millón, billón, trillón" follow the Spanish and Catalan long scale, as ovos-number-parser numbers_an.py DEFAULT_SCALE (a lead).

Occitan, long scale:

> ovos-number-parser numbers_oc.py, a lead that cites Lo Congrès dicod'Òc: [...] "bilion" 10^12 in the long scale [...] "miliard" names 10^9, so "bilion" is 10^12.

Mirandese, long scale:

> ovos-number-parser numbers_mwl.py (a lead): DEFAULT_SCALE=Scale.LONG, DECIMAL_MARKER=["bírgula", "ponto", "birgula", ...], NEGATIVE_SIGN=["menos"], fractions "meio", "tércio", "quarto", "meia" ("ũa i meia -> 1.5") [...]

Each word and each setting in a lexicon carries the source of its rule. [../lexicon-format.md](../lexicon-format.md) describes the lexicon format.

## Galician "mil e"

In Galician, the table of cardinals in RAG Normas 16.1 writes "cento un", with no "e" after "cento". The table ends at "mil", so it shows no form after "mil". Text also writes "dous mil e vinte e seis", and a split reading gives a wrong value, so the "e" between groups is optional. Both forms read as one number.

```python
>>> read("A lei entra en vigor en dous mil e vinte e seis.", "gl")
[('dous mil e vinte e seis', '2026')]
>>> read("en dous mil vinte e seis", "gl")
[('dous mil vinte e seis', '2026')]
```

> Maintainer ruling: "be lenient and read 'mil e' as one number"

## Spanish "punto"

Spanish writes either mark, so "punto" stays a decimal marker: "dos punto cinco" is 2.5. The Ortografía (2010) recommends the point, and much of Latin America writes and says it. "el apartado 3 punto 2" reads 3.2, and that is the known cost.

```python
>>> read("El valor es dos punto cinco, o dos coma cinco.", "es")
[('dos punto cinco', '2.5'), ('dos coma cinco', '2.5')]
```

> RAE-ASALE, Diccionario panhispánico de dudas, 2.ª edición, "punto": "En algunas áreas hispanohablantes, separa la parte entera de la parte decimal en los números escritos con cifras: π = 3.1416… En España y amplias zonas de América se usa para ello la coma (→ coma2, 5): π = 3,1416… Ambas opciones son válidas de acuerdo con la normativa internacional."

> Sociedad Española de Astronomía, "¿Punto o coma?": "hasta 2010 recomendaban la coma (Diccionario panhispánico de dudas, 2005) mientras que ahora recomiendan el punto".

## Mirandese hundreds

A round hundred from 400 to 900 is two words, as the Convenção Ortográfica prints it: "seis cientos". `spell` gives the one word "seicientos" as the second spelling. Before tens or units, before "mil" and before "milhones" the hundred is one word. An "i" stands between "mil" and a round hundred, and no "i" when tens or units follow. The reader accepts every form.

After "milhon" or "milhones", `spell` writes "i" only when the rest is below 1000. [Ferreira, I.1.iv](https://sendim.net/gramatica/numarales) leaves it out between millions and thousands.

```python
>>> from numtag import spell
>>> [s.text for s in spell('600', 'mwl')]
['seis cientos', 'seicientos']
>>> [spell(n, 'mwl')[0].text for n in ('637', '1200', '1233')]
['seicientos i trinta i siete', 'mil i duzientos', 'mil duzientos i trinta i trés']
>>> [spell(n, 'mwl')[0].text for n in ('2000500', '2800097')]
['dous milhones i cinco cientos', 'dous milhones uitecientos mil i nobenta i siete']
>>> read('mil i uitecientos', 'mwl')
[('mil i uitecientos', '1800')]
```

> Amadeu Ferreira, "Ls numarales": "solo se úsan quando se quier andicar un númaro cierto an cientos, mas yá nun se úsan se metir tamien dezenas i ounidades"; "nun se usa antre ls miles i ls cientos, mas solo se tubir ounidades a seguir: mil duzientos i trinta i trés; quatro mil seicientos i binte dous. [Mas yá se diç: mil i duzientos, porque nun hai ounidades a seguir als cientos]"

## Mirandese ordinals and fractions

Mirandese uses the ordinals 1 to 10. Past ten, the cardinal stands in their place, so `spell` writes the ordinals 1 to 10 and raises `OutOfRangeError` above 10. The reader also reads the forms in "-eno" ("onzeno", "binteno"). A fraction is the cardinal and the part word: "meio", "tércio", and the ordinal from 4 to 10. Over more than 10, the part word is the cardinal and "abos". "ua quarta parte" also reads as 1/4.

```python
>>> from numtag import spell
>>> [s.text for s in spell('8', 'mwl', form='ordinal')]
['uitabo', 'outabo']
>>> [s.text for s in spell('3/4', 'mwl')]
['trés quartos', 'trés quartas partes']
>>> read('Quedou cun trés quartas partes.', 'mwl')
[('trés quartas partes', '0.75')]
```

> Amadeu Ferreira, "Ls numarales" (2008), II.1: "Ls numarales ourdinales son mui pouco ousados an mirandés [...], a nun ser ls purmeiros dieç númaros. Tratando-se dun númaro ourdinal mais grande do que dieç son ousados ls numarales cardinales cula mesma funcion"; IV: "Tirando metade, meio i tércio, ls numarales fracionários formán-se acrecentando la palabra parte al númaro ourdinal".

> J. Leite de Vasconcellos, Estudos de Philologia Mirandesa I (1900), §190, p. 351: "prumeiro", "treceiro, terceiro", "sétimo ou sétemo", "nono"; "O povo faz pouco uso dos ordinaes."

[../known-defects.md](../known-defects.md) lists wrong readings and spellings of these languages, with their issues. The list is not complete.

---
[← Portuguese](pt.md) · [Home](../index.md) · [French →](fr.md)

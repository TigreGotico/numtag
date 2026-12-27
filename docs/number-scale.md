# Number scale

<!-- agent-hint
covers: Long and short scale: the scale argument, the lexicon default and the number_scale field.
source: numtag/tagger.py:tag_numbers, numtag/lexicon/__init__.py:load, the scale setting of each lexicon
generated: no
verify: sed '/^\x60\x60\x60/d' docs/number-scale.md | python -m doctest -o NORMALIZE_WHITESPACE /dev/stdin
see: values.md, languages/pt.md
-->

Large scale words have two values. In the short scale, a billion is a thousand millions (10^9). In the long scale, a billion is a million millions (10^12). numtag reads each language in its own scale by default. Every mention states the scale when its value depends on it.

## The default scale per language

| `lang` | Default | Example | Value |
|---|---|---|---|
| European Portuguese | long | "um bilião" | 10^12 |
| `pt-BR` | short | "um bilhão" | 10^9 |
| English | short | "one billion" | 10^9 |

```python
>>> from numtag import tag_numbers, Scale
>>> def read(text, lang, **options):
...     return [(m.value, m.number_scale) for m in tag_numbers(text, lang, **options)]
>>> read("um bilião", "pt-PT")
[('1000000000000', <Scale.LONG: 'long'>)]
>>> read("um bilhão", "pt-BR")
[('1000000000', <Scale.SHORT: 'short'>)]
>>> read("one billion", "en")
[('1000000000', <Scale.SHORT: 'short'>)]
```

The pt-BR lexicon is the European Portuguese lexicon with the short scale, and with no space between digit groups. Both read both spellings, "bilião" and "bilhão". The scale alone decides the value.

```python
>>> read("um bilhão", "pt-PT")
[('1000000000000', <Scale.LONG: 'long'>)]
```

## The scale argument

The keyword argument `scale` replaces the default scale. It takes `Scale.LONG`, `Scale.SHORT`, `"long"` or `"short"`.

```python
>>> read("one billion", "en", scale=Scale.LONG)
[('1000000000000', <Scale.LONG: 'long'>)]
>>> read("um bilião", "pt-PT", scale="short")
[('1000000000', <Scale.SHORT: 'short'>)]
```

## When number_scale is set

`number_scale` is set only when the value depends on the scale. That is the case when the words hold "bilião", "bilhão", "billion", "trilião", "trillion" or a larger scale word, also after digits. It is `None` when both scales give the same value: "mil", "milhão", "million", "a thousand million", digits alone, and every smaller number.

```python
>>> read("2 biliões", "pt-PT")
[('2000000000000', <Scale.LONG: 'long'>)]
>>> read("um milhão", "pt-PT")
[('1000000', None)]
>>> read("a thousand million", "en")
[('1000000000', None)]
>>> read("1000000000000", "en")
[('1000000000000', None)]
```

The mention always states the scale it used. A caller never needs to know that "bilião" is 10^12 in Portugal and "bilhão" is 10^9 in Brazil. When `number_scale` is `None`, the value is the same in both scales.

## The scale of a fraction

`spell` writes the part word of the scale, and the reader takes the part word at the scale. The part 1/10^12 is "one trillionth" in the short scale and "one billionth" in the long scale.

```python
>>> from numtag import spell
>>> [spell("1/1000000000000", "en", scale=scale, first=True)[0].text for scale in ("short", "long")]
['one trillionth', 'one billionth']
>>> [tag_numbers("one billionth", "en", scale=scale)[0].value for scale in ("short", "long")]
['0.000000001', '0.000000000001']
```

A part word with no count follows the scale too. Estonian "triljondik" is 10^-12 in its default scale, the short one, and 10^-18 in the long one.

## The -illion words

"milhão" and "million" are the -illion words of rank 1, and "bilião" and "billion" of rank 2. The word of a rank is 10^(3 × rank + 3) in the short scale and 10^(6 × rank) in the long scale. Rank 1 gives 10^6 in both scales, so "milhão" and "million" set no `number_scale`. The lexicons hold the -illion words of ranks 1 to 20 and of rank 100 ("centilião", "centillion").

> Wikipedia, "Long and short scales": "For the same magnitude name (n-illion), the value is 10^3n+3 in the short scale but 10^6n in the long scale for positive integers n".

```python
>>> [(len(m.value) - 1, m.number_scale.value) for m in tag_numbers("um centilião", "pt-PT")]
[(600, 'long')]
>>> [(len(m.value) - 1, m.number_scale.value) for m in tag_numbers("one centillion", "en")]
[(303, 'short')]
```

The sources of the default scales are in [languages/pt.md](languages/pt.md) and [languages/en.md](languages/en.md).

A word can change its value with the scale where the dictionaries of the language give it both values. Estonian and Latvian use the short scale. Estonian "biljon" is 10^9 there and 10^12 in the long scale, and "triljon" is 10^12 by default ([Estonian](languages/uralic-turkic.md#the-scale), [Latvian](languages/baltic.md)). When a text can mean the other value, read `number_scale` or pass `scale`.

The examples below use this helper.

```python
>>> from numtag import tag_numbers, tag_vague_quantities, spell
>>> def read(text, lang):
...     return [(m.text, m.value) for m in tag_numbers(text, lang)]
```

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

Source: maintainer ruling for the half of a scale noun, and Priberam for the half dozen:

> Priberam, "dúzia": "meia dúzia": "Conjunto de seis.".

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

## A short scale word after digits

A short scale word reads as the scale word that it names, and only right behind digits. It touches them or stands after one space. The span takes the period of the short word. "bn" in English and "bln" in Italian follow the number scale, as their full words do.

```python
>>> read("Sales rose to $3bn.", "en")
[('3bn', '3000000000')]
>>> read("Es kostet 3,5 Mio. Euro.", "de")
[('3,5 Mio.', '3500000')]
>>> read("20 тыс. человек", "ru")
[('20 тыс.', '20000')]
```

A short word that is also a unit needs a currency sign beside it: "m" is the metre, "k" is a distance and "tn" is a ton. A single letter after a sign must touch the digits. A sign beside two numbers belongs to one: it belongs to the number that it touches, else to the number before it ("five € 3m cable" is 5 and 3).

Each short word reads in the case of its source. In another case it reads only beside a currency sign: "$3BN" is 3 billion, and "the 2 BN" is 2, a battalion. da "3 Mia" is 3 and a name. With no sign, the digits read alone and stay sure: "3 m" is 3, three metres.

```python
>>> read("The bridge cost £3m and is 30 m long.", "en")
[('3m', '3000000'), ('30', '30')]
>>> read("Cuesta 3 M€.", "es")
[('3 M', '3000000')]
```

Some forms of the source are not in the lexicon, because the text gives no sure reading: de "Bio" (also organic), el "εκ." (also centimetre) and "χιλ." (also millimetre), pt "tri" and tr "Tn" (also ton).

> Unicode CLDR 47, the short compact decimals: en "0B", de "0 Mio.", ru "0 тыс.", it "0 Mln", pl "0 mln". Each entry of a lexicon names its own source.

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
[← Values](values.md) · [Home](index.md) · [Confidence and homographs →](confidence-and-homographs.md)

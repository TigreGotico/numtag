# Portuguese

<!-- agent-hint
covers: What numtag reads in European and Brazilian Portuguese.
source: numtag/lexicon/pt-PT.json, tests/gold/pt-PT.jsonl, numtag/lexicon/pt-BR.json, tests/gold/pt-BR.jsonl
generated: no
verify: sed '/^\x60\x60\x60/d' docs/languages/pt.md | python -m doctest -o NORMALIZE_WHITESPACE /dev/stdin && PYTHONPATH=tests python -c $'import re,sys\nfrom pathlib import Path\nfrom test_gold import score_file\nrows=re.findall(r"has (\\d+) rows, and numtag reads (\\d+)",Path(sys.argv[1]).read_text())\ngot=[(str(s.rows),str(s.correct)) for s in (score_file(Path("tests/gold/"+l+".jsonl")) for l in sys.argv[2:])]\nprint(rows,got)\nsys.exit(0 if rows==got and rows else 1)' docs/languages/pt.md pt-PT pt-BR
see: ../rulings.md, ../number-scale.md
-->

numtag reads European Portuguese and Brazilian Portuguese. The tag `pt-BR` reads Brazilian Portuguese. Every other `pt` tag (`pt`, `pt-PT`, `pt-AO`, `pt-MZ`) reads European Portuguese. The lexicon files are `numtag/lexicon/pt-PT.json` and `numtag/lexicon/pt-BR.json`.

## Two lexicons, one grammar

`pt-BR.json` extends `pt-PT.json`. It changes two settings and keeps every word.

| Setting | `pt-PT` | `pt-BR` |
|---|---|---|
| `scale` | long: "bilião" is 10^12 | short: "bilhão" is 10^9 |
| `space_groups` | true: "1 000 000" is one number | false: a space separates two numbers |

Both lexicons read both spellings of each word: "bilião" and "bilhão", "dezasseis" and "dezesseis", "catorze" and "quatorze".

```python
>>> from numtag import tag_numbers
>>> def read(text, lang="pt-PT"):
...     return [(m.text, m.value) for m in tag_numbers(text, lang)]
>>> read("O clube deve um bilhão de euros.", "pt-PT")
[('um bilhão', '1000000000000')]
>>> read("O clube deve um bilhão de reais.", "pt-BR")
[('um bilhão', '1000000000')]
>>> read("Moram lá 1 000 000 de pessoas.", "pt-PT")
[('1 000 000', '1000000')]
>>> read("Dezasseis ou dezesseis, catorze ou quatorze.", "pt-BR")
[('Dezasseis', '16'), ('dezesseis', '16'), ('catorze', '14'), ('quatorze', '14')]
```

> Priberam, "bilhão", sense 1: "[Informal] Um milhão de milhões (10^12)."

> Priberam, "bilião", sense 2: "[Brasil] Mil milhões (10^9)".

> FLiP, "separadores numéricos": "é aconselhável não utilizar outro separador para as classes de algarismos senão o espaço (ex.: 1000000 ou 1 000 000)".

## What the lexicon reads

| Role | Entries | Examples |
|---|---|---|
| unit | 12 | "zero", "um", "uma", "dois", "duas" |
| ten | 22 | "dez", "onze", "dezasseis", "dezesseis", "vinte" |
| hundred | 18 | "cem", "cento", "duzentos", "duzentas" |
| scale numeral | 1 | "mil" |
| scale noun | 92 | "milhar", "milhão", "milhões", "bilião", "bilhão", up to "centilião" |
| collective | 6 | "dezena", "dúzia", "centena" and their plurals |
| half | 2 | "meio", "meia" |
| denominator | 32 | "terço", "quarto", "décimo", "milésimo" and their plurals |
| ordinal | 132 | "primeiro" to "nongentésimo", in both genders and numbers |
| ordinal scale | 6 | "milésimo", "milionésimo", "bilionésimo" |
| ordinal suffix | 2 | "º", "ª" |

The words are case-insensitive. Digits use "." to group and "," for decimals: "1.234.567,5".

```python
>>> read("Pagou 1.234.567,5 euros e ficou em 1.º lugar na 2.ª volta.")
[('1.234.567,5', '1234567.5'), ('1.º', '1'), ('2.ª', '2')]
>>> read("Comprou duas dúzias, três quartos e um terço de dúzia.")
[('duas dúzias', '24'), ('três quartos', '0.75'), ('um terço de dúzia', '4')]
```

## The settings

| Setting | Value | Source |
|---|---|---|
| `joiner_tens_units` | required | Gramática do Português (Gulbenkian), via Ciberdúvidas 8981 |
| `joiner_after_hundred` | required | the same |
| `joiner_between_groups` | optional | Gulbenkian, Cunha & Cintra, maintainer ruling |
| `joiner_before_last_group` | required | Gulbenkian, Cunha & Cintra, Teyssier, maintainer ruling |
| `joiner_before_round_hundred` | true | Gulbenkian, Cunha & Cintra, Teyssier |
| `comma_between_classes` | true | Gulbenkian, via Ciberdúvidas 8981 |
| `plural_scale_needs_count` | true | Priberam, "milhão" and "milhar" |
| `scale_noun_agrees` | true | Squarisi, Correio Braziliense, and Priberam, "milhão" |
| `ordinal_style` | every_word | CLDR 49 RBNF pt %spellout-ordinal-masculine |
| `fraction_of_scale` | true | Priberam, "quarto", "terço" and "milhão" |

The sections below quote each source and show each rule at work. The main rule of Portuguese numbers is the joiner before the last group.

> Gramática do Português (Fundação Calouste Gulbenkian, 2013-2020, p. 932/933), quoted in Ciberdúvidas 8981: "a conjunção e liga os numerais que denotam as diferentes ordens (centenas, dezenas e unidades) de uma mesma classe [ex. 321 – trezentos e vinte e um]".

```python
>>> read("Pagou trezentos e vinte e um euros, mil e duzentos euros, e não mil duzentos.")
[('trezentos e vinte e um', '321'), ('mil e duzentos', '1200'), ('mil', '1000'), ('duzentos', '200')]
```

## Word lists

| List | Words | Use |
|---|---|---|
| `joiner` | "e" | joins the parts of a number |
| `decimal_marker` | "vírgula", "virgula" | starts the fraction part |
| `minus` | "menos" | makes the number negative |
| `minus_idioms` | "pelo menos", "ao menos", "mais ou menos", "a menos" | "menos" in these is no sign |
| `article_one` | "um", "uma" | the article that is also the number one |
| `of` | "de" | "dois milhões de dúzias" |
| `fraction_of` | "de" | "um terço de dúzia" |
| `denominator_particle` | "avos" | "doze avos" |
| `class_noun` | "milhar" | "duas dezenas de milhar" |
| `half_unit` | 20 units of measure and of time | "meio quilo", "meia hora" |
| `abbreviation` | "dez" | "dez." for "dezembro" |
| `lone_decimal_mark` | ",", "." | ",5" and ".5" |
| `range_cue` | "entre" | "entre cem mil e um milhão" (source: Priberam, "entre") |

## Known misreadings

The European Portuguese gold corpus has 479 rows, and numtag reads 474 of them right. The Brazilian corpus has 470 rows, and numtag reads 465 right. The same five sentences fail in both.

| Sentence | Gold | numtag |
|---|---|---|
| Ele tem menos dois anos do que eu. | 2 | -2 |
| O erro foi de um centésimo de segundo. | 0.01 | 0.01, and "segundo" as 2 at 0.4 |
| O apartamento tem três quartos e uma sala. | 3, and "uma" at a low score | 0.75 at 0.4, and "uma" at 0.3 |
| Está no meio da sala. | no number | 0.5 at 0.4 |
| Dormiu no quarto dos fundos. | no number | 4 at 0.4 |

```python
>>> read("Ele tem menos dois anos do que eu.")
[('menos dois', '-2')]
```

Four of the five get the low score 0.4, so a caller that drops weak mentions loses the wrong reading. Read [../confidence-and-homographs.md](../confidence-and-homographs.md).

"a menos" before a number is read as the comparing idiom, so a minus sign after it is lost. In CETEMPúblico, 33 of 60 hits of "a menos" and a number compare ("o que corresponde a menos 2243 empresas"). 16 have the sign. A temperature unit after the number marks only 2 of the 16 sign hits.

```python
>>> read("o que corresponde a menos 2243 empresas")
[('2243', '2243')]
>>> read("o termómetro desceu já a menos 15 graus")
[('15', '15')]
```

## The joiner before the last group

In Portuguese, "e" joins the tens and the units, and the hundreds to the rest of their class ("trezentos e vinte e um"). Between two classes, "e" is required before a last group that is below a hundred or a round hundred. Without the "e", that group starts another number. Before any other group, the "e" is optional.

```python
>>> read("No cheque lia-se mil duzentos euros, sem o e.", "pt-PT")
[('mil', '1000'), ('duzentos', '200')]
>>> read("A viagem custou mil e duzentos euros.", "pt-PT")
[('mil e duzentos', '1200')]
>>> read("O comboio transporta mil duzentos e cinquenta passageiros.", "pt-PT")
[('mil duzentos e cinquenta', '1250')]
>>> read("O formulário dizia mil trinta páginas, sem o e.", "pt-PT")
[('mil', '1000'), ('trinta', '30')]
>>> read("O livro tem mil e trinta páginas.", "pt-PT")
[('mil e trinta', '1030')]
```

The same rule holds after every scale word.

```python
>>> read("A empresa faturou dois milhões e trezentos mil euros no ano passado.", "pt-PT")
[('dois milhões e trezentos mil', '2300000')]
>>> read("O relatório escreveu dois milhões trezentos mil euros, sem o e.", "pt-PT")
[('dois milhões', '2000000'), ('trezentos mil', '300000')]
>>> read("Plantámos um milhão duzentos mil e trezentos pinheiros.", "pt-PT")
[('um milhão duzentos mil e trezentos', '1200300')]
```

> Gramática do Português (Fundação Calouste Gulbenkian, 2013-2020, p. 932/933), quoted in Ciberdúvidas 8981: "Liga também as duas classes mais à direita do numeral que contenham valores expressos (ou seja, com casas preeenchidas com algarismos diferentes de zero) quando a segunda termina em dois zeros [...] ou quando começa por zero [...]. Nos outros casos, a conjunção é omitida entre as classes".

> Cunha & Cintra, Nova Gramática do Português Contemporâneo (1984), p. 372, quoted in Ciberdúvidas 34389: "Não se emprega a conjunção entre os milhares e as centenas, salvo quando o número terminar numa centena com dois zeros: 1892 = mil oitocentos e noventa e dois 1800 = mil e oitocentos".

> Teyssier, Manual de Língua Portuguesa (1989), pp. 181-182, quoted in [Ciberdúvidas 31900](https://ciberduvidas.iscte-iul.pt/consultorio/perguntas/a-conjuncao-e-nos-numerais/31900): "E não figura entre os milhares e as centenas, excepto quando a mil se segue um algarismo simples, p. ex.: 4.226: Quatro mil duzentos e vinte e seis 1.400: mil e quatrocentos 1.030: mil e trinta".

> Maintainer ruling: "The 'e' is only required in the final piece; otherwise it is optional."

## A comma between classes

In Portuguese, a comma after a scale word and before a number word links two classes of one number. The classes go from the largest down, so the class after the comma is smaller: "2 mil, milhões de pessoas" is 2000 and then a noun phrase. The joiner rule still holds after the comma: a round last group needs "e", so a comma before it ends the number.

```python
>>> read("O cheque era de dois milhões, duzentos e trinta e seis mil trezentos e vinte e um euros.", "pt-PT")
[('dois milhões, duzentos e trinta e seis mil trezentos e vinte e um', '2236321')]
>>> read("Dos dois milhões, trezentos mil foram para impostos.", "pt-PT")
[('dois milhões', '2000000'), ('trezentos mil', '300000')]
```

> Gramática do Português (Fundação Calouste Gulbenkian, 2013-2020, p. 932/933), quoted in Ciberdúvidas 8981: "Nos outros casos, a conjunção é omitida entre as classes [ex. 2 236 321 – dois milhões, duzentos e trinta e seis mil trezentos e vinte e um]". The same page: "é costume os milhões e os milhares serem simplesmente separados com vírgula, ficando o e subentendido".

## A half after a cardinal or before a noun

A half before a noun that it halves is not part of the number before it. "uma hora e meia" is a duration: one hour and a half hour. numtag gives the two numbers, and a date library reads the duration. This reading is a maintainer ruling. A half before a unit of measure is half of that unit.

```python
>>> read("Esperou uma hora e meia.", "pt-PT")
[('uma', '1'), ('meia', '0.5')]
>>> read("Pesou um milhão e meio quilo.", "pt-PT")
[('um milhão', '1000000'), ('meio', '0.5')]
```

> Dicio, "Meio-dia e meio ou meio-dia e meia": "A palavra meia é um numeral fracionário e se refere à metade de um todo, de uma unidade. Sendo um numeral fracionário, deverá estabelecer concordância com a unidade fracionada".

A half after a small cardinal joins it: "às três e meia" is 3.5. No outside source covers a half after a small cardinal, so this reading is structural. A clock reader takes the hour and the half from the words.

```python
>>> read("Saímos às três e meia.", "pt-PT")
[('três e meia', '3.5')]
```

## Ordinals

In Portuguese every word of an ordinal is ordinal, and a cardinal count before "milésimo" multiplies it. In English only the last word is ordinal.

```python
>>> read("Ficou em vigésimo primeiro lugar.", "pt-PT")
[('vigésimo primeiro', '21')]
>>> read("O dois milésimo visitante ganhou.", "pt-PT")
[('dois milésimo', '2000')]
>>> read("It was the twenty-first day.", "en")
[('twenty-first', '21')]
```

Source: CLDR 49 RBNF pt and pt_PT, %spellout-ordinal-masculine, rule `2000: <%spellout-cardinal-masculine< milésimo[ >>];`. A cardinal count before "milésimo" multiplies it.

## Fractions

A count and a denominator make a fraction. "avos" joins only a denominator above ten, so "dez avos" is no fraction. A fraction word after "e" adds that part of one.

```python
>>> read("Cada herdeiro recebe um doze avos.", "pt-PT")
[('um doze avos', '1/12')]
>>> read("A resposta é doze vinte e cinco avos.", "pt-PT")
[('doze vinte e cinco avos', '0.48')]
>>> read("Escreveu dez avos no quadro.", "pt-PT")
[('dez', '10')]
>>> read("Ganhou dois milhões e quarto.", "pt-PT")
[('dois milhões e quarto', '2000000.25')]
```

> Priberam, "avo", [Matemática]: "Palavra que se junta a um denominador maior que dez para indicar a divisão da unidade no número de partes iguais indicado por esse denominador (ex.: doze vinte e cinco avos = 12/25)."

"quinto", "sexto" and "décimo" are both a denominator and an ordinal. After "um" or "uma", the word after them decides. As a fraction the word is a noun, and "de" or a contraction of "de" joins its complement, so the fraction stays. Any other word is the noun that the ordinal adjective orders: "um quinto andar" is the fifth floor. At the end of the text, or before punctuation or a joiner, the fraction stays. An ordinal before "parte" qualifies the part, so "a décima parte" is a tenth.

```python
>>> read("Recebeu um quinto da herança.", "pt-PT")
[('um quinto', '0.2')]
>>> read("Comprou um quinto andar em Lisboa.", "pt-PT")
[('um', '1'), ('quinto', '5')]
>>> read("Recebeu a décima parte do valor.", "pt-PT")
[('décima parte', '0.1')]
```

> Priberam, "quinto": "adjectivo numeral e nome masculino 1. Que ou o que numa série vem logo depois do quarto. nome masculino 2. Quinta parte."; "de": "Une ao nome o seu complemento (ex.: folha de papel)". Ciberdúvidas 33764: "No primeiro caso, estamos em presença de um adjetivo numeral que qualifica parte; no segundo caso, em presença de um nome."

A verb after "um quinto" also makes the ordinal. An ordinal read this way has the low score of a word with a second meaning: "Um décimo sobreviveu." reads the ordinal 10 at that score.

## Words that are no number

A hyphenated compound with a word that is not a number word is one noun, so "segunda-feira" holds no number. "dez." before a digit or a lower-case word is the abbreviation of "dezembro". At a sentence end, "dez." is ten.

```python
>>> read("Na segunda-feira chegam três.", "pt-PT")
[('três', '3')]
>>> read("A reunião é a 3 dez. 2025.", "pt-PT")
[('3', '3'), ('2025', '2025')]
>>> read("Os bilhetes eram dez.", "pt-PT")
[('dez', '10')]
```

> Dicio, "Abreviaturas: lista de abreviações": "dezembro - dez.".

"menos" before a number makes it negative, except in idioms such as "pelo menos" and "mais ou menos". "meios" is a noun in "meios de pagamento", so it gives no fraction.

```python
>>> read("A temperatura desceu para menos quarenta e dois graus.", "pt-PT")
[('menos quarenta e dois', '-42')]
>>> read("Precisa de pelo menos dois dias.", "pt-PT")
[('dois', '2')]
>>> read("Aceitamos dois meios de pagamento.", "pt-PT")
[('dois', '2')]
```

After a vague amount and its scale words, a joiner and a number keep the scale words in the number, because Portuguese requires "e" before the last group: "alguns mil e cinco" reads 1005, as "mil e cinco" does. [slavic.md](slavic.md#croatian-vague-quantities-before-a-scale-word) gives the Croatian contrast.

```python
>>> read("alguns mil e cinco", "pt-PT")
[('mil e cinco', '1005')]
```

---
[← Supported languages](index.md) · [Home](../index.md) · [Iberian languages and Occitan →](ibero.md)

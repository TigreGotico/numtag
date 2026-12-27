# Confidence and homographs

<!-- agent-hint
covers: What a low confidence means, which words get one, and what a caller does with them.
source: numtag/tagger.py:CONFIDENCE, numtag/grammar.py, the ambiguous and article words of each lexicon
generated: no
verify: sed '/^\x60\x60\x60/d' docs/confidence-and-homographs.md | python -m doctest -o NORMALIZE_WHITESPACE /dev/stdin
see: getting-started.md, rulings.md
-->

Some number words have a second meaning. Portuguese "uma" is also the article "a", and "segundo" is also "according to". English "second" is also a unit of time. numtag tags these words and gives them a low confidence. The caller decides what to keep.

## The scores

The confidence is a fixed score in (0, 1]. It is not a probability. The same text and language always give the same score.

| Score | When |
|---|---|
| 1.0 | The words are a number for certain. |
| 0.4 | The number rests on a word with a common meaning that is not a number ("segundo", "quarto", "meio", "second", "half", "score"). |
| 0.3 | An article stands alone before its noun phrase. The next word starts no number, or it is a number in digits, an ordinal or a lone word with a second meaning. Portuguese "um" or "uma" in "comprei uma casa". |

The gold corpus and its tests use 0.5 as the line between a weak mention and a clear number. A caller that wants only clear numbers keeps the mentions at 0.5 or above.

A weak mention also says why it is weak. Its `reasons` field holds `Reason.ARTICLE` for an article and `Reason.HOMOGRAPH` for a word with a second meaning. `Reason.HOMOGRAPH` means that no cue of the lexicon decided the word: the words next to it fit both meanings. A sure number has no reasons. The scores can change in a release, and the reasons keep their meaning, so filter on the reason.

## Articles

In Portuguese, "um" and "uma" are both the number one and the indefinite article. Alone before a noun, the word gets 0.3. A hyphenated noun ("guarda-chuva") counts as a noun. A word in quotation marks counts as a noun too ("um «site»"). An article that is the whole text, such as a line of a vocabulary file, also gets 0.3: no noun decides it. Inside a number, it is part of the number and the number gets the full score.

```python
>>> from numtag import tag_numbers
>>> def read(text, lang):
...     return [(m.text, m.value, m.confidence) for m in tag_numbers(text, lang)]
>>> read("Comprei uma casa.", "pt-PT")
[('uma', '1', 0.3)]
>>> read("Devo levar um guarda-chuva.", "pt-PT")
[('um', '1', 0.3)]
>>> read("Selecionamos um «site».", "pt-PT")
[('um', '1', 0.3)]
>>> read("um", "pt-PT")
[('um', '1', 0.3)]
>>> read("Comprei uma dúzia de ovos.", "pt-PT")
[('uma dúzia', '12', 1.0)]
>>> read("Recebeu um milhão de euros.", "pt-PT")
[('um milhão', '1000000', 1.0)]
```

The low score needs a word after the article. An article before punctuation or at the end of the text keeps the full score, because no noun follows it. Before a word such as "ou", the article gets the low score, also when a number comes next. Before a number in digits or an ordinal, the article also gets the low score. The number is part of its noun phrase, as in "un 20 por ciento" and "um segundo facto".

```python
>>> read("Quantos filhos tens? Tenho um.", "pt-PT")
[('um', '1', 1.0)]
>>> read("Faltam uma ou duas semanas.", "pt-PT")
[('uma', '1', 0.3), ('duas', '2', 1.0)]
>>> read("Baja el brillo a un 20 por ciento.", "es")
[('un', '1', 0.3), ('20', '20', 1.0)]
>>> read("Dá-me um segundo facto.", "pt-PT")
[('um', '1', 0.3), ('segundo', '2', 0.4)]
```

> DPD "uno, una" 1.1: "Como determinante, toma la forma un ante sustantivos masculinos, los preceda inmediatamente o no"; 2.2: "Es incorrecta la apócope de uno y sus compuestos cuando no van antepuestos a un sustantivo"

Before a lone word with a second meaning, the article also gets the low score. Catalan "nou" is nine and "new", and "un nou prosèlit" is "a new convert". The word keeps its own score 0.4.

```python
>>> read("Hem fet un nou prosèlit.", "ca")
[('un', '1', 0.3), ('nou', '9', 0.4)]
```

English "a" and "an" count one only before a word that takes a count: a multiplier, a collective, a fraction word or a half. Examples are "a hundred", "a dozen", "a third" and "a half". Alone, they are not a number, so numtag gives no mention.

```python
>>> read("I bought a house.", "en")
[]
>>> read("I bought a dozen eggs and a third of a pie.", "en")
[('a dozen', '12', 1.0), ('a third', '1/3', 1.0)]
```

German and Spanish count with a form that is not the article: "eins" and "uno". A lone article at the end of a clause is the article or a pronoun. So "ein", "eines", "un" and "una" get the low score there. The counting form keeps the full score.

```python
>>> read("Muéstrame una.", "es")
[('una', '1', 0.3)]
>>> read("Quedó uno.", "es")
[('uno', '1', 1.0)]
>>> read("Er lud mich ein.", "de")
[('ein', '1', 0.3)]
```

> DPD "uno, una" 2.2: "Es incorrecta la apócope de uno y sus compuestos cuando no van antepuestos a un sustantivo"

### After a noun that names a number

After a noun that labels a thing by its number, the word for one is mostly the number and not the article: "capítulo um", "capitolo uno". It gets the full score there, also before another noun. The lexicon lists these nouns in `number_noun`. A noun that the article often follows is not in the list: Portuguese "página" and Italian "scena" keep the low score.

numtag looks only at the noun before the word. So an article right after a listed noun gets the full score too, as in "in questo livello un solo errore" ([limits.md](limits.md)). A comma between them keeps the low score.

```python
>>> from numtag import tag_numbers
>>> [(m.text, m.confidence) for m in tag_numbers("O capítulo um vai de 1949 a 1991", "pt")][0]
('um', 1.0)
>>> [(m.text, m.confidence) for m in tag_numbers("mette in scena un concerto", "it")]
[('un', 0.3)]
>>> [(m.text, m.confidence) for m in tag_numbers("in questo livello un solo errore è fatale", "it")]
[('un', 1.0)]
>>> [(m.text, m.confidence) for m in tag_numbers("in questo livello, un solo errore è fatale", "it")]
[('un', 0.3)]
```

The sources are the `number_noun` fields of the lexicons, for example "Então este foi o capítulo um." from OPUS text.

## Words with a second meaning

A lexicon entry can carry `"ambiguous": true`. In Portuguese these are "meio", "meia", and "quarto" and "quartos" as a fraction. The ordinals "segundo", "quarto", "quinto" and "sexto" are ambiguous in every gender and number. In English they are "half", "second" and "score". In French, "premier" is also "prime" and "original" in every gender and number. In Italian, "primo" is also "prime", and "prima" is also "before". "prima di" reads as "before", so "prima" holds no number there. After a determiner, "per" or "in", it is the ordinal ("la prima di tre"). After a verb or an adjective, the ordinal is lost ("è prima della classe", [#976](https://github.com/TigreGotico/numtag/issues/976)).

Such a word gives 0.4 when the number rests on it. That means the word alone, a fraction with it as the denominator, or an article or the word for one with it as the collective. When other number words make the reading clear, the number gets 1.0.

```python
>>> read("Chegou em segundo lugar.", "pt-PT")
[('segundo', '2', 0.4)]
>>> read("Comeu três quartos do bolo.", "pt-PT")
[('três quartos', '0.75', 0.4)]
>>> read("A score of people came.", "en")
[('A score', '20', 0.4)]
>>> read("Ficou em vigésimo segundo lugar com um milhão e meio de votos.", "pt-PT")
[('vigésimo segundo', '22', 1.0), ('um milhão e meio', '1500000', 1.0)]
>>> read("Three score and ten years.", "en")
[('Three score and ten', '70', 1.0)]
```

The lexicon can hold cues on the words next to a lone word (see [the lexicon format](lexicon-format.md#context-cues)). A cue makes the word a sure number, removes the mention, or keeps the homograph. Before an article, Portuguese "segundo" is the preposition "according to", and after a cardinal, "segundos" is the unit of time. A cue looks only at one word on each side.

```python
>>> read("Segundo o último relatório, a cooperativa vendeu.", "pt-PT")
[]
>>> read("Esperou sessenta e seis segundos.", "pt-PT")
[('sessenta e seis', '66', 1.0)]
>>> read("Chegou em segundo lugar.", "pt-PT")
[('segundo', '2', 0.4)]
```

A word before the homograph can also make the reading clear when it agrees only with the number. In Catalan, the adjective "nou" ("new") is "noves" after "les" and "nous" after "els", so "a les nou" is nine o'clock. After "el", "nou" can also be "the new one". Nine counts a plural noun, so between a singular determiner and a singular noun of the lexicon, "nou" is no number.

```python
>>> read("Avisa'm a les nou del matí.", "ca")
[('nou', '9', 1.0)]
>>> read("Ha arribat el nou.", "ca")
[('nou', '9', 0.4)]
>>> read("Obre el nou missatge.", "ca")
[]
```

A word next to the homograph can also make the other meaning likely. Hungarian "hat" is six and the verb "to take effect". The verb ends a clause ("A gyógyszer nem hat."). It also follows "nem" ("not") and stands before the -ra pronoun of what it acts on ("hat rám"). There "hat" gives 0.4.

Before a noun, "hat" counts the noun. The case form "hatkor" ("at six") is no verb form.

The cues look only at the words next to "hat". After "nem", "hat" gives 0.4 also before a noun: "nem hat perc" ("not six minutes"). A joiner after "hat" ends the clause when no number follows it: "hat és működik" gives 0.4, and "hat és hét" stays sure. The value stays 6, and the caller decides.

Right after a request verb, "hat" is no verb, because a finite verb does not follow another finite verb in one clause. So it is six: "kérek hat", "legyen hat", "állítsd hat".

A word that is weak only at the end of a clause is sure when it is the whole text with no punctuation. Such a one-word text is a spoken answer: "hat", fr "neuf" and ro "nouă" give the full score alone. With a full stop ("Hat.") or inside a clause, they give 0.4.

```python
>>> read("A gyógyszer nem hat.", "hu")
[('hat', '6', 0.4)]
>>> read("Ez a zene hat rám.", "hu")
[('hat', '6', 0.4)]
>>> read("Hat perc múlva indulunk.", "hu")
[('Hat', '6', 1.0)]
```

A whole number before the joiner and a minus word also make the reading clear.

```python
>>> read("Faltam três e um quarto.", "pt-PT")
[('três e um quarto', '3.25', 1.0)]
>>> read("Temperatuur oli miinus viis kraadi.", "et")
[('miinus viis', '-5', 1.0)]
```

The score does not tell which meaning is right. It tells only that no cue of the lexicon decided the word, so the caller decides from the context. Where the next word decides, a lexicon cue removes the mention: in "Segundo o jornal", "segundo" means "according to".

## Words that are no number

A cue of the lexicon removes the mention where the words next to a homograph show that it is no number. A collective with no count, as "score" in "The final score was seven.", gives no mention.

```python
>>> read("The final score was seven.", "en")
[('seven', '7', 1.0)]
```

```python
>>> read("Segundo o jornal, choveu muito.", "pt-PT")
[]
```

Digits before a denominator count its parts: "3 quarters" is 0.75 and "2 terços" is 2/3. An ambiguous denominator takes no digits, because a fraction in digits is written "3/4". So "3 quartos" keeps the count three.

```python
>>> read("O apartamento tem 3 quartos e uma sala.", "pt-PT")[0]
('3', '3', 1.0)
>>> read("Comeu 2 terços do bolo.", "pt-PT")
[('2 terços', '2/3', 1.0)]
```

A digit count equal to its denominator gives a fraction of one, and in digits that is a count of things: "2 вторых места" are two second places, and "the 4 quarters of the game" are four quarters.

```python
>>> read("Команда заняла 2 вторых места.", "ru")
[('2', '2', 1.0), ('вторых', '2', 1.0)]
```

## What a caller does with a low score

| Need | Action |
|---|---|
| Clear numbers only, for example to write digits | Keep the mentions with a confidence of 0.5 or above. |
| Every number except the articles | Drop the mentions with `Reason.ARTICLE` in their `reasons`. |
| Every possible number, for example for a grammar that checks position | Keep all mentions, and let the grammar decide. A date grammar takes "uma" in "daqui a uma semana" as a count, because a count goes there. |
| A count after a known noun or verb | Keep the low mention when the slot needs a number, and drop it in other places. |

numtag gives one reading per stretch of words, its first choice. At a few points the grammar has two well-formed readings of the same words, and the mention does not show the other one:

| Words | numtag reads | The other reading |
|---|---|---|
| "três e meia" | 3.5 | 3 and a half, as a clock time |
| "cinco mil e sessenta e sete milhões" | 5067000000 | 5000 and 67000000, as two limits of a range |
| "dois mil meio" | 2000 and 0.5 | 2000.5, which no source gives |

```python
>>> [(m.text, m.value) for m in tag_numbers("Saímos às três e meia.", "pt-PT")]
[('três e meia', '3.5')]
>>> [(m.text, m.value) for m in tag_numbers("O custo foi de cinco mil e sessenta e sete milhões.", "pt-PT")]
[('cinco mil e sessenta e sete milhões', '5067000000')]
>>> [(m.text, m.value) for m in tag_numbers("dois mil meio", "pt-PT")]
[('dois mil', '2000'), ('meio', '0.5')]
```

[known-defects.md](known-defects.md) lists wrong readings of a homograph or an article, with their issues. The list is not complete.

## Sources

The lexicon entry of each weak word cites its second meaning.

> Wiktionary, "second", noun: "A unit of time historically and commonly defined as a sixtieth of a minute".

> Wiktionary, "half", noun: "One of two usually roughly equal parts into which anything may be divided, or considered as divided".

> Dicio, "Meio-dia e meio ou meio-dia e meia": "A palavra meia é um numeral fracionário e se refere à metade de um todo, de uma unidade".

---
[← Number scale](number-scale.md) · [Home](index.md) · [API reference →](api.md)

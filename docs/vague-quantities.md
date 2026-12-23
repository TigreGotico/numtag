# Vague quantities
<!-- agent-hint
covers: How tag_vague_quantities finds amounts with no exact number, and the fields of VagueQuantity and VagueKind.
source: numtag/vague.py:tag_vague_quantities, numtag/lexicon/*.json (vague_quantifier entries)
generated: no
verify: sed '/^\x60\x60\x60/d' docs/vague-quantities.md | python -m doctest -o NORMALIZE_WHITESPACE /dev/stdin
see: api.md, confidence-and-homographs.md
-->

This page shows how to find the words that state an amount but no exact number, such as "several million" or "a few", and what each result holds.

## tag_vague_quantities

```text
tag_vague_quantities(text: str, lang: str) -> list[VagueQuantity]
```

`tag_vague_quantities` returns the words of `text` that state an amount but no exact number. The list is in reading order, and no two results overlap. `lang` works as in `tag_numbers`, and a language with no lexicon raises `UnsupportedLanguageError`. A language with no `vague_quantifier` entries returns an empty list.

A vague word never becomes a digit, so `tag_numbers` gives no mention for it. A count before a plural scale word makes an ordinary number, and no vague quantity: "three million" is 3000000.

```python
>>> from numtag import tag_numbers, tag_vague_quantities, VagueKind
>>> text = "Navios-tanque podem carregar desde várias centenas de toneladas."
>>> [(q.text, q.kind.value, q.scale, q.lower_bound) for q in tag_vague_quantities(text, "pt-PT")]
[('várias centenas', 'magnitude', '100', '200')]
>>> tag_numbers(text, "pt-PT")
[]
>>> tag_vague_quantities("It serves a region of three million people.", "en")
[]
```

There are two kinds of result.

| Kind | Words | `scale` | `lower_bound` |
|---|---|---|---|
| `VagueKind.MAGNITUDE` | a plural scale word with no count: "millions", "dozens", "milhares", "dezenas" | the scale word: "1000000", "12" | two of the scale: "2000000", "24" |
| `VagueKind.MAGNITUDE` | a vague word and the scale words after it: "several million", "a few dozen", "muitos mil milhões" | the product of the scale words: "1000000", "12", "1000000000" | two of the scale when one plural scale word follows ("alguns milhares"), else `None` |
| `VagueKind.MAGNITUDE` | a plural scale word and the scale word that it counts: "hundreds of thousands", "milhares de milhões" | the product of the scales: "100000", "1000000000" | two of the product: "200000", "2000000000" |
| `VagueKind.AMOUNT` | a vague word alone: "many", "several", "a few", "umpteen", "muitos", "alguns" | `None` | `None` |

```python
>>> text = "Benthic landers have deployment durations from a few days to several years."
>>> [(q.text, q.kind.value) for q in tag_vague_quantities(text, "en")]
[('a few', 'amount'), ('several', 'amount')]
>>> [(q.text, q.scale, q.lower_bound) for q in tag_vague_quantities("Several million years ago.", "en")]
[('Several million', '1000000', None)]
```

A word that is also an ordinary noun, adjective or adverb gets a low confidence and `Reason.HOMOGRAPH`, as in `tag_numbers`. "a lot" also names an area of land, and "bastante" also means "enough". A scale word after the vague word makes the quantity reading clear, but a scale word that is itself a homograph gives the low confidence back: "several scores" may mean test results.

```python
>>> [(q.text, q.confidence, sorted(q.reasons)) for q in tag_vague_quantities("O ciclismo é um esporte bastante popular.", "pt-BR")]
[('bastante', 0.4, [<Reason.HOMOGRAPH: 'homograph'>])]
```

"many" after "how" is no vague quantity, because "how many" asks for a number. Fixed counts are no vague quantity. "half a dozen" and "meia dúzia" have a value, so `tag_numbers` reads them. An exact part word before a scale word is no vague quantity, but it stops the scale word: eo "duona miliono" gives no result in `tag_vague_quantities` and no number.

## A scale word of a scale word

A plural scale word that has no count, and the scale word that it counts after "of" or "de", state one magnitude. "milhares de milhões" is a thousand millions, 1000000000, with a lower bound of two of that product. A noun after "of" ends the magnitude, so "thousands of dollars" is "thousands" alone.

> Priberam, "superpetroleiro", shown on the page of "centena": "na ordem das centenas de milhares de toneladas". Cambridge Dictionary, "thousand": "a thousand/thousands of something".

```python
>>> [(q.text, q.scale, q.lower_bound) for q in tag_vague_quantities("Foram gastos milhares de milhões de euros.", "pt-PT")]
[('milhares de milhões', '1000000000', '2000000000')]
```

## VagueQuantity

A `VagueQuantity` is a frozen dataclass.

| Field | Type | Meaning |
|---|---|---|
| `char_span` | `tuple[int, int]` | The half-open character range of the words, as in `NumberMention` |
| `text` | `str` | The exact words |
| `kind` | `VagueKind` | `MAGNITUDE` or `AMOUNT` |
| `scale` | `str` or `None` | The digit string of the scale of a magnitude, a positive whole number |
| `lower_bound` | `str` or `None` | Two of the scale, when the scale word is plural |
| `confidence` | `float` | A fixed score from 0 to 1, not part of equality |
| `reasons` | `frozenset[Reason]` | Keyword only, not part of equality. Why the confidence is low |

A `VagueQuantity` checks its fields when it is made. It raises `ValueError` in these cases. The span does not fit the text. An amount has a scale or a bound, or a magnitude has no scale. A scale or bound is not a positive whole digit string, or the bound is below the scale. The confidence is not a number from 0 to 1.

```python
>>> from numtag import VagueQuantity
>>> VagueQuantity((0, 7), "several", VagueKind.AMOUNT, "100")
Traceback (most recent call last):
  ...
ValueError: an amount takes no scale and no lower bound
```

## VagueKind

`VagueKind` is a string enum with two members: `VagueKind.MAGNITUDE` (`"magnitude"`) and `VagueKind.AMOUNT` (`"amount"`).

---
[← Errors and capabilities](errors.md) · [Home](index.md) · [Values →](values.md)

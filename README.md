# numtag

<!-- agent-hint
covers: What numtag does, how to install it, a first example and the way into docs/.
source: numtag/__init__.py:__all__, numtag/tagger.py:tag_numbers, numtag/lexicon/*.json
generated: no
verify: diff <(awk '/^\x60\x60\x60python/{n++;f=(n==1);next} /^\x60\x60\x60/{f=0} f' README.md | python -) <(awk '/^\x60\x60\x60text/{f=1;next} /^\x60\x60\x60/{f=0} f' README.md)
see: docs/index.md, docs/getting-started.md, AGENTS.md
-->

numtag finds every number in a text. For each number it gives the exact words, their character offsets, an exact value, the kind of number and how it is written. It reads number words ("duas dúzias"), digits ("1.234,5") and both together ("2 milhões"). `spell` goes the other way and writes a value as words. The [support table](docs/languages/index.md) shows each language and its score.

Try it in the browser: [TigreGotico/numtag Space](https://huggingface.co/spaces/TigreGotico/numtag).

## Install

numtag needs Python 3.11 or later.

```bash
uv pip install --prerelease=allow numtag
```

## Quickstart

```python
from numtag import spell, tag_numbers

for m in tag_numbers("Comprou duas dúzias de ovos e ganhou um milhão de euros.", "pt-PT"):
    print(m.char_span, repr(m.text), m.value, m.kind.value)
print(spell("1200", "pt-PT")[0].text)
```

```text
(8, 19) 'duas dúzias' 24 cardinal
(37, 46) 'um milhão' 1000000 cardinal
mil e duzentos
```

A value is a canonical digit string such as `"24"`, `"2.5"` or `"1/3"`, never an `int` or a `float`. The span slices the original text. `spell` returns a tuple of spellings, with the default one first.

numtag reads numbers only. It builds no date, clock time, unit or range, and it does not detect the language. [What numtag does not read](docs/limits.md) shows the real result for each of these.

## Documentation

[docs/index.md](docs/index.md) lists every page in reading order.

| You want to | Read |
|---|---|
| Start | [Getting started](docs/getting-started.md), [what numtag does not read](docs/limits.md) |
| Put the numbers of a text in digits | [Digits, digit runs and measures](docs/other-views.md) |
| Write a number as words | [Writing numbers](docs/writing-numbers.md), [errors](docs/errors.md) |
| Look up a function or a field | [API reference](docs/api.md) |
| Check a language | [Support table](docs/languages/index.md), [known defects](docs/known-defects.md) |
| Add a language | [Adding a language](docs/adding-a-language.md) |

Contributors and agents find the setup and test commands in [AGENTS.md](AGENTS.md).

## License

The package licence is `Apache-2.0 AND Unicode-3.0`. The code and the lexicons are Apache-2.0. Some rules in the `writer` blocks of the lexicons come from the Unicode CLDR rule-based number formats, copyright Unicode, Inc., under the Unicode License v3. The text is in [LICENSE-CLDR](LICENSE-CLDR).

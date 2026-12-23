"""No number word vanishes.

A token of a gold row that is a word of a lexicon entry and that a gold mention covers must also be covered by a
mention of tag_numbers. A token that no gold mention covers is no number in that row, so it is free. In a script with
spaces a token is a run of word characters and combining marks, looked up with the fold of the lexicon. In a lexicon
with `word_spaces` false (ja, zh) the scan takes the longest entry word at each character.

The test does not check these forms: an entry of more than one word; a number in digits or with an ordinal indicator
("12", "1ª", "2º") and a Roman numeral; a word with an affix that the lookup does not strip, such as a bn or ne
classifier suffix ("তিনটে", "दुईटा"), and an ar or he proclitic or article ("بخمسة", "الأول", "לשלושה").
"""
import json
import re
from functools import cache
from pathlib import Path

import pytest

from numtag import tag_numbers
from numtag.lexicon import load
from numtag.tokenize import _combining_marks

ROOT = Path(__file__).parent.parent
GOLD = ROOT / "tests" / "gold"
MARKS = _combining_marks()

# The gold rows where a number word vanishes today, each with its open issue.
KNOWN = {
    ("cs", "Bylo jich kolem tisíce."): 918,
    ("hr", "Bilo ih je oko tisuće."): 918,
    ("he", "קניתי תריסר ביצים."): 919,
    ("hu", "Egy hét múlva jövök."): 920,
}


@cache
def number_words(lang: str) -> frozenset[str]:
    """The lookup forms of the one-word entries of a lexicon and of each lexicon that it extends."""
    script = load(lang).script
    words: set[str] = set()
    name = lang
    while name:
        data = json.loads((ROOT / "numtag" / "lexicon" / f"{name}.json").read_text(encoding="utf-8"))
        words |= {form for entry in data.get("entries", []) if " " not in entry["word"]
                  for form in script.lexicon_forms(entry["word"])}
        name = data.get("extends")
    return frozenset(words)


def number_tokens(text: str, lang: str) -> list[tuple[int, int, str]]:
    """(start, end, words) of each number word of ``text``."""
    lexicon, words = load(lang), number_words(lang)
    fold = lexicon.script.fold
    if lexicon.word_spaces:
        token = re.compile(rf"[\w{MARKS}{re.escape(lexicon.script.word_chars)}]+")
        return [(m.start(), m.end(), m.group()) for m in token.finditer(text) if fold(m.group()) in words]
    found, start, longest = [], 0, max(map(len, words))
    while start < len(text):
        end = next((start + n for n in range(min(longest, len(text) - start), 0, -1)
                    if fold(text[start:start + n]) in words), None)
        if end is None:
            start += 1
            continue
        found.append((start, end, text[start:end]))
        start = end
    return found


def gold_words(text: str, lang: str, gold: list[tuple[int, int]] | None) -> list[tuple[int, int, str]]:
    """(start, end, word) of each number word of ``text`` that a gold span covers. With ``gold`` None, every number
    word is a number."""
    return [(start, end, word) for start, end, word in number_tokens(text, lang)
            if gold is None or any(s < end and start < e for s, e in gold)]


def words_and_read(text: str, lang: str, gold: list[tuple[int, int]] | None) -> tuple[list[str], list[str]]:
    """The gold words of ``text``, and those of them that a mention covers."""
    words = gold_words(text, lang, gold)
    spans = [m.char_span for m in tag_numbers(text, lang)]
    return [word for _, _, word in words], [word for start, end, word in words
                                            if any(s < end and start < e for s, e in spans)]


def vanishes(text: str, lang: str, gold: list[tuple[int, int]] | None) -> bool:
    words, read = words_and_read(text, lang, gold)
    return read != words


def gold_rows():
    for path in sorted(GOLD.glob("*.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                row = json.loads(line)
                yield path.stem, row["text"], [(m["start"], m["end"]) for m in row["mentions"]]


def test_no_number_word_of_a_gold_row_vanishes():
    rows = list(gold_rows())
    found = {(lang, text) for lang, text, gold in rows if vanishes(text, lang, gold)}
    assert len(rows) > 9000
    assert sorted(found - KNOWN.keys()) == []
    assert sorted(KNOWN.keys() - found) == [], "a known row reads well: remove it from KNOWN and its xfail"


@pytest.mark.parametrize("lang, text", [
    pytest.param(lang, text, marks=pytest.mark.xfail(strict=True, raises=AssertionError,
                                                      reason=f"#{issue}: a number word of the gold row vanishes"))
    for (lang, text), issue in KNOWN.items()
])
def test_a_known_vanished_word(lang, text):
    gold = next(g for name, t, g in gold_rows() if (name, t) == (lang, text))
    words, read = words_and_read(text, lang, gold)
    assert read == words


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#161: en: «billion» after «a million» vanishes")
def test_a_scale_word_after_a_scale_word_does_not_vanish():
    words, read = words_and_read("a million billion", "en", None)
    assert read == words


def test_a_word_that_the_gold_row_gives_no_number_is_free():
    # Priberam, "quarto", sense 4: a room (the gold row pt-PT.jsonl:373 has no mention)
    assert words_and_read("Dormiu no quarto dos fundos.", "pt-PT", []) == ([], [])
    assert not vanishes("Dormiu no quarto dos fundos.", "pt-PT", None)


def test_a_word_that_no_mention_covers_vanishes(monkeypatch):
    mentions = tag_numbers("a million", "en")
    monkeypatch.setitem(globals(), "tag_numbers", lambda text, lang: mentions)
    assert words_and_read("a million billion", "en", [(0, 17)]) == (["million", "billion"], ["million"])
    mentions = []
    assert words_and_read("a million billion", "en", [(0, 17)]) == (["million", "billion"], [])

"""No number word vanishes.

A token of a gold row that is a word of a lexicon entry and that a gold mention covers must also be covered by a
mention of tag_numbers. A token that no gold mention covers is no number in that row, so it is free. A token is a
run of word characters, so an entry of more than one word or a script with no spaces is not checked here.
"""
import json
import re
from functools import cache
from pathlib import Path

import pytest

from numtag import tag_numbers
from numtag.tokenize import fold

ROOT = Path(__file__).parent.parent
GOLD = ROOT / "tests" / "gold"
WORD = re.compile(r"\w+")

# The gold rows where a number word vanishes today, each with its open issue.
KNOWN = {
    ("cs", "Bylo jich kolem tisíce."): 918,
    ("hr", "Bilo ih je oko tisuće."): 918,
    ("he", "קניתי תריסר ביצים."): 919,
    ("hu", "Egy hét múlva jövök."): 920,
}


@cache
def number_words(lang: str) -> frozenset[str]:
    """The folded one-word entries of a lexicon and of each lexicon that it extends."""
    words: set[str] = set()
    while lang:
        data = json.loads((ROOT / "numtag" / "lexicon" / f"{lang}.json").read_text(encoding="utf-8"))
        words |= {fold(entry["word"]) for entry in data.get("entries", []) if " " not in entry["word"]}
        lang = data.get("extends")
    return frozenset(words)


def vanished(text: str, lang: str, gold: list[tuple[int, int]] | None) -> list[str]:
    """The number words of ``text`` that a gold span covers and no mention covers. With ``gold`` None, every
    number word is a number."""
    spans = [m.char_span for m in tag_numbers(text, lang)]
    lost = []
    for token in WORD.finditer(text):
        start, end = token.span()
        if fold(token.group()) not in number_words(lang):
            continue
        expected = gold is None or any(s < end and start < e for s, e in gold)
        if expected and not any(s < end and start < e for s, e in spans):
            lost.append(token.group())
    return lost


def gold_rows():
    for path in sorted(GOLD.glob("*.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                row = json.loads(line)
                yield path.stem, row["text"], [(m["start"], m["end"]) for m in row["mentions"]]


def test_no_number_word_of_a_gold_row_vanishes():
    rows = list(gold_rows())
    found = {(lang, text) for lang, text, gold in rows if vanished(text, lang, gold)}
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
    assert vanished(text, lang, gold) == []


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#161: en: «billion» after «a million» vanishes")
def test_a_scale_word_after_a_scale_word_does_not_vanish():
    assert vanished("a million billion", "en", None) == []


def test_a_word_that_the_gold_row_gives_no_number_is_free():
    # Priberam, "quarto", sense 4: a room (the gold row pt-PT.jsonl:373 has no mention)
    assert vanished("Dormiu no quarto dos fundos.", "pt-PT", []) == []
    assert vanished("Dormiu no quarto dos fundos.", "pt-PT", None) == []
    assert vanished("a million billion", "en", [(0, 17)]) == ["billion"]

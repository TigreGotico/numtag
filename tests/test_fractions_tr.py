"""Turkish fractions: the denominator in the locative, then the count («üçte bir»).
The words are typed by hand from the TDK entries cited in numtag/lexicon/tr.json."""
from fractions import Fraction

import pytest

from numtag import spell, tag_numbers
from numtag.mention import Kind


def read(text: str) -> list[tuple[Fraction, Kind]]:
    return [(Fraction(m.value), m.kind) for m in tag_numbers(text, "tr")]


# (value, spellings, value read back)
CASES = [
    ("1/2", ["yarım"], Fraction(1, 2)),
    ("1/3", ["üçte bir"], Fraction(1, 3)),
    ("2/3", ["üçte iki"], Fraction(2, 3)),
    ("3/4", ["dörtte üç"], Fraction(3, 4)),
    ("1/4", ["dörtte bir", "çeyrek"], Fraction(1, 4)),
    ("7/10", ["onda yedi"], Fraction(7, 10)),
    ("1/1000", ["binde bir"], Fraction(1, 1000)),
    ("1/21", ["yirmi birde bir"], Fraction(1, 21)),
    ("3.5", ["üç virgül beş", "üç buçuk"], Fraction(7, 2)),
]


class TestTurkishFractions:
    @pytest.mark.parametrize("value, words, _", CASES)
    def test_spelling(self, value, words, _):
        assert [s.text for s in spell(value, "tr")] == words

    @pytest.mark.parametrize("value, words, expected", CASES)
    def test_every_spelling_reads_back(self, value, words, expected):
        for text in words:
            assert read(text)[0][0] == expected, text

    @pytest.mark.xfail(strict=True, raises=AssertionError,
                       reason="«yüzde beş» reads as the cardinal 5, not 5/100 (#709)")
    def test_five_hundredths(self):
        assert [s.text for s in spell("5/100", "tr")] == ["yüzde beş"]
        assert read("yüzde beş") == [(Fraction(5, 100), Kind.FRACTION)]

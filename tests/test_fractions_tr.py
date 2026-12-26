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

    def test_five_hundredths(self):
        # The reader takes «yüzde» as the percent sign (docs/reading-rules.md, "Percent phrases")
        assert [s.text for s in spell("5/100", "tr")] == ["yüzde beş"]
        assert read("yüzde beş") == [(Fraction(5), Kind.CARDINAL)]


@pytest.mark.parametrize("lang, text, expected", [
    # the count is the whole number after the locative, never a piece of it
    ("tr", "on ikide on iki", ["12", "12"]),
    ("tr", "on birde on üç", ["11", "13"]),
    ("tr", "yirmide bir milyon", ["20", "1000000"]),
    ("tr", "üçte on üç", ["3", "13"]),
    ("tr", "üçte iki yüz kişi", ["3", "200"]),
    ("az", "on ikidə on iki", ["12", "12"]),
    ("az", "üçdə iki min üç", ["3", "2003"]),
    # a count of a thousand or more below the parts
    ("tr", "yüz binde iki bin", ["0.02"]),
    # what reads as before
    ("tr", "üçte beş", ["3", "5"]),
    ("tr", "yirmide on beş", ["0.75"]),
    ("tr", "binde yüz yirmi beş", ["0.125"]),
    ("tr", "ikide bir on kişi", ["0.5", "10"]),
    ("tr", "onda bir, on iki", ["0.1", "12"]),
    ("az", "yüzdə iyirmi beş", ["0.25"]),
    ("az", "iki tam onda beş", ["2.5"]),
])
def test_the_count_is_the_whole_number(lang, text, expected):
    assert [m.value for m in tag_numbers(text, lang)] == expected

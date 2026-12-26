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


@pytest.mark.parametrize("lang, text, expected", [
    # digits after a locative are a clock and a count
    ("tr", "saat on birde 2 toplantım var", ["11", "2"]),
    ("tr", "Saat onda 5 kişi geldi", ["10", "5"]),
    ("tr", "yarın saat dokuzda 3 toplantı var", ["9", "3"]),
    ("tr", "saat sekizde 5 dakika bekle", ["8", "5"]),
    ("tr", "on ikide 10 kişi gelecek", ["12", "10"]),
    ("az", "saat üçdə 2 bilet al", ["3", "2"]),
    ("az", "on birdə 2 iclasım var", ["11", "2"]),
    # a case or possessive form ends the count
    ("tr", "Çalışanların üçte ikisi yüz liradan az alıyor", ["2/3", "100"]),
    ("az", "dörddə üçü yüz nəfər", ["0.75", "100"]),
    # the parts of the next fraction are no count
    ("tr", "üçte iki binde bir", ["2/3", "0.001"]),
    ("tr", "üçte iki yüz binde bir", ["2/3", "0.00001"]),
    ("az", "dörddə üç yüzdə yetmiş beş", ["0.75", "0.75"]),
    # Turkish says "yüz" and "bin" with no "bir"
    ("tr", "ikide bir bin lira istiyor", ["0.5", "1000"]),
    ("tr", "ikide bir yüz lira", ["0.5", "100"]),
])
def test_the_count_ends(lang, text, expected):
    assert [m.value for m in tag_numbers(text, lang)] == expected

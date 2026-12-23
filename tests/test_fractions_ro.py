"""Romanian part nouns ("pătrime", "doisprezecime"). Each expected value is
the numerator over the denominator, worked out by hand; sources are in
numtag/lexicon/ro.json."""
from fractions import Fraction

import pytest

from numtag import spell, tag_numbers
from numtag.mention import Kind


def fractions(text: str) -> list[tuple[tuple[int, int], Fraction, Kind]]:
    return [(m.char_span, Fraction(m.value), m.kind) for m in tag_numbers(text, "ro")]


# (words, numerator, denominator)
PART_NOUNS = [
    ("o pătrime", 1, 4),
    ("trei pătrimi", 3, 4),
    ("o unsprezecime", 1, 11),
    ("zece unsprezecimi", 10, 11),
    ("o doisprezecime", 1, 12),
    ("cinci doisprezecimi", 5, 12),
    ("o douăsprezecime", 1, 12),
    ("șapte douăsprezecimi", 7, 12),
    ("o treisprezecime", 1, 13),
    ("unsprezece treisprezecimi", 11, 13),
    ("o paisprezecime", 1, 14),
    ("trei paisprezecimi", 3, 14),
    ("o cincisprezecime", 1, 15),
    ("patru cincisprezecimi", 4, 15),
    ("o șaisprezecime", 1, 16),
    ("trei șaisprezecimi", 3, 16),
    ("o șaptesprezecime", 1, 17),
    ("două șaptesprezecimi", 2, 17),
    ("o optsprezecime", 1, 18),
    ("cinci optsprezecimi", 5, 18),
    ("o nouăsprezecime", 1, 19),
    ("opt nouăsprezecimi", 8, 19),
    ("o douăzecime", 1, 20),
    ("trei douăzecimi", 3, 20),
    ("o treizecime", 1, 30),
    ("șapte treizecimi", 7, 30),
    ("o patruzecime", 1, 40),
    ("nouă patruzecimi", 9, 40),
    ("o cincizecime", 1, 50),
    ("trei cincizecimi", 3, 50),
    ("o șaizecime", 1, 60),
    ("șapte șaizecimi", 7, 60),
    ("o șaptezecime", 1, 70),
    ("trei șaptezecimi", 3, 70),
    ("o optzecime", 1, 80),
    ("trei optzecimi", 3, 80),
    ("o nouăzecime", 1, 90),
    ("șapte nouăzecimi", 7, 90),
    ("o miliardime", 1, 1000000000),
    ("trei miliardimi", 3, 1000000000),
]


@pytest.mark.parametrize("words,numerator,denominator", PART_NOUNS)
def test_a_count_and_a_part_noun_are_one_fraction(words, numerator, denominator):
    assert fractions(words) == [((0, len(words)), Fraction(numerator, denominator), Kind.FRACTION)]


def test_the_article_o_is_the_count_one():
    mention, = tag_numbers("o pătrime", "ro")
    assert (mention.char_span, mention.text, mention.value, mention.kind) == ((0, 9), "o pătrime", "0.25", Kind.FRACTION)
    assert mention.confidence == 1.0


def test_the_fraction_ends_before_the_noun_it_measures():
    # 3 / 4 = 0.75; "din buget" is no part of the number
    mention, = tag_numbers("trei pătrimi din buget", "ro")
    assert (mention.char_span, mention.text, mention.value, mention.kind) == ((0, 12), "trei pătrimi", "0.75", Kind.FRACTION)
    # 2 + 1/4 = 2.25
    mention, = tag_numbers("doi și o pătrime", "ro")
    assert (mention.char_span, mention.value, mention.kind) == ((0, 16), "2.25", Kind.FRACTION)


@pytest.mark.parametrize("text", [
    "ultima pătrime a sezonului",              # the last quarter of the season: no count
    "A plătit în douăsprezecimi provizorii.",  # CADE: monthly sums granted before the budget vote
])
def test_a_part_noun_with_no_count_is_no_number(text):
    assert tag_numbers(text, "ro") == []


def test_a_cardinal_that_a_part_noun_starts_with_stays_a_cardinal():
    assert fractions("Au trecut cincisprezece zile.") == [((10, 23), Fraction(15), Kind.CARDINAL)]


HALF = "#548: the reader keeps \"o\" and \"jumătate\" apart and has no plural \"jumătăți\""
DE = "#548: the reader does not take \"de\" between a count of 20 or more and a part noun"


def writer_rows():
    for denominator in [*range(2, 21), 100, 1000, 1000000]:
        for numerator in dict.fromkeys([1, 2, 3, denominator - 1]):
            if numerator == denominator or numerator == 999999:  # 999999: the writer test below
                continue
            reason = None
            if denominator == 2:
                reason = HALF
            elif numerator % 100 == 0 or numerator % 100 >= 20:
                reason = DE
            marks = [pytest.mark.xfail(strict=True, raises=AssertionError, reason=reason)] if reason else []
            yield pytest.param(numerator, denominator, marks=marks, id=f"{numerator}/{denominator}")


@pytest.mark.parametrize("numerator,denominator", list(writer_rows()))
def test_the_reader_reads_the_fraction_that_the_writer_writes(numerator, denominator):
    words = spell(f"{numerator}/{denominator}", "ro")[0].text
    assert fractions(words) == [((0, len(words)), Fraction(numerator, denominator), Kind.FRACTION)], words


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#548: the writer drops «de mii» from a numerator of six digits")
def test_the_writer_spells_a_numerator_of_six_digits_as_the_cardinal():
    assert spell("999999/1000000", "ro")[0].text == "nouă sute nouăzeci și nouă de mii nouă sute nouăzeci și nouă de milionimi"


@pytest.mark.parametrize("numerator,denominator,words", [
    (11, 16, "unsprezece șaisprezecimi"),   # DEX: "ȘAISPREZECIME, șaisprezecimi, s. f."
    (1, 16, "o șaisprezecime"),
    (3, 15, "trei cincisprezecimi"),        # DEX: "CINCISPREZECIME, cincisprezecimi"
    (1, 13, "o treisprezecime"),
    (1, 19, "o nouăsprezecime"),
])
def test_the_writer_spells_the_part_noun_of_a_teen_without_a_doubled_e(numerator, denominator, words):
    assert spell(f"{numerator}/{denominator}", "ro")[0].text == words
    assert fractions(words) == [((0, len(words)), Fraction(numerator, denominator), Kind.FRACTION)]

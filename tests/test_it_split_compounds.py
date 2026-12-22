"""Italian number words as a speech recogniser writes them: synthetic rows.

A compound split by spaces, a missing accent and an unelided vowel read as one
mention, and its first spelling is the standard form. Two numbers said one
after the other stay two mentions. Expected values are typed by hand.
"""
import pytest

from numtag import spell, tag_numbers

ONE = [
    # as written, value, standard spelling
    ("duemila ventiquattro", "2024", "duemilaventiquattro"),
    ("due mila venti quattro", "2024", "duemilaventiquattro"),
    ("duemilaventi sei", "2026", "duemilaventisei"),
    ("duemila e ventisei", "2026", "duemilaventisei"),
    ("cento trentatre", "133", "centotrentatré"),
    ("cento venti tre", "123", "centoventitré"),
    ("mille nove cento ottanta due", "1982", "millenovecentottantadue"),
    ("tre cento", "300", "trecento"),
    ("sei cento", "600", "seicento"),
    ("quattro cento cinquanta", "450", "quattrocentocinquanta"),
    ("novanta nove", "99", "novantanove"),
    ("dieci mila", "10000", "diecimila"),
    ("mille e cento", "1100", "millecento"),
    ("un milione due cento mila", "1200000", "un milione duecentomila"),
    ("venti uno", "21", "ventuno"),
    ("trenta otto", "38", "trentotto"),
    ("ventiuno", "21", "ventuno"),
    ("trentauno", "31", "trentuno"),
    ("ventiotto", "28", "ventotto"),
    ("trentatre", "33", "trentatré"),
]
APART = [
    ("due tre", ["2", "3"]),
    ("venti trenta", ["20", "30"]),
    ("mille mille", ["1000", "1000"]),
    ("otto zero quattro duemilaventisei", ["8", "0", "4", "2026"]),
    ("cinque tre duemilaventisei", ["5", "3", "2026"]),
]


@pytest.mark.parametrize("text, value, standard", ONE)
def test_a_split_or_unaccented_compound_is_one_number(text, value, standard):
    (mention,) = tag_numbers(text, "it")
    assert (mention.text, mention.value) == (text, value)
    assert spell(mention.value, "it")[0].text == standard


@pytest.mark.parametrize("text, values", APART)
def test_two_numbers_in_a_row_stay_apart(text, values):
    assert [m.value for m in tag_numbers(text, "it")] == values

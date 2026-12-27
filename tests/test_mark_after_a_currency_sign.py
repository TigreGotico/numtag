"""A lone decimal mark right after a currency sign starts a number: "$.50"."""
import re
import sys
import unicodedata

import pytest

from numtag import tag_numbers
from numtag.tokenize import CURRENCY_SIGNS


def values(text, lang="en"):
    return [(m.text, m.value) for m in tag_numbers(text, lang)]


def test_the_currency_signs_are_the_ones_of_unicode():
    # another version of Unicode can have fewer or more of the late ones
    every = "".join(map(chr, range(sys.maxunicode + 1)))
    found = set(re.findall(f"[{CURRENCY_SIGNS}]", every))
    unicode = {char for char in every if unicodedata.category(char) == "Sc"}
    assert {char for char in found ^ unicode if char < "\u20bf"} == set()
    assert {unicodedata.category(char) for char in found} <= {"Sc", "Cn"}


@pytest.mark.parametrize("text, lang, found", [
    ("£.50", "en", [(".50", "0.5")]), ("It costs $.50.", "en", [(".50", "0.5")]), ("€,50", "de", [(",50", "0.5")]), ("R$,50", "pt-BR", [(",50", "0.5")]),
    ("US$.50", "en", [(".50", "0.5")]), ("$.5 million", "en", [(".5 million", "500000")]), ("£.5m", "en", [(".5m", "500000")]),
    ("In 2020 $.50 a share", "en", [("2020", "2020"), (".50", "0.5")]), ("$.50 USD", "en", [(".50", "0.5")]), ("$1 $.50", "en", [("1", "1"), (".50", "0.5")]),
    ("$.25 $.50 $.75", "en", [(".25", "0.25"), (".50", "0.5"), (".75", "0.75")]), ("$.25-$.50", "en", [(".25", "0.25"), (".50", "0.5")]),
    ("$.25/$.50", "en", [(".25", "0.25"), (".50", "0.5")]), ("a 3m £.50 cable", "en", [("3", "3"), (".50", "0.5")]),
])
def test_the_mark_starts_a_number(text, lang, found):
    assert values(text, lang) == found


@pytest.mark.parametrize("text, lang, found", [
    # the currency sign belongs to the 5
    ("5€.50", "en", [("5", "5"), ("50", "50")]),
    # "." is no decimal mark of German, and "," is none of English
    ("€.50", "de", [("50", "50")]), ("€,50", "en", [("50", "50")]),
    ("$...50", "en", [("50", "50")]), ("v.50", "en", [("50", "50")]), ("$5.50", "en", [("5.50", "5.5")]), ("$1,500", "en", [("1,500", "1500")]),
])
def test_the_mark_starts_no_number(text, lang, found):
    assert values(text, lang) == found


def test_a_minus_before_the_mark_does_not_hide_the_mark():
    assert [m.value.lstrip("-") for text in ("$-.50", "$-.5 million") for m in tag_numbers(text, "en")] == ["0.5", "500000"]

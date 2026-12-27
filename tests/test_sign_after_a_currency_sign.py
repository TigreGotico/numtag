"""A minus right after a currency sign is the sign of the number: "$-5"."""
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
    ("$-5", "en", [("-5", "-5")]), ("$\u22125", "en", [("\u22125", "-5")]), ("($-5)", "en", [("-5", "-5")]),
    ("$-5,000.50", "en", [("-5,000.50", "-5000.5")]), ("$-2 million", "en", [("-2 million", "-2000000")]),
    ("£-3m", "en", [("-3m", "-3000000")]), ("$-3.5bn", "en", [("-3.5bn", "-3500000000")]),
    ("€-2,5 Mio.", "de", [("-2,5 Mio.", "-2500000")]), ("€ -2,5 Mio.", "de", [("-2,5 Mio.", "-2500000")]), ("€-5", "nl", [("-5", "-5")]),
    ("$-1/2 million", "en", [("-1/2 million", "-500000")]), ("$-2 1/2", "en", [("-2 1/2", "-2.5")]), ("$-2½", "en", [("-2½", "-2.5")]),
    ("£-½m", "en", [("-½m", "-500000")]), ("₹-5 लाख", "hi", [("-5 लाख", "-500000")]), ("¥-500", "ja", [("-500", "-500")]),
    # letters before the currency sign, and a code
    ("US$-5", "en", [("-5", "-5")]), ("R$-5", "pt-BR", [("-5", "-5")]), ("USD -5", "en", [("-5", "-5")]),
    ("from $-5 to $10", "en", [("-5", "-5"), ("10", "10")]), ("$-5-10", "en", [("-5", "-5"), ("10", "10")]),
])
def test_a_minus_after_a_currency_sign(text, lang, found):
    assert values(text, lang) == found


@pytest.mark.parametrize("text, lang, found", [
    # the currency sign belongs to the number before it, so the dash is the dash of a range
    ("5€-6€", "en", [("5", "5"), ("6", "6")]), ("5 €-6 €", "de", [("5", "5"), ("6", "6")]), ("fünf €-6 €", "de", [("fünf", "5"), ("6", "6")]),
    ("5 Mio. €-6 Mio. €", "de", [("5 Mio.", "5000000"), ("6 Mio.", "6000000")]), ("5€-½€", "en", [("5", "5"), ("½", "0.5")]),
    ("$5-2 million", "en", [("5", "5"), ("2 million", "2000000")]), ("$5-$2 million", "en", [("5", "5"), ("2 million", "2000000")]),
    ("€3-5m", "en", [("3", "3"), ("5m", "5000000")]),
    # a label and a list mark
    ("A-$5", "en", [("5", "5")]), ("- 5", "en", [("5", "5")]), ("- 5 apples\n- $5 a month", "en", [("5", "5"), ("5", "5")]),
])
def test_a_dash_that_is_no_sign(text, lang, found):
    assert values(text, lang) == found


@pytest.mark.parametrize("text, lang, found", [
    ("£.50", "en", [(".50", "0.5")]), ("It costs $.50.", "en", [(".50", "0.5")]), ("$-.50", "en", [("-.50", "-0.5")]), ("€,50", "de", [(",50", "0.5")]),
    ("5€.50", "en", [("5", "5"), ("50", "50")]),
])
def test_a_lone_decimal_mark_after_a_currency_sign(text, lang, found):
    assert values(text, lang) == found


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#1078: a minus before a currency sign is lost")
@pytest.mark.parametrize("text, lang, value", [
    ("-$5", "en", "-5"), ("\u2212£3m", "en", "-3000000"), ("-$2 million", "en", "-2000000"), ("minus $5", "en", "-5"),
    ("-€2,5 Mio.", "de", "-2500000"), ("-¥500", "ja", "-500"),
])
def test_a_minus_before_a_currency_sign(text, lang, value):
    assert values(text, lang)[0][1] == value

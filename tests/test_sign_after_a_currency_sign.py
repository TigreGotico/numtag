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
    ("USD -5", "en", [("-5", "-5")]), ("losses ($-5, $-3)", "en", [("-5", "-5"), ("-3", "-3")]),
    # after a price with its own currency sign, and in a column
    ("$-5 $-3", "en", [("-5", "-5"), ("-3", "-3")]), ("$5m $-3m", "en", [("5m", "5000000"), ("-3m", "-3000000")]),
    ("$5\n$-3\n$10", "en", [("5", "5"), ("-3", "-3"), ("10", "10")]), ("Loss | $-5 | $-3", "en", [("-5", "-5"), ("-3", "-3")]),
    ("Week 3: $-200", "en", [("3", "3"), ("-200", "-200")]),
    ("from $-5 to $10", "en", [("-5", "-5"), ("10", "10")]), ("$-5-10", "en", [("-5", "-5"), ("10", "10")]),
])
def test_a_minus_after_a_currency_sign(text, lang, found):
    assert values(text, lang) == found


@pytest.mark.parametrize("text, lang, found", [
    # the currency sign stands behind its number, so the dash can be the dash of a range
    ("5€-6€", "en", [("5", "5"), ("6", "6")]), ("5 €-6 €", "de", [("5", "5"), ("6", "6")]), ("fünf €-6 €", "de", [("fünf", "5"), ("6", "6")]),
    ("5 Mio. €-6 Mio. €", "de", [("5 Mio.", "5000000"), ("6 Mio.", "6000000")]), ("5€-½€", "en", [("5", "5"), ("½", "0.5")]),
    ("5 €-2 1/2 €", "en", [("5", "5"), ("2 1/2", "2.5")]), ("5 €-6", "de", [("5", "5"), ("6", "6")]), ("quatre-vingts €-90 €", "fr", [("quatre-vingts", "80"), ("90", "90")]),
    ("2½€-3½€", "en", [("2½", "2.5"), ("3½", "3.5")]), ("½€-1€", "en", [("½", "0.5"), ("1", "1")]),
    ("五百¥-600¥", "zh", [("五百", "500"), ("600", "600")]), ("三千￥-4000￥", "ja", [("三千", "3000"), ("4000", "4000")]),
    ("5 \u200f₪-10 \u200f₪", "he", [("5", "5"), ("10", "10")]), ("5 \u200f€-10 \u200f€", "ar", [("5", "5"), ("10", "10")]),
    ("5,-€-6,-€", "de", [("5", "5"), ("6", "6")]), ("5,- €-6,- €", "de", [("5", "5"), ("6", "6")]), ("5.-€-6.-€", "de", [("5", "5"), ("6", "6")]),
    ("van €5,-€-6", "nl", [("5", "5"), ("6", "6")]),
    # letters touch the currency sign
    ("5 US$-10 US$ a day", "en", [("5", "5"), ("10", "10")]), ("5 Mio. US$-6 Mio. US$", "de", [("5 Mio.", "5000000"), ("6 Mio.", "6000000")]),
    ("5 R$-6 R$", "pt-BR", [("5", "5"), ("6", "6")]), ("5 A$-10 A$", "en", [("5", "5"), ("10", "10")]), ("10 T€-12 T€", "de", [("10", "10"), ("12", "12")]),
    ("one US$-2 US$", "en", [("one", "1"), ("2", "2")]), ("the US$-10 billion deal", "en", [("10 billion", "10000000000")]), ("US$-5", "en", [("5", "5")]),
    # a number with no currency sign of its own before the price
    ("Week 3 $-200", "en", [("3", "3"), ("200", "200")]), ("In 2020 $-5 million", "en", [("2020", "2020"), ("5 million", "5000000")]),
    ("$5-2 million", "en", [("5", "5"), ("2 million", "2000000")]), ("$5-$2 million", "en", [("5", "5"), ("2 million", "2000000")]),
    ("€3-5m", "en", [("3", "3"), ("5m", "5000000")]),
    # a label and a list mark
    ("A-$5", "en", [("5", "5")]), ("- 5", "en", [("5", "5")]), ("- 5 apples\n- $5 a month", "en", [("5", "5"), ("5", "5")]),
])
def test_a_dash_that_is_no_sign(text, lang, found):
    assert values(text, lang) == found


@pytest.mark.parametrize("text, lang, found", [
    ("£.50", "en", [(".50", "0.5")]), ("It costs $.50.", "en", [(".50", "0.5")]), ("$-.50", "en", [("-.50", "-0.5")]), ("€,50", "de", [(",50", "0.5")]),
    ("$.25 $.50 $.75", "en", [(".25", "0.25"), (".50", "0.5"), (".75", "0.75")]), ("$1 $.50", "en", [("1", "1"), (".50", "0.5")]),
    ("$-.5 million", "en", [("-.5 million", "-500000")]),
    # the currency sign belongs to the 5, and "." is no decimal mark of German
    ("5€.50", "en", [("5", "5"), ("50", "50")]), ("5 €.50", "en", [("5", "5"), ("50", "50")]), ("€-.50", "de", [("50", "50")]),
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


def test_a_number_that_loses_its_sign_is_a_whole_mention():
    five, six = tag_numbers("5 €-6 million €", "en")
    assert (six.text, six.char_span, six.value) == ("6 million", (4, 13), "6000000")
    assert [(p.text, p.char_span, p.value) for p in six.parts] == [("6", (4, 5), "6"), ("million", (6, 13), "1000000")]

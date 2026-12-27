"""A minus right after a currency sign is the sign of the number, "$-5", except behind a number with no currency sign."""
import re
import sys
import unicodedata

import pytest

from numtag import languages, tag_numbers
from numtag.lexicon import load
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
    ("$-5,000.50", "en", [("-5,000.50", "-5000.5")]), ("$-2 million", "en", [("-2 million", "-2000000")]), ("$-0", "en", [("-0", "0")]),
    ("£-3m", "en", [("-3m", "-3000000")]), ("$-3.5bn", "en", [("-3.5bn", "-3500000000")]),
    ("€-2,5 Mio.", "de", [("-2,5 Mio.", "-2500000")]), ("€ -2,5 Mio.", "de", [("-2,5 Mio.", "-2500000")]), ("€-5", "nl", [("-5", "-5")]),
    ("$-2 1/2", "en", [("-2 1/2", "-2.5")]), ("$-2½", "en", [("-2½", "-2.5")]), ("£-½m", "en", [("-½m", "-500000")]),
    ("₹-5 लाख", "hi", [("-5 लाख", "-500000")]), ("¥-500", "ja", [("-500", "-500")]), ("USD -5", "en", [("-5", "-5")]),
    ("a loss of $-2 million", "en", [("-2 million", "-2000000")]), ("$-5 USD", "en", [("-5", "-5")]), ("from $-5 to $10", "en", [("-5", "-5"), ("10", "10")]),
    ("$-5\n$\n", "en", [("-5", "-5")]), ("$-5-10", "en", [("-5", "-5"), ("10", "10")]),
    # the numbers before it have a currency sign of their own in front
    ("$-5 $-3", "en", [("-5", "-5"), ("-3", "-3")]), ("$5 and $-3", "en", [("5", "5"), ("-3", "-3")]), ("$5m $-3m", "en", [("5m", "5000000"), ("-3m", "-3000000")]),
    ("losses ($-5, $-3)", "en", [("-5", "-5"), ("-3", "-3")]), ("Loss | $-5 | $-3", "en", [("-5", "-5"), ("-3", "-3")]),
    # another line
    ("$5\n$-3\n$10", "en", [("5", "5"), ("-3", "-3"), ("10", "10")]), ("Week 3\n$-200", "en", [("3", "3"), ("-200", "-200")]),
])
def test_a_minus_after_a_currency_sign(text, lang, found):
    assert values(text, lang) == found


def test_an_article_is_no_number_before_the_price():
    assert values("una pérdida de $-2 millones", "es")[-1] == ("-2 millones", "-2000000")
    assert values("un €-2 €", "es")[-1] == ("2", "2")


def test_the_first_part_holds_the_minus():
    mention, = tag_numbers("$-2 million", "en")
    assert mention.char_span == (1, 11)
    assert [(p.text, p.char_span, p.value) for p in mention.parts] == [("-2", (1, 3), "-2"), ("million", (4, 11), "1000000")]


@pytest.mark.parametrize("text, lang, found", [
    # a range of prices with the currency sign behind the number
    ("5€-6€", "en", [("5", "5"), ("6", "6")]), ("5 €-6 €", "de", [("5", "5"), ("6", "6")]), ("fünf €-6 €", "de", [("fünf", "5"), ("6", "6")]),
    ("5 Mio. €-6 Mio. €", "de", [("5 Mio.", "5000000"), ("6 Mio.", "6000000")]), ("5€-½€", "en", [("5", "5"), ("½", "0.5")]),
    ("5 €-2 1/2 €", "en", [("5", "5"), ("2 1/2", "2.5")]), ("5 €-6", "de", [("5", "5"), ("6", "6")]), ("quatre-vingts €-90 €", "fr", [("quatre-vingts", "80"), ("90", "90")]),
    ("2½€-3½€", "en", [("2½", "2.5"), ("3½", "3.5")]), ("½€-1€", "en", [("½", "0.5"), ("1", "1")]),
    ("五百¥-600¥", "zh", [("五百", "500"), ("600", "600")]), ("三千￥-4000￥", "ja", [("三千", "3000"), ("4000", "4000")]),
    ("5 百 €-6 百 €", "zh", [("5 百", "500"), ("6 百", "600")]), ("5 兆 €-6 兆 €", "ja", [("5 兆", "5000000000000"), ("6 兆", "6000000000000")]),
    ("5 \u200f₪-10 \u200f₪", "he", [("5", "5"), ("10", "10")]), ("5 \u200f€-10 \u200f€", "ar", [("5", "5"), ("10", "10")]),
    ("5,-€-6,-€", "de", [("5", "5"), ("6", "6")]), ("5,- €-6,- €", "de", [("5", "5"), ("6", "6")]), ("5.-€-6.-€", "de", [("5", "5"), ("6", "6")]),
    ("van €5,-€-6", "nl", [("5", "5"), ("6", "6")]), ("5+ €-6+ €", "en", [("5", "5"), ("6", "6")]),
    # with a word that is no number word
    ("5 Bio. €-6 Bio. €", "de", [("5", "5"), ("6", "6")]), ("10 T €-12 T €", "de", [("10", "10"), ("12", "12")]), ("5 Stück €-6 Stück €", "de", [("5", "5"), ("6", "6")]),
    ("5 MM €-6 MM €", "es", [("5", "5"), ("6", "6")]), ("5 tr ₫-6 tr ₫", "vi", [("5", "5"), ("6", "6")]), ("5 million €-6 million €", "fr", [("5", "5"), ("6", "6")]),
    ("5 milione €-6 milione €", "it", [("5", "5"), ("6", "6")]),
    # letters touch the currency sign
    ("5 US$-10 US$ a day", "en", [("5", "5"), ("10", "10")]), ("5 Mio. US$-6 Mio. US$", "de", [("5 Mio.", "5000000"), ("6 Mio.", "6000000")]),
    ("5 R$-6 R$", "pt-BR", [("5", "5"), ("6", "6")]), ("5 A$-10 A$", "en", [("5", "5"), ("10", "10")]), ("10 T€-12 T€", "de", [("10", "10"), ("12", "12")]),
    ("one US$-2 US$", "en", [("one", "1"), ("2", "2")]), ("the US$-10 billion deal", "en", [("10 billion", "10000000000")]), ("US$-5", "en", [("5", "5")]),
    ("5€-6m", "en", [("5", "5"), ("6", "6")]), ("5m€-6m€", "en", [("5m", "5000000"), ("6m", "6000000")]),
    # the texts that limits.md names
    ("Week 3 $-200", "en", [("3", "3"), ("200", "200")]), ("In 2020 $-5 million", "en", [("2020", "2020"), ("5 million", "5000000")]),
    ("$-10-$-5", "en", [("-10", "-10"), ("5", "5")]), ("$-1/2", "en", [("1", "1"), ("2", "2")]), ("€-.50", "de", [("50", "50")]),
    ("$5-2 million", "en", [("5", "5"), ("2 million", "2000000")]), ("$5-$2 million", "en", [("5", "5"), ("2 million", "2000000")]),
    ("€3-5m", "en", [("3", "3"), ("5m", "5000000")]),
    # a label and a list mark
    ("A-$5", "en", [("5", "5")]), ("- 5", "en", [("5", "5")]), ("- 5 apples\n- $5 a month", "en", [("5", "5"), ("5", "5")]),
])
def test_a_dash_that_is_no_sign(text, lang, found):
    assert values(text, lang) == found


@pytest.mark.parametrize("space, behind", [(" ", " "), ("", ""), (" ", ""), ("", " ")])
def test_a_range_of_prices_has_no_negative_number(space, behind):
    wrong = []
    for lang in languages():
        lexicon = load(lang)
        for word in {w for w, entries in lexicon.readings.items() if any(e.role.startswith("scale") for e in entries)} | set(lexicon.scale_abbreviations):
            text = f"5{space}{word}{behind}€-6{space}{word}{behind}€"
            wrong += [(lang, text) for m in tag_numbers(text, lang) if m.value.startswith("-")]
    assert wrong == []


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#1078: a minus before a currency sign is lost")
@pytest.mark.parametrize("text, lang, value", [
    ("-$5", "en", "-5"), ("\u2212£3m", "en", "-3000000"), ("-$2 million", "en", "-2000000"), ("minus $5", "en", "-5"),
    ("-€2,5 Mio.", "de", "-2500000"), ("-¥500", "ja", "-500"),
])
def test_a_minus_before_a_currency_sign(text, lang, value):
    assert values(text, lang)[0][1] == value

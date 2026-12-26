"""German "Halbe" after a count: n/2 where the words end, an adjective before a noun."""
from fractions import Fraction

import pytest

from numtag import spell, tag_numbers


def read(text):
    return [(m.text, m.value, m.confidence) for m in tag_numbers(text, "de")]


@pytest.mark.parametrize("count", [2, 3, 5, 11, 12, 13, 21, 99, 100, 342, 1000, 1002, 21000, 810842])
def test_the_written_halves_read_back(count):
    text = spell(f"{count}/2", "de")[0].text
    ((written, value, confidence),) = read(text)
    assert (written, Fraction(value), confidence) == (text, Fraction(count, 2), 1.0)


@pytest.mark.parametrize("text, expected", [
    ("Das macht fünf Halbe.", [("fünf Halbe", "2.5", 1.0)]),
    ("Drei Halbe, bitte!", [("Drei Halbe", "1.5", 1.0)]),
    # an adjective before its noun, with the count apart
    ("drei halbe Brote", [("drei", "3", 1.0), ("halbe", "0.5", 0.4)]),
    ("Wir blieben zwei halbe Tage.", [("zwei", "2", 1.0), ("halbe", "0.5", 0.4)]),
    ("drei halbe, trockene Brote", [("drei", "3", 1.0), ("halbe", "0.5", 0.4)]),
    ("tausend halbe, trockene Brote", [("tausend", "1000", 1.0), ("halbe", "0.5", 0.4)]),
    ("drei halbe (trockene) Brote", [("drei", "3", 1.0), ("halbe", "0.5", 0.4)]),
    ("drei halbe „Brote“", [("drei", "3", 1.0), ("halbe", "0.5", 0.4)]),
    ("drei halbe - trockene Brote", [("drei", "3", 1.0), ("halbe", "0.5", 0.4)]),
    ("drei halbe – trockene Brote", [("drei", "3", 1.0), ("halbe", "0.5", 0.4)]),
    # a slash joins two adjectives
    ("zwei halbe/ganze Tage", [("zwei", "2", 1.0), ("halbe", "0.5", 0.4)]),
    ("Zimmer drei halbe/volle Pension", [("drei", "3", 1.0), ("halbe", "0.5", 0.4)]),
    ("drei Halbe/Ganze", [("drei", "3", 1.0), ("Halbe", "0.5", 0.4)]),
    # the noun has a capital, and a text from speech has none
    ("Tausend Halbe, bitte!", [("Tausend Halbe", "500", 1.0)]),
    ("drei Halbe (vom Fass)", [("drei Halbe", "1.5", 1.0)]),
    ("das macht drei halbe", [("drei halbe", "1.5", 1.0)]),
    ("Das macht drei halbe. Danke!", [("drei halbe", "1.5", 1.0)]),
    # digits
    ("1 Halbe", [("1 Halbe", "0.5", 1.0)]),
    ("1 halbe Pizza", [("1 halbe", "0.5", 1.0)]),
    ("5 halbe Brote", [("5", "5", 1.0), ("halbe", "0.5", 0.4)]),
    # the words go on, so the two readings stay apart
    ("fünf Halbe sind zweieinhalb", [("fünf", "5", 1.0), ("Halbe", "0.5", 0.4), ("zweieinhalb", "2.5", 1.0)]),
    # a clock, an ordinal, a mixed number and one half
    ("um halb drei", [("drei", "3", 1.0)]),
    ("die zweite Halbe", [("zweite", "2", 1.0), ("Halbe", "0.5", 0.4)]),
    ("drei und ein halb", [("drei und ein halb", "3.5", 1.0)]),
    ("eine halbe", [("eine halbe", "0.5", 1.0)]),
])
def test_the_half_beside_other_words(text, expected):
    assert read(text) == expected

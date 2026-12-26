"""Dutch fractions: the ordinal word names the parts, and a space sets the count apart.

The values are arithmetic on the words. e-ANS 7.3 writes "vijf honderdenderde (5/103)", and e-ANS 7.2.1
writes an ordinal below a thousand as one word: "de honderdentiende verdieping".
"""
import pytest

from numtag import tag_numbers


def read(text):
    return [(m.text, str(m.value), m.kind.value) for m in tag_numbers(text, "nl")]


@pytest.mark.parametrize("text, expected", [
    ("twintig derde", [("twintig derde", "20/3", "fraction")]),
    ("honderd derde van dat bedrag", [("honderd derde", "100/3", "fraction")]),
    ("Dat is vijftig negende.", [("vijftig negende", "50/9", "fraction")]),
    ("tweehonderd zevende", [("tweehonderd zevende", "200/7", "fraction")]),
    ("twee derde", [("twee derde", "2/3", "fraction")]),
    ("de twee derde meerderheid", [("twee derde", "2/3", "fraction")]),
    ("negen zeventiende", [("negen zeventiende", "9/17", "fraction")]),
    ("zeven dertigste", [("zeven dertigste", "7/30", "fraction")]),
    ("drie en vijf twaalfde", [("drie en vijf twaalfde", "41/12", "fraction")]),
])
def test_a_count_apart_names_the_parts(text, expected):
    assert read(text) == expected


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="https://github.com/TigreGotico/numtag/issues/1054")
def test_a_part_word_above_a_hundred():
    """The example of e-ANS 7.3 for 5/103."""
    assert read("vijf honderdenderde") == [("vijf honderdenderde", "5/103", "fraction")]


@pytest.mark.parametrize("text, expected", [
    ("op de honderdentiende verdieping", [("honderdentiende", "110", "ordinal")]),
    ("zijn vijfentachtigste verjaardag", [("vijfentachtigste", "85", "ordinal")]),
    ("de drieëntwintigste dag", [("drieëntwintigste", "23", "ordinal")]),
    ("duizend en tiende", [("duizend en tiende", "1010", "ordinal")]),
    ("de duizend derde bezoeker", [("duizend derde", "1003", "ordinal")]),
    ("de honderd derde dag", [("honderd derde", "103", "ordinal")]),
    ("de vijftiende eeuw", [("vijftiende", "15", "ordinal")]),
    ("de twaalfde plaats", [("twaalfde", "12", "ordinal")]),
    ("een vijftigste verjaardag", [("een", "1", "cardinal"), ("vijftigste", "50", "ordinal")]),
    ("voor een elfde keer", [("een", "1", "cardinal"), ("elfde", "11", "ordinal")]),
    ("twintig eerste prijzen", [("twintig eerste", "21", "ordinal")]),
])
def test_an_ordinal_stays(text, expected):
    assert read(text) == expected

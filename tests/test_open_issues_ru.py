"""Strict xfails for open issues that have no test yet. Each expected value is typed by hand from the issue."""
from numtag import tag_numbers, spell
from numtag.writer import SpokenForm


def values(text, lang):
    return [m.value for m in tag_numbers(text, lang)]



def test_feminine_count_with_genitive_ordinal_is_a_fraction():
    # three thousandths = 3/1000
    assert values("три тысячных", "ru") == ["0.003"]


def test_ten_thirds_before_a_noun_is_a_fraction():
    # 13 is «тринадцатый», so «десять третьих» is no ordinal
    assert values("десять третьих выборов", "ru") == ["10/3"]

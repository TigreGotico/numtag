"""Strict xfails for open issues that have no test yet. Each expected value is typed by hand from the issue."""
import pytest

from numtag import tag_numbers


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#680: it: 'mezzi' after a count is no fraction")
def test_tre_mezzi_is_three_halves():
    # 3/2 = 1.5
    assert [(m.text, m.value) for m in tag_numbers("tre mezzi", "it")] == [("tre mezzi", "1.5")]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#681: it: 'millesimo primo' reads 1000th and 1st")
def test_millesimo_primo_is_the_1001st():
    # 1000 + 1
    assert [(m.text, m.value, m.kind.value) for m in tag_numbers("millesimo primo", "it")] \
        == [("millesimo primo", "1001", "ordinal")]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#687: it: 'un' and an ordinal before 'di' read no fraction")
@pytest.mark.parametrize("text, expected", [
    ("un undicesimo della somma", [("un undicesimo", "1/11")]),  # 1/11
    ("un ventunesimo del totale", [("un ventunesimo", "1/21")]),  # 1/21
])
def test_un_and_an_ordinal_before_di_is_one_part(text, expected):
    assert [(m.text, m.value) for m in tag_numbers(text, "it")] == expected


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#688: it: 'un centunesimo' reads the ordinal 101")
def test_un_centunesimo_is_one_part():
    # 1/101
    assert [(m.text, m.value) for m in tag_numbers("un centunesimo", "it")] == [("un centunesimo", "1/101")]

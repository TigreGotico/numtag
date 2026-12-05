"""Strict xfails for open issues that have no test yet. Each expected value is typed by hand from the issue."""
import pytest

from numtag import tag_numbers


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#it-fraction-1: it: 'mezzi' after a count is no fraction")
def test_tre_mezzi_is_three_halves():
    # 3/2 = 1.5
    assert [(m.text, m.value) for m in tag_numbers("tre mezzi", "it")] == [("tre mezzi", "1.5")]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#it-fraction-2: it: 'millesimo primo' reads 1000th and 1st")
def test_millesimo_primo_is_the_1001st():
    # 1000 + 1
    assert [(m.text, m.value, m.kind.value) for m in tag_numbers("millesimo primo", "it")] \
        == [("millesimo primo", "1001", "ordinal")]

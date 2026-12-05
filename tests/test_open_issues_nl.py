"""Strict xfails for open issues that have no test yet. Each expected value is typed by hand from the issue."""
import pytest

from numtag import tag_numbers


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#683: nl: 'halve' after a count is no fraction")
def test_drie_halve_is_three_halves():
    # 3/2 = 1.5
    assert [(m.text, m.value) for m in tag_numbers("drie halve", "nl")] == [("drie halve", "1.5")]


@pytest.mark.xfail(strict=True, raises=AssertionError,
                   reason="#684: nl: a count before 'honderdste' or 'duizendste' reads one ordinal")
@pytest.mark.parametrize("text, value", [("drie honderdste", "0.03"), ("drie duizendste", "0.003")])
def test_a_count_before_a_scale_ordinal_spaced_is_parts(text, value):
    # 3/100 = 0.03, 3/1000 = 0.003
    assert [(m.text, m.value) for m in tag_numbers(text, "nl")] == [(text, value)]


@pytest.mark.xfail(strict=True, raises=AssertionError,
                   reason="#nl-fraction-3: nl: 'derden', 'vierden', 'tienden' have another sense and are not read")
@pytest.mark.parametrize("text, value", [("twee derden", "2/3"), ("drie vierden", "0.75"), ("drie tienden", "0.3")])
def test_a_count_and_a_plural_with_another_sense(text, value):
    # 2/3, 3/4 = 0.75, 3/10 = 0.3
    assert [(m.text, m.value) for m in tag_numbers(text, "nl")] == [(text, value)]

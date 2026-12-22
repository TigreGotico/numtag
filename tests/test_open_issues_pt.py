"""Strict xfails for open issues that have no test yet. Each expected value is typed by hand from the issue."""
import pytest

from numtag import tag_numbers, spell
from numtag.writer import SpokenForm


def values(text, lang):
    return [m.value for m in tag_numbers(text, lang)]



@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#137: pt, es, it, nl: a plural part word after a decimal reads as an ordinal ('2,5 centésimas')")
def test_plural_part_word_after_a_decimal_is_not_an_ordinal():
    # 2 + 5/100 is read as 2.5 hundredths = 0.025
    assert values("2 vírgula 5 centésimas", "pt-PT") == ["0.025"]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#460: part-noun fractions in pt-PT, format version for word lists, तीन पाव")
def test_ordinal_before_a_part_noun_stays_an_ordinal():
    # segunda = 2nd
    assert [(m.value, m.kind.name) for m in tag_numbers("a segunda parte do filme", "pt-PT")] == [("2", "ORDINAL")]

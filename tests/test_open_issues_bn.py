"""Strict xfails for open issues that have no test yet. Each expected value is typed by hand from the issue."""
import pytest

from numtag import tag_numbers, spell
from numtag.writer import SpokenForm


def values(text, lang):
    return [m.value for m in tag_numbers(text, lang)]



@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#453: bn writer: offer দুশো / দু শ as variants for 200")
def test_two_hundred_has_the_bengali_variants():
    texts = [s.text for s in spell("200", "bn")]
    assert "দুশো" in texts
    assert "দু শ" in texts


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#534: bn: negative sign lost on read-back; 400001/4 spelled as two numbers")
def test_negative_fraction_keeps_its_sign_on_read_back():
    # -13/4 = -3.25
    assert values(spell("-13/4", "bn")[0].text, "bn") == ["-3.25"]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#534: bn: negative sign lost on read-back; 400001/4 spelled as two numbers")
def test_fraction_above_one_reads_back_as_one_value():
    # 400001/4 = 100000.25
    assert values(spell("400001/4", "bn")[0].text, "bn") == ["100000.25"]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#550: bn: spelling variants ঊন-, চোদ্দ, তিপ্পান্ন, আটাশ, দেড়শো not read or written; লক্ষ করা reads 100000; লক্ষতম")
@pytest.mark.parametrize("word, value", [
    ("ঊনসত্তর", "69"),
    ("চোদ্দ", "14"),
    ("আটাশ", "28"),
    ("তিপ্পান্ন", "53"),
    ("দেড়শো", "150"),
])
def test_attested_spelling_reads_its_value(word, value):
    assert values(word, "bn") == [value]

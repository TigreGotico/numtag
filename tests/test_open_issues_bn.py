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
def test_fraction_above_one_is_spelled_as_one_value():
    # «চার লাখ এক-চতুর্থাংশ» is 400000 and a quarter; 400001/4 = 100000.25
    spellings = [s.text for s in spell("400001/4", "bn")]
    assert "চার লাখ এক-চতুর্থাংশ" not in spellings
    assert [values(text, "bn") for text in spellings] == [["100000.25"]] * len(spellings)


@pytest.mark.parametrize("word, value", [
    ("ঊনসত্তর", "69"),
    pytest.param("চোদ্দ", "14", marks=pytest.mark.xfail(strict=True, raises=AssertionError, reason="#550: bn: spelling variant চোদ্দ not read")),
    ("আটাশ", "28"),
    ("তিপ্পান্ন", "53"),
    ("দেড়শো", "150"),
])
def test_attested_spelling_reads_its_value(word, value):
    assert values(word, "bn") == [value]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#673: bn: সাড়ে before a one-word hundred is dropped")
@pytest.mark.parametrize("text, value", [
    # 200 + 50, 300 + 50, 1800 + 50
    ("সাড়ে দুইশো", "250"),
    ("সাড়ে তিনশো", "350"),
    ("সাড়ে আঠারোশো", "1850"),
])
def test_a_half_word_before_a_one_word_hundred_adds_a_half_of_the_hundred(text, value):
    assert values(text, "bn") == [value]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#534: bn: the minus word «ঋণ» is lost")
def test_rin_ek_is_minus_one():
    # spell("-1", "bn") gives «ঋণ এক»
    assert values("ঋণ এক", "bn") == ["-1"]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#925: bn: «একটা» and «একটি» as «a» read 1 at 1.0")
@pytest.mark.parametrize("text", ["একটা বই", "একটি বই"])
def test_ekta_before_a_noun_is_weak(text):
    # Thompson 2012: "ekti gan a song"
    assert [m.confidence < 0.5 for m in tag_numbers(text, "bn")] == [True]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#926: bn: a suffix on the last «ভাগ» stops the fraction")
def test_a_suffix_on_the_last_bhag_keeps_the_fraction():
    # Bangla Academy, entry তেভাগা: "তিন ভাগের এক ভাগ" is 1/3
    assert values("তিন ভাগের এক ভাগই", "bn") == ["1/3"]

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


@pytest.mark.parametrize("word, value", [
    ("ঊনসত্তর", "69"),
    ("চোদ্দ", "14"),
    ("আটাশ", "28"),
    ("তিপ্পান্ন", "53"),
    ("দেড়শো", "150"),
])
def test_attested_spelling_reads_its_value(word, value):
    assert values(word, "bn") == [value]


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


# 200 - 50 + ... : পৌনে takes a quarter of a hundred, সওয়া adds one
@pytest.mark.parametrize("text, value", [("পৌনে দুশো", "175"), ("সওয়া তিনশো", "325"), ("সাড়ে তিন হাজার", "3500")])
def test_a_quarter_word_before_a_one_word_hundred(text, value):
    assert values(text, "bn") == [value]


@pytest.mark.parametrize("word, value", [("আটাশি", "88"), ("চোদ্দটি", "14")])
def test_more_attested_spellings(word, value):
    assert values(word, "bn") == [value]


def test_lokkho_the_verb_is_no_number():
    assert values("আমি এটা লক্ষ করা শুরু করলাম", "bn") == []
    assert values("দুই লক্ষ টাকা", "bn") == ["200000"]


@pytest.mark.parametrize("text, value", [("একটা বই", "1"), ("একটি বই", "1"), ("রূপের ছটা", "6")])
def test_indefinite_noun_and_glow_are_weak(text, value):
    assert [(m.value, m.confidence) for m in tag_numbers(text, "bn")] == [(value, 0.4)]


@pytest.mark.parametrize("text, value", [("একটা বাজে", "1"), ("রাত একটা", "1"), ("একটি দিন", "1"), ("একটা করে", "1"),
                                         ("ছটা আপেল", "6"), ("ছটা বাজে", "6"), ("সকাল ছটা", "6")])
def test_a_count_cue_gives_the_full_confidence(text, value):
    assert [(m.value, m.confidence) for m in tag_numbers(text, "bn")] == [(value, 1.0)]


@pytest.mark.parametrize("suffixed", ["ভাগই", "ভাগে", "ভাগেই"])
def test_a_suffix_on_the_last_part_word_keeps_the_fraction(suffixed):
    assert values(f"তিন ভাগের এক {suffixed}", "bn") == ["1/3"]


def texts(value, form="cardinal"):
    return [s.text for s in spell(value, "bn", form=form)]


@pytest.mark.parametrize("value, first, later", [("30", "ত্রিশ", "তিরিশ"), ("31", "একত্রিশ", None)])
def test_thirty_is_trish_first(value, first, later):
    assert texts(value)[0] == first
    assert later is None or later in texts(value)


@pytest.mark.parametrize("value, first", [("20", "বিশতম"), ("120", "একশো বিশতম")])
def test_ordinal_of_twenty_follows_the_cardinal(value, first):
    assert texts(value, "ordinal")[0] == first
    assert first.replace("বিশতম", "কুড়িতম") in texts(value, "ordinal")


def test_the_lokkho_ordinal_is_offered():
    assert "এক লক্ষতম" in texts("100000", "ordinal")


@pytest.mark.parametrize("text", ["সন্ধ্যায় ছটা দেখলাম", "ভোরে ছটা দেখা যায়"])
def test_a_locative_time_of_day_leaves_the_glow_sense_weak(text):
    assert [(m.value, m.confidence) for m in tag_numbers(text, "bn")] == [("6", 0.4)]

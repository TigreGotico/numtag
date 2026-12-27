"""The part word of a fraction follows the scale, in the writer and in the reader.

Expected words: in the short scale 10^9 is "billion" and 10^12 "trillion"; in the long scale 10^12 is "billion" and
10^18 "trillion" (Oxford Advanced Learner's Dictionary, "billion": "one million million", old-fashioned British).
Estonian "biljon" is dated for 10^12 (EKI ühendsõnastik, "biljon"). Portuguese "bilionésimo": one of a "bilião" of
parts (Priberam), and "bilião" is 10^12 in Portugal and 10^9 in Brazil.
"""
import pytest

from numtag import tag_numbers, spell
from numtag.writer import UnsupportedFormError

BILLION, TRILLION = 10 ** 9, 10 ** 12
ROWS = [
    ("en", "short", f"1/{BILLION}", "one billionth"),
    ("en", "short", f"1/{TRILLION}", "one trillionth"),
    ("en", "long", f"1/{TRILLION}", "one billionth"),
    ("en", "long", f"3/{TRILLION}", "three billionths"),
    ("en", "long", f"1/{10 ** 18}", "one trillionth"),
    ("en-US", "long", f"3/{TRILLION}", "three billionths"),
    ("et", "short", f"1/{TRILLION}", "üks triljondik"),
    ("et", "long", f"1/{TRILLION}", "üks biljondik"),
    ("et", "long", f"3/{TRILLION}", "kolm biljondikku"),
    ("et", "long", f"1/{BILLION}", "üks miljardik"),
    ("pt-PT", "long", f"1/{TRILLION}", "um bilionésimo"),
    ("pt-PT", "short", f"3/{BILLION}", "três bilionésimos"),
    ("pt-BR", "short", f"1/{BILLION}", "um bilionésimo"),
    ("pt-BR", "short", f"1/{TRILLION}", "um trilionésimo"),
    ("pt-BR", "long", f"1/{TRILLION}", "um bilionésimo"),
    ("pt-BR", "short", f"5/{10 ** 15}", "cinco quatrilionésimos"),
]


def fraction(value):
    top, bottom = value.split("/")
    return "0." + top.rjust(len(bottom) - 1, "0")


@pytest.mark.parametrize("lang, scale, value, text", ROWS)
def test_the_writer_and_the_reader_take_the_same_scale(lang, scale, value, text):
    assert spell(value, lang, scale=scale)[0].text == text
    assert [(m.text, m.value) for m in tag_numbers(text, lang, scale=scale)] == [(text, fraction(value))]


@pytest.mark.parametrize("lang", ("en", "en-US", "et", "pt-PT", "pt-BR"))
@pytest.mark.parametrize("value", ("1/3", "7/10", "2/100", "1/1000", "3/1000000"))
def test_a_part_below_a_billion_has_the_same_words_in_both_scales(lang, value):
    assert spell(value, lang, scale="short") == spell(value, lang, scale="long") == spell(value, lang)


def test_a_part_with_no_word_in_the_long_scale_is_refused():
    with pytest.raises(UnsupportedFormError):
        spell(f"1/{10 ** 15}", "et", scale="long")


@pytest.mark.parametrize("word, short, long", [("biljondik", 9, 12), ("triljondik", 12, 18), ("kvadriljondik", 15, 24)])
def test_an_estonian_part_word_with_no_count_follows_the_scale(word, short, long):
    for scale, zeros in (("short", short), ("long", long)):
        mention, = tag_numbers(word, "et", scale=scale)
        assert (mention.value, mention.number_scale) == (fraction(f"1/{10 ** zeros}"), scale)

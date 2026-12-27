"""The digit zero counts a scale word: "0 million people" is 0."""
import pytest

from numtag import numbers_to_digits, tag_numbers


def values(text, lang):
    return [str(m.value) for m in tag_numbers(text, lang) if m.confidence == 1.0]


@pytest.mark.parametrize("text, lang, found", [
    ("0兆円", "ja", ["0"]), ("0億円", "ja", ["0"]), ("0万円", "ja", ["0"]), ("0兆元", "zh", ["0"]), ("0億元", "zh", ["0"]),
    ("0만원", "ko", ["0"]), ("0억원", "ko", ["0"]), ("0조원", "ko", ["0"]),
    ("0 million people", "en", ["0"]), ("0.0 million", "en", ["0"]), ("$0m", "en", ["0"]), ("0 Mio. Euro", "de", ["0"]),
    ("0 millones de euros", "es", ["0"]), ("0 mil euros", "es", ["0"]), ("0 тысяч", "ru", ["0"]),
    ("0.5兆円", "ja", ["500000000000"]), ("0.5 million", "en", ["500000"]), ("0 million 500 thousand", "en", ["500000"]),
])
def test_the_digit_zero_counts_a_scale_word(text, lang, found):
    assert values(text, lang) == found


# a clock time, a score, a group of digits, and Korean words that start with the syllables for zero
@pytest.mark.parametrize("text, lang, found", [
    ("A las 20:00 mil personas", "es", ["20", "1000"]), ("à 20:00 mille personnes", "fr", ["20", "1000"]),
    ("alle 20:00 mille persone", "it", ["20", "1000"]), ("um 20:00 tausend Menschen", "de", ["20", "1000"]),
    ("20:00万人参加", "zh", ["20", "10000"]), ("10:00億円", "ja", ["10", "100000000"]), ("At 10:00 millions of people watched", "en", ["10"]),
    ("25 000 million euros", "en", ["25000000000"]), ("EUR 10 000 million", "en", ["10000000000"]), ("3-0 mil personas", "es", ["3", "1000"]),
    ("국회의원 공천", "ko", []), ("한미 공조", "ko", []), ("영조 대왕", "ko", []), ("영천 시장에서", "ko", []), ("어른을 공경", "ko", []),
    ("공만 있으면 된다", "ko", []), ("영만 씨", "ko", []), ("영만이 형", "ko", []),
])
def test_other_zeros_count_nothing(text, lang, found):
    assert values(text, lang) == found


def test_the_text_of_a_clock_time_stays():
    assert numbers_to_digits("A las 20:00 mil personas", "es") == "A las 20:00 1000 personas"

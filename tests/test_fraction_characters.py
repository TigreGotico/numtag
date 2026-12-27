"""A Unicode fraction character ("½") is a fraction in digits, with or without a whole number before it."""
import unicodedata

import pytest

from numtag import Form, Kind, Role, numbers_to_digits, tag_numbers, tagger
from numtag.tokenize import FRACTION_CHARACTERS


def values(text, lang="en"):
    return [(m.text, m.value) for m in tag_numbers(text, lang)]


def test_each_character_has_the_value_that_unicode_gives():
    # U+00BC-BE and U+2150-215E, without the numerator alone (U+215F) and zero thirds (U+2189)
    assert "".join(FRACTION_CHARACTERS) == "¼½¾⅐⅑⅒⅓⅔⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞"
    for char, (top, bottom) in FRACTION_CHARACTERS.items():
        assert int(top) / int(bottom) == pytest.approx(unicodedata.numeric(char))
        assert [m.kind for m in tag_numbers(char, "en")] == [Kind.FRACTION]


@pytest.mark.parametrize("text, lang, found", [
    ("Add 2½ cups of milk.", "en", [("2½", "2.5")]), ("Add ½ cup of oil.", "en", [("½", "0.5")]),
    ("Il faut 1½ tasse de lait.", "fr", [("1½", "1.5")]), ("Mix 1 ¾ cups and ⅔ cup.", "en", [("1 ¾", "1.75"), ("⅔", "2/3")]),
    ("It took 5 ½ hours.", "en", [("5 ½", "5.5")]), ("2 ½ kg", "en", [("2 ½", "2.5")]), ("2½kg", "en", [("2½", "2.5")]),
    ("½cup", "en", [("½", "0.5")]), ("a ½-inch pipe", "en", [("½", "0.5")]), ("1½-2 hours", "en", [("1½", "1.5"), ("2", "2")]),
    ("a 3½-year-old", "en", [("3½", "3.5")]), ("Kasparov won 7½–4½.", "en", [("7½", "7.5"), ("4½", "4.5")]),
    ("1½-two hours", "en", [("1½", "1.5"), ("two", "2")]), ("5-½ inch", "en", [("5", "5"), ("½", "0.5")]),
    ("Rates rose 2½%.", "en", [("2½", "2.5")]), ("It cost £1½.", "en", [("1½", "1.5")]), ("at ½ past 3", "en", [("½", "0.5"), ("3", "3")]),
    ("every 1½ days", "en", [("1½", "1.5")]), ("10 ½ price tickets", "en", [("10 ½", "10.5")]), ("two ½", "en", [("two ½", "2.5")]),
    # the group mark of the language, and a space as the group mark
    ("1,500½", "en", [("1,500½", "1500.5")]), ("1.500 ½", "pt-PT", [("1.500 ½", "1500.5")]), ("12 345 ½", "sv", [("12 345 ½", "12345.5")]),
    ("12 345½", "fr", [("12 345½", "12345.5")]),
    # the digits of the script
    ("२½ किलो", "hi", [("२½", "2.5")]), ("২½ কেজি", "bn", [("২½", "2.5")]), ("٢½ كيلو", "ar", [("٢½", "2.5")]), ("۲½ کیلو", "fa", [("۲½", "2.5")]),
    # no spaces between the words
    ("大さじ1½", "ja", [("1½", "1.5")]), ("约½杯", "zh", [("½", "0.5")]), ("2½컵", "ko", [("2½", "2.5")]),
])
def test_a_fraction_character_in_a_sentence(text, lang, found):
    assert values(text, lang) == found


@pytest.mark.parametrize("text, lang, found", [
    ("-½", "en", [("-½", "-0.5")]), ("-2½", "en", [("-2½", "-2.5")]), ("minus 2½", "en", [("minus 2½", "-2.5")]),
    ("minus ½ degree", "en", [("minus ½", "-0.5")]), ("menos ½ grau", "pt-PT", [("menos ½", "-0.5")]),
    ("minus 1/2 degree", "en", [("minus 1/2", "-0.5")]), ("minus 1/2 million", "en", [("minus 1/2 million", "-500000")]),
    ("minus -½", "en", [("-½", "-0.5")]),
    # a subtraction, and "at least"
    ("five minus ½", "en", [("five", "5"), ("½", "0.5")]), ("2½ minus ½", "en", [("2½", "2.5"), ("½", "0.5")]),
    ("2½ minus 1", "en", [("2½", "2.5"), ("1", "1")]), ("2½ menos ½", "pt-PT", [("2½", "2.5"), ("½", "0.5")]),
    ("pelo menos ½ litro", "pt-PT", [("½", "0.5")]),
])
def test_a_sign_or_a_minus_word_covers_the_fraction(text, lang, found):
    assert values(text, lang) == found


@pytest.mark.parametrize("text, lang, found", [
    ("2½ million people", "en", [("2½ million", "2500000")]), ("½ million", "en", [("½ million", "500000")]),
    ("$2½bn", "en", [("2½bn", "2500000000")]), ("£½m", "en", [("½m", "500000")]), ("£2½m", "en", [("2½m", "2500000")]),
    ("2½ Mio. Euro", "de", [("2½ Mio.", "2500000")]), ("1½ million d'euros", "fr", [("1½ million", "1500000")]),
    ("½億円", "ja", [("½億", "50000000")]),
    ("½ mil personas", "es", [("½ mil", "500")]), ("2½万人", "ja", [("2½万", "25000")]), ("½ लाख", "hi", [("½ लाख", "50000")]), ("2½ लाख", "hi", [("2½ लाख", "250000")]),
    ("2½万円", "ja", [("2½万", "25000")]), ("2½ Tausend", "de", [("2½ Tausend", "2500")]),
    ("2½ mil millones", "es", [("2½ mil millones", "2500000000")]),
    # metres, and a thousand that starts a longer number
    ("2½m", "en", [("2½", "2.5")]), ("½ mil doscientos", "es", [("½", "0.5"), ("mil doscientos", "1200")]),
    # a million has a count, so the words after it are a number of their own
    ("½ миллиона два раза", "ru", [("½ миллиона", "500000"), ("два", "2")]), ("2½ miliona dwa lata temu", "pl", [("2½ miliona", "2500000"), ("dwa", "2")]),
    ("2½ milyon bir yılda", "tr", [("2½ milyon", "2500000"), ("bir", "1")]), ("2½亿一年", "zh", [("2½亿", "250000000"), ("一", "1")]),
    ("½億五千万円", "ja", [("½億", "50000000"), ("五千万", "50000000")]), ("½ миллиона 2 1/2 часа", "ru", [("½ миллиона", "500000"), ("2 1/2", "2.5")]),
    ("½ миллиона 3/4 часа", "ru", [("½ миллиона", "500000"), ("3/4", "0.75")]),
])
def test_a_scale_word_after_it(text, lang, found):
    assert values(text, lang) == found


@pytest.mark.parametrize("text, found", [
    # a code, a chain and a second character
    ("n½", []), ("one½", []), ("mp3½", []), ("½5", []), ("½½", []), ("3.5½", [("3.5", "3.5")]), ("½/2", [("2", "2")]), ("1/2½", [("1/2", "0.5")]),
    # the other characters with a value
    ("m²", []), ("2²", [("2", "2")]), ("①", []), ("⅟5", []), ("↉", []), ("Ⅳ", [("Ⅳ", "4")]),
])
def test_what_gives_no_fraction(text, found):
    assert values(text) == found


def test_a_year_is_no_whole_part_unless_it_touches_the_character():
    assert values("In 2023 ½ of adults") == [("2023", "2023"), ("½", "0.5")]
    assert values("2023½") == [("2023½", "2023.5")]


@pytest.mark.parametrize("text, lang, found", [
    ("1⁄2 cup", "en", [("1⁄2", "0.5")]), ("2 1⁄2 cups", "en", [("2 1⁄2", "2.5")]), ("5 1⁄2", "sv", [("5 1⁄2", "5.5")]),
    # NFKC writes "2½" as "21⁄2" and "1¹⁄₆₄" as "11⁄64": the whole number is not known
    ("21⁄2 cups", "en", [("21", "21"), ("2", "2")]), ("11⁄64", "en", [("11", "11"), ("64", "64")]),
])
def test_the_fraction_slash(text, lang, found):
    assert values(text, lang) == found


@pytest.mark.parametrize("fraction", ["1/2 cup ", "½ cup ", "2½ cups ", "minus ½ cup ", "minus 1/2 cup "])
def test_the_work_grows_with_the_length_of_the_text(fraction, monkeypatch):
    read = []

    def counted(tokens, lexicon, runs=tagger._runs):
        read.append(len(tokens))
        return runs(tokens, lexicon)
    monkeypatch.setattr(tagger, "_runs", counted)
    work = []
    for count in (10, 100):
        read.clear()
        assert len(tag_numbers(fraction * count, "en")) == count
        work.append(sum(read))
    assert work[1] <= 11 * work[0]


def test_the_mention_holds_the_characters_as_written():
    text = "Mix −2½ and 1 ¾ cups"
    first, second = tag_numbers(text, "en")
    assert (first.char_span, first.text, first.value) == ((4, 7), "−2½", "-2.5")
    assert (second.char_span, second.kind, second.form, second.confidence) == ((12, 15), Kind.FRACTION, Form.DIGITS, 1.0)
    assert [(p.role, p.text, p.value) for p in second.parts] == [(Role.COUNT, "1", "1"), (Role.COUNT, "¾", "0.75")]
    assert all(text[p.char_span[0]:p.char_span[1]] == p.text for m in (first, second) for p in m.parts)


def test_numbers_to_digits_keeps_the_characters():
    assert numbers_to_digits("Add two cups, ½ cup and 2½ spoons.", "en") == "Add 2 cups, ½ cup and 2½ spoons."
    assert numbers_to_digits("२½ किलो", "hi") == "२½ किलो"
    assert numbers_to_digits("٢½ كيلو", "ar") == "2½ كيلو"

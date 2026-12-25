"""Luxembourgish grammar rules. Each expected value is worked out by hand; sources are in numtag/lexicon/lb.json."""
import pytest

from numtag import UnsupportedFormError, numbers_to_digits, spell
from helpers import read, sure

C, O, F, D = "cardinal", "ordinal", "fraction", "decimal"

# D'Lëtzebuerger Orthografie (2019), § 4.3.4.8, and the entries of the dictionary LOD
UNITS = "null eent zwee dräi véier fënnef sechs siwen aacht néng zéng eelef zwielef dräizéng véierzéng fofzéng siechzéng " \
        "siwwenzéng uechtzéng nonzéng".split()
TENS = {20: "zwanzeg", 30: "drësseg", 40: "véierzeg", 50: "fofzeg", 60: "sechzeg", 70: "siwwenzeg", 80: "achtzeg", 90: "nonzeg"}
#: the ordinals of LOD with the digits of their entries, in the masculine form
ORDINALS = {1: "éischten", 2: "zweeten", 3: "drëtten", 4: "véierten", 5: "fënneften", 6: "sechsten", 7: "siwenten", 8: "aachten",
            9: "néngten", 10: "zéngten", 11: "eeleften", 12: "zwieleften", 13: "dräizéngten", 19: "nonzéngten", 20: "zwanzegsten",
            21: "eenanzwanzegsten", 56: "sechsafofzegsten", 80: "achtzegsten", 100: "honnertsten", 1000: "dausendsten"}


def words(number: int) -> str:
    """The words of 0 to 99: the unit, "an" before z, d, a, n and u and "a" before v, f and s, then the ten."""
    if number < 20:
        return UNITS[number]
    ten, unit = number // 10 * 10, number % 10
    if not unit:
        return TENS[ten]
    return ("een" if unit == 1 else UNITS[unit]) + ("a" if TENS[ten][0] in "vfs" else "an") + TENS[ten]


def lb(text: str) -> list[tuple[str, str, str]]:
    return read(text, "lb")


def one(value: str, **options) -> str:
    return spell(value, "lb", first=True, **options)[0].text


@pytest.mark.parametrize("number", range(100))
def test_spell_and_the_reader_count_from_0_to_99(number):
    assert one(str(number)) == words(number)
    assert lb(words(number)) == [(words(number), str(number), C)]


# § 6.1.1: the n stays before a vowel, d, h, n, t and z, and at the end
WRITTEN = [
    ("100", "honnert"), ("101", "honnerteent"), ("200", "zweehonnert"), ("366", "dräihonnertsechsasechzeg"),
    ("700", "siwenhonnert"), ("1000", "dausend"), ("2026", "zweedausendsechsanzwanzeg"), ("100000", "honnertdausend"),
    ("101000", "honnerteentdausend"), ("21000", "eenanzwanzegdausend"),
    ("1000000", "eng Millioun"), ("1000005", "eng Millioun fënnef"),
    ("2000000", "zwou Milliounen"), ("2000002", "zwou Milliounen zwee"), ("2000004", "zwou Millioune véier"),
    ("2000100", "zwou Milliounen honnert"), ("2000200", "zwou Milliounen zweehonnert"), ("2000041", "zwou Milliounen eenavéierzeg"),
    ("2000040", "zwou Millioune véierzeg"), ("2005000", "zwou Millioune fënnefdausend"),
    ("7000000", "siwe Milliounen"), ("8000000", "aacht Milliounen"), ("17000000", "siwwenzéng Milliounen"),
    ("2000000000", "zwou Milliarden"), ("3005000000", "dräi Milliarde fënnef Milliounen"), ("7" + "0" * 18, "siwen Trilliounen"),
]


@pytest.mark.parametrize("value, text", WRITTEN)
def test_the_n_rule_of_a_larger_number(value, text):
    assert one(value) == text
    assert lb(text) == [(text, value, C)]


@pytest.mark.parametrize("number, text", ORDINALS.items())
def test_ordinals(number, text):
    assert one(str(number), form="ordinal") == text
    assert lb(text) == [(text, str(number), O)]


@pytest.mark.parametrize("value, text", [
    ("1000000", "milliounsten"), ("10000000", "zéngmilliounsten"), ("3000000000", "dräimilliardsten"), ("1000000000000", "billiounsten")])
def test_the_ordinal_of_a_scale_word_is_one_word(value, text):
    assert one(value, form="ordinal") == text
    assert lb(text) == [(text, value, O)]


@pytest.mark.parametrize("gender, case, one_, two, second", [
    ("masculine", "nominative", "een", "zwee", "zweeten"), ("feminine", "nominative", "eng", "zwou", "zweet"),
    ("neuter", "nominative", "een", "zwee", "zweet"), ("masculine", "dative", "engem", "zwee", "zweeten"),
    ("feminine", "dative", "enger", "zwou", "zweeter"), ("neuter", "dative", "engem", "zwee", "zweeten")])
def test_gender_and_case(gender, case, one_, two, second):
    agreement = {"gender": gender, "case": case}
    assert [one("1", **agreement), one("2", **agreement), one("2", form="ordinal", **agreement)] == [one_, two, second]


@pytest.mark.parametrize("value, text, kind", [
    ("7.25", "siwe Komma zwee fënnef", D), ("0.5", "null Komma fënnef", D), ("-3", "minus dräi", C),
    ("1/2", "een halleft", F), ("3/2", "annerhallef", F), ("5/2", "zwee an en halleft", F), ("1/4", "ee Véierel", F),
    ("4/5", "véier Fënneftel", F), ("7/8", "siwen Aachtel", F), ("7/10", "siwen Zéngtel", F), ("7/4", "siwe Véierel", F),
    ("1/100", "een Honnertstel", F), ("7/2", "dräi an en halleft", F), ("201/2", "honnert an en halleft", F),
    ("2000000.5", "zwou Millioune Komma fënnef", D), ("1000000.5", "eng Millioun Komma fënnef", D),
    ("2000002.5", "zwou Milliounen zwee Komma fënnef", D)])
def test_decimals_and_fractions(value, text, kind):
    decimal = {"1/2": "0.5", "3/2": "1.5", "5/2": "2.5", "1/4": "0.25", "4/5": "0.8", "7/8": "0.875", "7/10": "0.7", "7/4": "1.75",
               "1/100": "0.01", "7/2": "3.5", "201/2": "100.5"}
    assert one(value) == text
    assert lb(text) == [(text, decimal.get(value, value), kind)]


def test_a_year_from_1100_to_1999_counts_the_hundreds():
    assert [one(year, form="year") for year in ("1984", "1900", "1066", "2026")] == [
        "nonzénghonnertvéieranachtzeg", "nonzénghonnert", "dausendsechsasechzeg", "zweedausendsechsanzwanzeg"]
    assert lb("nonzénghonnertvéieranachtzeg") == [("nonzénghonnertvéieranachtzeg", "1984", C)]


# The dictionary and the orthography give each of these spellings beside the usual one.
@pytest.mark.parametrize("text, value, kind", [
    ("siechzeg", "60", C), ("eenasiechzeg", "61", C), ("uechtzeg", "80", C), ("eenanuechtzeg", "81", C), ("zing", "10", C),
    ("ning", "9", C), ("fofzing", "15", C), ("fofzinghonnert", "1500", C), ("uechtzegsten", "80", O), ("siwe", "7", C), ("zwéin", "2", C)])
def test_a_second_spelling_reads(text, value, kind):
    assert lb(text) == [(text, value, kind)]


def test_two_numbers_with_a_joiner_stay_two():
    assert lb("zwee an zwanzeg") == [("zwee", "2", C), ("zwanzeg", "20", C)]


def test_a_volume_reads_in_digits_and_in_words():
    assert lb("Volume 50") == [("50", "50", C)]
    assert numbers_to_digits("Volume op fofzeg", "lb") == "Volume op 50"


def test_the_article_and_the_pronoun_are_a_weak_one():
    assert sure("ech hunn eng Schwëster", "lb") == [("eng", "1", 0.3)]
    assert sure("ab elo kann ee sech umellen", "lb") == [("ee", "1", 0.3)]
    assert sure("ech hätt gär en Ee", "lb") == [("Ee", "1", 0.4)]  # an egg
    assert sure("Kann een aacht Deeg waarden?", "lb") == [("een", "1", 0.4), ("aacht", "8", 1.0)]  # can one wait
    assert lb("fréier war a villen Dierfer e Mëller") == []


def test_eischter_after_a_determiner_is_the_ordinal_and_else_may_be_the_adverb():
    assert sure("an der éischter Rei", "lb") == [("éischter", "1", 1.0)]
    assert sure("net éischter", "lb") == [("éischter", "1", 0.4)]


@pytest.mark.parametrize("text", [
    "e puer dausend Euro", "e puer honnert Milliounen Euro", "zeg Romaner", "Dosende vu Leit", "Milliarde Stären",
    "an deem Véierel wunne vill Leit", "dräimol", "honnertmol"])
def test_an_amount_with_no_exact_value_and_a_word_that_holds_a_number_read_nothing(text):
    assert lb(text) == []


def test_the_half_before_an_hour_is_no_number():
    assert lb("et ass hallwer dräi") == [("dräi", "3", C)]
    assert lb("eng hallef Dosen Eeër") == [("eng hallef Dosen", "6", C)]


def test_a_period_after_a_day_or_a_century_makes_an_ordinal():
    assert lb("den 1. Mäerz") == [("1", "1", O)]
    assert lb("am 19. Joerhonnert") == [("19", "19", O)]


@pytest.mark.parametrize("text, value", [
    ("eent", "1"), ("eenanzwanzeg", "21"), ("honnerteent", "101"), ("honnerteen", "101"), ("zweehonnerteng", "201"),
    ("eng Millioun", "1000000"), ("enger Millioun", "1000000"), ("eng Dosen", "12"), ("ee Véierel", "0.25"), ("ee Komma fënnef", "1.5"),
    ("een Drëttel", "1/3")])
def test_one_inside_a_longer_number_is_sure(text, value):
    assert sure(text, "lb") == [(text, value, 1.0)]


@pytest.mark.parametrize("gender", ["masculine", "feminine", "neuter"])
def test_a_digit_after_the_decimal_word_has_no_gender(gender):
    assert one("0.21", gender=gender) == "null Komma zwee eent"


@pytest.mark.parametrize("fraction", ["2/2", "4/2", "200/2", "2000001/2"])
def test_halves_with_no_reading_are_refused(fraction):
    with pytest.raises(UnsupportedFormError):
        spell(fraction, "lb")

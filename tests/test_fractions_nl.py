"""Dutch fractions: the ordinal word names the parts, and a space sets the count apart.

The values are arithmetic on the words. e-ANS 7.3 writes "vijf honderdenderde (5/103)", and e-ANS 7.2.1
writes an ordinal below a thousand as one word: "de honderdentiende verdieping".
"""
import pytest

from numtag import tag_numbers
from numtag.digits import Rational


def read(text):
    return [(m.text, str(m.value), m.kind.value) for m in tag_numbers(text, "nl")]


@pytest.mark.parametrize("text, expected", [
    ("twintig derde", [("twintig derde", "20/3", "fraction")]),
    ("honderd derde van dat bedrag", [("honderd derde", "100/3", "fraction")]),
    ("Dat is vijftig negende.", [("vijftig negende", "50/9", "fraction")]),
    ("tweehonderd zevende", [("tweehonderd zevende", "200/7", "fraction")]),
    ("twee derde", [("twee derde", "2/3", "fraction")]),
    ("de twee derde meerderheid", [("twee derde", "2/3", "fraction")]),
    ("negen zeventiende", [("negen zeventiende", "9/17", "fraction")]),
    ("zeven dertigste", [("zeven dertigste", "7/30", "fraction")]),
    ("drie en vijf twaalfde", [("drie en vijf twaalfde", "41/12", "fraction")]),
])
def test_a_count_apart_names_the_parts(text, expected):
    assert read(text) == expected


@pytest.mark.parametrize("text, value", [
    ("vijf honderdenderde", "5/103"), ("zeven honderddertigste", "7/130"), ("twee eenentwintigste", "2/21"),
    ("drieëntwintig drie tiende", "233/10"), ("drieëntwintig en drie tiende", "233/10"),
    ("zeven drie kwart", "31/4"), ("zeven en drie kwart", "31/4"), ("honderd twee derde", "302/3"), ("honderd en twee derde", "302/3"), ("één één derde", "4/3"),
])
def test_the_forms_of_e_ans(text, value):
    """e-ANS 7.3: "vijf honderdenderde (5/103)", "drieëntwintig drie tiende" (23 3/10) and "zeven drie kwart" (7 3/4);
    the joiner is optional there."""
    assert [(m.text, m.value) for m in tag_numbers(text, "nl")] == [(text, Rational(*value.split("/")).canonical())]


@pytest.mark.parametrize("text, expected", [
    ("een honderddertigste verjaardag", [("een honderddertigste", "130", "ordinal")]),
    ("de honderd vijfentwintigste dag", [("honderd vijfentwintigste", "125", "ordinal")]),
    ("twaalf een half", [("twaalf", "12", "cardinal"), ("een half", "0.5", "fraction")]),
    ("twaalf een kwart", [("twaalf", "12", "cardinal"), ("een kwart", "0.25", "fraction")]),
    ("In groep acht twee derde van de leerlingen", [("acht", "8", "cardinal"), ("twee derde", "2/3", "fraction")]),
    ("In groep acht drie kwart van de kinderen", [("acht", "8", "cardinal"), ("drie kwart", "0.75", "fraction")]),
    ("Om tien drie kwart van de zaal vol", [("tien", "10", "cardinal"), ("drie kwart", "0.75", "fraction")]),
    ("In negentien vijfennegentig een derde van de bevolking",
     [("negentien", "19", "cardinal"), ("vijfennegentig", "95", "cardinal"), ("een derde", "1/3", "fraction")]),
    ("de tien, twee derde", [("tien", "10", "cardinal"), ("twee derde", "2/3", "fraction")]),
])
def test_other_words_beside_a_part_word_stay(text, expected):
    assert read(text) == expected


@pytest.mark.parametrize("text, expected", [
    ("op de honderdentiende verdieping", [("honderdentiende", "110", "ordinal")]),
    ("zijn vijfentachtigste verjaardag", [("vijfentachtigste", "85", "ordinal")]),
    ("de drieëntwintigste dag", [("drieëntwintigste", "23", "ordinal")]),
    ("duizend en tiende", [("duizend en tiende", "1010", "ordinal")]),
    ("de duizend derde bezoeker", [("duizend derde", "1003", "ordinal")]),
    ("de honderd derde dag", [("honderd derde", "103", "ordinal")]),
    ("de vijftiende eeuw", [("vijftiende", "15", "ordinal")]),
    ("de twaalfde plaats", [("twaalfde", "12", "ordinal")]),
    ("een vijftigste verjaardag", [("een", "1", "cardinal"), ("vijftigste", "50", "ordinal")]),
    ("voor een elfde keer", [("een", "1", "cardinal"), ("elfde", "11", "ordinal")]),
    ("twintig eerste prijzen", [("twintig eerste", "21", "ordinal")]),
])
def test_an_ordinal_stays(text, expected):
    assert read(text) == expected


@pytest.mark.parametrize("determiner", ["deze", "die", "dit", "dat", "mijn", "jouw", "je", "uw", "jullie", "zijn", "haar", "hun",
                                        "ons", "onze", "geen", "elke", "iedere", "welke", "'t", "m'n", "z'n", "d'r"])
def test_a_spaced_ordinal_stays_after_a_determiner(determiner):
    assert read(f"{determiner} honderd derde keer") == [("honderd derde", "103", "ordinal")]


@pytest.mark.parametrize("text, expected", [
    ("onze twee derde meerderheid", [("twee derde", "2/3", "fraction")]),
    ("m'n twee derde deel", [("twee derde", "2/3", "fraction")]),
    ("die drie vierde van de leden", [("drie vierde", "0.75", "fraction")]),
])
def test_a_small_count_after_a_determiner_is_a_fraction(text, expected):
    assert read(text) == expected


@pytest.mark.parametrize("text, count, ordinal, value", [
    ("artikel 5 twaalfde lid", "5", "twaalfde", "12"),
    ("groep 8 elfde plaats", "8", "elfde", "11"),
    ("Hij werd in 2019 twaalfde", "2019", "twaalfde", "12"),
    ("Hij eindigde in 2020 vijftiende", "2020", "vijftiende", "15"),
    ("op 20 twaalfde", "20", "twaalfde", "12"),
])
def test_digits_count_no_long_part_word(text, count, ordinal, value):
    assert read(text) == [(count, count, "cardinal"), (ordinal, value, "ordinal")]


@pytest.mark.parametrize("text, expected", [
    ("2 derde van de bevolking", [("2 derde", "2/3", "fraction")]),
    ("3 vierde van de leden", [("3 vierde", "0.75", "fraction")]),
    ("1 derde van de mensen", [("1 derde", "1/3", "fraction")]),
    ("4 vijfde van de tijd", [("4 vijfde", "0.8", "fraction")]),
    ("9 tiende van de gevallen", [("9 tiende", "0.9", "fraction")]),
    ("1 en 2 derde", [("1 en 2 derde", "5/3", "fraction")]),
    ("2 tiende seconde", [("2 tiende", "0.2", "fraction")]),
    ("een 2 derde meerderheid", [("een", "1", "cardinal"), ("2 derde", "2/3", "fraction")]),
    ("3 kwart van de leden", [("3 kwart", "0.75", "fraction")]),
])
def test_digits_count_a_short_part_word(text, expected):
    assert read(text) == expected


@pytest.mark.parametrize("text, lang, count, ordinal, value", [
    ("artikel 5 derde lid", "nl", "5", "derde", "3"), ("Hij werd in 2019 derde", "nl", "2019", "derde", "3"),
    ("op 20 derde", "nl", "20", "derde", "3"), ("met 7 derde plaatsen", "nl", "7", "derde", "3"),
    ("Hij werd in 2014 zevende in de koers", "nl", "2014", "zevende", "7"), ("In 2011 vierde men feest", "nl", "2011", "vierde", "4"),
    ("در سال 2019 سوم شد", "fa", "2019", "سوم", "3"),
    # West Frisian lines of the OPUS corpora
    ("op de PC fan 2000 tredde", "fy", "2000", "tredde", "3"), ("Hy waard yn 1954 fiifde", "fy", "1954", "fiifde", "5"),
    ("yn 2009 santjinde", "fy", "2009", "santjinde", "17"), ("100 tredde prizen", "fy", "100", "tredde", "3"),
])
def test_digits_above_the_parts_of_a_whole_count_no_parts(text, lang, count, ordinal, value):
    assert [(m.text, m.value, m.kind.value) for m in tag_numbers(text, lang)] == [(count, count, "cardinal"), (ordinal, value, "ordinal")]


@pytest.mark.parametrize("text, values", [
    ("de drie derde landen", ["3", "3"]), ("drie derde prijzen", ["3", "3"]), ("de drie derde klassers", ["3", "3"]),
    ("vier vierde plaatsen", ["4", "4"]), ("in drie derde van het grondgebied", ["1"]), ("drie derde", ["1"]),
    ("drie derde deel", ["1"]), ("dit evenwicht van vier vierde delen", ["1"]), ("twee derde van de leden", ["2/3"]), ("twee derde deel van de stad", ["2/3"]),
    ("drie derde is één", ["1", "1"]), ("vier vierde is gelijk aan één hele", ["1", "1"]), ("vier vierde min een vierde", ["1", "0.25"]),
    ("drie derde plus een derde", ["1", "1/3"]), ("vijf vijfde ervan", ["1"]), ("drie derde daarvan", ["1"]),
    ("drie derde keer twee", ["1", "2"]), ("drie derde maal twee", ["1", "2"]), ("drie derde gedeeld door twee", ["1", "2"]),
    ("drie derde of twee derde", ["1", "2/3"]), ("vier vierde maat", ["1"]), ("drie derde, twee derde", ["1", "2/3"]),
    ("honderd twee derde deel", ["302/3"]), ("vijf twee derde deel", ["17/3"]), ("acht twee derde van de leerlingen", ["8", "2/3"]),
    ("twee derde landen", ["2/3"]), ("de drie vierde meerderheid", ["0.75"]),
])
def test_a_count_equal_to_the_parts_is_a_whole_or_counts_things(text, values):
    assert [v for _, v, _ in read(text)] == values


@pytest.mark.parametrize("text, lang, found, value", [
    ("125 honderdste", "nl", "125 honderdste", "1.25"), ("فقط با 200 صدم ثانيه", "fa", "200 صدم", "2"),
    ("264 صدم ثانیه", "fa", "264 صدم", "2.64"), ("۱۲۰ صدم", "fa", "۱۲۰ صدم", "1.2"), ("21 صدم ثانیه", "fa", "21 صدم", "0.21"),
])
def test_digits_count_hundredths_past_one_whole(text, lang, found, value):
    assert [(m.text, m.value) for m in tag_numbers(text, lang)] == [(found, value)]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="https://github.com/TigreGotico/numtag/issues/1054")
@pytest.mark.parametrize("text, values", [("hoofdstuk 3 vierde alinea", ["3", "4"]), ("als 100 duizendste bezoeker", ["100000"]),
    ("zo'n vijftien honderdste", ["0.15"]), ("het scheelde haar vijftien honderdste", ["0.15"]), ("negen duizend zeventiende", ["9/1017"])])
def test_a_count_before_an_ordinal(text, values):
    assert [v for _, v, _ in read(text)] == values

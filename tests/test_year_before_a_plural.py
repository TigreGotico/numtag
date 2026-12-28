"""A year right before a plural for thousands or millions counts nothing: ru "в 2015 тысячи мигрантов"."""
import pytest

from numtag import tag_numbers


def values(text, lang):
    return [str(m.value) for m in tag_numbers(text, lang)]


@pytest.mark.parametrize("lang, text, found", [
    # WikiMatrix and GlobalVoices of OPUS
    ("pl", "11 lutego 2010 tysiące Irańczyków wzięło udział", ["11", "2010"]), ("pl", "15 marca 2011 tysiące demonstrantów", ["15", "2011"]),
    ("ru", "15 декабря 1970 тысячи гдыньских рабочих собрались", ["15", "1970"]), ("ru", "6 июля 2012 тысячи пользователей Интернета", ["6", "2012"]),
    ("ru", "В 2015 тысячи африканских мигрантов погибли", ["2015"]), ("ru", "В 2015 тысячи рублей были украдены", ["2015"]),
    ("pl", "W 2015 miliony złotych trafiły do firm", ["2015"]), ("cs", "V roce 2015 tisíce korun zmizely", ["2015"]),
    ("uk", "у 2015 тисячі людей", ["2015"]), ("cs", "v roce 2015 tisíce lidí", ["2015"]), ("sk", "v roku 2015 tisíce ľudí", ["2015"]),
    ("hr", "u 2015 tisuće ljudi", ["2015"]), ("sr", "u 2015 hiljade ljudi", ["2015"]), ("sr", "u 2020 milioni ljudi", ["2020"]),
    ("pl", "w 2015 miliony ludzi", ["2015"]), ("cs", "v roce 2015 miliony lidí", ["2015"]), ("uk", "у 2015 мільйони людей", ["2015"]),
    ("uk", "у 2015 більйони зірок", ["2015"]), ("lt", "2015 tūkstančiai žmonių", ["2015"]), ("lt", "2015 milijonai žmonių", ["2015"]),
    ("uk", "у 2015 більярди зірок", ["2015"]), ("uk", "у 2015 квінтильйони зірок", ["2015"]), ("uk", "у 2015 трильярди зірок", ["2015"]),
    ("cs", "v roce 2015 biliony korun", ["2015"]), ("cs", "v roce 2015 trilióny hvězd", ["2015"]), ("cs", "v roce 2015 biliardy hvězd", ["2015"]),
    ("sk", "v roku 2015 bilióny eur", ["2015"]), ("sk", "v roku 2015 triliardy hviezd", ["2015"]),
    ("pl", "w 2015 biliony złotych", ["2015"]), ("pl", "w 2015 biliardy gwiazd", ["2015"]), ("pl", "w 2015 tryliony gwiazd", ["2015"]),
    ("hr", "u 2015 bilijarde zvijezda", ["2015"]), ("sr", "u 2015 bilijarde zvezda", ["2015"]), ("sr", "u 2015 bilioni zvezda", ["2015"]),
    ("sr", "u 2020 milione ljudi", ["2020"]), ("en", "in 2020 quadrillions of stars", ["2020"]), ("en", "in 2020 sextillions of atoms", ["2020"]),
])
def test_a_year_before_a_nominative_plural(lang, text, found):
    assert values(text, lang) == found


@pytest.mark.parametrize("lang, text, value", [
    ("ru", "более чем 2000 тысяч твитов", "2000000"), ("pl", "2000 tysięcy studentów", "2000000"), ("pl", "1283 tysięcy", "1283000"),
    ("pl", "2 tysiące", "2000"), ("ru", "32 тысячи человек", "32000"), ("ru", "1 022 тысячи рублей", "1022000"), ("cs", "3 tisíce korun", "3000"), ("uk", "4 мільйони", "4000000"),
    ("uk", "2 більярди", "2000000000000000"), ("uk", "2015 більярдів", "2015000000000000000"), ("cs", "3 biliony korun", "3000000000000"),
    ("sk", "4 bilióny eur", "4000000000000"), ("sr", "3 bilijarde zvezda", "3000000000000000"), ("en", "2,020 quadrillions", "2020000000000000000"),
    ("uk", "2 більйони", "2000000000"), ("lt", "22 milijonai", "22000000"), ("lt", "2015 milijonų", "2015000000"),
    ("ru", "1180 миллиардов юаней", "1180000000000"),
    # one plural for a count and for a great quantity: docs/limits.md
    ("es", "en 2020 millones de personas", "2020000000"), ("de", "noch vor 2020 Millionen neuer Arbeitsplätze", "2020000000"),
    ("it", "circa 1200 miliardi di dollari", "1200000000000"), ("de", "für insgesamt 1384 Millionen Kronen", "1384000000"),
])
def test_a_count_before_a_plural(lang, text, value):
    assert values(text, lang) == [value]


# Albanian Wikipedia: "1.5 milion (një milion e gjysmë)", "nga gjysmë milioni deri në një milion e gjysmë banorë"
@pytest.mark.parametrize("text, found", [
    ("një milion e gjysmë njerëz", ["1500000"]), ("3 milion e gjysmë njerëz", ["3500000"]), ("dy milion e gjysmë", ["2500000"]),
    ("gjysmë milion", ["500000"]), ("nga gjysmë milioni deri në një milion e gjysmë banorë", ["500000", "1500000"]), ("dy e gjysmë", ["2.5"]), ("dy milion e tre", ["2000003"]),
])
def test_the_half_of_an_albanian_scale_noun(text, found):
    assert values(text, "sq") == found

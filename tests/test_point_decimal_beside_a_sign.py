"""A percent sign, a percent word or a currency sign beside digits with a point makes them an amount and no time of day."""
import pytest

from numtag import tag_numbers


@pytest.mark.parametrize("lang, text, values", [
    ("de", "um 1.25 % gestiegen", ["1.25"]), ("de", "1.25%", ["1.25"]), ("de", "kostet 3.50 €", ["3.5"]), ("de", "€3.50", ["3.5"]),
    ("it", "il 1.25% degli elettori", ["1.25"]), ("pt-PT", "custa €12.30", ["12.3"]), ("tr", "$ 4.29", ["4.29"]),
    ("fr-FR", "3.50 €", ["3.5"]), ("nl", "€ 9.45", ["9.45"]), ("da", "12.10%", ["12.1"]), ("pl", "1.25%", ["1.25"]),
    ("ru", "10.15 %", ["10.15"]), ("sv", "24.00 %", ["24"]), ("es", "24.00 %", ["24"]),
])
def test_an_amount_beside_a_sign(lang, text, values):
    assert [m.value for m in tag_numbers(text, lang) if m.confidence == 1.0] == values


@pytest.mark.parametrize("lang, text", [("de", "um 11.30"), ("de", "Treffen 11.30, Eintritt frei"), ("it", "alle 14.30"), ("de", "kostet 3.50 Euro"),
                                        ("sv", "klockan 11.30"), ("sv", "kl. 0.30"), ("it", "alle ore 0.20"), ("tr", "saat 0.30")])
def test_a_time_stays_a_time(lang, text):
    assert tag_numbers(text, lang) == []


@pytest.mark.parametrize("lang, text, values", [
    ("de", "um 11.30 $5 Eintritt", ["5"]), ("sv", "kl. 14.30 € 5", ["5"]), ("de", "Treffen 11.30 $5", ["5"]), ("de", "um 1.25 % 2010", ["1.25", "2010"]),
    # the clock word keeps the time apart from the thousand
    ("sv", "kl 7.30 tusen personer", ["1000"]), ("sv", "klockan 7.30 tusen personer", ["1000"]), ("it", "ore 11.30 mille persone", ["1000"]),
    ("fi", "kello 7.30 tuhat ihmistä", ["1000"]), ("da", "klokken 7.30 tusind", ["1000"]), ("tr", "saat 7.30 bin kişi", ["1000"]),
])
def test_a_time_before_another_number(lang, text, values):
    assert [m.value for m in tag_numbers(text, lang)] == values


@pytest.mark.parametrize("lang, text, value", [
    ("de", "1.25 Prozent", "1.25"), ("de", "um 1.25 Prozent gestiegen", "1.25"), ("de", "5 Prozent", "5"), ("nl", "1.25 procent", "1.25"),
    ("pt-PT", "1.25 por cento", "1.25"), ("pt-PT", "vinte por cento", "20"), ("ru", "1.25 процента", "1.25"), ("da", "1.25 procent", "1.25"),
    ("sv", "1.25 procent", "1.25"), ("pl", "1.25 procenta", "1.25"), ("cs", "1.25 procenta", "1.25"), ("bg", "до 5.33 процента", "5.33"),
    ("de", "mehr als ein Prozent der Bevölkerung", "1"), ("nl", "minder dan een procent bezet", "1"), ("sv", "en procent av befolkningen", "1"),
    ("ru", "до сорока процентов электората", "40"), ("pt-PT", "cerca de meio por cento dos americanos", "0.5"),
])
def test_an_amount_before_a_percent_word(lang, text, value):
    assert [(m.value, m.confidence) for m in tag_numbers(text, lang)] == [(value, 1.0)]

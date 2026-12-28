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
                                        ("sv", "klockan 11.30"), ("sv", "kl. 0.30")])
def test_a_time_stays_a_time(lang, text):
    assert tag_numbers(text, lang) == []


@pytest.mark.parametrize("lang, text, values", [
    ("de", "um 11.30 $5 Eintritt", ["5"]), ("sv", "kl. 14.30 € 5", ["5"]), ("de", "Treffen 11.30 $5", ["5"]), ("de", "Eintritt um 11.30, €5", ["5"]), ("de", "um 1.25 % 2010", ["1.25", "2010"]),
    # a sign belongs to one number
    ("de", "Eintritt 5 € 20.00 Uhr", ["5"]), ("de", "Karten 8 € 19.30 Uhr Beginn", ["8"]), ("nl", "5 € 11.30 uur", ["5"]), ("de", "zwanzig € 20.00 Uhr", ["20"]),
    ("tr", "saat 11.30 %50 indirim", ["50"]), ("tr", "11.30 %20", ["20"]), ("de", "2.50 € 3.20 €", ["2.5", "3.2"]), ("de", "Eintritt € 3.50", ["3.5"]),
    # a time and a price with a dash
    ("de", "Eintritt € 5 - 20.00 Uhr", ["5"]), ("de", "Eintritt € 5 – 20.00 Uhr", ["5"]), ("nl", "€ 7,50 - 20.00 uur", ["7.5"]),
    ("de", "Samstag 20.00 - 8 €", ["8"]), ("de", "Samstag, 20.00 – 8 € Eintritt", ["8"]), ("de", "um 20.00 - 5 € Eintritt", ["5"]),
    ("it", "sabato 21.00 - 5 €", ["5"]), ("fr-FR", "samedi 20.00 - 5 €", ["5"]), ("pt-PT", "sábado 20.00 - 5 €", ["5"]), ("de", "um 11.30 - 5 %", ["5"]),
    ("it", "24 ore 0.50 euro", ["24", "0.5"]), ("tr", "24 saat 0.50 lira", ["24", "0.5"]),
    ("fr-FR", "3.50 € 2 pièces", ["3.5", "2"]), ("it", "3.50 € 2 pezzi", ["3.5", "2"]),
    ("de", "3.50 € 2 Stück", ["3.5", "2"]), ("it", "2.50$ 3 pezzi", ["2.5", "3"]), ("nl", "€3.50 €4.50", ["3.5", "4.5"]), ("nl", "€ 3.50 € 4.50", ["3.5", "4.5"]),
    # the comma of ar is a decimal mark only beside a sign
    ("ar", "3,5$ 20 قطعة", ["3.5", "20"]), ("ar", "السعر 55,5 $ 3 كيلو", ["55.5", "3"]), ("ar", "٣,٥$ ٢٠ قطعة", ["3.5", "20"]), ("ar", "٣,٥ $", ["3.5"]),
    # the clock word keeps the time apart from the thousand
    ("sv", "kl 7.30 tusen personer", ["1000"]), ("sv", "klockan 7.30 tusen personer", ["1000"]),
    ("fi", "kello 7.30 tuhat ihmistä", ["1000"]), ("da", "klokken 7.30 tusind", ["1000"]),
])
def test_a_time_before_another_number(lang, text, values):
    assert [m.value for m in tag_numbers(text, lang)] == values


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="https://github.com/TigreGotico/numtag/issues/1142")
@pytest.mark.parametrize("lang, text", [("de", "um 1.25-1.50 %"), ("nl", "€ 1.25-1.50"), ("de", "von 1.25 bis 1.50 %")])
def test_both_limits_of_a_range(lang, text):
    assert [m.value for m in tag_numbers(text, lang)] == ["1.25", "1.5"]


@pytest.mark.parametrize("lang, text, value", [
    ("de", "1.25 Prozent", "1.25"), ("de", "um 1.25 Prozent gestiegen", "1.25"), ("de", "5 Prozent", "5"), ("nl", "1.25 procent", "1.25"),
    ("pt-PT", "1.25 por cento", "1.25"), ("pt-PT", "vinte por cento", "20"), ("ru", "1.25 процента", "1.25"), ("da", "1.25 procent", "1.25"),
    ("sv", "1.25 procent", "1.25"), ("pl", "1.25 procenta", "1.25"), ("cs", "1.25 procenta", "1.25"), ("bg", "до 5.33 процента", "5.33"),
    ("de", "mehr als ein Prozent der Bevölkerung", "1"), ("nl", "minder dan een procent bezet", "1"), ("sv", "en procent av befolkningen", "1"),
    ("ru", "до сорока процентов электората", "40"), ("pt-PT", "cerca de meio por cento dos americanos", "0.5"),
])
def test_an_amount_before_a_percent_word(lang, text, value):
    assert [(m.value, m.confidence) for m in tag_numbers(text, lang)] == [(value, 1.0)]

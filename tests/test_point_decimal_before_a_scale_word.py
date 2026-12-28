"""Digits with a point before a scale word are an amount and no time of day, and "buçuk" adds a half to digits."""
import pytest

from numtag import tag_numbers


def read(text, lang):
    return [(m.text, m.value) for m in tag_numbers(text, lang) if m.confidence == 1.0]


@pytest.mark.parametrize("lang, text, found, value", [
    # OPUS: WikiMatrix, GlobalVoices, News-Commentary and TED2020
    ("tr", "4.29 milyonluk nüfusuyla", "4.29 milyonluk", "4290000"),
    ("tr", "ödeme şirketi VeriFone 1.18 milyar $'a", "1.18 milyar", "1180000000"),
    ("tr", "5.33 milyon USD transfer oldu", "5.33 milyon", "5330000"),
    ("pt-PT", "foi assistido por 10.24 milhões de telespectadores", "10.24 milhões", "10240000"),
    ("pt-PT", "teve 1.15 mil milhões de euros em prejuízos", "1.15 mil milhões", "1150000000"),
    ("it", "nel 1997 per 1.25 milioni di sterline", "1.25 milioni", "1250000"),
    ("it", "da quel budget di 2.13 mila miliardi di dollari", "2.13 mila miliardi", "2130000000000"),
    ("fr", "au groupe japonais Nikkei pour 1.32 milliard de dollars", "1.32 milliard", "1320000000"),
    ("nl", "Ajax betaalde 16.25 miljoen euro", "16.25 miljoen", "16250000"),
    ("da", "hele præfekturet har 1.26 millioner indbyggere", "1.26 millioner", "1260000"),
    ("pl", "czyli za 1.22 mln euro", "1.22 mln", "1220000"),
    ("cs", "okolo 1.42 milionu liber", "1.42 milionu", "1420000"),
    ("ru", "Стоимость – 8.57 миллиарда долларов", "8.57 миллиарда", "8570000000"),
    ("bg", "от 4.40 милиона зрители", "4.40 милиона", "4400000"),
    ("uk", "Це приблизно 1.45 мільярдів доларів", "1.45 мільярдів", "1450000000"),
    ("lt", "buvo parduota 1.14 milijonų kopijų", "1.14 milijonų", "1140000"),
    ("de", "kostet 1.25 Millionen Euro", "1.25 Millionen", "1250000"),
    ("de", "kostet 1.25 Mio. Euro", "1.25 Mio.", "1250000"),
    ("de", "kostet 1.25Mio Euro", "1.25Mio", "1250000"),
    ("es", "24.00 millones", "24.00 millones", "24000000"),
    ("it", "1.25 per cento", "1.25", "1.25"),
    ("ar", "١,٥مليون شخص", "١,٥مليون", "1500000"),
])
def test_an_amount_before_a_scale_word(lang, text, found, value):
    assert (found, value) in read(text, lang)
    assert not [m for m in tag_numbers(text, lang) if m.value in ("1000", "1000000", "1000000000")]


@pytest.mark.parametrize("lang, text, values", [
    ("de", "Gegen 11.29 Uhr", []), ("de", "um 11.30", []), ("de", "11.30", []), ("de", "24.00", []), ("es", "24.00", []), ("de", "kostet 3.50 Euro", []),
    # a clock word before the digits keeps the time: a thousand people at half past eleven
    ("it", "alle 11.30 mille persone", ["1000"]), ("es", "a las 11.30 mil personas", ["1000"]), ("pt-PT", "às 11.30 mil pessoas", ["1000"]),
    # a singular noun takes no such count
    ("da", "blev set af 7.30 million", []),
])
def test_a_time_stays_a_time(lang, text, values):
    assert [value for _, value in read(text, lang)] == values


@pytest.mark.parametrize("lang, text, expected", [
    # TED2020, WikiMatrix and OpenSubtitles of OPUS
    ("tr", "yaklaşık 21 buçuk milyon oy", [("21 buçuk milyon", "21500000")]),
    ("tr", "4 buçuk milyar yıl önce", [("4 buçuk milyar", "4500000000")]),
    ("tr", "2 buçuk bin", [("2 buçuk bin", "2500")]),
    ("tr", "iki buçuk milyon", [("iki buçuk milyon", "2500000")]),
    ("tr", "5 milyon 2 buçuk bin", [("5 milyon 2 buçuk bin", "5002500")]),
    ("tr", "2 buçuk kat", [("2 buçuk", "2.5")]),
    ("tr", "yarım milyon", [("yarım milyon", "500000")]),
    ("de", "2 einhalb Millionen", [("2 einhalb Millionen", "2500000")]),
    ("lv", "2 ar pusi miljoni", [("2 ar pusi miljoni", "2500000")]),
    ("ru", "в 2015 полмиллиона", [("2015", "2015"), ("полмиллиона", "500000")]),
    ("uk", "у 90 пів мільйона людей", [("90", "90"), ("пів мільйона", "500000")]),
])
def test_a_half_word_adds_to_digits(lang, text, expected):
    assert read(text, lang) == expected

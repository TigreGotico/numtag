"""A full scale word behind digits: with no space ("70mila"), and the words hi "मिलियन" and nl "mrd"."""
import pytest

from numtag import tag_numbers


def read(text, lang):
    return [(m.text, m.value) for m in tag_numbers(text, lang)]


@pytest.mark.parametrize("lang, text, span, value", [
    ("it", "tra gli altri 460mila nuovi italiani", "460mila", "460000"),
    ("it", "circa 70mila miliardi di dollari", "70mila miliardi", "70000000000000"),
    ("it", "3,5milioni di euro", "3,5milioni", "3500000"),
    ("es", "5mil rupias, eso es mucho", "5mil", "5000"), ("pt", "100mil pessoas", "100mil", "100000"),
    ("fr", "20millions d'euros", "20millions", "20000000"), ("de", "10tausend Menschen", "10tausend", "10000"),
    ("en", "5million people", "5million", "5000000"), ("nl", "3miljoen euro", "3miljoen", "3000000"),
    ("tr", "25bin kişi", "25bin", "25000"), ("ru", "20тысяч человек", "20тысяч", "20000"),
    ("ar", "قروض بقيمة 62مليار دولار", "62مليار", "62000000000"),
    ("hi", "कोई 25लाख भारतीय", "25लाख", "2500000"),
])
def test_the_word_touches_the_digits(lang, text, span, value):
    assert read(text, lang) == [(span, value)]


@pytest.mark.parametrize("lang, text, span, value", [
    ("hi", "देश में 1.5 मिलियन पंजीकृत शरणार्थी हैं", "1.5 मिलियन", "1500000"),
    ("hi", "680 मिलियन अमरीकी डालर", "680 मिलियन", "680000000"),
    ("hi", "इसकी लागत $1.3 बिलियन आने का अनुमान है", "1.3 बिलियन", "1300000000"),
    ("hi", "अफ़्रीका करीब १३ मिलियन डॉलर", "१३ मिलियन", "13000000"),
    ("hi", "$5.3 ट्रिलियन", "5.3 ट्रिलियन", "5300000000000"),
    ("hi", "दस मिलियन लोग", "दस मिलियन", "10000000"),
    ("nl", "ruwweg $100 mrd kunnen binnenhalen", "100 mrd", "100000000000"),
    ("nl", "naar €18 mrd.", "18 mrd.", "18000000000"),
    ("nl", "in totaal $1,5 mrd ontvangen", "1,5 mrd", "1500000000"),
    ("nl", "ruim 5 mrd per jaar", "5 mrd", "5000000000"),
])
def test_the_word_after_a_space(lang, text, span, value):
    assert read(text, lang) == [(span, value)]


@pytest.mark.parametrize("lang, text, expected", [
    ("it", "5millimetri", [("5", "5")]), ("de", "5Millimeter", [("5", "5")]), ("en", "5m", [("5", "5")]),
    ("en", "a 3D film", [("3", "3")]), ("hi", "मिलियन", []), ("nl", "mrd", []),
])
def test_other_words_do_not_multiply(lang, text, expected):
    assert read(text, lang) == expected

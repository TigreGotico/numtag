"""The Portuguese writer joins the two rightmost classes with "e" when the last one is below 100 or a
round hundred (Gramática do Português, p. 932/933: «2 300 000 – dois milhões e trezentos mil»,
«2 007 000 – dois milhões e sete mil»). The expected words are those of CLDR RBNF pt and pt_PT, but for
four rows: 2345000 and 1234500, pt-PT 1001500000000 and pt-BR 1002345000000. In 2345000, 1234500 and 1002345000000
CLDR writes an "e" that the grammar omits («2 236 321 – dois milhões, duzentos e trinta e seis mil trezentos e vinte
e um»). In 1001500000000 the count of millions is "mil e quinhentos", as in «mil e quinhentos milhões de dólares»
(CETEMPúblico 2.0, ext15536), and CLDR has a class "mil milhões" of its own."""
import pytest

from numtag import spell, tag_numbers

LANGS = ("pt-PT", "pt-BR")
# value, masculine, feminine
ROUND_LAST_CLASS = [
    ("2300000", "dois milhões e trezentos mil", "dois milhões e trezentas mil"),
    ("1001000", "um milhão e mil", "um milhão e mil"),
    ("1100000", "um milhão e cem mil", "um milhão e cem mil"),
    ("1500000", "um milhão e quinhentos mil", "um milhão e quinhentas mil"),
    ("2500000", "dois milhões e quinhentos mil", "dois milhões e quinhentas mil"),
    ("2007000", "dois milhões e sete mil", "dois milhões e sete mil"),
]
OTHER = [
    ("2345000", "dois milhões trezentos e quarenta e cinco mil", "dois milhões trezentas e quarenta e cinco mil"),
    ("1234500", "um milhão duzentos e trinta e quatro mil e quinhentos",
     "um milhão duzentas e trinta e quatro mil e quinhentas"),
    ("2236321", "dois milhões duzentos e trinta e seis mil trezentos e vinte e um",
     "dois milhões duzentas e trinta e seis mil trezentas e vinte e uma"),
    ("1000", "mil", "mil"),
    ("1200", "mil e duzentos", "mil e duzentas"),
    ("1250", "mil duzentos e cinquenta", "mil duzentas e cinquenta"),
    ("2000300", "dois milhões e trezentos", "dois milhões e trezentas"),
    ("1000000", "um milhão", "um milhão"),
    ("1001", "mil e um", "mil e uma"),
    ("1100", "mil e cem", "mil e cem"),
]


@pytest.mark.parametrize("lang", LANGS)
@pytest.mark.parametrize(("value", "masculine", "feminine"), ROUND_LAST_CLASS + OTHER)
def test_conjunction_before_the_last_class(lang, value, masculine, feminine):
    assert spell(value, lang)[0].text == masculine
    assert spell(value, lang, gender="masculine")[0].text == masculine
    assert spell(value, lang, gender="feminine")[0].text == feminine


@pytest.mark.parametrize(("lang", "value", "words"), [
    ("pt-PT", "2000000300000", "dois biliões e trezentos mil"),
    ("pt-PT", "1000001000000", "um bilião e um milhão"),
    ("pt-BR", "1000001000000", "um trilhão e um milhão"),
    ("pt-PT", "1000005000000", "um bilião e cinco milhões"),
    ("pt-PT", "1001500000000", "um bilião mil e quinhentos milhões"),
    ("pt-BR", "2000300000", "dois bilhões e trezentos mil"),
    ("pt-BR", "1000005000000", "um trilhão e cinco milhões"),
    ("pt-BR", "1002345000000", "um trilhão dois bilhões trezentos e quarenta e cinco milhões"),
])
def test_conjunction_before_a_last_class_above_the_thousands(lang, value, words):
    assert spell(value, lang)[0].text == words


@pytest.mark.parametrize("lang", LANGS)
@pytest.mark.parametrize("gender", ("masculine", "feminine"))
@pytest.mark.parametrize("value", [row[0] for row in ROUND_LAST_CLASS])
def test_round_last_class_reads_back_as_one_number(lang, gender, value):
    text = spell(value, lang, gender=gender)[0].text
    assert [(m.text, m.value) for m in tag_numbers(text, lang)] == [(text, value)]

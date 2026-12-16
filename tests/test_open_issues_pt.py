"""Strict xfails for open issues that have no test yet. Each expected value is typed by hand from the issue."""
import pytest

from numtag import tag_numbers, spell
from numtag.writer import SpokenForm


def values(text, lang):
    return [m.value for m in tag_numbers(text, lang)]



@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#137: pt, es, it, nl: a plural part word after a decimal reads as an ordinal ('2,5 centésimas')")
def test_plural_part_word_after_a_decimal_is_not_an_ordinal():
    # 2 + 5/100 is read as 2.5 hundredths = 0.025
    assert values("2 vírgula 5 centésimas", "pt-PT") == ["0.025"]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#460: part-noun fractions in pt-PT, format version for word lists, तीन पाव")
def test_ordinal_before_a_part_noun_stays_an_ordinal():
    # segunda = 2nd
    assert [(m.value, m.kind.name) for m in tag_numbers("a segunda parte do filme", "pt-PT")] == [("2", "ORDINAL")]


def words(text, lang):
    return [(m.text, m.value) for m in tag_numbers(text, lang)]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#908: pt: «segundo» as the unit of time reads the ordinal 2")
@pytest.mark.parametrize("lang", ["pt-PT", "pt-BR"])
def test_segundo_as_a_unit_of_time_is_no_number(lang):
    # the gold row pt-PT.jsonl:274 and pt-BR.jsonl:274
    assert words("O erro foi de um centésimo de segundo.", lang) == [("um centésimo", "0.01")]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#909: pt: «meio» and «quarto» as nouns read 0.5 and 4")
@pytest.mark.parametrize("lang", ["pt-PT", "pt-BR"])
@pytest.mark.parametrize("text", ["Está no meio da sala.", "Dormiu no quarto dos fundos."])
def test_a_place_or_a_room_is_no_number(text, lang):
    # the gold rows pt-PT.jsonl:372-373 and pt-BR.jsonl:372-373
    assert words(text, lang) == []


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#909: pt: «quartos» as rooms after digits reads 4")
def test_rooms_after_digits_are_no_number():
    # Priberam, "quarto", sense 4: a room
    assert words("O apartamento tem 3 quartos e uma sala.", "pt-PT") == [("3", "3"), ("uma", "1")]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#910: pt: «três quartos e uma sala» reads 0.75")
@pytest.mark.parametrize("lang", ["pt-PT", "pt-BR"])
def test_three_rooms_is_the_count_three(lang):
    # the gold row pt-PT.jsonl:284 and pt-BR.jsonl:284
    assert words("O apartamento tem três quartos e uma sala.", lang) == [("três", "3"), ("uma", "1")]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#912: pt: «um googol» reads only the article 1")
@pytest.mark.parametrize("lang", ["pt-PT", "pt-BR"])
def test_a_googol_is_ten_to_the_hundredth(lang):
    assert words("um googol", lang) == [("um googol", "1" + "0" * 100)]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#913: pt: a digit date and clock time read only 15")
def test_each_digit_run_of_a_date_and_a_clock_time_is_one_integer():
    assert values("Em 3.5.2025, às 15h30 a turma saiu.", "pt-PT") == ["3", "5", "2025", "15", "30"]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#921: pt: «menos» that compares reads as the sign")
@pytest.mark.parametrize("lang", ["pt-PT", "pt-BR"])
def test_menos_that_compares_keeps_the_count(lang):
    # the gold row pt-PT.jsonl:258 and pt-BR.jsonl:258
    assert words("Ele tem menos dois anos do que eu.", lang) == [("dois", "2")]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#837: pt: 3/2 «três meios» reads back as 3")
@pytest.mark.parametrize("lang", ["pt-PT", "pt-BR"])
def test_tres_meios_is_three_halves(lang):
    assert words("três meios", lang) == [("três meios", "1.5")]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#163: pt: «a menos 15 graus» loses the minus word")
def test_a_menos_before_digits_and_a_temperature_is_the_sign():
    assert words("o termómetro desceu já a menos 15 graus", "pt-PT") == [("menos 15", "-15")]

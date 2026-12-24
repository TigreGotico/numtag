"""Vietnamese: the changed units after a ten, the word for an empty place, the regional pairs and the homographs.

Each expected spelling is typed from the CLDR 47 rbnf rules (scripts/cldr/vi.xml) or from a
dictionary example. The speller of this file is an implementation of the CLDR rules apart from
numtag. The sources are in numtag/lexicon/vi.json.
"""
import pytest
from helpers import read, sure

from numtag import SpokenForm, numbers_to_digits, spell

C, O = "cardinal", "ordinal"
UNITS = ["không", "một", "hai", "ba", "bốn", "năm", "sáu", "bảy", "tám", "chín"]


def vi(text: str) -> list[tuple[str, str, str]]:
    return read(text, "vi")


def first(value: str, **options) -> str:
    return spell(value, "vi", first=True, **options)[0].text


def below_hundred(n: int) -> str:
    """%%teen: "5: lăm;". %%x-ty: "1: mốt;", "4: tư;", and 5 from %%teen."""
    if n < 10:
        return UNITS[n]
    tens, unit = divmod(n, 10)
    if tens == 1:
        return "mười" + (" " + ("lăm" if unit == 5 else UNITS[unit]) if unit else "")
    return UNITS[tens] + " mươi" + (" " + {1: "mốt", 4: "tư", 5: "lăm"}.get(unit, UNITS[unit]) if unit else "")


def after_hundred(n: int) -> str:
    """%%after-hundred: "0: lẻ =%spellout-cardinal=;", "10: =%spellout-cardinal=;"."""
    return ("lẻ " if n < 10 else "") + cardinal(n)


def cardinal(n: int) -> str:
    if n < 100:
        return below_hundred(n)
    if n < 1000:
        return UNITS[n // 100] + " trăm" + (" " + after_hundred(n % 100) if n % 100 else "")
    if n < 10**6:
        rest = n % 1000  # %%after-thousand-or-more: "0: không trăm =%%after-hundred=;", "100: =%spellout-cardinal=;"
        return cardinal(n // 1000) + " nghìn" + (" " + ("không trăm " + after_hundred(rest) if rest < 100 else cardinal(rest))
                                                 if rest else "")
    scale, word = (10**9, "tỷ") if n >= 10**9 else (10**6, "triệu")
    return cardinal(n // scale) + " " + word + (" " + after_hundred(n % scale) if n % scale else "")


# ovos-number-parser speaks the CLDR rule set spellout-numbering for vi, which is spellout-cardinal.
TYPED = {0: "không", 1: "một", 2: "hai", 3: "ba", 4: "bốn", 5: "năm", 6: "sáu", 7: "bảy", 8: "tám", 9: "chín", 10: "mười",
         11: "mười một", 14: "mười bốn", 15: "mười lăm", 20: "hai mươi", 21: "hai mươi mốt", 24: "hai mươi tư",
         25: "hai mươi lăm", 31: "ba mươi mốt", 55: "năm mươi lăm", 99: "chín mươi chín", 100: "một trăm"}


def test_the_speller_of_this_file_writes_the_typed_words():
    assert {n: cardinal(n) for n in TYPED} == TYPED


def test_a_bare_number_from_0_to_100_is_the_cldr_cardinal():
    assert {n: first(str(n)) for n in range(101)} == {n: cardinal(n) for n in range(101)}


def test_every_number_from_1_to_100_but_5_reads_back():
    numbers = [n for n in range(1, 101) if n != 5]
    wrong = [(n, cardinal(n), vi(cardinal(n))) for n in numbers if vi(cardinal(n)) != [(cardinal(n), str(n), C)]]
    assert wrong == []


LARGE = {
    101: "một trăm lẻ một", 105: "một trăm lẻ năm", 110: "một trăm mười", 115: "một trăm mười lăm",
    121: "một trăm hai mươi mốt", 999: "chín trăm chín mươi chín", 1000: "một nghìn",
    1002: "một nghìn không trăm lẻ hai", 1010: "một nghìn không trăm mười", 1100: "một nghìn một trăm",
    2026: "hai nghìn không trăm hai mươi sáu", 10055: "mười nghìn không trăm năm mươi lăm",
    21000: "hai mươi mốt nghìn", 100000: "một trăm nghìn", 1000000: "một triệu", 1000005: "một triệu lẻ năm",
    1001000: "một triệu một nghìn", 2500000: "hai triệu năm trăm nghìn",
    123123123: "một trăm hai mươi ba triệu một trăm hai mươi ba nghìn một trăm hai mươi ba",
    1000000000: "một tỷ", 1000000000000: "một nghìn tỷ",
}


def test_the_speller_of_this_file_writes_the_large_numbers():
    assert {n: cardinal(n) for n in LARGE} == LARGE


@pytest.mark.parametrize("n, text", LARGE.items())
def test_a_large_number_is_written(n, text):
    assert first(str(n)) == text


@pytest.mark.parametrize("n, text", LARGE.items())
def test_a_large_number_reads_back(n, text):
    assert vi(text) == [(text, str(n), C)]


# Soha Tra Từ, «linh»: "một trăm linh tám (108)", "một nghìn không trăm linh hai (1002)"; «ngàn»: "giống" "nghìn";
# «tỉ»: "một tỉ đồng"; «tư»: "bốn tư (bốn mươi bốn)". vtudien.com, «nhăm»: "Hai mươi nhăm".
@pytest.mark.parametrize("text, value", [
    ("một trăm linh tám", "108"), ("một nghìn không trăm linh hai", "1002"), ("một ngàn", "1000"),
    ("hai ngàn không trăm lẻ năm", "2005"), ("một tỉ", "1000000000"), ("bốn mươi bốn", "44"), ("hai mươi nhăm", "25"),
    ("chín mươi nhăm", "95"), ("hai chục", "20"),
])
def test_the_other_word_of_a_pair_reads(text, value):
    assert vi(text) == [(text, value, C)]


@pytest.mark.parametrize("value, name, text", [
    ("108", "north", "một trăm linh tám"), ("1002", "north", "một nghìn không trăm linh hai"),
    ("1002", "south", "một ngàn không trăm lẻ hai"), ("21000", "south", "hai mươi mốt ngàn"),
    ("44", "bon", "bốn mươi bốn"), ("24", "bon", "hai mươi bốn"),
])
def test_a_named_variant(value, name, text):
    assert first(value, variant=name) == text


# %spellout-ordinal: "1: thứ nhất;", "2: thứ nhì;", "3: thứ =%spellout-cardinal=;", "4: thứ tư;".
ORDINALS = {1: "thứ nhất", 2: "thứ nhì", 3: "thứ ba", 4: "thứ tư", 5: "thứ năm", 6: "thứ sáu", 7: "thứ bảy", 8: "thứ tám",
            9: "thứ chín", 10: "thứ mười", 18: "thứ mười tám", 21: "thứ hai mươi mốt"}


@pytest.mark.parametrize("n, text", ORDINALS.items())
def test_an_ordinal_is_written_and_read(n, text):
    assert first(str(n), form=SpokenForm.ORDINAL) == text
    if n != 5:  # the reader misses "thứ năm" (#983)
        assert vi(text) == [(text, str(n), O)]


def test_the_ordinal_of_two_has_a_variant_with_hai():
    assert first("2", form=SpokenForm.ORDINAL, variant="hai") == "thứ hai"
    assert vi("thứ hai") == [("thứ hai", "2", O)]


def test_an_ordinal_in_a_phrase():
    # Soha Tra Từ, «thứ»: "vua Hùng Vương đời thứ mười tám"
    assert vi("vua Hùng Vương đời thứ mười tám") == [("thứ mười tám", "18", O)]


def test_a_negative_number():
    assert first("-5") == "âm năm"  # "-x: âm →→;"
    assert vi("âm ba mươi") == [("âm ba mươi", "-30", C)]
    assert vi("nhiệt độ xuống đến âm 10 độ") == [("âm 10", "-10", C)]  # Soha Tra Từ, «âm»


def test_a_decimal():
    assert first("1.5") == "một phẩy năm"  # Soha Tra Từ, «phẩy»: "một phẩy năm (1,5)"
    assert vi("7,3") == [("7,3", "7.3", "decimal")]  # vtudien.com, «phẩy»: "Điểm trung bình bảy phẩy ba: 7,3."
    assert vi("điểm trung bình bảy phẩy ba") == [("bảy phẩy ba", "7.3", "decimal")]


# Soha Tra Từ, «năm»: the year ("sinh viên năm thứ tư", "ba tháng đầu năm", "bé đã được hai năm ba tháng")
# and the number 5 ("nhà có năm người").
@pytest.mark.parametrize("text, expected", [
    ("năm 2026", [("2026", "2026", C)]),
    ("sinh viên năm thứ tư", [("thứ tư", "4", O)]),
    ("ba tháng đầu năm", [("ba", "3", C)]),
    ("những ngày cuối năm", []),
    ("bé đã được hai năm ba tháng", [("hai", "2", C), ("ba", "3", C)]),
    ("hai mươi năm", [("hai mươi", "20", C)]),
    ("mười năm", [("mười", "10", C)]),
])
def test_nam_the_year_is_no_five(text, expected):
    assert vi(text) == expected


def test_nam_the_number_five():
    assert vi("năm trăm đồng") == [("năm trăm", "500", C)]  # vtudien.com, «trăm»: "Năm trăm đồng."
    assert vi("năm mươi ba") == [("năm mươi ba", "53", C)]  # Soha Tra Từ, «ba»


# Soha Tra Từ: «ba» "(Phương ngữ) cha": "thưa ba con đi học!"; «hai»: "anh Hai", "chị Hai"; «tám»: "gạo tám", "cơm tám";
# «chín»: "nồi khoai đã chín"; «tư»: "chuyện đời tư"; «mốt»: "chạy theo mốt"; «không»: "không ai". vtudien.com, «không»:
# "Nó không đến".
@pytest.mark.parametrize("text", ["thưa ba con đi học!", "anh Hai", "chị Hai", "gạo tám", "cơm tám", "nồi khoai đã chín",
                                  "chuyện đời tư", "chạy theo mốt", "Nó không đến", "năm nay"])
def test_a_common_word_is_no_number(text):
    assert vi(text) == []
    assert numbers_to_digits(text, "vi") == text


# Soha Tra Từ, «năm»: "nhà có năm người"; «phẩy»: "một phẩy năm (1,5)"; «không»: "thắng hai không"; «ba»: "ba trăm bảy (ba
# trăm bảy mươi)"; «vạn»: "mua một vạn gạch".
@pytest.mark.parametrize("text, values", [
    pytest.param("nhà có năm người", ["5"], id="lone năm"),
    pytest.param("âm năm", ["-5"], id="lone năm after âm"),
    pytest.param("thứ năm", ["5"], id="năm after thứ"),
    pytest.param("một phẩy năm", ["1.5"], id="năm after phẩy"),
    pytest.param("không phẩy hai", ["0.2"], id="không before phẩy"),
    pytest.param("ba trăm bảy", ["370"], id="a short form"),
    pytest.param("một vạn", ["10000"], id="vạn"),
])
@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#983: the vi reader misses this number")
def test_a_number_that_the_reader_misses(text, values):
    assert [v for _, v, _ in vi(text)] == values


# vtudien.com, «ba»: "Cha."; Soha Tra Từ, «chín»: "vườn cam chín đỏ".
@pytest.mark.parametrize("text", ["ba tôi đi làm", "vườn cam chín đỏ"])
@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#983: the vi reader takes a common word for a number")
def test_a_common_word_that_the_reader_takes_for_a_number(text):
    assert vi(text) == []


@pytest.mark.parametrize("text, expected", [
    ("ngày làm việc tám tiếng", [("tám", "8", 1.0)]),  # Soha Tra Từ, «tám»
    ("toà nhà có sáu tầng", [("sáu", "6", 1.0)]),  # Soha Tra Từ, «sáu»
    ("một tuần có bảy ngày", [("một", "1", 1.0), ("bảy", "7", 1.0)]),  # Soha Tra Từ, «bảy»
])
def test_a_number_word_in_a_phrase_is_a_sure_number(text, expected):
    assert sure(text, "vi") == expected


# Soha Tra Từ, «chục»: "mấy chục người"; «nghìn»: "mấy nghìn đồng". Each phrase states an amount with no exact number.
@pytest.mark.parametrize("text", ["mấy chục người", "mấy nghìn đồng", "hàng trăm người", "vài nghìn người", "hàng chục nghìn người",
                                  "vài triệu đồng", "mấy trăm nghìn đồng", "mấy mươi"])
def test_an_amount_with_no_exact_number_is_no_number(text):
    assert vi(text) == []
    assert numbers_to_digits(text, "vi") == text


def test_a_weekday_name_is_read_as_its_ordinal():
    # Soha Tra Từ, «thứ»: "từ dùng trước danh từ số lượng để chỉ ngày trong tuần": "thứ hai là ngày đầu tuần".
    # The day name is the ordinal word, so the reader gives the ordinal.
    assert vi("nghỉ học ngày thứ bảy") == [("thứ bảy", "7", O)]


def test_a_text_with_no_tone_marks_reads_no_number():
    assert vi("mot, bon, sau, bay, tam, chin, muoi") == []


def test_digits_with_the_marks_of_the_language():
    assert vi("1.234.567") == [("1.234.567", "1234567", C)]
    assert vi("3,14") == [("3,14", "3.14", "decimal")]

"""Vietnamese: the changed units after a ten, the word for an empty place, the regional pairs and the homographs.

Each expected spelling is typed from the CLDR 47 rbnf rules (scripts/cldr/vi.xml) or from a
dictionary example. The speller of this file is an implementation of the CLDR rules apart from
numtag. The sources are in numtag/lexicon/vi.json.
"""
import pytest
from helpers import read, sure

from numtag import SpokenForm, numbers_to_digits, spell, tag_mixed_measures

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


# Soha Tra Từ: «ba» "(Phương ngữ) cha": "thưa ba con đi học!"; «tám»: "gạo tám", "cơm tám";
# «chín»: "nồi khoai đã chín"; «tư»: "chuyện đời tư"; «mốt»: "chạy theo mốt"; «không»: "không ai". vtudien.com, «không»:
# "Nó không đến".
@pytest.mark.parametrize("text", ["thưa ba con đi học!", "gạo tám", "cơm tám", "nồi khoai đã chín",
                                  "chuyện đời tư", "chạy theo mốt", "Nó không đến", "năm nay"])
def test_a_common_word_is_no_number(text):
    assert vi(text) == []
    assert numbers_to_digits(text, "vi") == text


# Soha Tra Từ, «ba»: "ba trăm bảy (ba trăm bảy mươi)", "cao một mét ba (một mét ba mươi phân)": a digit right after a
# hundred or a scale word takes the next lower place. "lẻ" and "linh" stand before a unit.
@pytest.mark.parametrize("text, value", [
    ("ba trăm bảy", "370"), ("một nghìn hai", "1200"), ("một triệu hai", "1200000"), ("năm trăm hai", "520"),
    ("ba trăm lẻ bảy", "307"), ("một nghìn không trăm linh hai", "1002"), ("hai mươi ba", "23"), ("mười tư", "14"),
    ("năm chục", "50"),
])
def test_a_digit_after_a_place_word(text, value):
    assert vi(text) == [(text, value, C)]


# CLDR %spellout-cardinal: "x.x: ←← phẩy →→;", one word for each decimal.
DECIMALS = {"0.2": "không phẩy hai", "0.5": "không phẩy năm", "2.5": "hai phẩy năm", "5.2": "năm phẩy hai", "3.05": "ba phẩy không năm",
            "3.14": "ba phẩy một bốn", "-0.5": "âm không phẩy năm", "0.001": "không phẩy không không một",
            "100.25": "một trăm phẩy hai năm", "20.5": "hai mươi phẩy năm"}


@pytest.mark.parametrize("value, text", DECIMALS.items())
def test_a_decimal_is_written_and_read(value, text):
    assert first(value) == text
    assert vi(text) == [(text, value, "decimal")]


def test_a_decimal_counts_a_scale_word():
    assert vi("một phẩy năm triệu") == [("một phẩy năm triệu", "1500000", C)]
    assert vi("năm phẩy hai tỷ đồng") == [("năm phẩy hai tỷ", "5200000000", C)]


def test_a_last_decimal_that_is_also_the_year_is_not_sure():
    # "ba phẩy hai năm" is 3.25, and also 3.2 years. Soha Tra Từ, «phẩy»: "một phẩy năm (1,5)" has one decimal
    assert sure("ba phẩy hai năm", "vi") == [("ba phẩy hai năm", "3.25", 0.4)]
    assert sure("một phẩy năm", "vi") == [("một phẩy năm", "1.5", 1.0)]


# Soha Tra Từ, «năm»: "nhà có năm người"; «không»: "số không". vtudien.com: «băm»
# "Hà Nội băm sáu phố phường".
@pytest.mark.parametrize("text, values", [
    pytest.param("chỉ năm con", ["5"], id="năm before con, also the year of an animal"),
    pytest.param("không", ["0"], id="lone không"),
    pytest.param("băm sáu", ["36"], id="băm"),
    pytest.param("3 triệu 5", ["3500000"], id="digits in the short form"),
    pytest.param("ba tư tuổi", ["34"], id="34, and Ba Tư (Persia)"),
    pytest.param("bà ấy năm tư tuổi", ["54"], id="54, and the fourth year"),
    pytest.param("năm một chín bảy lăm", ["1975"], id="a year in digits"),
    pytest.param("hai trăm nghìn một trăm gam", ["200000", "100"], id="a price and a hundred"),
    pytest.param("phòng hai trăm một", ["201"], id="a room number with no lẻ"),
    pytest.param("xe buýt số một trăm bốn", ["104"], id="a route number with no lẻ"),
    pytest.param("một thế kỷ rưỡi", ["1", "0.5"], id="rưỡi after a noun of two words"),
    pytest.param("năm triệu chứng", ["5"], id="năm before a name of name_after_number"),
    pytest.param("năm giờ mới dậy", ["5"], id="năm giờ mới: five o'clock, not a year"),
    pytest.param("năm giờ đã dậy rồi", ["5"], id="năm giờ đã: five o'clock, not a year"),
])
@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#983: the vi reader misses this number")
def test_a_number_that_the_reader_misses(text, values):
    assert [v for _, v, _ in vi(text)] == values


# vtudien.com, «rưỡi»: "Từ đặt sau một đơn vị chỉ số để nói một nửa của đơn vị ấy: Một đồng rưỡi; Một tháng rưỡi", "Hai tháng rưỡi"
@pytest.mark.parametrize("text, count, value, unit", [
    ("hai tháng rưỡi", "2", "2.5", "tháng"), ("ba mươi tám độ rưỡi", "38", "38.5", "độ"), ("một đồng rưỡi", "1", "1.5", "đồng"),
    ("2 năm rưỡi", "2", "2.5", "năm"), ("năm tuần rưỡi", "5", "5.5", "tuần"), ("một trăm lẻ năm ngày rưỡi", "105", "105.5", "ngày"),
    # WikiMatrix and TED2020
    ("bảy ngày rưỡi", "7", "7.5", "ngày"), ("hai tiếng rưỡi", "2", "2.5", "tiếng"), ("12 cân rưỡi", "12", "12.5", "cân"),
])
def test_a_half_after_a_unit(text, count, value, unit):
    assert vi(text) == [(text.split(f" {unit}")[0], count, C), ("rưỡi", "0.5", "fraction")]
    assert [(m.text, m.value, m.unit) for m in tag_mixed_measures(text, "vi")] == [(text, value, unit)]


@pytest.mark.parametrize("text, values", [
    # one number with no unit, and half of the scale word
    ("hai triệu rưỡi", ["2500000"]), ("hai rưỡi", ["2.5"]), ("đến 2 rưỡi chiều", ["2.5"]), ("hai trăm rưỡi nghìn", ["250000"]),
    # the clock time 3:30 is no 3.5
    ("ba giờ rưỡi", ["3"]),
    # no count before the unit
    ("tháng rưỡi", []), ("gấp rưỡi", []), ("năm tháng rưỡi", []),
])
def test_a_half_with_no_counted_unit(text, values):
    assert [v for _, v, _ in vi(text)] == values
    assert tag_mixed_measures(text, "vi") == []


@pytest.mark.parametrize("text, digits", [
    ("hai tháng rưỡi", "2 tháng rưỡi"), ("đến hai rưỡi chiều", "đến 2 rưỡi chiều"), ("hai triệu rưỡi", "2500000"),
])
def test_the_word_for_a_half_stays_in_digits(text, digits):
    assert numbers_to_digits(text, "vi") == digits
    assert [v for _, v, _ in vi(digits)] == [v for _, v, _ in vi(text)]


# Soha Tra Từ, «năm»: "nhà có năm người"; vtudien.com: «nhóm» "Chia mỗi nhóm năm người", «lần» "năm lần bảy lượt", «chương» "sách có
# năm chương", «ngón» "Bàn tay năm ngón"
@pytest.mark.parametrize("text, values", [
    ("nhà có năm người", ["5"]), ("Chia mỗi nhóm năm người", ["5"]), ("sách có năm chương", ["5"]), ("bàn tay năm ngón", ["5"]),
    ("đã dặn đi dặn lại năm lần", ["5"]),
    # QED, TED2020 and WikiMatrix
    ("Có năm loại nhà xây dựng", ["5"]), ("Trong vòng năm tuần", ["5"]), ("Cả năm chiếc đã di chuyển", ["5"]), ("ba đến năm tiếng", ["3", "5"]),
    ("Có thêm năm người khác", ["5"]), ("Khoảng năm giây", ["5"]),
    # the year, or a part of another number
    ("50 năm cuộc đời", ["50"]), ("10 năm lần lượt là 90% và 86%", ["10", "90", "86"]), ("hai mươi năm người", ["20"]),
    ("hàng năm lần thứ hai", ["2"]), ("những năm bài hát", []), ("một phần năm giây", ["1"]), ("tháng năm người", []),
    ("thứ năm tuần này", ["5"]),
    # "mỗi năm người" is mostly "each year people", "là năm cuộc" the year of an event. The first five are from QED, TED2020 and WikiMatrix
    ("Bởi vì mỗi năm người thắng cuộc lại đến từ một nhóm bộ tộc khác.", ["1"]),
    ("tăng lương mỗi năm người tuyển dụng có thể dùng sự bí mật đó", []), ("hơn nữa mỗi năm người âm cũng chỉ lên có một lần", ["1"]),
    ("Đó là năm cuộc nội chiến kết thúc và cả một thập kí trước khi Albert Einstein được sinh ra!", ["1"]),
    ("Đây là năm cuộc tàn sát Wounded Knee diễn ra.", []),
    ("Đó là năm cuộc nội chiến", []), ("mỗi năm quả đạn", ["5"]), ("bao năm người ta vẫn thế", []), ("nửa năm người ta mới xong", []),
    # nouns that are not in the list: the year of an animal, months, days
    ("năm con Rồng", []), ("năm tháng qua", []), ("năm ngày", []),
])
def test_five_before_a_counted_noun(text, values):
    assert [v for _, v, _ in vi(text)] == values


@pytest.mark.parametrize("text, values", [
    pytest.param("Cứ mỗi năm người lại có một người mắc chứng khó đọc", ["5", "1"], id="mỗi năm người: five people, not each year"),
    pytest.param("cầu thủ Italia xuất sắc nhất năm lần thứ 5", ["5"], id="năm lần thứ: the year, not five times"),
])
@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#983: the vi reader takes the year for 5 or 5 for the year")
def test_five_or_the_year_that_the_reader_mistakes(text, values):
    assert [v for _, v, _ in vi(text)] == values


# vtudien.com, «trăm»: "Trăm hai (kng.; một trăm hai mươi, nói tắt)"; «sáu»: "Trăm sáu (kng.; sáu mươi chẵn)"; «hăm»: "Hai mươi (khi
# sau nó có hàng đơn vị từ 1 đến 9)", "Hăm lăm, hăm sáu"
@pytest.mark.parametrize("text, found", [
    ("trăm hai", [("trăm hai", "120", 1.0)]), ("trăm sáu", [("trăm sáu", "160", 1.0)]), ("trăm lẻ năm", [("trăm lẻ năm", "105", 1.0)]),
    ("trăm hai mươi người", [("trăm hai mươi", "120", 1.0)]), ("trăm hai người", [("trăm hai", "120", 0.4)]),
    ("hăm lăm tuổi", [("hăm lăm", "25", 1.0)]), ("hăm sáu", [("hăm sáu", "26", 1.0)]), ("ngày hăm ba tháng Chạp", [("hăm ba", "23", 1.0)]),
    # WikiMatrix
    ("Hăm mốt Lê Lai, hăm hai Lê Lợi", [("Hăm mốt", "21", 1.0), ("hăm hai", "22", 1.0)]), ("độ hăm lăm, hăm sáu", [("hăm lăm", "25", 1.0), ("hăm sáu", "26", 1.0)]),
    ("một trăm hăm sáu", [("một trăm hăm sáu", "126", 1.0)]), ("hai trăm sáu", [("hai trăm sáu", "260", 1.0)]),
])
def test_a_hundred_with_no_count_and_the_short_twenty(text, found):
    assert sure(text, "vi") == found


# vtudien.com: «trăm» "Bạc trăm", "Trăm mối bên lòng", "Trăm nghe không bằng một thấy"; «hăm» "Hăm giết"
@pytest.mark.parametrize("text, values", [
    ("trăm mối bên lòng", []), ("Trăm nghe không bằng một thấy", ["1"]), ("bạc trăm", []), ("trăm năm", []), ("cả trăm người", []),
    ("hàng trăm hai bên đường", ["2"]), ("nhiều trăm hai mươi", ["20"]), ("5 trăm hai mươi nghìn", ["20000"]),
    # percent before a number: "GDP giảm 2 phần trăm năm nay" is a line of TED2020
    ("GDP giảm 2 phần trăm năm nay.", ["2"]), ("giảm 5 phần trăm mười năm qua", ["5", "10"]), ("giảm 5 phần trăm hai mươi năm qua", ["5", "20"]),
    ("chiếm 90 phần trăm ba mươi người còn lại", ["90", "30"]), ("tăng ba phần trăm sáu tháng qua", ["3", "6"]),
    ("tám mươi phần trăm hai mươi phần trăm", ["80", "20"]), ("đạt 5 phần trăm lẻ năm", ["5"]),
    # vtudien.com, «hăm»: "kẻo cháu bé bị hăm" (nappy rash); «mốt»: 21 is "hăm mốt"
    ("bé bị hăm một tuần nay", ["1"]), ("bé bị hăm ba ngày nay", ["3"]), ("bé bị hăm hai tuần rồi", ["2"]), ("nó hăm một người", ["1"]), ("mấy trăm người", []), ("hăm giết", []), ("hăm doạ ba người", ["3"]),
])
def test_a_great_number_and_a_threat_hold_no_hundred_and_no_twenty(text, values):
    assert [v for _, v, _ in vi(text)] == values


# vtudien.com, «ba»: "Cha."; Soha Tra Từ, «chín»: "phải suy nghĩ cho thật chín rồi hãy làm"; vtudien.com, «năm ba»: "Vài ba".
@pytest.mark.parametrize("text", ["phải suy nghĩ cho thật chín rồi hãy làm", "năm ba bữa",
                                  "một trăm mấy", "hai chục mấy", "ông ba", "ba và con", "hôm qua ba nói"])
@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#983: the vi reader takes a common word for a number")
def test_a_common_word_that_the_reader_takes_for_a_number(text):
    assert vi(text) == []


# vtudien.com: «ba» "Cha.", «tôi» "Từ cá nhân tự xưng", «ơi» "Bố ơi!"; «chín» "Cơm chín", "cam chín vàng"; «chín chắn».
# Vietnamese Wikipedia: Ba Lan (Poland), Ba Đình (a district of Hà Nội), Hai Bà Trưng (the sisters Trưng).
@pytest.mark.parametrize("text", ["ba mẹ", "ba tôi đi làm", "ba ơi", "vườn cam chín đỏ", "cơm chín", "suy nghĩ chín chắn", "Ba Lan",
                                  "quận Ba Đình", "Hai Bà Trưng"])
def test_a_family_word_a_ripe_fruit_and_a_name_are_no_number(text):
    assert vi(text) == []
    assert numbers_to_digits(text, "vi") == text


# vtudien.com, «ba»: "Cha."; «lẻ»: "Riêng một mình", "Trơ trọi một mình"
@pytest.mark.parametrize("text", ["ba nói", "Ba nói đúng rồi", "Ba ơi, mở cửa"])
def test_the_father_who_speaks_is_no_number(text):
    assert vi(text) == []


@pytest.mark.parametrize("text, found", [
    ("gọi cho ba", ("ba", "3")), ("xe của ba", ("ba", "3")), ("ba đi làm", ("ba", "3")), ("hôm nay ba đi làm", ("ba", "3")),
    ("ba với mẹ", ("ba", "3")), ("ba đang ngủ", ("ba", "3")), ("Tôi đến một mình", ("một", "1")), ("Trơ trọi một mình", ("một", "1")), ("ba lô", ("ba", "3"))])
def test_the_father_alone_and_three_lots_are_no_sure_number(text, found):
    assert sure(text, "vi") == [(*found, 0.4)]


@pytest.mark.parametrize("text, values", [
    ("sáu chia cho ba", ["6", "3"]), ("mười hai chia cho ba?", ["12", "3"]), ("số này chia hết cho ba", ["3"]),
    ("chín là bội số của ba", ["9", "3"]), ("căn bậc hai của ba", ["2", "3"]), ("bình phương của ba", ["3"])])
def test_a_division_by_three_keeps_its_number(text, values):
    assert [v for _, v, _ in vi(text)] == values


@pytest.mark.parametrize("text, found", [
    ("Tháng ba đi làm lại", ("ba", "3")), ("cả ba đi làm", ("ba", "3")), ("tháng một mình đi Đà Lạt", ("một", "1")),
    ("cho ba người", ("ba", "3")), ("nhà của ba người", ("ba", "3")), ("phòng ba đang bận", ("ba", "3")),
    ("mười một mình", ("mười một", "11")), ("Kim đồng hồ chỉ năm giờ.", ("năm", "5")), ("đợi năm phút", ("năm", "5"))])
def test_a_number_beside_a_homograph_is_sure(text, found):
    assert sure(text, "vi") == [(*found, 1.0)]


@pytest.mark.parametrize("text, values", [("ba với ba là sáu", ["3", "3", "6"]), ("hai năm giờ mới gặp", ["2"]),
                                          ("mười năm giờ đã khác", ["10"]), ("mấy năm giờ mới gặp", []),
                                          ("hai giờ năm phút", ["2", "5"])])
def test_the_numbers_of_a_sum_and_of_years(text, values):
    assert [v for _, v, _ in vi(text)] == values


@pytest.mark.parametrize("text", ["thứ ba năm giờ chiều họp", "thứ hai năm giờ chiều", "ngày mười năm giờ sáng", "tháng ba năm giờ sáng"])
def test_five_o_clock_after_a_day_or_a_month(text):
    """"năm" after a number is also the year, so the 5 is not sure."""
    assert sure(text, "vi")[1:] == [("năm", "5", 0.4)]


def test_ba_em_has_two_meanings():
    # vtudien.com, «em»: "Có ba em, hai trai một gái." (three younger siblings); "ba em" is also "my father"
    assert sure("ba em", "vi") == [("ba", "3", 0.4)]


@pytest.mark.parametrize("text, expected", [
    ("ngày làm việc tám tiếng", [("tám", "8", 1.0)]),  # Soha Tra Từ, «tám»
    ("toà nhà có sáu tầng", [("sáu", "6", 1.0)]),  # Soha Tra Từ, «sáu»
    ("một tuần có bảy ngày", [("một", "1", 1.0), ("bảy", "7", 1.0)]),  # Soha Tra Từ, «bảy»
])
def test_a_number_word_in_a_phrase_is_a_sure_number(text, expected):
    assert sure(text, "vi") == expected


# Soha Tra Từ, «chục»: "mấy chục người"; «nghìn»: "mấy nghìn đồng". vtudien.com: «vài ba», «dăm ba», «năm ba», «một vài». Each phrase states an amount with no exact number.
@pytest.mark.parametrize("text", ["mấy chục người", "mấy nghìn đồng", "hàng trăm người", "vài nghìn người", "hàng chục nghìn người",
                                  "vài triệu đồng", "mấy trăm nghìn đồng", "mấy mươi", "vài ba người", "dăm ba quyển sách",
                                  "đôi ba lần", "năm ba người", "một vài người", "một số người", "mười mấy người",
                                  "hai mươi mấy", "năm mươi mấy", "vài ba nghìn người", "vài ba chục người"])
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


# Soha Tra Từ, «chục»: "số gộp chung mười đơn vị làm một"; English Wikipedia: "hai mươi • hai chục". So a digit and "chục" are a
# ten: 100 + 20. "mười hai chục" is twelve tens.
@pytest.mark.parametrize("text, value", [
    ("một trăm hai chục", "120"), ("ba trăm hai chục", "320"), ("hai trăm năm chục", "250"), ("hai trăm ba chục nghìn", "230000"),
    ("một triệu hai chục nghìn", "1020000"), ("mười hai chục", "120"), ("một trăm chục", "1000"), ("một chục", "10"),
])
def test_a_digit_and_chuc_are_a_ten(text, value):
    assert sure(text, "vi") == [(text, value, 1.0)]


def test_chuc_takes_no_unit_after_it():
    assert vi("giá hai chục năm trăm") == [("hai chục", "20", C), ("năm trăm", "500", C)]


# "năm" is the count of the scale word after it, as "bảy" is in "hai trăm bảy nghìn" (207000), and else it is the year.
@pytest.mark.parametrize("text, value", [
    ("một trăm năm nghìn", "105000"), ("một trăm năm triệu", "105000000"), ("năm trăm năm nghìn", "505000"),
    ("một triệu năm trăm năm nghìn", "1505000"), ("hai trăm bảy nghìn", "207000"), ("hai mươi năm nghìn", "25000"),
])
def test_nam_before_a_scale_word_goes_on_the_number(text, value):
    assert sure(text, "vi") == [(text, value, 1.0)]


@pytest.mark.parametrize("text, number, value", [
    ("một trăm năm nữa", "một trăm", "100"), ("một trăm năm trước", "một trăm", "100"), ("bốn nghìn năm lịch sử", "bốn nghìn", "4000"),
    ("hai mươi năm", "hai mươi", "20"),
])
def test_nam_after_a_round_number_is_the_year(text, number, value):
    assert vi(text) == [(number, value, C)]


# Soha Tra Từ: «mốt» "hai mốt (hai mươi mốt)", "hai trăm mốt (hai trăm mười)", "ba nghìn mốt"; «tư» "bốn tư (bốn mươi bốn)"; «lăm»
# "bốn lăm"; «chín» "chín sáu (kng; chín mươi sáu)"; «hai» "ba vạn hai (ba mươi hai nghìn)". vtudien.com: «tư» "Một trăm tư"; «nhăm»
# "Hai nhăm".
@pytest.mark.parametrize("text, value", [
    ("hai mốt", "21"), ("hai trăm mốt", "210"), ("ba nghìn mốt", "3100"), ("bốn tư", "44"), ("một trăm tư", "140"), ("năm trăm tư", "540"),
    ("ba triệu tư", "3400000"), ("một trăm tư nghìn", "140000"), ("bốn lăm", "45"), ("hai nhăm", "25"), ("hai lăm nghìn", "25000"),
    ("bốn trăm hai lăm", "425"), ("một nghìn chín trăm bảy lăm", "1975"), ("một trăm năm lăm", "155"),
])
def test_a_changed_digit_keeps_the_place_of_the_short_form(text, value):
    assert sure(text, "vi") == [(text, value, 1.0)]


# vtudien.com, «rưởi»: "để chỉ một nửa của mỗi số ấy: Một trăm rưởi; Một triệu rưởi"; «rưỡi»: "Một chục rưỡi".
@pytest.mark.parametrize("text, value", [
    ("một trăm rưởi", "150"), ("một triệu rưỡi", "1500000"), ("hai nghìn rưỡi", "2500"), ("một chục rưỡi", "15"), ("một vạn rưỡi", "15000"),
    ("hai trăm rưỡi nghìn", "250000"),
])
def test_a_half_after_a_place_word_is_half_of_it(text, value):
    assert sure(text, "vi") == [(text, value, 1.0)]


# Soha Tra Từ: «vạn» "số đếm, bằng mười nghìn"; «hai» "ba vạn hai (ba mươi hai nghìn)". vtudien.com, «bảy»: "Hai vạn bảy".
@pytest.mark.parametrize("text, value", [("một vạn", "10000"), ("ba vạn hai", "32000"), ("hai vạn bảy", "27000"), ("ba vạn chín nghìn", "39000")])
def test_van_is_ten_thousand(text, value):
    assert sure(text, "vi") == [(text, value, 1.0)]


def test_van_with_no_count_is_no_number():
    assert vi("hàng vạn cán bộ") == []  # vtudien.com, «vạn»


# vtudien.com: «lẻ» "Hai trăm lẻ năm", "Mua lẻ, bán lẻ", "Tiền lẻ"; «linh» "Linh thiêng". Linh is also a given name.
@pytest.mark.parametrize("text, expected", [
    ("hai trăm lẻ năm", [("hai trăm lẻ năm", "205", C)]),
    ("một nghìn không trăm linh năm", [("một nghìn không trăm linh năm", "1005", C)]),
    ("hai nghìn lẻ năm", [("hai nghìn lẻ năm", "2005", C)]),
    ("một trăm lẻ năm nghìn", [("một trăm lẻ năm nghìn", "105000", C)]),
    ("Linh năm nay hai mươi tuổi", [("hai mươi", "20", C)]),
    ("bán lẻ năm 2026", [("2026", "2026", C)]),
    ("tâm linh năm nay", []),
    ("số lẻ năm", []),
    ("tiền lẻ năm nghìn", [("năm nghìn", "5000", C)]),
])
def test_a_joiner_and_nam_read_only_inside_a_number(text, expected):
    assert vi(text) == expected


# vtudien.com: «ba rọi», «ba ba», «ba hoa», «ba gai», «chín muồi», «chín suối», «chín tới», «ba lô», «ba chỉ», «ba gác», «tư nhân», «tư liệu», «tư vấn».
# Vietnamese Wikipedia: Ba Vì, Ba Tri, Ba Tơ, Ba Tư (Iran).
@pytest.mark.parametrize("text", ["thịt ba rọi", "con ba ba", "ăn nói ba hoa", "anh chàng ba gai", "điều kiện đã chín muồi", "hồn về chín suối",
                                  "cơm mới chín tới", "đeo ba lô", "thịt ba chỉ", "xe ba gác", "núi Ba Vì", "nước Ba Tư", "Ba Tri", "Ba Tơ",
                                  "ba và mẹ", "ba của tôi", "số tư nhân", "năm bảy ngày", "sinh viên năm tư"])
def test_a_compound_and_a_place_name_are_no_number(text):
    assert vi(text) == []


@pytest.mark.parametrize("text, expected", [
    ("ba quả táo", [("ba", "3", 1.0)]),
    ("tháng chín tới", [("chín", "9", 1.0)]),
    ("ba lô hàng", [("ba", "3", 0.4)]),  # three lots, and also a backpack
    ("ba chỉ vàng", [("ba", "3", 0.4)]),  # three chỉ of gold, and also pork belly
    ("căn bậc ba của 27", [("ba", "3", 1.0), ("27", "27", 1.0)]),
    ("năm bảy lăm", [("bảy lăm", "75", 1.0)]),
])
def test_the_number_beside_a_compound_stays(text, expected):
    assert sure(text, "vi") == expected


@pytest.mark.parametrize("text, expected", [
    ("mười triệu tư liệu", [("mười triệu", "10000000", C)]),
    ("hai mươi tư vấn viên", [("hai mươi", "20", C)]), ("hai mươi tư nhân viên", [("hai mươi tư", "24", C)]),
    ("in tám mươi tư bản", [("tám mươi tư", "84", C)]), ("ba triệu phú", [("ba", "3", C)]),
    ("hai tỷ lệ", [("hai", "2", C)]), ("triệu phú", []), ("tỷ lệ", []),
])
def test_a_number_does_not_end_in_the_first_word_of_a_name(text, expected):
    assert vi(text) == expected


# vtudien.com, «ba»: "Thứ ba: Anh Ba, anh Tư"; «hai»: "Bác hai". The word is a birth order, and in "cho anh hai vé" a count.
@pytest.mark.parametrize("text, word, value", [("anh hai", "hai", "2"), ("chị hai", "hai", "2"), ("bác hai", "hai", "2"), ("anh ba", "ba", "3"),
                                               ("cô ba", "ba", "3"), ("dì ba", "ba", "3"), ("anh sáu", "sáu", "6"), ("chú bảy", "bảy", "7")])
def test_a_birth_order_name_is_not_sure(text, word, value):
    assert sure(text, "vi") == [(word, value, 0.4)]


def test_the_age_after_a_kinship_word_is_sure():
    assert sure("anh ba tuổi", "vi") == [("ba", "3", 1.0)]


# A choice from a menu. "số năm" is also "the number of years".
@pytest.mark.parametrize("text, expected", [
    ("số ba", [("ba", "3", 1.0)]), ("số tư", [("tư", "4", 1.0)]), ("chọn số năm", [("năm", "5", 0.4)]),
    ("cái thứ năm", [("thứ năm", "5", 1.0)]), ("số năm kinh nghiệm", []), ("thứ năm mươi", [("thứ năm mươi", "50", 1.0)]),
    ("tháng tư", [("tư", "4", 1.0)]), ("âm năm", [("âm năm", "-5", 1.0)]), ("lịch âm năm 2026", [("2026", "2026", 1.0)]),
])
def test_five_and_four_after_a_word_that_names_a_number(text, expected):
    assert sure(text, "vi") == expected


# Soha Tra Từ, «mốt»: "hai trăm mốt (hai trăm mười)". So the short form of 1 is "mốt", and "một" after a price counts its unit.
@pytest.mark.parametrize("text, expected", [
    ("lương mười triệu một tháng", ["10000000", "1"]), ("10 triệu một tháng", ["10000000", "1"]), ("hai trăm nghìn một ngày", ["200000", "1"]),
    ("năm mươi nghìn một ly", ["50000", "1"]), ("vé hai trăm một người", ["200", "1"]), ("hai triệu ba một tháng", ["2300000", "1"]),
    ("hai chục nghìn một chục trứng", ["20000", "10"]), ("một trăm lẻ một", ["101"]), ("hai trăm một nghìn", ["201000"]),
    ("một nghìn một trăm người", ["1100"]),
])
def test_mot_after_a_place_word_starts_a_new_number(text, expected):
    assert [(v, c) for _, v, c in sure(text, "vi")] == [(v, 1.0) for v in expected]


# 1200000 tickets, or a million for two tickets; 30010 eggs, or 30000 for ten.
@pytest.mark.parametrize("text, number, value", [
    ("một triệu hai vé", "một triệu hai", "1200000"), ("một trăm hai người", "một trăm hai", "120"),
    ("hai trăm ba con gà", "hai trăm ba", "230"), ("một trăm ba lô", "một trăm ba", "130"), ("ba mươi nghìn mười quả", "ba mươi nghìn mười", "30010"),
])
def test_a_price_and_a_count_is_not_sure(text, number, value):
    assert sure(text, "vi") == [(number, value, 0.4)]


@pytest.mark.parametrize("text, value", [
    ("một triệu hai", "1200000"), ("một triệu hai đồng", "1200000"), ("một triệu hai mỗi tháng", "1200000"), ("năm trăm tư vé", "540"),
    # vtudien.com: «nhé» "Từ đặt ở cuối câu", «ạ» "Em chào thầy ạ", «được» "làm được"; Vietnamese Wiktionary: «nha» "Nhé"
    ("một triệu hai nhé", "1200000"), ("một triệu hai ạ", "1200000"), ("một triệu hai nha", "1200000"), ("một triệu hai được không", "1200000"),
    ("năm hai nghìn hai mươi mốt dịch bùng phát", "2021"), ("hai nghìn không trăm hai mươi người", "2020"), ("một triệu mười nghìn đồng", "1010000"),
])
def test_a_price_with_no_count_after_it_is_sure(text, value):
    assert [(v, c) for _, v, c in sure(text, "vi")] == [(value, 1.0)]


# vtudien.com: «triệu chứng» "Triệu chứng bệnh thương hàn", «tỷ trọng», «tỉ suất», «tư thế», «tư cách», «tư bản», «nhân viên», «thế kỷ»,
# «chứng từ», «lệ phí».
@pytest.mark.parametrize("text, expected", [
    ("ba triệu chứng chính", ["3"]), ("ba triệu tập hội nghị", ["3"]), ("hai tỷ trọng", ["2"]), ("hai tỉ suất", ["2"]), ("hai tư thế", ["2"]),
    ("hai tư cách", ["2"]), ("một trăm tư nhân", ["100"]), ("hai mươi tư nhân viên", ["24"]), ("hai tư nhân viên", ["24"]),
    ("một trăm tư nhân viên", ["140"]), ("hai mươi tư thế kỷ", ["24"]), ("hai mươi tư bản", ["24"]), ("ba triệu chứng từ", ["3000000"]),
    ("mười tỷ lệ phí", ["10000000000"]),
])
def test_a_name_and_a_noun_after_a_number(text, expected):
    assert [(v, c) for _, v, c in sure(text, "vi")] == [(v, 1.0) for v in expected]


# Vietnamese Wikipedia, "504 (số)": "504 (năm trăm linh tư)". Soha Tra Từ, «linh»: "Đồng nghĩa" "lẻ".
@pytest.mark.parametrize("text, value", [("năm trăm linh tư", "504"), ("một trăm lẻ tư", "104"), ("một nghìn không trăm linh tư", "1004"),
                                         ("hai nghìn linh tư", "2004")])
def test_tu_after_a_joiner_is_four(text, value):
    assert sure(text, "vi") == [(text, value, 1.0)]


# Everyday sentences: prices, rents, recipes, addresses, telephone numbers, ages, health and times. Each value is worked out by hand.
@pytest.mark.parametrize("text, expected", [
    ("lương mười triệu một tháng", "10000000 1"),
    ("lương 10 triệu một tháng", "10000000 1"),
    ("hai trăm nghìn một ngày", "200000 1"),
    ("phòng này năm trăm nghìn một đêm", "500000 1"),
    ("cà phê năm mươi nghìn một ly", "50000 1"),
    ("ba triệu một cái", "3000000 1"),
    ("vé hai trăm một người", "200 1"),
    ("tiền nhà hai triệu ba một tháng", "2300000 1"),
    ("tiền thuê nhà bốn triệu rưỡi mỗi tháng", "4500000"),
    ("giá một trăm hai mươi nghìn đồng một ký", "120000 1"),
    ("thịt bò hai trăm năm mươi nghìn một cân", "250000 1"),
    ("xăng tăng lên hai mươi mốt nghìn năm trăm đồng một lít", "21500 1"),
    ("điện hết một triệu hai trăm năm mươi nghìn", "1250000"),
    ("lương cơ bản tám triệu, phụ cấp một triệu hai", "8000000 1200000"),
    ("thưởng Tết hai mươi lăm triệu", "25000000"),
    ("nhà bán ba tỷ hai", "3200000000"),
    ("căn hộ hai tỷ tám trăm triệu", "2800000000"),
    ("đất mười hai triệu một mét vuông", "12000000 1"),
    ("vay ngân hàng năm trăm triệu trong hai mươi năm", "500000000 20"),
    ("lãi suất sáu phẩy năm phần trăm", "6.5"),
    ("giảm giá ba mươi phần trăm", "30"),
    ("trả góp mười hai tháng, mỗi tháng một triệu rưỡi", "12 1500000"),
    ("xe máy bốn mươi hai triệu năm trăm nghìn", "42500000"),
    ("hai trăm gam bột mì", "200"),
    ("ba quả trứng và một trăm gam đường", "3 100"),
    ("hai thìa cà phê muối", "2"),
    ("nửa lít sữa và bốn quả trứng", "4"),
    ("đun sôi mười lăm phút", "15"),
    ("nướng ở một trăm tám mươi độ trong bốn mươi phút", "180 40"),
    ("cho hai trăm năm mươi mililit nước", "250"),
    ("ướp ba mươi phút rồi chiên", "30"),
    ("số nhà một trăm hai mươi ba đường Lê Lợi", "123"),
    ("số mười hai ngõ ba mươi tư phố Huế", "12 34"),
    ("ngõ bảy mươi sáu", "76"),
    ("tầng mười chín phòng một nghìn chín trăm lẻ hai", "19 1902"),
    ("phòng ba trăm linh tư", "304"),
    ("phường mười quận ba", "10 3"),
    ("quận một thành phố Hồ Chí Minh", "1"),
    ("quốc lộ một", "1"),
    ("xe buýt số ba mươi hai", "32"),
    ("số điện thoại không chín một hai ba bốn sáu bảy chín tám", "9 1 2 3 4 6 7 9 8"),
    ("gọi một một ba", "1 1 3"),
    ("cháu bé hai tuổi rưỡi", "2 0.5"),
    ("bà tôi tám mươi tư tuổi", "84"),
    ("anh ấy ba mươi ba tuổi", "33"),
    ("con gái mười tám tháng tuổi", "18"),
    ("chị tôi hai mươi chín tuổi, anh tôi ba mươi mốt tuổi", "29 31"),
    ("cụ thọ một trăm lẻ tư tuổi", "104"),
    ("ba triệu chứng chính của bệnh", "3"),
    ("có hai triệu chứng: sốt và ho", "2"),
    ("uống ngày ba lần, mỗi lần hai viên", "3 2"),
    ("uống hai viên một ngày", "2 1"),
    ("huyết áp một trăm hai mươi trên tám mươi", "120 80"),
    ("huyết áp mười hai trên tám", "12 8"),
    ("sốt ba mươi chín độ", "39"),
    ("sốt ba mươi tám độ rưỡi", "38 0.5"),
    ("nhịp tim bảy mươi hai lần một phút", "72 1"),
    ("tiêm hai mũi cách nhau bốn tuần", "2 4"),
    ("nặng sáu mươi lăm ký, cao một mét bảy", "65 1 7"),
    ("cân nặng ba ký hai", "3 2"),
    ("cao một mét sáu mươi lăm", "1 65"),
    ("đường huyết sáu phẩy hai", "6.2"),
    ("một trăm linh tư ca mắc mới", "104"),
    ("hai mươi tư nhân viên y tế", "24"),
    ("hai mươi tư giờ một ngày", "24 1"),
    ("họp lúc hai giờ ba mươi chiều", "2 30"),
    ("tàu chạy lúc mười chín giờ mười lăm", "19 15"),
    ("bốn giờ kém mười", "4 10"),
    ("thứ hai đến thứ sáu", "2 6"),
    ("từ hai đến ba ngày", "2 3"),
    ("hai ba lần một tuần", "2 3 1"),
    ("một nghìn chín trăm bảy mươi lăm", "1975"),
    ("sinh năm một chín tám mươi", "1 9 80"),
    ("thế kỷ hai mươi mốt", "21"),
    ("mua một trăm hai mươi cái ghế", "120"),
    ("đội bóng thắng ba một", "3 1"),
    ("tỷ số hai không", "2"),
    ("bớt cho em hai chục đi", "20"),
    ("ngày ba mươi tháng tư", "30 4"),
    ("dân số chín mươi tám triệu người", "98000000"),
    ("bán được hai nghìn ba trăm hai mươi tư chiếc", "2324"),
    ("từ một triệu đến một triệu rưỡi", "1000000 1500000"),
    ("hai trăm rưỡi một bát phở", "250 1"),
    ("bốn mươi lăm nghìn một tô phở", "45000 1"),
    ("một nghìn hai một cây kem", "1200 1"),
    ("hai triệu tám mỗi tháng", "2800000"),
])
def test_an_everyday_sentence(text, expected):
    assert [(v, c) for _, v, c in sure(text, "vi")] == [(v, 1.0) for v in expected.split()]

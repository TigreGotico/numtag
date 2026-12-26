"""Korean: the Sino-Korean and the native numerals, the spaces of 한글 맞춤법 and the homographs.

Each expected spelling is typed from the CLDR 47 rbnf rules (scripts/cldr/ko.xml), from the
headwords of 표준국어대사전 or from the examples of 한글 맞춤법 and 표준어 규정. The spellers of this
file are an implementation of the CLDR rules apart from numtag. The sources are in
numtag/lexicon/ko.json.
"""
import pytest
from helpers import read, sure

from numtag import SpokenForm, numbers_to_digits, spell

C, O = "cardinal", "ordinal"
DIGITS = "일이삼사오육칠팔구"
NATIVE_UNITS = ["", "하나", "둘", "셋", "넷", "다섯", "여섯", "일곱", "여덟", "아홉"]
NATIVE_TENS = ["", "열", "스물", "서른", "마흔", "쉰", "예순", "일흔", "여든", "아흔"]


def ko(text: str) -> list[tuple[str, str, str]]:
    return read(text, "ko")


def first(value: str, **options) -> str:
    return spell(value, "ko", first=True, **options)[0].text


def group(n: int) -> str:
    """One group below 10000: 일 drops before 십, 백 and 천 ("10: 십[→→];", "100: 백[→→];", "1000: 천[→→];")."""
    text = "".join(("" if digit == 1 else DIGITS[digit - 1]) + word
                   for place, word in ((1000, "천"), (100, "백"), (10, "십")) if (digit := n // place % 10))
    return text + (DIGITS[n % 10 - 1] if n % 10 else "")


def sino(n: int) -> str:
    """%spellout-cardinal-sinokorean: a space after each group of 만; 일 drops before 만 and stays before 억."""
    if n == 0:
        return "영"
    return " ".join(("" if count == 1 and word == "만" else group(count)) + word
                    for scale, word in ((10**16, "경"), (10**12, "조"), (10**8, "억"), (10**4, "만"), (1, ""))
                    if (count := n // scale % 10000))


def native(n: int) -> str:
    """%spellout-cardinal-native, 1 to 99, as one word (한글 맞춤법 제44항)."""
    return NATIVE_TENS[n // 10] + NATIVE_UNITS[n % 10]


# ovos-number-parser speaks the CLDR rule set spellout-cardinal-sinokorean for ko, so these are its words.
TYPED = {0: "영", 1: "일", 2: "이", 3: "삼", 4: "사", 5: "오", 6: "육", 7: "칠", 8: "팔", 9: "구", 10: "십", 11: "십일",
         12: "십이", 19: "십구", 20: "이십", 21: "이십일", 55: "오십오", 99: "구십구", 100: "백"}


def test_the_speller_of_this_file_writes_the_typed_words():
    assert {n: sino(n) for n in TYPED} == TYPED


def test_a_bare_number_from_0_to_100_is_sino_korean():
    assert {n: first(str(n)) for n in range(101)} == {n: sino(n) for n in range(101)}


def test_every_number_from_10_to_100_reads_back():
    wrong = [(n, sino(n), ko(sino(n))) for n in range(10, 101) if ko(sino(n)) != [(sino(n), str(n), C)]]
    assert wrong == []


# 한글 맞춤법 제44항 and its 해설 print the first three.
LARGE = {
    1234567898: "십이억 삼천사백오십육만 칠천팔백구십팔",
    2367295: "이백삼십육만 칠천이백구십오",
    73243786789276354: "칠경 삼천이백사십삼조 칠천팔백육십칠억 팔천구백이십칠만 육천삼백오십사",
    101: "백일", 110: "백십", 111: "백십일", 999: "구백구십구", 1000: "천", 1001: "천일", 1100: "천백", 2026: "이천이십육",
    9999: "구천구백구십구", 10000: "만", 11000: "만 천", 12345: "만 이천삼백사십오", 20000: "이만",
    100000: "십만", 1000000: "백만", 10000000: "천만", 100000000: "일억", 123456789: "일억 이천삼백사십오만 육천칠백팔십구",
    1000000000000: "일조",
}


def test_the_speller_of_this_file_writes_the_large_numbers():
    assert {n: sino(n) for n in LARGE} == LARGE


@pytest.mark.parametrize("n, text", LARGE.items())
def test_a_large_number_is_written_with_a_space_after_each_group_of_man(n, text):
    assert first(str(n)) == text


@pytest.mark.parametrize("n, text", LARGE.items())
def test_a_large_number_reads_back(n, text):
    assert ko(text) == [(text, str(n), C)]


# %spellout-cardinal-native: "1: 하나;", "20: 스물[→→];". 표준국어대사전 has each word of 1 to 10 and each ten.
NATIVE = {1: "하나", 2: "둘", 3: "셋", 4: "넷", 5: "다섯", 6: "여섯", 7: "일곱", 8: "여덟", 9: "아홉", 10: "열", 11: "열하나",
          12: "열둘", 20: "스물", 21: "스물하나", 30: "서른", 40: "마흔", 50: "쉰", 60: "예순", 70: "일흔", 80: "여든",
          90: "아흔", 99: "아흔아홉"}
# %spellout-cardinal-native-attributive: "1: 한;", "20: 스무;", "21: 스물[→→];".
ATTRIBUTIVE = {1: "한", 2: "두", 3: "세", 4: "네", 5: "다섯", 10: "열", 11: "열한", 12: "열두", 13: "열세", 14: "열네",
               20: "스무", 21: "스물한", 22: "스물두", 23: "스물세", 99: "아흔아홉"}


@pytest.mark.parametrize("n, text", NATIVE.items())
def test_the_native_variant(n, text):
    assert first(str(n), variant="native") == text


@pytest.mark.parametrize("n, text", ATTRIBUTIVE.items())
def test_the_attributive_case(n, text):
    assert first(str(n), case="attributive") == text


def test_every_native_number_from_1_to_99_reads_back():
    wrong = [(n, native(n), ko(native(n))) for n in range(1, 100) if ko(native(n)) != [(native(n), str(n), C)]]
    assert wrong == []


@pytest.mark.parametrize("n, text", [(n, text) for n, text in ATTRIBUTIVE.items() if n not in (1, 3, 4)])
def test_an_attributive_number_reads_before_its_unit_noun(n, text):
    assert ko(f"{text} 개") == [(text, str(n), C)]  # 한글 맞춤법 제43항: "한 개"


# 표준국어대사전 has 첫째 to 열째 as headwords; 표준어 규정 제6항 has 열두째 and 스물두째.
ORDINALS = {1: "첫째", 2: "둘째", 3: "셋째", 4: "넷째", 5: "다섯째", 6: "여섯째", 7: "일곱째", 8: "여덟째", 9: "아홉째",
            10: "열째", 12: "열두째", 13: "열셋째", 20: "스무째", 22: "스물두째"}
# 표준국어대사전, «둘째»: "순서가 두 번째가 되는 차례."; «셋째»: "세 번째"; «넷째»: "네 번째"; «열째»: "열 번째".
COUNT_ORDINALS = {1: "첫 번째", 2: "두 번째", 3: "세 번째", 4: "네 번째", 5: "다섯 번째", 10: "열 번째", 12: "열두 번째",
                  20: "스무 번째", 26: "스물여섯 번째", 99: "아흔아홉 번째", 100: "백 번째", 102: "백두 번째", 104: "백네 번째",
                  110: "백열 번째"}


@pytest.mark.parametrize("n, text", ORDINALS.items())
def test_an_ordinal_is_written_and_read(n, text):
    assert first(str(n), form=SpokenForm.ORDINAL) == text
    assert ko(text) == [(text, str(n), O)]


@pytest.mark.parametrize("n, text", COUNT_ORDINALS.items())
def test_the_count_variant_of_an_ordinal_is_written_and_read(n, text):
    assert first(str(n), form=SpokenForm.ORDINAL, variant="count") == text
    assert ko(text) == [(text, str(n), O)]


@pytest.mark.parametrize("text, value", [("2번째", "2"), ("2 번째", "2"), ("첫번째", "1"), ("두번째", "2"), ("세번째", "3")])
def test_an_ordinal_after_digits_or_in_one_word(text, value):
    assert ko(text) == [(text, value, O)]


def test_a_negative_number():
    assert first("-5") == "마이너스 오"  # "-x: 마이너스 →→;"
    assert ko("마이너스 삼십") == [("마이너스 삼십", "-30", C)]


# %spellout-cardinal-sinokorean: "x.x: ←←점→→→;", one word for each decimal and no space.
DECIMALS = {"3.14": "삼점일사", "0.5": "영점오", "-2.5": "마이너스 이점오", "0.05": "영점영오", "12.345": "십이점삼사오", "100.25": "백점이오",
            "10000.5": "만점오"}


@pytest.mark.parametrize("value, text", DECIMALS.items())
def test_a_decimal_is_one_word(value, text):
    assert first(value) == text
    assert ko(text) == [(text, value, "decimal")]


def test_a_decimal_of_the_native_variant_is_sino_korean():
    # %spellout-cardinal-native: "x.x: =%spellout-cardinal-sinokorean=;"
    assert first("3.14", variant="native") == "삼점일사"


def test_the_digit_by_digit_form_joins_only_the_decimal_word():
    assert first("12.5", form=SpokenForm.DIGITS) == "일 이점오"
    assert first("125", form=SpokenForm.DIGITS) == "일 이 오"


# 표준국어대사전: «점»10 "작고 둥글게 찍은 표." is also the point of a score, «이점»1 is "이로운 점.", «만점» is "규정한 점수에 꽉 찬 점수."
@pytest.mark.parametrize("text, expected", [
    ("이점이 있다", []), ("오점", []), ("만점", []), ("십 점 이십 점", ["10", "20"]), ("오십 점 육십 점", ["50", "60"])])
def test_a_score_is_no_decimal(text, expected):
    assert [v for _, v, _ in ko(text)] == expected


# 한글 맞춤법 제44항: "12억 3456만 7898"; 제43항: "숫자와 어울리어 쓰이는 경우에는 붙여 쓸 수 있다."
@pytest.mark.parametrize("text, number, value", [
    ("3만 원", "3만", 30000), ("3만원", "3만", 30000), ("100만 원", "100만", 10**6), ("10만 명", "10만", 10**5),
    ("3천 원", "3천", 3000), ("3백 원", "3백", 300), ("3십 분", "3십", 30), ("50억 원", "50억", 50 * 10**8),
    ("1만 5천 원", "1만 5천", 15000), ("1만5천원", "1만5천", 15000), ("1만오천원", "1만오천", 15000),
    ("5백만 원", "5백만", 5 * 10**6), ("1천 5백만 원", "1천 5백만", 15 * 10**6), ("2천억 원", "2천억", 2000 * 10**8),
    ("1억 2천만 원", "1억 2천만", 120 * 10**6), ("1조 5000억 원", "1조 5000억", 15 * 10**11),
    ("12억 3456만 7898", "12억 3456만 7898", 1234567898), ("12억3456만7898", "12억3456만7898", 1234567898),
    ("2만 5000원", "2만 5000", 25000), ("1.5만 원", "1.5만", 15000)])
def test_a_scale_word_after_digits_is_part_of_the_number(text, number, value):
    assert ko(text) == [(number, str(value), C)]


def test_digits_with_a_scale_word_are_written_in_digits():
    assert numbers_to_digits("3만 원 주세요", "ko") == "30000 원 주세요"


# 표준국어대사전: «조각»1, «경기»11, «만큼», «조건»2, «조합»1, «조끼»2, «경주»4, «백화점» and «천사»4 start with a scale word and are nouns.
@pytest.mark.parametrize("text, value", [("5조각", "5"), ("3경기", "3"), ("5만큼", "5"), ("3년만에", "3"),
                                         ("3조건", "3"), ("3조합", "3"), ("1조끼", "1"), ("3경주", "3"), ("2백화점", "2"), ("3천사", "3"),
                                         ("2조항", "2"), ("5경우", "5"), ("3경험", "3"), ("2조카", "2"), ("3천재", "3")])
def test_a_noun_after_digits_that_holds_a_scale_word(text, value):
    assert [v for _, v, _ in ko(text)] == [value]


@pytest.mark.parametrize("text, value", [("3천사백원", 3400), ("2조사천억 원", 2 * 10**12 + 4000 * 10**8), ("3조 원", 3 * 10**12), ("2백 원", 200)])
def test_a_scale_word_that_starts_such_a_noun_still_counts(text, value):
    assert [v for _, v, _ in ko(text)] == [str(value)]


# «만»6: "시기나 햇수를 꽉 차게 헤아림을 이르는 말."
def test_man_before_an_age_in_digits_is_no_ten_thousand():
    assert ko("만 18세 이상") == [("18", "18", C)]
    assert numbers_to_digits("만 18세 이상", "ko") == "만 18세 이상"
    assert ko("만 원") == [("만", "10000", C)]


# 한글 맞춤법 제41항: "조사는 그 앞말에 붙여 쓴다."
@pytest.mark.parametrize("text, number, value", [
    ("첫 번째로", "첫 번째로", 1), ("두 번째로", "두 번째로", 2), ("세 번째로 할게요", "세 번째로", 3), ("네 번째를 골라 줘", "네 번째를", 4),
    ("세번째로", "세번째로", 3), ("첫번째는", "첫번째는", 1), ("열두 번째의", "열두 번째의", 12), ("3번째로", "3번째로", 3),
    ("2 번째부터", "2 번째부터", 2), ("다섯 번째요", "다섯 번째요", 5)])
def test_an_ordinal_with_a_particle(text, number, value):
    assert ko(text) == [(number, str(value), O)]


def test_two_numbers_with_scale_words_stay_two():
    # after 억, 조 and 경 the next group has its own scale word (제44항: "12억 3456만 7898")
    assert "3000000000002" not in [v for _, v, _ in ko("3조 2항")]
    assert [v for _, v, _ in ko("1만 원 5천 원")] == ["10000", "5000"]
    assert [v for _, v, _ in ko("3만-5만 원")] == ["30000", "50000"]


# 한글 맞춤법 제43항, 해설: "(제)육십칠 번(원칙)"; 제45항, 해설: "천 원 내지 이천 원", "열 명 내지 스무 명".
@pytest.mark.parametrize("text, expected", [
    ("만 원", [("만", "10000", 1.0)]),
    ("천 원 내지 이천 원", [("천", "1000", 1.0), ("이천", "2000", 1.0)]),
    ("열 명 내지 스무 명", [("열", "10", 1.0), ("스무", "20", 1.0)]),
    ("육십칠 번", [("육십칠", "67", 1.0)]),
    ("두 시 삼십 분", [("두", "2", 1.0), ("삼십", "30", 1.0)]),
])
def test_a_numeral_before_a_unit_noun_is_a_sure_number(text, expected):
    assert sure(text, "ko") == expected


# 표준국어대사전: «이»5 is the pronoun "this", «일»1 is "work", «네»3 is the answer "yes", «오»2 is an interjection, «팔»1 is
# "arm", «한»5 is a feeling, «만일»1 is "if", «만»12 is the particle "only".
@pytest.mark.parametrize("text", ["이 사람", "네", "네, 알겠습니다", "오, 좋아", "내가 한 일", "일이 많다", "팔이 아프다",
                                  "만일 비가 오면", "하나만 주세요", "열만 주세요", "사이", "오이", "이사",
                                  # a native ten takes a native unit ("20: 스물[→→];", "2: 둘;"), so 이 is the particle
                                  "열이 나요", "일흔이 넘은", "서른이 되면", "열사",
                                  # «구경»1, «구조»5, «백조»1, «천사»4, «열»5 (a fever), «쉬다»2 (a hoarse voice)
                                  "구경 가자", "영화 구경 가자", "구조 헬기", "백조가 난다", "백조 한 마리", "천사 같은 아이",
                                  "열 나요", "열 좀 재 줘", "쉰 목소리", "쉰 냄새가 나요"])
def test_a_common_word_is_no_number(text):
    assert ko(text) == []
    assert numbers_to_digits(text, "ko") == text


# 표준국어대사전: «이만»2 "이 정도로 하고.", «백일»2 "백 번째 되는 날", «이천»5 and «사천»5 are cities, «이백»2 is a poet, «오만»1
# "매우 종류가 많은", «천만» in "천만 다행"; 일만 is also "only work", and 이 after a number is also the particle.
@pytest.mark.parametrize("text", ["이만 갈게요", "일만 하지 마", "백일 잔치", "이천 시청", "사천 요리", "이백 시인", "오만 가지", "천만 다행",
                                  "구조", "천사", "열"])
def test_a_number_that_is_also_a_common_word_is_not_sure(text):
    assert [m[2] for m in sure(text, "ko")] == [0.4]


@pytest.mark.parametrize("text, value", [("이만 원", "20000"), ("이만 원을 주세요", "20000"), ("이천 명", "2000"), ("쉰 살", "50"),
                                         ("열 시간", "10"), ("구조 원", str(9 * 10**12)), ("이만 삼천", "23000")])
def test_a_homograph_before_a_unit_noun_is_a_sure_number(text, value):
    assert [m[1:] for m in sure(text, "ko")] == [(value, 1.0)]


# 표준국어대사전: «구경하다» "흥미나 관심을 가지고 보다.", «구조하다»2, «이만하다»2 "상태, 모양, 성질 따위의 정도가 이러하다.", «오만하다»,
# «천하다»1 "지체, 지위 따위가 낮다.", «일조하다», «만하다», «만두»1 (food). 한 is also the end of the form before a noun.
@pytest.mark.parametrize("text", ["구경한 영화", "구조한 사람", "이만한 크기", "이만한 일로", "오만한 태도", "천한 신분", "일조한 사람", "갈 만한 데",
                                  "구조한 개", "구조한 마리", "구경한 개", "오만한 명", "구조한",
                                  "이만한 일", "할 만한 일", "할 만한 말", "구조한 분", "천한 사람",
                                  "맛있는 이만두", "만세 삼창", "십만세"])
def test_a_word_that_ends_in_a_numeral_syllable_is_no_number(text):
    assert ko(text) == []


@pytest.mark.parametrize("text, value", [("천한 명", 1001), ("이만한 명", 20001), ("백한 번", 101), ("백한 사람", 101),
                                         ("이만두 명", 20002), ("백세 명", 103), ("백만이 원", 1000002)])
def test_a_numeral_syllable_before_a_unit_noun_is_the_last_digit(text, value):
    assert [m[1:] for m in sure(text, "ko")] == [(str(value), 1.0)]


@pytest.mark.parametrize("text, value", [("천한", 1001), ("이만한", 20001), ("백한", 101), ("이만두", 20002), ("백세", 103), ("오천만이", 50000002)])
def test_a_numeral_syllable_at_the_end_of_the_whole_text_is_not_sure(text, value):
    assert sure(text, "ko") == [(text, str(value), 0.4)]


# 표준국어대사전: «이»25 is the particle of the subject, so "오천만이 산다" is "50 million live (there)".
@pytest.mark.parametrize("text", ["오천만이 산다", "이백만이 넘는", "삼십만이 왔다", "일억이 넘는", "이억이 필요하다", "백이 넘는", "삼천이 넘는", "이조이",
                                  "백점이 넘는", "백십점이 나왔다", "이백점이 넘는다", "구십점이 넘는"])
def test_a_number_with_the_particle_i_is_not_sure(text):
    assert [m[2] for m in sure(text, "ko")] == [0.4]


@pytest.mark.parametrize("text", ["구경이 재미있다", "만점이 나왔다", "이경이 지났다"])
def test_a_noun_with_the_particle_i_is_no_number(text):
    assert ko(text) == []


# 한글 맞춤법 제44항: "십이억 삼천사백오십육만 칠천팔백구십팔". The reader reads no lone digit after the space.
@pytest.mark.parametrize("text", ["칠십육만 삼", "오조 삼천백십팔억 육천삼백삼십이만 일", "이만 삼", "육천삼백삼십이만 한 번째"])
def test_a_number_that_lost_its_last_digit_is_not_sure(text):
    assert [m[2] for m in sure(text, "ko")] == [0.4]


@pytest.mark.parametrize("text, value", [("칠십육만 칠천팔백세 번째", 767803), ("백세 번째", 103), ("이백세 번째", 203)])
def test_an_ordinal_that_ends_in_se(text, value):
    assert ko(text) == [(text, str(value), O)]


# 표준국어대사전: «몇» "그리 많지 않은 얼마만큼의 수를 막연하게 이르는 말."; «수백»4 "백의 여러 배가 되는 수."
@pytest.mark.parametrize("text", ["수백 명", "수천 명", "수만 원", "수십만 명", "수백만 원", "몇 십 명", "몇 백 명", "몇 천 원", "몇 만 원",
                                  "몇 십만 명", "몇 백만 원", "몇백 명", "몇십만 원"])
def test_an_amount_with_no_exact_number_is_no_number(text):
    assert ko(text) == []
    assert numbers_to_digits(text, "ko") == text


# 표준국어대사전, «세»9: "나이를 세는 단위." After a number the word is the unit noun.
def test_se_after_a_number_is_the_unit_of_age():
    assert ko("이십 세") == [("이십", "20", C)]
    assert ko("20 세") == [("20", "20", C)]


# 한글 맞춤법 제43항: "다만, 순서를 나타내는 경우나 숫자와 어울리어 쓰이는 경우에는 붙여 쓸 수 있다."
@pytest.mark.parametrize("text, value", [("80원", "80"), ("10개", "10"), ("7미터", "7"), ("2 학년", "2")])
def test_digits_with_a_unit_noun(text, value):
    assert [v for _, v, _ in ko(text)] == [value]


def test_a_unit_noun_that_is_also_a_numeral_is_no_part_of_the_number():
    # 한글 맞춤법 제43항, 해설: "이천십팔 년 오 월 이십 일(원칙)": 일 is the day.
    assert [v for _, v, _ in ko("이천십팔 년 십이 월 이십 일")] == ["2018", "12", "20"]


# 한글 맞춤법 제43항: "(제)삼 층(원칙) / 삼층(허용)", "한 개", "두시 삼십분 오초"; 제44항: "12억 3456만 7898".
@pytest.mark.parametrize("text, values", [
    pytest.param("삼 층", ["3"], id="a lone Sino-Korean digit"),
    pytest.param("한 개", ["1"], id="한"),
    pytest.param("집 세 채", ["3"], id="세"),
    pytest.param("자동차 네 대", ["4"], id="네"),
    pytest.param("만 일", ["10001"], id="a lone digit after 만"),
    pytest.param("삼십층", ["30"], id="a unit noun written together"),
    pytest.param("이만 삼", ["20003"], id="a lone digit after a scale word"),
])
@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#982: the ko reader misses this number")
def test_a_number_that_the_reader_misses(text, values):
    assert [v for _, v, _ in ko(text)] == values


# 표준국어대사전, «만»6: "시기나 햇수를 꽉 차게 헤아림을 이르는 말."; «세»: "나이를 세는 단위."
@pytest.mark.parametrize("text, values", [
    ("만 이십 세", ["20"]), ("만 이십 세 이상", ["20"]), ("만 열여덟 살", ["18"]), ("만 5세 아동", ["5"]),
    ("만 육십오 세부터", ["65"]), ("올해 만 서른다섯 살이다", ["35"]),
    # no age: 10000 + 20 won, and 10000 + 20 people
    ("만 이십 원", ["10020"]), ("만 이십 명", ["10020"]),
    # 15000 years: no age of a person
    ("만 오천 살 먹은 나무", ["15000"]), ("만 이천 세", ["12000"]), ("만 세 살", [])])
def test_man_before_an_age_is_the_word_for_full_years(text, values):
    assert [v for _, v, _ in ko(text)] == values


# «만»6 "시기나 햇수를 꽉 차게 헤아림을 이르는 말." (a full 20 years).
@pytest.mark.parametrize("text, values", [
    ("3조 2항", ["3", "2"]), ("2조로 나누다", ["2"]), ("30여만 명", []),
    ("일흔이 넘은", ["70"]), ("오십이 넘은", ["50"]), ("10만여 명", []), ("3~5만 원", ["30000", "50000"]),
    ("마이너스 만 이", ["-10002"]), ("천한 살", ["1001"]), ("3천사람", ["3000"]), ("만 30원", ["10030"])])
@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#982: the ko reader reads this text wrong")
def test_a_text_that_the_reader_reads_wrong(text, values):
    assert [v for _, v, _ in ko(text)] == values

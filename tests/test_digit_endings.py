"""A case ending behind a hyphen changes no value: pl "30-stu" (#1090), ru "5-ти тысяч" and et "2 mln-i" (#1075)."""
import pytest

from numtag import tag_numbers


def read(text, lang):
    return [(m.text, m.value) for m in tag_numbers(text, lang)]


@pytest.mark.parametrize("lang, text, expected", [
    ("pl", "Ali Baba i 40-stu rozbójników", [("40", "40")]),
    ("pl", "grupa 20-stu osób", [("20", "20")]),
    ("pl", "16-sto letni chłopak", [("16", "16")]),
    ("pl", "20-tu żołnierzy", [("20", "20")]),
    ("pl", "z 5-ciu 200 osób", [("5", "5"), ("200", "200")]),
    ("pl", "wypłatę 10-ciu miliardów dolarów", [("10-ciu miliardów", "10000000000")]),
    ("pl", "I co z tymi 5-ma milionami?", [("5-ma milionami", "5000000")]),
    ("pl", "ponad 30-stu tysięcy ludzi", [("30-stu tysięcy", "30000")]),
    ("pl", "na wysokości 8-miu kilometrów", [("8", "8")]),
    ("pl", "około 7-miu tysięcy", [("7-miu tysięcy", "7000")]),
    ("pl", "z 5-cioma tysiącami", [("5-cioma tysiącami", "5000")]),
    ("pl", "15-nastu tysięcy", [("15-nastu tysięcy", "15000")]),
    ("ru", "Где-то около 5-ти тысяч.", [("5-ти тысяч", "5000")]),
    ("ru", "чек на 30-ть тысяч", [("30-ть тысяч", "30000")]),
    ("ru", "с беднейшими 2-мя миллиардами", [("2-мя миллиардами", "2000000000")]),
    ("ru", "около 5-и миллиардов клеток", [("5-и миллиардов", "5000000000")]),
    ("ru", "Я знаю тебя с 16-ти лет.", [("16", "16")]),
    ("uk", "трохи більше 10-ти мільйонів", [("10-ти мільйонів", "10000000")]),
    ("uk", "більше 32-ох мільйонів людей", [("32-ох мільйонів", "32000000")]),
    ("uk", "ще 84-ьох мільйонів", [("84-ьох мільйонів", "84000000")]),
    ("uk", "35-тьма мільярдами доларів", [("35-тьма мільярдами", "35000000000")]),
    ("cs", "před 50-ti miliony lety", [("50-ti miliony", "50000000")]),
    ("cs", "do 20-ti minut", [("20", "20")]),
    ("bg", "да изхарча 10-те хиляди", [("10-те хиляди", "10000")]),
    ("bg", "въпроса със 100-те милиона", [("100-те милиона", "100000000")]),
    ("bg", "през 90-те години", [("90", "90")]),
    ("lt", "Dėl 30-ies tūkstančių", [("30-ies tūkstančių", "30000")]),
    ("lt", "tai 90-ties milijonų", [("90-ties milijonų", "90000000")]),
    ("lt", "Štai pasiūlymas 20-čiai milijonų.", [("20-čiai milijonų", "20000000")]),
    ("lt", "3-jų milijardų žmonių", [("3-jų milijardų", "3000000000")]),
    ("et", "2 mln-i eurot", [("2 mln", "2000000")]),
    ("et", "2 mln-it", [("2 mln", "2000000")]),
    ("et", "2 mld-i eurot", [("2 mld", "2000000000")]),
    ("et", "2,52 miljonit elanikku (23 % Mali ca 10,8 mln-st)", [("2,52 miljonit", "2520000"), ("23", "23"),
                                                                 ("10,8 mln", "10800000")]),
    ("et", "10 mld-t eurot", [("10 mld", "10000000000")]),
    ("et", "25-le uue kaardi omanikule", [("25", "25")]),
])
def test_an_ending_is_no_number(lang, text, expected):
    assert read(text, lang) == expected


@pytest.mark.parametrize("lang, text, expected", [
    ("pl", "dla stu osób", [("stu", "100")]),
    ("pl", "40-tysięczny tłum", [("40-tysięczny", "40000")]),
    ("pl", "miasto 100-tysięczne", [("100-tysięczne", "100000")]),
    ("pl", "30 stu", [("30", "30"), ("stu", "100")]),
    ("ru", "5-й миллион", [("5-й", "5"), ("миллион", "1000000")]),
    ("uk", "7-ма армія", [("7", "7")]),
    ("uk", "10-те тисячоліття", [("10", "10")]),
    ("bg", "5-та армия", [("5-та", "5")]),
    ("et", "2 mln eurot", [("2 mln", "2000000")]),
    ("et", "2 mln-aastane", [("2 mln", "2000000")]),
])
def test_other_words_behind_a_number_stay(lang, text, expected):
    assert read(text, lang) == expected

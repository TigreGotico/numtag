"""An ordinal after a number and the word for "and" is a number apart: ru "20 и вторая половина" (#1119)."""
import pytest

from numtag import tag_numbers


def read(text, lang):
    return [(m.text, m.value) for m in tag_numbers(text, lang)]


@pytest.mark.parametrize("lang, text, count, ordinal, value", [
    # WikiMatrix of OPUS
    ("ru", "первый в 1992 и второй в 2012", "1992", "второй", "2"),
    ("bg", "поставената под номер 2 и трета в света", "2", "трета", "3"),
    ("bg", "място в Billboard 200 и трето в Канада", "200", "трето", "3"),
    ("bg", "от 1790 и третият с нечетима дата", "1790", "третият", "3"),
    ("it", "fu sesto in 350 e terzo in 500", "350", "terzo", "3"),
    ("it", "quinto nel 1981 e quarto nel 1982", "1981", "quarto", "4"),
    ("es", "cuarto en 1998 y séptimo en 1997", "1998", "séptimo", "7"),
    ("es", "tercer top 10 y quinto top 20", "10", "quinto", "5"),
    ("pt", "em 2009 e 2011 e quarto em 2012", "2011", "quarto", "4"),
    ("pt", "terceiros em outros dois e sétimo ou melhores", "dois", "sétimo", "7"),
    ("en", "Chile at position number 20 and first in transparency", "20", "first", "1"),
    # written for this test
    ("ru", "после 20 и вторая половина", "20", "вторая", "2"),
    ("ru", "в группе 5-ти и третья группа", "5", "третья", "3"),
    ("ru", "их было пять и третья группа", "пять", "третья", "3"),
    ("bg", "след 20 и втората половина", "20", "втората", "2"),
    ("pl", "w grupie 5 i trzecia grupa", "5", "trzecia", "3"),
    ("ca", "grup 5 i cinquè grup", "5", "cinquè", "5"),
    ("fa", "گروه ۵ و سوم گروه", "۵", "سوم", "3"),
    ("fa", "20 و سوم", "20", "سوم", "3"),
    ("hr", "nakon 20 i druga polovica", "20", "druga", "2"),
    ("sr", "posle 20 i druga polovina", "20", "druga", "2"),
    ("en", "the 100 and first day", "100", "first", "1"),
])
def test_the_ordinal_stands_apart(lang, text, count, ordinal, value):
    found = read(text, lang)
    at = found.index((ordinal, value))
    assert found[at - 1][0] == count


@pytest.mark.parametrize("lang, text, mention, value", [
    ("ru", "пять и одна вторая", "пять и одна вторая", "5.5"),
    ("ru", "20 и четверть", "20 и четверть", "20.25"),
    ("ru", "три целых и третья", "три целых и третья", "10/3"),
    ("bg", "пет и една трета", "пет и една трета", "16/3"),
    ("bg", "сто и втора година", "сто и втора", "102"),
    ("pl", "pięć i jedna trzecia", "pięć i jedna trzecia", "16/3"),
    ("pl", "pięć i ćwierć", "pięć i ćwierć", "5.25"),
    ("it", "cinque e un terzo", "cinque e un terzo", "16/3"),
    ("es", "a las cuatro y cuarto", "cuatro y cuarto", "4.25"),
    ("es", "Son las 4 y cuarto.", "4 y cuarto", "4.25"),
    ("es", "cinco y tercio", "cinco y tercio", "16/3"),
    ("es", "cinco y tercera parte", "cinco y tercera parte", "16/3"),
    ("ca", "les quatre i quart", "quatre i quart", "4.25"),
    ("gl", "as oito e cuarto da maña", "oito e cuarto", "8.25"),
    ("ast", "Les dos y cuartu.", "dos y cuartu", "2.25"),
    ("el", "Είναι έξι και τέταρτο.", "έξι και τέταρτο", "6.25"),
    ("pt", "dois mil e terço", "dois mil e terço", "6001/3"),
    ("pt", "dois milhões e quarto", "dois milhões e quarto", "2000000.25"),
    ("fa", "پنج و یک سوم", "پنج و یک سوم", "16/3"),
])
def test_a_part_stays_a_part(lang, text, mention, value):
    assert (mention, value) in read(text, lang)


@pytest.mark.parametrize("lang, text, value", [
    ("bg", "двадесет и трети", "23"), ("fa", "بیست و سوم", "23"), ("hr", "dvadeset i treći", "23"), ("sr", "dvadeset i treći", "23"),
    ("es", "treinta y un", "31"), ("en", "one hundred and first", "101"), ("pt", "vinte e um avos", "1/21"), ("it", "ventitré", "23"),
])
def test_number_words_stay_one_number(lang, text, value):
    assert read(text, lang) == [(text, value)]

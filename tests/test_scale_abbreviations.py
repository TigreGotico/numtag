"""Short scale words behind digits: "3 Mio." is 3 x 10^6. The forms are the short compact decimals of Unicode CLDR 47."""
import pytest

from helpers import sure
from numtag import Scale, numbers_to_digits, tag_numbers


@pytest.mark.parametrize("text, lang, found, value", [
    ("Sales rose to $3bn.", "en", "3bn", "3000000000"), ("7 bn people", "en", "7 bn", "7000000000"),
    ("a $1.5tn plan", "en", "1.5tn", "1500000000000"), ("it cost £3m", "en", "3m", "3000000"), ("$250k a year", "en", "250k", "250000"),
    ("raised $3M", "en", "3M", "3000000"), ("€2B in sales", "en", "2B", "2000000000"),
    ("Es kostet 3 Mio. Euro.", "de", "3 Mio.", "3000000"), ("3,5 Mrd. Euro", "de", "3,5 Mrd.", "3500000000"),
    ("20 Tsd. Stück", "de", "20 Tsd.", "20000"), ("3 Mio Euro", "de", "3 Mio", "3000000"), ("$3BN", "en", "3BN", "3000000000"), ("5 mrd. forint", "hu", "5 mrd", "5000000000"), ("5 Mrd. Euro", "lb", "5 Mrd.", "5000000000"),
    ("Costa 5 mln di euro.", "it", "5 mln", "5000000"), ("2,5 Mld di euro", "it", "2,5 Mld", "2500000000"),
    ("2 mln. euro", "nl", "2 mln.", "2000000"), ("4 mld euro", "nl", "4 mld", "4000000000"),
    ("5 mio. kr.", "da", "5 mio.", "5000000"), ("2 mia. kroner", "da", "2 mia.", "2000000000"),
    ("5 mill. kroner", "nb", "5 mill.", "5000000"), ("3 mn kronor", "sv", "3 mn", "3000000"), ("4 md kronor", "sv", "4 md", "4000000000"),
    ("5 milj. euroa", "fi", "5 milj.", "5000000"), ("5 mln eurot", "et", "5 mln", "5000000"), ("2 trln eurot", "et", "2 trln", "2000000000000"),
    ("5 mlrd. eurų", "lt", "5 mlrd.", "5000000000"), ("5 milj. eiro", "lv", "5 milj.", "5000000"),
    ("5 mil. lei", "ro", "5 mil.", "5000000"), ("5 млн. лева", "bg", "5 млн.", "5000000"), ("1 хил. лева", "bg", "1 хил.", "1000"), ("5 mil. eura", "hr", "5 mil.", "5000000"),
    ("5 mio. evrov", "sl", "5 mio.", "5000000"), ("5 млрд динара", "sr", "5 млрд", "5000000000"),
    ("5 Mrd forint", "hu", "5 Mrd", "5000000000"), ("5 Mn TL", "tr", "5 Mn", "5000000"), ("5 mln manat", "az", "5 mln", "5000000"),
    ("5 jt rupiah", "id", "5 jt", "5000000"), ("5 mln lekë", "sq", "5 mln", "5000000"),
    ("5 mln zł", "pl", "5 mln", "5000000"), ("20 tys. osób", "pl", "20 tys.", "20000"), ("5 млн рублей", "ru", "5 млн", "5000000"),
    ("20 тыс. человек", "ru", "20 тыс.", "20000"), ("1,5 млрд гривень", "uk", "1,5 млрд", "1500000000"),
    ("5 mld. Kč", "cs", "5 mld.", "5000000000"), ("5 mil. eur", "sk", "5 mil.", "5000000"),
    ("R$ 3 mi", "pt-BR", "3 mi", "3000000"), ("R$ 3 bi", "pt-BR", "3 bi", "3000000000"), ("2 K€", "fr", "2 K", "2000"), ("3 M €", "es", "3 M", "3000000"), ("3 M€", "es", "3 M", "3000000"),
    # the crowns stay outside the number
    ("2 tkr", "sv", "2 t", "2000"), ("2 t kr", "sv", "2 t", "2000"), ("7,25 mnkr", "sv", "7,25 mn", "7250000"), ("5,42 mdkr", "sv", "5,42 md", "5420000000"),
    ("1/2 tkr", "sv", "1/2 t", "500"), ("5 mio.kr.", "da", "5 mio.", "5000000"),
    ("majetek v hodnotě 10 mil. korun", "cs", "10 mil.", "10000000"), ("1/2 mil. Kč", "cs", "1/2 mil.", "500000"), ("5 mil. €", "cs", "5 mil.", "5000000"),
    ("5 mil. CZK", "cs", "5 mil.", "5000000"), ("5 mil. eur", "cs", "5 mil.", "5000000"), ("2,5 mil. korun", "cs", "2,5 mil.", "2500000"),
    # OPUS WikiMatrix: the period before a word in lower case marks the abbreviation
    ("4,7 mil. lidí v USA má švédské předky", "cs", "4,7 mil.", "4700000"), ("před 540 mil. let", "cs", "540 mil.", "540000000"),
    ("20 mil. cestujících", "cs", "20 mil.", "20000000"), ("3,4 mil. t", "cs", "3,4 mil.", "3400000"), ("5 mil. čtenářů", "cs", "5 mil.", "5000000"), ("přes 10 mil. korun", "cs", "10 mil.", "10000000"),
    ("1 mld. 5 mil. lidí", "cs", "1 mld. 5 mil.", "1005000000"), ("5 mil. 300 tis. lidí", "cs", "5 mil. 300 tis.", "5300000"),
    ("5 mil. ľudí", "sk", "5 mil.", "5000000"),
    ("3 M€ d'aide", "fr", "3 M", "3000000"), ("5 Md d'euros", "fr", "5 Md", "5000000000"),
])
def test_a_short_scale_word_multiplies_the_digits_before_it(text, lang, found, value):
    assert sure(text, lang) == [(found, value, 1.0)]


@pytest.mark.parametrize("text, lang, value", [
    # three metres, a run of five kilometres, five miles, a tonne, a ton, a motorway, a capital M in a size
    ("3m", "en", "3"), ("3 m", "en", "3"), ("a board of 3 m", "en", "3"), ("a 5k run", "en", "5"), ("3 t of coal", "en", "3"),
    ("5 tn of steel", "en", "5"), ("$3 m", "en", "3"), ("3 m", "de", "3"), ("3 m", "fr", "3"), ("3 M", "es", "3"),
    ("5 mi", "pt-BR", "5"), ("5 mil", "cs", "5"), ("5 mil.", "cs", "5"), ("5 mil", "sk", "5"), ("5 тис", "uk", "5"),
    ("Ujel 5 mil. Potom spal.", "cs", "5"), ("Stálo to 5 mil. Potom odešel", "cs", "5"), ("Vzdálenost 600 mil.", "cs", "600"),
    ("asi 5 mil... a dost", "cs", "5"), ("5 mil. Čtenáři", "cs", "5"), ("za 5 mil.", "cs", "5"), ("5 mm", "cs", "5"), ("5 mil od pobřeží", "cs", "5"), ("5 mil personas", "es", "5000"), ("5 mil pessoas", "pt-PT", "5000"), ("2 t kol", "sv", "2"), ("5 akr", "sv", "5"), ("5 kr", "sv", "5"), ("3 εκ.", "el", "3"), ("5 χιλ.", "el", "5"), ("3 Bio", "de", "3"), ("3 bnm", "en", "3"), ("3-Mio", "de", "3"),
])
def test_a_unit_is_no_scale_word(text, lang, value):
    assert [v for _, v, _ in sure(text, lang)] == [value]


@pytest.mark.parametrize("text, values", [
    ("a 3m $5 cable", ["3", "5"]), ("5 € 3m cable", ["5", "3"]), ("5M€ 3m cable", ["5000000", "3"]), ("five € 3m cable", ["5", "3"]),
    ("a 3m £ 1.50 cable", ["3", "1.5"]), ("five £3m houses", ["5", "3000000"]), ("the € 3m house", ["3000000"])])
def test_the_currency_sign_of_another_number_makes_no_scale_word(text, values):
    assert [v for _, v, _ in sure(text, "en")] == values


@pytest.mark.parametrize("text, values", [
    ("3 tis. a 5 mil. lidí", ["3000", "5000000"]), ("2 mld. a 5 mil. korun", ["2000000000", "5000000"]), ("5 mil. až 6 mil. lidí", ["5000000", "6000000"]),
])
def test_a_czech_million_beside_another_number(text, values):
    assert [v for _, v, _ in sure(text, "cs")] == values


@pytest.mark.parametrize("text, lang", [("Mio.", "de"), ("Mia kommt", "de"), ("mln", "it"), ("bn", "en"), ("Euro Mrd.", "de")])
def test_a_short_scale_word_alone_is_no_number(text, lang):
    assert tag_numbers(text, lang) == []


def test_the_word_after_the_period_starts_a_new_number():
    assert sure("Es kostet 3 Mio. Zwei Leute zahlen.", "de") == [("3 Mio.", "3000000", 1.0), ("Zwei", "2", 1.0)]


def test_the_short_word_follows_the_number_scale():
    assert [m.value for m in tag_numbers("$3bn", "en", scale=Scale.LONG)] == ["3000000000000"]


def test_numbers_to_digits_takes_the_period():
    assert numbers_to_digits("Es kostet 3 Mio. Euro", "de") == "Es kostet 3000000 Euro"
    assert numbers_to_digits("$3bn", "en") == "$3000000000"


# A length, a run, a television, a cable, a street, a phone, a ton: a unit or a name behind a digit, with and without a price.
@pytest.mark.parametrize("text, lang, values", [
    ("5 t of coal", "en", ["5"]), ("a truck of 5 t costs $900", "en", ["5", "900"]), ("$900 for 5 t of coal", "en", ["900", "5"]),
    ("a 10 k run", "en", ["10"]), ("the 10k run costs $20", "en", ["10", "20"]), ("$20 for a 10 k run", "en", ["20", "10"]),
    ("the 10k $20 run", "en", ["10", "20"]), ("a 4 K TV", "en", ["4"]), ("a $300 4K TV", "en", ["300", "4"]),
    ("a 4K € 300 TV", "en", ["4", "300"]), ("2 M cable", "en", ["2"]), ("$5 for the 2 M cable", "en", ["5", "2"]),
    ("7 B Street", "en", ["7"]), ("Flat 7B, $900 a month", "en", ["7", "900"]), ("I paid $900 at 7 B Street", "en", ["900", "7"]),
    ("the Mi 5 phone", "en", ["5"]), ("the Mi 5 for $200", "en", ["5", "200"]), ("a 5 mi run", "en", ["5"]),
    ("el cable de 2 M", "es", ["2"]), ("el cable de 2 M por 5 €", "es", ["2", "5"]), ("5 € el cable de 2 M", "es", ["5", "2"]),
    ("o Mi 5 por R$ 900", "pt-BR", ["5", "900"]), ("5 mi de corrida", "pt-BR", ["5"]), ("R$ 20 por 5 mi", "pt-BR", ["20", "5"]),
    ("la télé 4K à 300 €", "fr", ["4", "300"]), ("le câble de 2 M à 5 €", "fr", ["2", "5"]), ("5 € les 2 M", "fr", ["5", "2"]),
    ("das Kabel mit 2 M für 5 €", "de", ["2", "5"]), ("der 4K Fernseher", "de", ["4"]), ("das Mi 5", "de", ["5"]),
    ("Klokken 3 Mia ringer", "da", ["3"]), ("Klokka 3 Bill.", "nb", ["3"]), ("5 tn stål", "da", ["5"]),
    ("5 t čelika", "hr", ["5"]), ("5 т угля", "ru", ["5"]), ("5 t kömür", "tr", ["5"]), ("5 Tn yük", "tr", ["5"]),
])
def test_a_unit_or_a_name_behind_a_digit_stays_out(text, lang, values):
    assert [v for _, v, _ in sure(text, lang)] == values


# A square metre, a battalion, a meganewton, a neighbourhood of a rukun tetangga, a phone, a twin turbo.
@pytest.mark.parametrize("text, lang, values", [
    ("€15m2 tiles", "en", ["15"]), ("tiles at £25m² or £20m2", "en", ["25", "20"]), ("$3b2b", "en", ["3"]), ("3bn2", "en", ["3"]),
    ("the 2 Bn Parachute Regiment", "en", ["2"]), ("1 Bn Royal Welsh and 3 Bn Royal Scots", "en", ["1", "3"]), ("2 BN, 5th Marines", "en", ["2", "5"]),
    ("bron bär 5 MN last", "sv", ["5"]), ("kuvvet 3 MN", "tr", ["3"]), ("ils sont 21 MDS", "fr", ["21"]), ("RT 5 RB 3", "id", ["5", "3"]),
    ("Amarok 2.0 bi turbo", "pt-BR", ["2"]), ("ganhou 2 bi mundiais", "pt-BR", ["2"]),
])
def test_another_use_of_the_letters_is_no_scale_word(text, lang, values):
    assert [v for _, v, _ in sure(text, lang)] == values


def test_a_sign_before_a_decimal_point_belongs_to_the_next_number():
    assert sure("a 3m £.50 cable", "en")[0] == ("3", "3", 1.0)


def test_md_is_the_roman_number_only():
    assert sure("le 21 MD", "fr")[0] == ("21", "21", 1.0)


def test_the_danish_short_word_reads_in_lower_case():
    assert sure("3 mia kr", "da") == [("3 mia", "3000000000", 1.0)]
    assert sure("3 bill. kr", "nb") == [("3 bill.", "3000000000000", 1.0)]


# "7 mio. Euro", "4.802 tsd Euro" (German Wikipedia), "knapps 7 mio." (Luxembourgish), "1,7 md d'euros", "6 mds€" (French)
@pytest.mark.parametrize("text, lang, found, value", [
    ("3 mio euro", "de", "3 mio", "3000000"), ("rund 7 mio. Euro", "de", "7 mio.", "7000000"), ("3 mrd euro", "de", "3 mrd", "3000000000"),
    ("4.802 tsd Euro", "de", "4.802 tsd", "4802000"), ("knapps 7 mio.", "lb", "7 mio.", "7000000"), ("2 mrd Euro", "lb", "2 mrd", "2000000000"),
    ("pour 1,7 md d'euros", "fr", "1,7 md", "1700000000"), ("l'Europe, 6 mds€", "fr", "6 mds", "6000000000"), ("6 Mds€", "fr", "6 Mds", "6000000000"),
])
def test_a_short_word_in_lower_case_reads_where_it_is_in_print(text, lang, found, value):
    assert sure(text, lang) == [(found, value, 1.0)]


@pytest.mark.parametrize("lang", ["es", "fr", "ca", "gl", "eu", "pt-PT"])
def test_a_lower_case_m_beside_the_euro_sign_is_no_sure_million(lang):
    assert sure("5 m€", lang) == [("5", "5", 1.0)]
    assert sure("30 m €", lang) == [("30", "30", 1.0)]
    assert sure("5 M€", lang) == [("5 M", "5000000", 1.0)]


def test_a_longer_short_word_in_lower_case_reads_beside_the_sign():
    assert sure("55 mn €", "tr") == [("55 mn", "55000000", 1.0)]


@pytest.mark.parametrize("text, lang, values", [
    ("USD 3m", "en", ["3000000"]), ("EUR 2.5bn", "en", ["2500000000"]), ("3m USD", "en", ["3000000"]), ("3 M EUR", "es", ["3000000"]),
    ("EUR 5k and 3m of cable", "en", ["5000", "3"]), ("5 USD 3m cable", "en", ["5", "3"]), ("a 3m EUR 5 cable", "en", ["3", "5"]),
    ("a 3m USB cable", "en", ["3"]), ("usd 3m", "en", ["3"]), ("USD 3 m", "en", ["3"]),
])
def test_a_currency_code_is_a_currency_sign(text, lang, values):
    assert [v for _, v, _ in sure(text, lang) if v != "1"] == values


@pytest.mark.parametrize("text, lang, values", [
    ("€3-5m", "en", ["3", "5000000"]), ("€3–5m", "en", ["3", "5000000"]), ("$3k-5k", "en", ["3000", "5000"]), ("€3m-5m", "en", ["3000000", "5000000"]),
    ("USD 3-5m", "en", ["3", "5000000"]), ("3-5 M€", "es", ["3", "5000000"]), ("a rope of 3-5m", "en", ["3", "5"]), ("€3, 5m", "en", ["3", "5"]),
    ("£500k-1m", "en", ["500000", "1000000"]), ("€1.25-1.5m", "en", ["1.25", "1500000"]), ("$3bn-200k", "en", ["3000000000", "200000"]),
    ("$3bn–200k", "en", ["3000000000", "200000"]), ("3 million-200 thousand", "en", ["3000000", "200000"]),
])
def test_the_sign_of_a_range_stands_before_its_first_number(text, lang, values):
    assert [v for _, v, _ in sure(text, lang) if v != "1"] == values


@pytest.mark.parametrize("text, lang, found, value", [
    ("3 Mio. 500 Tsd. Euro", "de", "3 Mio. 500 Tsd.", "3500000"), ("2 Mrd. 300 Mio. Euro", "de", "2 Mrd. 300 Mio.", "2300000000"),
    ("2 mio. 300 tsd. Euro", "de", "2 mio. 300 tsd.", "2300000"), ("1 Mrd. 3 Mio. 500 Tsd.", "de", "1 Mrd. 3 Mio. 500 Tsd.", "1003500000"),
    ("3 mln. 200 tūkst. eurų", "lt", "3 mln. 200 tūkst.", "3200000"),
])
def test_two_short_words_that_go_down_are_one_number(text, lang, found, value):
    assert sure(text, lang) == [(found, value, 1.0)]


def test_a_larger_or_equal_short_word_starts_a_new_number():
    assert [v for _, v, _ in sure("3 Tsd. 500 Mio.", "de")] == ["3000", "500000000"]
    assert [v for _, v, _ in sure("3 Mio. 5 Mio.", "de")] == ["3000000", "5000000"]
    assert [v for _, v, _ in sure("3 Mio. 5000 Tsd.", "de")] == ["3000000", "5000000"]
    assert [v for _, v, _ in sure("It raised $3bn. 200k people came.", "en")] == ["3000000000", "200"]
    assert [v for _, v, _ in sure("Es kostet 3 Mio. 500 Leute zahlen.", "de")] == ["3000000", "500"]


@pytest.mark.parametrize("text, values", [
    ("€30 - 5m cable", ["30", "5"]), ("£12 – 10m rope", ["12", "10"]), ("HDMI lead, £8 - 3m", ["8", "3"]), ("$25 — 2m USB cable", ["25", "2"]),
    ("USD 30 - 2m lead", ["30", "2"]), ("€30-5m cable", ["30", "5"]), ("€5-5m", ["5", "5"]), ("$1,000-5m cable", ["1000", "5"]), ("the ILS 3m antenna", ["3"]),
])
def test_a_price_before_a_length_is_no_range(text, values):
    assert [v for _, v, _ in sure(text, "en") if v != "1"] == values


def test_a_range_compares_the_digits_of_any_length():
    assert [v for _, v, _ in sure("$1,000-2,000k", "en")] == ["1000", "2000000"]
    assert [v for _, v, _ in sure("€3-" + "9" * 5000 + "m", "en")] == ["3", "9" * 5000 + "000000"]


@pytest.mark.parametrize("scale, value", [
    # EKI ühendsõnastik, "triljon": 10^12, and 10^18 "Prantsusmaal, Saksamaal"
    (None, "15" + "0" * 11), (Scale.SHORT, "15" + "0" * 11), (Scale.LONG, "15" + "0" * 17),
])
def test_the_estonian_trillion_follows_the_scale(scale, value):
    assert [(m.text, m.value) for m in tag_numbers("Võlg on 1,5 trln eurot.", "et", scale=scale)] == [("1,5 trln", value)]


def test_two_estonian_short_words_that_go_down_are_one_number():
    assert sure("2 trln 300 mld eurot", "et") == [("2 trln 300 mld", "2300000000000", 1.0)]


@pytest.mark.parametrize("text, lang, found", [
    ("a $3bn-plus deal", "en", [("3bn", "3000000000")]), ("a $3m-a-year job", "en", [("3m", "3000000")]), ("a 7 bn-dollar plan", "en", [("7 bn", "7000000000")]),
    ("a $2½bn-plus deal", "en", [("2½bn", "2500000000")]), ("a $1/2bn-plus deal", "en", [("1/2bn", "500000000")]), ("$3bn-5bn", "en", [("3bn", "3000000000"), ("5bn", "5000000000")]),
    ("der 3 Mio-Deal", "de", [("3 Mio", "3000000")]), ("der 3 Mio.-Deal", "de", [("3 Mio.", "3000000")]),
    # the long words, in sentences of the OPUS corpora
    ("Das 700 Milliarden-Dollar Rettungspaket", "de", [("700 Milliarden", "700000000000")]), ("30 billion-plus barrels of oil", "en", [("30 billion", "30000000000")]),
    ("the 2.7 billion-dollar project", "en", [("2.7 billion", "2700000000")]), ("til byen, 22 milliarder-dollar industri", "da", [("22 milliarder", "22000000000")]),
    # three metres, a run of ten kilometres, the word alone, bills of a hundred
    ("a $3k-a-month flat", "en", [("3k", "3000")]), ("pluja de 40 mil·límetres", "ca", [("40", "40")]),
    ("20 mil·lilitres d'oli", "ca", [("20", "20")]), ("40 mil·limètres", "oc", [("40", "40")]), ("2 mille-feuilles", "fr", [("2", "2")]),
    ("2 mil-folhas", "pt-BR", [("2", "2")]), ("la 24 Mille-Miglia", "it", [("24", "24")]), ("2 Tausend-Euro-Scheine", "de", [("2", "2")]),
    # a year; the group mark makes a count
    ("In 2008 million-dollar homes were rare.", "en", [("2008", "2008")]), ("Im Jahr 2010 Millionen-Projekte", "de", [("2010", "2010")]),
    ("1994 million-seller lists by year", "en", [("1994", "1994")]), ("das 1.500 Millionen-Euro-Paket", "de", [("1.500 Millionen", "1500000000")]),
    ("a 1,500 million-dollar deal", "en", [("1,500 million", "1500000000")]),
    ("$5 t-shirt", "en", [("5", "5")]), ("€10 k-pop album", "en", [("10", "10")]), ("£3 m-commerce", "en", [("3", "3")]),
    ("5 hundred-dollar bills", "en", [("5", "5")]), ("a 3m-wide road", "en", [("3", "3")]), ("a 10k-run", "en", [("10", "10")]), ("the bn-plus club", "en", []),
])
def test_a_hyphen_and_a_word_after_the_short_word(text, lang, found):
    assert [(m, v) for m, v, _ in sure(text, lang)] == found


def test_the_digits_keep_the_crowns():
    assert numbers_to_digits("Det kostar 2 tkr.", "sv") == "Det kostar 2000kr."


@pytest.mark.parametrize("text, lang, found", [
    ("Vi betalar 2 tkr två gånger per år.", "sv", [("2 t", "2000"), ("två", "2")]),
    ("Bolaget fick 3 mnkr tre år i rad.", "sv", [("3 mn", "3000000"), ("tre", "3")]),
    ("2 tkr fjärde kvartalet", "sv", [("2 t", "2000"), ("fjärde", "4")]), ("5 mrdkr to ganger", "nb", [("5 mrd", "5000000000"), ("to", "2")]),
    ("150 tkr 2019", "sv", [("150 t", "150000"), ("2019", "2019")]), ("2 TKR", "sv", [("2 T", "2000")]), ("5 Mkr", "sv", [("5 M", "5000000")]), ("5 mkr", "sv", [("5", "5")]), ("storlek 5 M", "sv", [("5", "5")]), ("2-3 tkr", "sv", [("2", "2"), ("3 t", "3000")]),
])
def test_the_crowns_end_the_number(text, lang, found):
    assert [(m, v) for m, v, _ in sure(text, lang)] == found


@pytest.mark.parametrize("text, lang, found", [
    # GlobalVoices, WikiMatrix and TED2020 of OPUS
    ("Classic Bugatti makes 3.4m euros", "en", [("3.4m", "3400000")]), ("Liberia needs about 383m dollars", "en", [("383m", "383000000")]),
    ("joins Inter for 7.1m pounds", "en", [("7.1m", "7100000")]), ("We can't spend 15 M EUROs", "en", [("15 M", "15000000")]),
    ("de 432M dollars en Inde", "fr", [("432M", "432000000")]), ("de 57.6M de dólares", "es", [("57.6M", "57600000")]),
    ("envolvendo 4,35 bi de Euros", "pt-BR", [("4,35 bi", "4350000000")]), ("cerca de 24 mi libras", "pt-BR", [("24 mi", "24000000")]),
    ("Yours for $13.5 M.", "en", [("13.5 M", "13500000")]), ("began a $7 M expansion", "en", [("7 M", "7000000")]),
    ("la balance de £ 10 M !", "fr", [("10 M", "10000000")]),
    ("3BN dollars", "en", [("3BN", "3000000000")]), ("3 bi de reais", "pt-BR", [("3 bi", "3000000000")]), ("€ 3 M", "es", [("3 M", "3000000")]),
    # an emission class, sweets, a length, a lower case letter with no source
    ("a 185B Euro 5 engine", "en", [("185", "185"), ("5", "5")]), ("$5 M&Ms", "en", [("5", "5")]), ("£3 m", "en", [("3", "3")]),
    ("5m eurozone", "en", [("5", "5")]), ("165m de euros", "es", [("165", "165")]),
    # a distance, a size and a class before a name that starts with "Euro"
    ("won the 100m Euro title in 2016", "en", [("100", "100"), ("2016", "2016")]), ("the 400m Euro Championships", "en", [("400", "400")]),
    ("the 1500 m Euro Indoor final", "en", [("1500", "1500")]), ("a 6m Euro pallet", "en", [("6", "6")]),
    ("a 185B Euro engine", "en", [("185", "185")]), ("a 5 K Euro-6 truck", "en", [("5", "5"), ("6", "6")]), ("a 100M Euro deal", "en", [("100M", "100000000")]),
    ("invested 100m Euro in 2016", "en", [("100m", "100000000"), ("2016", "2016")]), ("a loss of 100m Euro for the bank", "en", [("100m", "100000000")]),
    ("a 100m euro deal", "en", [("100m", "100000000")]), ("a 100M Euros deal", "en", [("100M", "100000000")]), ("3 mi de Euro", "pt-BR", [("3 mi", "3000000")]),
    ("the 100m Euro final", "en", [("100", "100")]), ("the 100m Euro record", "en", [("100", "100")]), ("the 200m Euro semi-finals", "en", [("200", "200")]),
    ("the 100m Euro semis", "en", [("100", "100")]), ("won 100m Euro gold", "en", [("100", "100")]), ("the 60m Euro sprint", "en", [("60", "60")]),
    ("the 1500m Euro trials", "en", [("1500", "1500")]), ("the 400m Euro Games race", "en", [("400", "400")]), ("a 100m Euro race", "en", [("100", "100")]),
    ("2b Euro Area government", "en", [("2", "2")]), ("2b euro area government", "en", [("2", "2")]),
    # any other word after the currency, and a word after the slash
    ("Il coûte 3 M Euro chaque année", "fr", [("3 M", "3000000")]), ("It cost 3m Euro last year", "en", [("3m", "3000000")]),
    ("has grown into a 12bn Euro business", "en", [("12bn", "12000000000")]), ("a 50m Euro move", "en", [("50m", "50000000")]),
    ("Le club paie €5 M/Saison", "fr", [("5 M", "5000000")]), ("The league pays $5 M/Season", "en", [("5 M", "5000000")]),
    ("MNC No €5 M/year no change", "en", [("5 M", "5000000")]), ("on average 500 M Euro/ year", "en", [("500 M", "500000000")]),
    ("$5 M & a car", "en", [("5 M", "5000000")]), ("$20 M & will send", "en", [("20 M", "20000000")]),
    ("400 m dollars' worth of food", "en", [("400 m", "400000000")]), ("5 m EUR", "en", [("5 m", "5000000")]),
    # a size, a shop and sweets
    ("$20 M/XL shirt", "en", [("20", "20")]), ("$20 M/2XL shirt", "en", [("20", "20"), ("2", "2")]), ("$20 M/L/XL", "en", [("20", "20")]), ("$9 M & A handbook", "en", [("9", "9")]),
    ("$20 M & L", "en", [("20", "20")]), ("$20 M & XL shirts", "en", [("20", "20")]),
    ("$20 M/L t-shirt", "en", [("20", "20")]), ("$5 M & S voucher", "en", [("5", "5")]), ("$5 M & M's", "en", [("5", "5")]),
    ("$5 M/year", "en", [("5 M", "5000000")]),
])
def test_the_name_of_a_currency_and_a_capital_after_a_space(text, lang, found):
    assert [(m, v) for m, v, _ in sure(text, lang)] == found


@pytest.mark.xfail(strict=True, reason="#1122: a currency code that is also an abbreviation, after a length")
@pytest.mark.parametrize("text", ["a 5 m SAR boat", "a 5 m CAD drawing"])
def test_a_length_before_an_abbreviation_that_is_a_currency_code(text):
    assert [v for _, v, _ in sure(text, "en")] == ["5"]


@pytest.mark.parametrize("text, lang, found", [
    ("3 млн. 200 тыс. рублей", "ru", [("3 млн. 200 тыс.", "3200000")]), ("3 mil. 200 tis. Kč", "cs", [("3 mil. 200 tis.", "3200000")]),
    ("3 mln. 200 tys. zł", "pl", [("3 mln. 200 tys.", "3200000")]), ("3 млн. 200 тис.", "uk", [("3 млн. 200 тис.", "3200000")]),
    ("1 млн 372 тыс. подписей", "ru", [("1 млн 372 тыс.", "1372000")]),
    # the end of a sentence, a list that goes up
    ("Их 3 млн. 200 человек", "ru", [("3 млн", "3000000"), ("200", "200")]), ("200 тыс. 3 млн", "ru", [("200 тыс.", "200000"), ("3 млн", "3000000")]),
    ("3 mil. 200 mld. Kč", "cs", [("3", "3"), ("200 mld.", "200000000000")]),
])
def test_a_period_between_two_short_words_that_go_down(text, lang, found):
    assert [(m, v) for m, v, _ in sure(text, lang)] == found


def test_a_range_with_two_equal_ends_multiplies_neither():
    assert [v for _, v, _ in sure("€1.5-1.50m", "en")] == ["1.5", "1.5"]

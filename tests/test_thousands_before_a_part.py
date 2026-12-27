"""A count of a thousand or more before a part word in cs, da, de, lb, nb, nn, sl and sv. Each value is count over parts, by hand or
from the pair that the writer got."""
from fractions import Fraction

import pytest

from numtag import spell, tag_numbers
from numtag.lexicon import load
from numtag.tokenize import tokenize

# counts that the writer gives with no joiner in them
COUNTS = {"de": (1000, 1002, 1100, 2003, 12013, 120700, 920700), "sv": (1000, 1002, 1021, 1342, 12007, 120700, 810842, 920700),
          "da": (1000, 5000, 12000, 120700),
          "lb": (1000, 5000, 12000, 21000), "cs": (1000, 5000, 12000, 120700), "sl": (1000, 5000, 12000, 21000),
          "nb": (1000, 1100, 2300, 5000, 12000, 100000), "nn": (1000, 5000, 12000, 100000)}


def read(text, lang):
    return [(m.text, m.value) for m in tag_numbers(text, lang)]


# the lb writer has no word for halves
@pytest.mark.parametrize("lang, parts", [(lang, parts) for lang in COUNTS for parts in range(3 if lang == "lb" else 2, 21)])
def test_the_written_fraction_reads_back(lang, parts):
    for count in COUNTS[lang]:
        text = spell(f"{count}/{parts}", lang)[0].text
        assert [(t, Fraction(v)) for t, v in read(text, lang)] == [(text, Fraction(count, parts))]


@pytest.mark.parametrize("lang, text, expected", [
    ("de", "Das sind zweitausend Hundertstel.", [("zweitausend Hundertstel", "20")]),
    ("de", "Tausend Achtel ergeben hundertfünfundzwanzig.", [("Tausend Achtel", "125"), ("hundertfünfundzwanzig", "125")]),
    ("sv", "Det blir tusen femtedelar.", [("tusen femtedelar", "200")]),
    ("nb", "Det blir tusen femtedeler.", [("tusen femtedeler", "200")]),
    ("nn", "Det blir tusen femtedelar.", [("tusen femtedelar", "200")]),
    ("sv", "Det är tusen halva.", [("tusen halva", "500")]),
    ("de", "Das sind drei Millionen fünfhunderttausend Zehntel.", [("drei Millionen fünfhunderttausend Zehntel", "350000")]),
    ("da", "Det er en million to tusind tredjedele.", [("en million to tusind tredjedele", "334000")]),
    ("cs", "Jsou to dva miliony tisíc třetin.", [("dva miliony tisíc třetin", "667000")]),
    ("hu", "Ez egymilliárd tized.", [("egymilliárd tized", "100000000")]),
    ("da", "Det er tusind tredjedele.", [("tusind tredjedele", "1000/3")]),
    ("cs", "Je to dva tisíce desetin sekundy.", [("dva tisíce desetin", "200")]),
    ("sl", "To je tisoč stotink sekunde.", [("tisoč stotink", "10")]),
    ("cs", "Je to pět tisíc desetin.", [("pět tisíc desetin", "500")]),
    ("sl", "To je tisoč četrtin.", [("tisoč četrtin", "250")]),
    ("lb", "Dat sinn dausend Véierel.", [("dausend Véierel", "250")]),
])
def test_in_a_sentence(lang, text, expected):
    assert read(text, lang) == expected


@pytest.mark.parametrize("lang, text, expected", [
    # issue 479
    ("sv", "två tusen tre hundradelar", [("två tusen", "2000"), ("tre hundradelar", "0.03")]),
    ("nb", "ett tusen to hundredeler", [("ett tusen", "1000"), ("to hundredeler", "0.02")]),
    ("nn", "eitt tusen to hundredelar", [("eitt tusen", "1000"), ("to hundredelar", "0.02")]),
    ("de", "Er lief die tausend Meter in drei Hundertstel Sekunden mehr.", [("tausend", "1000"), ("drei Hundertstel", "0.03")]),
    ("da", "tusind to hundrededele", [("tusind to hundrededele", "1000.02")]),
    ("cs", "tisíc dva setiny", [("tisíc", "1000"), ("dva setiny", "0.02")]),
    ("sl", "tisoč dve tretjini", [("tisoč", "1000"), ("dve tretjini", "2/3")]),
    ("lb", "dausend zwee Drëttel", [("dausend", "1000"), ("zwee Drëttel", "2/3")]),
    # "quarters" are also coins and parts of a game, so English counts no thousand parts
    ("en", "ten thousand quarters fell on the floor", [("ten thousand", "10000")]),
    # the part word is a singular, an ordinal or in another clause
    ("da", "den tolv tusind femte kunde", [("tolv tusind femte", "12005")]),
    ("cs", "v roce dva tisíce třetí čtvrtletí", [("dva tisíce třetí", "2003")]),
    ("cs", "dva tisíce pět třetina lidí odešla", [("dva tisíce pět", "2005"), ("třetina", "1/3")]),
    ("sl", "leta dva tisoč tretje četrtletje", [("dva tisoč tretje", "2003")]),
    ("sl", "prvega maja dva tisoč polovica ljudi", [("prvega", "1"), ("dva tisoč", "2000"), ("polovica", "0.5")]),
    ("lb", "zweedausend drëtte Quartal", [("zweedausend drëtte", "2003")]),
    # a Basque genitive has the form of a part word, and "urte" is a year
    ("eu", "bi mila eta bost lagunen artean", [("bi mila eta bost", "2005")]),
    ("eu", "bi mila urtean hiru laurden", [("bi mila", "2000"), ("hiru laurden", "0.75")]),
    # a year
    ("da", "i år to tusind tredjedele", [("to tusind", "2000")]),
    ("cs", "roku dva tisíce třetin", [("dva tisíce", "2000")]),
    ("sl", "leta dva tisoč tretjin", [("dva tisoč", "2000")]),
    ("lb", "am Joer zweedausend Drëttel", [("zweedausend", "2000")]),
    # a million with a mixed number, a singular part and an adjective
    ("de", "zwei Millionen zwei Drittel", [("zwei Millionen", "2000000"), ("zwei Drittel", "2/3")]),
    ("cs", "milion třetina lidí", [("milion", "1000000"), ("třetina", "1/3")]),
    ("sv", "en miljon halva priser", [("en miljon", "1000000"), ("halva", "0.5")]),
    # an adjective before its noun
    ("sv", "tusen halva priser", [("tusen", "1000"), ("halva", "0.5")]),
    ("nb", "tusen halve priser", [("tusen", "1000"), ("halve", "0.5")]),
    ("de", "tausend halbe Brote", [("tausend", "1000"), ("halbe", "0.5")]),
    ("sv", "två halva", [("två halva", "1")]),
    # an ordinal, a count with a unit, a half hour, a year
    ("de", "am siebten Mai", [("siebten", "7")]),
    ("de", "um halb drei", [("drei", "3")]),
    ("de", "zweitausend Meter", [("zweitausend", "2000")]),
    ("sv", "tusen delar", [("tusen", "1000")]),
    ("sv", "den tusende delen", [("tusende", "1000")]),
    ("de", "Im Jahr zweitausend Drittel der Stimmen", [("zweitausend", "2000")]),
    ("sv", "år tvåtusen tredjedelar", [("tvåtusen", "2000")]),
    ("de", "des Jahres zweitausend Drittel der Stimmen", [("zweitausend", "2000")]),
    ("de", "seit den Jahren zweitausend Drittel der Stimmen", [("zweitausend", "2000")]),
    ("de", "anno zweitausend Drittel der Stimmen", [("zweitausend", "2000")]),
    ("sv", "året tvåtusen tredjedelar av rösterna", [("tvåtusen", "2000")]),
    ("sv", "åren tvåtusen tredjedelar", [("tvåtusen", "2000")]),
    ("nb", "årene to tusen tredjedeler", [("to tusen", "2000")]),
    ("nn", "åra to tusen tredjedelar", [("to tusen", "2000")]),
])
def test_what_stays_apart(lang, text, expected):
    assert read(text, lang) == expected


@pytest.mark.parametrize("lang, count", [
    ("de", 21000),
    ("de", 810842),
    ("nb", 120700),
    ("nn", 120700),
    *((lang, count) for lang in (*COUNTS, "et", "fi", "hr", "hu", "sk") for count in (1000000, 5000000))])
def test_a_joined_count_or_a_million_reads_back(lang, count):
    text = spell(f"{count}/7", lang)[0].text
    assert [(t, Fraction(v)) for t, v in read(text, lang)] == [(text, Fraction(count, 7))]


@pytest.mark.parametrize("lang, text", [
    ("hu", "öt és ezer harmad"), ("fi", "viisi ja tuhat kolmasosaa"), ("et", "viis ja tuhat kolmandikku"),
    ("sk", "päť a tisíc tretín"), ("hr", "pet i tisuću trećina")])
def test_a_mixed_number_with_a_thousand_parts(lang, text):
    # 5 + 1000/3
    assert [(t, Fraction(v)) for t, v in read(text, lang)] == [(text, Fraction(1015, 3))]


@pytest.mark.parametrize("lang, text", [("fi", "viisi ja nolla kolmasosaa"), ("sk", "päť a nula tretín")])
def test_a_mixed_number_with_no_parts(lang, text):
    assert read(text, lang) == [(text, "5")]


def test_a_count_with_a_joiner_inside_is_not_cut():
    # 22000/3, not 20 + 2000/3
    assert read("dvadeset i dvije tisuće trećina", "hr") == [("dvadeset i dvije tisuće trećina", "22000/3")]


@pytest.mark.parametrize("lang, text, value", [
    # the joiner is inside the count
    ("de", "achthundertzweiundvierzig Siebtel", "842/7"),
    ("de", "eintausendeinundzwanzig Hundertstel", "10.21"),
    ("nb", "tusen og to halve", "501"),
    ("nb", "tusen og tolv tredeler", "1012/3"),
    ("nb", "hundre og tjue tusen sju hundre tredeler", "120700/3"),
    ("nn", "tusen og tre hundre tredelar", "1300/3"),
    # a count below the parts after the joiner is a mixed number
    ("nb", "tusen og to hundredeler", "1000.02"),
    ("nb", "to tusen og tre hundredeler", "2000.03"),
    ("de", "zweitausend und zwei Drittel", "6002/3"),
    ("de", "drei und ein halb", "3.5"),
    ("de", "zwei und drei Viertel", "2.75"),
    ("de", "fünf und drei Viertel", "5.75"),
    ("nb", "to og en halv", "2.5"),
    ("nb", "fem og tre firedeler", "5.75"),
    ("eu", "bi mila eta hiru heren", "2003/3"),
    ("eu", "bi mila eta bederatzi laurden", "502.25"),
    ("eu", "ehun eta hogei mila eta zazpiehun bosten", "24140"),
    ("eu", "bi mila eta bi heren", "6002/3"),
    ("eu", "bi mila eta hiru laurden", "2000.75"),
    # no count goes past the joiner here
    ("de", "tausend und fünf Viertel", "1001.25"),
    ("sv", "tusen och fem fjärdedelar", "1001.25"),
    ("fi", "tuhat ja viisi neljäsosaa", "1001.25"),
])
def test_a_joiner_before_a_part_word(lang, text, value):
    assert [(t, Fraction(v)) for t, v in read(text, lang)] == [(text, Fraction(value))]


def test_tens_written_apart():
    # 21000/3 is meant, and "ein und zwanzig" in three words is no number: never 20003/3
    assert read("ein und zwanzig tausend Drittel", "de") == [("ein", "1"), ("zwanzig tausend", "20000")]


@pytest.mark.parametrize("lang, text, expected", [
    ("nl", "duizendendrie vierde", "1000.75"),
    ("nl", "tweeëndrie vierde", "2.75"),
    ("nl", "tweeëndrie kwart", "2.75"),
    ("nl", "tweeëneen kwart", "2.25"),
    ("de", "zweiunddrei Viertel Stunden", "2.75"),
    ("de", "zweiundein Viertel", "2.25"),
    ("lb", "zweeandräi Véierel", "2.75"),
    ("da", "toogtre fjerdedele", "2.75"),
    ("nb", "toogtre firedeler", "2.75"),
    ("de", "tausendundzwei Hundertstel", "1000.02"),
    ("it", "duecentoetre quarti", "200.75"),
])
def test_a_glued_joiner_with_no_count_over_the_parts(lang, text, expected):
    ((_, value),) = read(text, lang)
    assert value == expected


@pytest.mark.parametrize("lang, text", [
    ("de", "hundertundfünf Viertel"), ("de", "hundertundzwei Drittel"), ("nl", "duizendentwee derde"),
    ("sv", "hundraochfem fjärdedelar"), ("sl", "stoindva tretjini"),
])
def test_a_glued_joiner_is_never_silent(lang, text):
    """Both senses are possible, 105/4 and 100 5/4, so the test takes no side: the words read as one number."""
    ((written, _),) = read(text, lang)
    assert written == text


@pytest.mark.parametrize("text, values", [
    ("fem og tyve tusind tredjedele", ["5", "20000"]),
    ("fem og tyve tusind halve", ["5", "20000.5"]),
    ("fem og halvfems tusind tiendedele", ["5", "90000"]),
    ("fem og tyve nul tredjedele", ["5", "20", "0"]),
])
def test_a_danish_ten_split_off_its_unit(text, values):
    # the orthography joins them ("femogtyve"), so the split words are numbers of their own
    assert [v for _, v in read(text, "da")] == values


@pytest.mark.parametrize("lang", ["cs", "da", "de", "et", "eu", "fi", "hr", "hu", "lb", "nb", "nn", "sk", "sl", "sv"])
def test_a_cut_or_split_fraction_raises_nothing(lang):
    for count in (25, 1002, 25000, 120700):
        text = spell(f"{count}/3", lang)[0].text
        words = [token.text for token in tokenize(text, load(lang))]
        for end in range(1, len(words) + 1):
            for cut in (" ".join(words[:end]), " ".join(words[:end] + words[-1:])):
                assert all(m.text in cut for m in tag_numbers(cut, lang))


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#1070: a Basque genitive reads as a part word")
@pytest.mark.parametrize("text, wrong", [
    ("bi mila eta bosten artean", "2000.2"),        # "among 2005", bost + the genitive -en, and no fraction
    ("bi mila eta hamabosten amaieran", "30001/15"),  # "at the end of 2015"
])
def test_a_basque_genitive_after_a_thousand_is_no_part(text, wrong):
    assert wrong not in [value for _, value in read(text, "eu")]

"""A count and a half before a scale word, and a half after a million. Sentences of OPUS, values by arithmetic."""
import pytest

from numtag import tag_numbers


@pytest.mark.parametrize("lang, text, values", [
    # a half after the word for a million or more is half of it
    ("sl", "Ocenjujemo, da bo umrla milijarda in pol ljudi.", ["1500000000"]), ("sl", "Kupna cena je milijon in pol dolarjev.", ["1500000"]),
    ("sl", "dva milijona in pol", ["2500000"]), ("sl", "2 milijona in pol", ["2500000"]),
    ("hr", "Upravo sam to prodao za milijun i pol dolara", ["1500000"]), ("hr", "Film je pogledalo oko milijardu i pol gledatelja.", ["1500000000"]),
    ("sr", "oko milion i po vernika", ["1500000"]), ("sr", "ima skoro milijardu i po aktivnih uređaja", ["1500000000"]),
    ("bg", "два милиона и половина", ["2500000"]), ("bg", "има милион и половина статии", ["1500000"]),
    ("mt", "żewġ miljuni u nofs", ["2500000"]), ("mt", "biljun u nofs", ["1500000000"]),
    ("lt", "milijono su puse dolerių vertės", ["1500000"]), ("kab", "sin n yimelyunen d wezgen", ["2500000"]),
    # lt "su puse" and sr "i po" add a half to the count
    ("lt", "Tai šalis su šešiais su puse milijono gyventojų", ["6500000"]), ("lt", "parduodamas jau metus už 27 su puse milijono", ["27500000"]),
    ("lt", "trys su puse tūkstančio", ["3500"]), ("lt", "4 su puse metų sutartį", ["4.5"]), ("lt", "Trys su puse mėnesio", ["3.5"]),
    ("sr", "Odgovor je da će koštati 6 i po miliona dolara.", ["6500000"]), ("sr", "šest i po milijardi", ["6500000000"]),
    ("sr", "uzeću od njega za tri i po hiljade", ["3500"]), ("sr", "nakon dve i po godine", ["2.5"]), ("sr", "јаких два и по милиона", ["2500000"]),
    # digits before the half
    ("id", "Ini adalah sebuah negara 6 setengah juta orang", ["6500000"]), ("id", "rata-rata 31 setengah juta orang", ["31500000"]),
    ("ms", "1 setengah juta hanya dalam sehari", ["1500000"]),
    ("ne", "साढे तीन हजार", ["3500"]), ("ne", "साढे तीन लाख", ["350000"]), ("ne", "साढे तीन घण्टा", ["3.5"]),
])
def test_a_count_and_a_half(lang, text, values):
    assert [m.value for m in tag_numbers(text, lang) if m.confidence == 1.0] == values


@pytest.mark.parametrize("lang, text, values", [
    ("id", "tahun 2003 setengah juta orang", ["2003", "500000"]), ("lt", "2003 metais puse milijono", ["2003", "500000"]),
    # half of one after a thousand, by the ruling in docs/reading-rules.md
    ("sl", "tisoč in pol", ["1000.5"]), ("hr", "tri tisuće i pol", ["3000.5"]), ("bg", "хиляда и половина", ["1000.5"]),
    ("sr", "dva miliona i pet", ["2000005"]), ("sr", "po dva i po tri", ["2", "3"]),
])
def test_what_stays_apart(lang, text, values):
    assert [m.value for m in tag_numbers(text, lang) if m.confidence == 1.0] == values

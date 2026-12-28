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
    ("lt", "milijono su puse dolerių vertės", ["1500000"]),
    # OPUS: 1500 births a day, 8500 squared is about 73 million
    ("hr", "svaki dan rodi tisuću i pol", ["1500"]), ("bg", "Като се умножи осем хиляди и половина на квадрат", ["8500"]), ("sr", "hiljadu i po", ["1500"]),
    # lt "su puse" and sr "i po" add a half to the count
    ("lt", "Tai šalis su šešiais su puse milijono gyventojų", ["6500000"]), ("lt", "parduodamas jau metus už 27 su puse milijono", ["27500000"]),
    ("lt", "trys su puse tūkstančio", ["3500"]), ("lt", "4 su puse metų sutartį", ["4.5"]), ("lt", "Trys su puse mėnesio", ["3.5"]), ("lt", "-148 su puse.", ["-148.5"]),
    ("sr", "Odgovor je da će koštati 6 i po miliona dolara.", ["6500000"]), ("sr", "nakon 3 i po sata", ["3.5"]), ("sr", "99 i po godina kazne", ["99.5"]),
    ("sr", "Слушам извињења већ 18 и по сати.", ["18.5"]), ("sr", "šest i po milijardi", ["6500000000"]),
    ("sr", "uzeću od njega za tri i po hiljade", ["3500"]), ("sr", "nakon dve i po godine", ["2.5"]), ("sr", "јаких два и по милиона", ["2500000"]),
    # after a million in cs, pl, uk and kab
    ("cs", "milión a půl mrtvých", ["1500000"]), ("cs", "miliarda a půl aktivních zařízení", ["1500000000"]), ("pl", "Milion i pół?", ["1500000"]),
    ("uk", "не захоче мільйона з половиною баксів", ["1500000"]), ("kab", "Ugar n umelyun d wezgen", ["1500000"]),
    # digits before the half
    ("id", "Ini adalah sebuah negara 6 setengah juta orang", ["6500000"]), ("id", "rata-rata 31 setengah juta orang", ["31500000"]),
    ("ms", "1 setengah juta hanya dalam sehari", ["1500000"]),
    ("ne", "साढे तीन हजार", ["3500"]), ("ne", "साढे तीन लाख", ["350000"]), ("ne", "साढे तीन घण्टा", ["3.5"]),
])
def test_a_count_and_a_half(lang, text, values):
    assert [m.value for m in tag_numbers(text, lang) if m.confidence == 1.0] == values


@pytest.mark.parametrize("lang, text, values", [
    ("id", "tahun 2003 setengah juta orang", ["2003", "500000"]), ("lt", "2003 metais puse milijono", ["2003", "500000"]), ("lt", "2003 su puse milijono", ["2003", "500000"]),
    # sr "по" is a preposition here (OPUS WikiMatrix)
    ("sr", "Фаренхајт 451 и по збиркама прича", ["451"]), ("sr", "1981 — 1585 и по последњем попису 1991. године", ["1981", "1585", "1991"]),
    ("sr", "1945 i po završetku rata", ["1945"]), ("sr", "2:0 и по правилу", ["2", "0"]), ("sr", "76 и по два војна хеликоптера", ["76", "2"]),
    # half of one, as the writer says it, where no source gives half of the scale word
    ("hu", "egymillió és fél", ["1000000.5"]), ("hu", "ötszázmilliárd és fél", ["500000000000.5"]), ("et", "kaks miljonit ja pool", ["2000000.5"]),
    ("fi", "kaksi miljoonaa ja puoli", ["2000000.5"]), ("pt-PT", "mil e meio", ["1000.5"]), ("bg", "сто и половина", ["100.5"]), ("hr", "sto i pol", ["100.5"]),
    ("sr", "dva miliona i pet", ["2000005"]), ("sr", "po dva i po tri", ["2", "3"]),
])
def test_what_stays_apart(lang, text, values):
    assert [m.value for m in tag_numbers(text, lang) if m.confidence == 1.0] == values


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="https://github.com/TigreGotico/numtag/issues/1143")
@pytest.mark.parametrize("text, values", [
    ("Бабилон 5 и по улози", ["5"]), ("формуле 1 и по томе", ["1"]),
])
def test_a_serbian_preposition_after_digits(text, values):
    assert [m.value for m in tag_numbers(text, "sr")] == values

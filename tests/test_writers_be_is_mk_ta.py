"""The writers of be, is, mk and ta write the forms that a grammar, an orthography or a dictionary prints.

Each number in a PRINTED table stands in the source beside its words; the full sources are in
scripts/rbnf_be_is_mk_ta.py. The other tables hold numbers composed by hand from the printed words.
"""
import pytest

from numtag import OutOfRangeError, SpokenForm, UnsupportedFormError, capabilities, spell


def write(number: int | str, lang: str, form: SpokenForm = SpokenForm.CARDINAL, gender: str | None = None) -> str:
    return spell(str(number), lang, form=form, gender=gender)[0].text


PRINTED = [
    # GrammarDB data/M.xml and the orthography manual: «пяцьдзясят, шэсцьдзясят, шэсцьсот, дзевяцьсот»
    ("be", 1, "адзін"), ("be", 50, "пяцьдзясят"), ("be", 60, "шэсцьдзясят"), ("be", 70, "семдзесят"), ("be", 80, "восемдзесят"),
    ("be", 200, "дзвесце"), ("be", 600, "шэсцьсот"), ("be", 700, "семсот"), ("be", 800, "восемсот"), ("be", 900, "дзевяцьсот"),
    # Ritreglur, § 2.4.1
    ("is", 22, "tuttugu og tveir"), ("is", 137, "eitt hundrað þrjátíu og sjö"),
    ("is", 2359, "tvö þúsund þrjú hundruð fimmtíu og níu"),
    # Правопис, §§ 161 and 170; Friedman 1993, p. 268
    ("mk", 22, "дваесет и два"), ("mk", 35, "триесет и пет"), ("mk", 44, "четириесет и четири"), ("mk", 101, "сто и еден"),
    ("mk", 112, "сто и дванаесет"), ("mk", 325, "триста дваесет и пет"), ("mk", 528, "петстотини дваесет и осум"),
    ("mk", 1020, "илјада и дваесет"), ("mk", 1025, "илјада дваесет и пет"), ("mk", 7223, "седум илјади двесте дваесет и три"),
    ("mk", 381401152, "триста осумдесет и еден милион четиристотини и една илјада сто педесет и два"),
    ("mk", 250725935, "двесте и педесет милиони седумстотини дваесет и пет илјади деветстотини триесет и пет"),
    ("mk", 200, "двесте"), ("mk", 300, "триста"), ("mk", 400, "четиристотини"), ("mk", 600, "шестотини"), ("mk", 2000, "две илјади"),
    # mk.wikipedia: usage, no norm
    ("mk", 1500, "илјада и петстотини"), ("mk", 1200000, "еден милион и двесте илјади"),
    # Andronov 1989, §§ 48 and 49, in Tamil letters
    ("ta", 13, "பதின்மூன்று"), ("ta", 19, "பத்தொன்பது"), ("ta", 21, "இருபத்தொன்று"), ("ta", 23, "இருபத்துமூன்று"),
    ("ta", 42, "நாற்பத்திரண்டு"), ("ta", 53, "ஐம்பத்துமூன்று"), ("ta", 75, "எழுபத்தைந்து"), ("ta", 86, "எண்பத்தாறு"),
    ("ta", 91, "தொண்ணூற்றொன்று"), ("ta", 400, "நானூறு"), ("ta", 500, "ஐந்நூறு"), ("ta", 800, "எண்ணூறு"), ("ta", 900, "தொள்ளாயிரம்"),
    ("ta", 204, "இருநூற்று நான்கு"), ("ta", 250, "இருநூற்று ஐம்பது"), ("ta", 8765, "எண்ணாயிரத்து எழுநூற்று அறுபத்தைந்து"),
    ("ta", 2000, "இரண்டாயிரம்"), ("ta", 3000, "மூவாயிரம்"), ("ta", 5000, "ஐயாயிரம்"), ("ta", 11000, "பதினோராயிரம்"),
    ("ta", 21000, "இருபத்தோராயிரம்"), ("ta", 43000, "நாற்பத்துமூன்றாயிரம்"), ("ta", 54000, "ஐம்பத்துநாலாயிரம்"),
    ("ta", 90000, "தொண்ணூறாயிரம்"), ("ta", 600000, "ஆறு லட்சம்"), ("ta", 33000000, "மூன்று கோடியே முப்பது லட்சம்"),
    ("ta", 10000000, "ஒரு கோடி"),
]
PRINTED_ORDINALS = [
    ("be", 4, "чацвёрты"), ("be", 9, "дзявяты"), ("be", 40, "саракавы"), ("be", 50, "пяцідзясяты"), ("be", 60, "шасцідзясяты"),
    ("be", 80, "васьмідзясяты"), ("be", 85, "восемдзесят пяты"), ("be", 200, "двухсоты"), ("be", 600, "шасцісоты"),
    ("be", 1000, "тысячны"), ("be", 2000, "двухтысячны"), ("be", 9000, "дзевяцітысячны"),
    # Friðjónsson 1978, p. 123; Málfarsbankinn, article 65658, with its joined words apart as Ritreglur § 2.4.1 writes them
    ("is", 21, "tuttugasti og fyrsti"), ("is", 22, "tuttugasti og annar"), ("is", 110, "hundraðasti og tíundi"),
    ("is", 120, "hundrað og tuttugasti"), ("is", 125, "hundrað tuttugasti og fimmti"), ("is", 136, "hundrað þrítugasti og sjötti"),
    ("is", 200, "tvö hundruðasti"), ("is", 267, "tvö hundruð sextugasti og sjöundi"), ("is", 717, "sjö hundruðasti og sautjándi"),
    ("is", 1000, "þúsundasti"), ("is", 1131, "eitt þúsund eitt hundrað þrítugasti og fyrsti"),
    ("is", 1530, "eitt þúsund fimm hundruð og þrítugasti"), ("is", 2070, "tvö þúsund og sjötugasti"),
    ("is", 2461, "tvö þúsund fjögur hundruð sextugasti og fyrsti"), ("is", 3019, "þrjú þúsundasti og nítjándi"),
    ("is", 4510, "fjögur þúsund fimm hundruðasti og tíundi"), ("is", 5315, "fimm þúsund þrjú hundruðasti og fimmtándi"),
    ("is", 7000, "sjö þúsundasti"), ("is", 7777, "sjö þúsund sjö hundruð sjötugasti og sjöundi"),
    ("is", 44444, "fjörutíu og fjögur þúsund fjögur hundruð fertugasti og fjórði"),
    # Правопис, §§ 164 and 171
    ("mk", 21, "дваесет и први"), ("mk", 44, "четириесет и четврти"), ("mk", 101, "сто и први"), ("mk", 123, "сто дваесет и трети"),
    ("mk", 325, "триста дваесет и петти"), ("mk", 1243, "илјада двесте четириесет и трети"),
    ("mk", 5323, "пет илјади триста дваесет и трети"), ("mk", 200, "двестоти"), ("mk", 300, "тристоти"), ("mk", 900, "деветстоти"),
    ("mk", 2000, "двеилјадити"), ("mk", 3000, "триилјадити"),
    # en.wiktionary, Module:number list/data/ta
    ("ta", 1, "முதலாவது"), ("ta", 13, "பதின்மூன்றாவது"), ("ta", 21, "இருபத்தொன்றாவது"), ("ta", 90, "தொண்ணூறாவது"),
    ("ta", 100, "நூறாவது"), ("ta", 900, "தொள்ளாயிரமாவது"), ("ta", 1000, "ஆயிரமாவது"), ("ta", 10000, "பத்தாயிரமாவது"),
]


@pytest.mark.parametrize(("lang", "number", "text"), PRINTED)
def test_a_printed_cardinal(lang, number, text):
    assert write(number, lang) == text


@pytest.mark.parametrize(("lang", "number", "text"), PRINTED_ORDINALS)
def test_a_printed_ordinal(lang, number, text):
    assert write(number, lang, SpokenForm.ORDINAL) == text


@pytest.mark.parametrize(("lang", "number", "text"), [
    ("be", 800000, "восемсот тысяч"), ("be", 700000, "семсот тысяч"),
    ("be", 21000, "дваццаць адна тысяча"), ("be", 22000, "дваццаць дзве тысячы"), ("be", 25000, "дваццаць пяць тысяч"),
    ("be", 12000, "дванаццаць тысяч"), ("be", 5000000000000, "пяць трыльёнаў"),
    # "only the last member is connected with og": the last member can be a hundred or a counted scale word
    ("is", 1200, "eitt þúsund og tvö hundruð"), ("is", 21000000, "tuttugu og ein milljón"), ("is", 2000000, "tvær milljónir"),
    ("is", 1500000, "ein milljón og fimm hundruð þúsund"), ("is", 1021000, "ein milljón tuttugu og eitt þúsund"),
    ("is", 3000000000, "þrír milljarðar"), ("is", 2000000000000, "tvær billjónir"),
    ("mk", 21000, "дваесет и една илјада"), ("mk", 11000, "единаесет илјади"), ("mk", 2000000000, "две милијарди"),
    # Tamil Wikipedia: "ஒரு டிரில்லியன் = ஒரு லட்சம் கோடி"; 150000 x 10^7
    ("ta", 1000000000000, "ஒரு லட்சம் கோடி"), ("ta", 1500000000000, "ஒரு லட்சத்து ஐம்பதாயிரம் கோடி"),
    ("ta", 111, "நூற்று பதினொன்று"), ("ta", 1100000, "பதினொரு லட்சம்"), ("ta", 2100000, "இருபத்தொரு லட்சம்"),
    ("ta", 1983, "ஆயிரத்து தொள்ளாயிரத்து எண்பத்துமூன்று"),
])
def test_a_composed_cardinal(lang, number, text):
    assert write(number, lang) == text


@pytest.mark.parametrize(("lang", "form", "number", "texts"), [
    ("be", SpokenForm.CARDINAL, 21, ("дваццаць адзін", "дваццаць адна", "дваццаць адно")),
    ("be", SpokenForm.CARDINAL, 800, ("восемсот",) * 3), ("be", SpokenForm.CARDINAL, 700, ("семсот",) * 3),
    ("be", SpokenForm.CARDINAL, 1702, ("адна тысяча семсот два", "адна тысяча семсот дзве", "адна тысяча семсот два")),
    ("be", SpokenForm.ORDINAL, 3, ("трэці", "трэцяя", "трэцяе")), ("be", SpokenForm.ORDINAL, 40, ("саракавы", "саракавая", "саракавое")),
    ("is", SpokenForm.CARDINAL, 1, ("einn", "ein", "eitt")), ("is", SpokenForm.CARDINAL, 2, ("tveir", "tvær", "tvö")),
    ("is", SpokenForm.CARDINAL, 3, ("þrír", "þrjár", "þrjú")), ("is", SpokenForm.CARDINAL, 4, ("fjórir", "fjórar", "fjögur")),
    ("is", SpokenForm.CARDINAL, 5, ("fimm", "fimm", "fimm")),
    ("is", SpokenForm.CARDINAL, 104, ("eitt hundrað og fjórir", "eitt hundrað og fjórar", "eitt hundrað og fjögur")),
    ("is", SpokenForm.ORDINAL, 1, ("fyrsti", "fyrsta", "fyrsta")), ("is", SpokenForm.ORDINAL, 2, ("annar", "önnur", "annað")),
    ("mk", SpokenForm.CARDINAL, 1, ("еден", "една", "едно")), ("mk", SpokenForm.CARDINAL, 2, ("два", "две", "две")),  # Friedman 1993, p. 267: "dva(M)/dve(N&F)"
    ("mk", SpokenForm.CARDINAL, 1002, ("илјада и два", "илјада и две", "илјада и две")),
    ("mk", SpokenForm.CARDINAL, 132, ("сто триесет и два", "сто триесет и две", "сто триесет и две")),
    ("mk", SpokenForm.ORDINAL, 20, ("дваесетти", "дваесетта", "дваесетто")),
])
def test_the_genders(lang, form, number, texts):
    assert tuple(write(number, lang, form, gender) for gender in ("masculine", "feminine", "neuter")) == texts
    assert write(number, lang, form) == texts[0]


@pytest.mark.parametrize(("number", "text"), [
    # Friðjónsson 1978, § 9.9, p. 125: 1971 and 1944, in the neuter
    (1971, "nítján hundruð sjötíu og eitt"), (1944, "nítján hundruð fjörutíu og fjögur"),
    # Tatoeba 868597, 385013, 384148 and 473109
    (1901, "nítján hundruð og eitt"), (1806, "átján hundruð og sex"), (1610, "sextán hundruð og tíu"), (2006, "tvö þúsund og sex"),
    # by the same rules
    (1100, "ellefu hundruð"), (1999, "nítján hundruð níutíu og níu"), (2000, "tvö þúsund"), (2021, "tvö þúsund tuttugu og eitt"),
    (874, "átta hundruð sjötíu og fjögur"), (4, "fjögur"), (-44, "mínus fjörutíu og fjögur"),
])
def test_an_icelandic_year_is_neuter_and_counts_hundreds(number, text):
    assert write(number, "is", SpokenForm.YEAR) == text


@pytest.mark.parametrize(("lang", "negative", "decimal"), [
    ("be", "мінус пяць", "два коска пяць"), ("is", "mínus fimm", "tveir komma fimm"), ("mk", "минус пет", "два запирка пет"),
    ("ta", "எதிர்ம ஐந்து", "இரண்டு புள்ளி ஐந்து"),
])
def test_a_negative_number_and_a_decimal(lang, negative, decimal):
    assert (write(-5, lang), write("2.5", lang)) == (negative, decimal)


@pytest.mark.parametrize(("lang", "cardinal", "ordinal"), [
    ("be", "999999999999999999", "9999"), ("is", "999999999999999999", "999999"), ("mk", "999999999999999", "9999"),
    ("ta", "99999999999999", "99999"),
])
def test_the_largest_number(lang, cardinal, ordinal):
    forms = capabilities(lang)["forms"]
    assert (forms["cardinal"]["maximum"], forms["ordinal"]["maximum"]) == (cardinal, ordinal)
    assert write(cardinal, lang) and write(ordinal, lang, SpokenForm.ORDINAL)
    with pytest.raises(OutOfRangeError):
        write(int(cardinal) + 1, lang)


@pytest.mark.parametrize("lang", ["is", "mk"])
def test_no_ordinal_of_zero(lang):
    with pytest.raises(UnsupportedFormError):
        write(0, lang, SpokenForm.ORDINAL)

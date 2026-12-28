"""Bosnian reads every Croatian number word and the words "hiljada" and "milion", and writes the Bosnian ones."""
import pytest

from numtag import SpokenForm, UnsupportedFormError, spell, tag_numbers

# The sentences and phrases are those of the page that each comment names. Each value is computed by hand.
READS = {
    # Halilović, Pravopis bosanskoga jezika, § 333 and § 334
    "tri tisuće": "3000", "osam milijardi": "8000000000", "tisuću dvjesto osam": "1208",
    "hiljadu devet stotina osamdeset peta": "1985", "milion sedamsto šezdeset i četiri": "1000764",
    # Browne and Alt, A Handbook of Bosnian, Serbian and Croatian, 3.3
    "tri hiljade petsto dvadeset sedam": "3527", "tri tisuće petsto dvadeset sedam": "3527",
    # studybosnian.com, "How to Say Dates in Bosnian"
    "hiljadu devetsto devedesete": "1990", "dvije hiljade dvadeset i četvrte": "2024", "dvije hiljade dvadeset šesta": "2026",
    # CLDR 47, long and short compact decimals of bs
    "5 hiljada": "5000", "3 hiljade": "3000", "2 miliona": "2000000", "3 milijarde": "3000000000", "4 biliona": "4000000000000",
    "5 hilj.": "5000", "2 mil.": "2000000", "2 mlrd.": "2000000000",
    # CLDR RBNF bs
    "trista": "300", "četristo": "400",
    # Wikipedia (bs): Tokio, Derventa, Charlotte Amalie, Milošnik džamija
    "dvadeset hiljada": "20000", "stotinu hiljada": "100000", "milion i po": "1500000", "dvije hiljadite": "2000",
    "dvije i po hiljade": "2500", "milion i pol": "1500000",
    "dvije hiljade i petsto": "2500", "pet hiljada": "5000", "tri milijuna": "3000000", "hiljadama": None,
}


@pytest.mark.parametrize(("text", "value"), READS.items())
def test_bosnian_reads_both_words(text, value):
    assert [(m.text, m.value) for m in tag_numbers(text, "bs")] == ([(text, value)] if value else [])


@pytest.mark.parametrize(("value", "gender", "text"), [
    ("1000", "masculine", "hiljadu"), ("2000", "masculine", "dvije hiljade"), ("3527", "masculine", "tri hiljade petsto dvadeset sedam"),
    ("1208", "masculine", "hiljadu dvjesto osam"), ("1000000", "masculine", "milion"), ("2000000", "feminine", "dva miliona"),
    ("5000000000", "masculine", "pet milijardi"), ("2000000000000", "masculine", "dva biliona"),
])
def test_bosnian_writes_a_cardinal(value, gender, text):
    assert spell(value, "bs", gender=gender)[0].text == text


@pytest.mark.parametrize(("value", "text"), [
    ("1000", "hiljadita"), ("1985", "hiljadu devetsto osamdeset peta"), ("2000", "dvije hiljadita"),
    ("2026", "dvije hiljade dvadeset šesta"), ("1000000", "milionita"),
])
def test_bosnian_writes_an_ordinal(value, text):
    assert spell(value, "bs", form=SpokenForm.ORDINAL, gender="feminine")[0].text == text


def test_bosnian_writes_a_part_of_a_thousand_and_refuses_a_millionth():
    assert spell("3/1000", "bs")[0].text == "tri hiljaditine"
    with pytest.raises(UnsupportedFormError):
        spell("3/1000000", "bs")

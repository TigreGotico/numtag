"""Marwari grammar rules. Each expected value is worked out by hand in the
comment beside it; sources are in numtag/lexicon/mwr.json."""
import pytest

from helpers import read

C = "cardinal"


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#417: अरब (Arabia) reads as 10^9; a bare अरब is also a count (Lalas Khaṇḍ 1 p. 121, 'पह अरब समपी'), so the fix needs a context cue on a scale role")
@pytest.mark.parametrize("text, expected", [
    # अरब (Arabia) before a place or people word is a word
    ("म्हैं अरब देस गयो हो।", []),
    ("अरब रा घोड़ा घणा चोखा व्है।", []),
    ("अरब सागर घणौ मोटौ है।", []),
])
def test_mwr_arab_arabia_is_a_word(text, expected):
    assert read(text, "mwr") == expected


@pytest.mark.parametrize("text, expected", [
    # a count before अरब: 2 × 10^9, 1 × 10^9, 5 × 10^9
    ("सरकार दो अरब रुपिया खरच किया।", [("दो अरब", "2000000000", C)]),
    ("एक अरब लोग", [("एक अरब", "1000000000", C)]),
    ("5 अरब रुपिया", [("5 अरब", "5000000000", C)]),
])
def test_mwr_arab_after_a_count(text, expected):
    assert read(text, "mwr") == expected


@pytest.mark.parametrize("text, expected", [
    # बारै (outside) after रै or सूं, or before a singular verb of going out
    ("वो बारै गयो।", []),
    ("छोरो घर रै बारै बैठो है।", []),
    ("गांव सूं बारै एक कुवो है।", [("एक", "1", C)]),
    ("डोकरी बारै गई।", []),
    # बारै (12) as a count
    ("बारै बजे रोटी खावां।", [("बारै", "12", C)]),
    ("बारै मास मेह बरसै।", [("बारै", "12", C)]),
    ("म्हारै कनै बारै रुपिया है।", [("बारै", "12", C)]),
    # 100 + 12
    ("एक सौ बारै गायां", [("एक सौ बारै", "112", C)]),
])
def test_mwr_barai_outside_is_a_word(text, expected):
    assert read(text, "mwr") == expected


O = "ordinal"


@pytest.mark.parametrize("text, expected", [
    # -वीं (feminine) on the cardinal: आठ 8, ग्यारा 11 (drops -ा), बारै 12 (drops -ै), बीस 20
    ("म्हारो भाई आठवीं कक्षा में है।", [("आठवीं", "8", O)]),
    ("म्हारो छोरो इण बरस ग्यारवीं कक्षा में पूगग्यो है।", [("ग्यारवीं", "11", O)]),
    ("म्हारो भाई इण बरस बारवीं कक्षा में पढ़ै है।", [("बारवीं", "12", O)]),
    ("म्हारै दादोसा री बीसवीं बरसी माथै आखो गांव भेळो होयग्यो।", [("बीसवीं", "20", O)]),
    # -वों, -वौ, -वौं, -वो (masculine): पांच 5, सतरै 17, छिहत्तर 76, नवासी 89, सत्ताईस 27, दस 10
    ("म्हारो घर गळी में पांचवों है।", [("पांचवों", "5", O)]),
    ("म्हारै छोटै भाई रो सतरवों जनमदिन है।", [("सतरवों", "17", O)]),
    ("म्हारै दादोसा रो छिहत्तरवों जलमदिन आपां मनायो।", [("छिहत्तरवों", "76", O)]),
    ("म्हारै दादोसा रो नवासीवौं जलमदिन आपां मनायो।", [("नवासीवौं", "89", O)]),
    ("ओ सत्ताईसवौ बरस है।", [("सत्ताईसवौ", "27", O)]),
    ("ओ दसवो बरस है।", [("दसवो", "10", O)]),
    # -वा: चौबीस 24
    ("ओ चौबीसवा बरस है।", [("चौबीसवा", "24", O)]),
    # the ordinal closes a compound: 1600 + 89, 2000 + 63
    ("दादोसा री जूनी पोथी में सोळा सौ नवासीवौ पानो फाट्योड़ो हो।", [("सोळा सौ नवासीवौ", "1689", O)]),
    ("म्हारो नंबर दो हजार तरेसठवों आयो।", [("दो हजार तरेसठवों", "2063", O)]),
    # the feminine of the own ordinals: तीजी 3, चौथी 4
    ("म्हारो छोरो इण बरस तीजी कक्षा में भणण लाग्यो है।", [("तीजी", "3", O)]),
    ("चौथी राणी हुई विराणी।", [("चौथी", "4", O)]),
    # the -मौ form stays
    ("पांचमौ छोरो आयो।", [("पांचमौ", "5", O)]),
])
def test_mwr_ordinal_suffixes_after_the_cardinal(text, expected):
    assert read(text, "mwr") == expected


@pytest.mark.parametrize("text, expected", [
    # a plural noun in -वों is no ordinal
    ("गांवों में मेळो भरीजसी।", []),
    # cardinals stay cardinals
    ("बारै मास मेह बरसै।", [("बारै", "12", C)]),
    ("सोळा सौ नवासी रुपिया", [("सोळा सौ नवासी", "1689", C)]),
    # बारै (outside) stays a word
    ("वो बारै गयो।", []),
])
def test_mwr_ordinal_suffixes_leave_other_words(text, expected):
    assert read(text, "mwr") == expected

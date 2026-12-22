"""Marwari grammar rules. Each expected value is worked out by hand in the
comment beside it; sources are in numtag/lexicon/mwr.json."""
import pytest

from helpers import read, sure

C = "cardinal"


@pytest.mark.parametrize("text, expected", [
    # अरब (Arabia) before a place or people word is a word
    ("म्हैं अरब देस गयो हो।", []),
    ("अरब रा घोड़ा घणा चोखा व्है।", []),
    ("अरब सागर घणौ मोटौ है।", []),
    # a bare अरब before a count noun is 10^9 (Lalas Khaṇḍ 1 p. 121, "पह अरब समपी")
    ("अरब रुपिया", [("अरब", "1000000000", C)]),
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


F = "fraction"


@pytest.mark.parametrize("text, expected", [
    # Bahal 1964 §5.2.2 p. 60: पूणौ दो 1¾, सवा दो 2¼, साढौ तीन 3½, साढा च्यार 4½
    ("पूणौ दो सेर", [("पूणौ दो", "1.75", F)]),
    ("सवा दो सेर", [("सवा दो", "2.25", F)]),
    ("साढौ तीन सेर", [("साढौ तीन", "3.5", F)]),
    ("साढा च्यार सेर", [("साढा च्यार", "4.5", F)]),
    # before सौ the sum counts hundreds: पूण सौ 75, सवा सौ 125, पूणौ दो सौ 175
    ("पूण सौ रुपिया", [("पूण सौ", "75", C)]),
    ("सवा सौ रुपिया", [("सवा सौ", "125", C)]),
    ("पूणौ दो सौ रुपिया", [("पूणौ दो सौ", "175", C)]),
    # a lone सौ is 100 (Bahal "100. सौ")
    ("सौ रुपिया", [("सौ", "100", C)]),
])
def test_mwr_prefix_addends_and_a_lone_hundred(text, expected):
    assert read(text, "mwr") == expected


@pytest.mark.parametrize("text, expected", [
    # a count and a part word: 2/3, 1/3, 2/4
    ("खेत रो दो तिहाई हिस्सो", [("दो तिहाई", "2/3", F)]),
    ("खेत रो एक तिहाई हिस्सो", [("एक तिहाई", "1/3", F)]),
    ("रोटी रो दोय चौथाई हिस्सो", [("दोय चौथाई", "0.5", F)]),
    # an ordinal form and हिस्सो: 1/10, 1/5
    ("कमाई रो दसवौ हिस्सो", [("दसवौ हिस्सो", "0.1", F)]),
    ("खेत रो पांचवों हिस्सो", [("पांचवों हिस्सो", "0.2", F)]),
    # the denominator, मांय सूं or में सूं, the numerator and a part word: 6/10, 5/100
    ("दस मांय सूं छः हिस्सा", [("दस मांय सूं छः हिस्सा", "0.6", F)]),
    ("सौ में सूं पांच भाग", [("सौ में सूं पांच भाग", "0.05", F)]),
    # बटा before a lone सौ: 24/100
    ("चौबीस बटा सौ हिस्सो", [("चौबीस बटा सौ", "0.24", F)]),
    # Bahal p. 60 prints "1½ डोड, डोडौ"
    ("डोडौ सेर घी", [("डोडौ", "1.5", F)]),
    # a half before a feminine noun: 1/2
    ("आधी रोटी", [("आधी", "0.5", F)]),
])
def test_mwr_fractions(text, expected):
    assert read(text, "mwr") == expected


@pytest.mark.parametrize("text, expected", [
    # part 2 and part 1 of a work, not 1/2 and 1/1: the half is आधौ (Bahal p. 60)
    ("किताब रो दूजो हिस्सो", [("दूजो", "2", "ordinal")]),
    ("किताब रो पैलो भाग", [("पैलो", "1", "ordinal")]),
])
def test_mwr_first_and_second_part_of_a_work(text, expected):
    assert read(text, "mwr") == expected


@pytest.mark.parametrize("text, expected", [
    # सो is also "so, that" (Lalas "सो डोकरी आधी रात में"): alone it is 100 at the homograph confidence 0.4
    ("सो वो गयो", [("सो", "100", 0.4)]),
    ("सो बात", [("सो", "100", 0.4)]),
    # with a count or after बटा it is sure: 100, 5/100
    ("एक सो", [("एक सो", "100", 1.0)]),
    ("पांच बटा सो", [("पांच बटा सो", "0.05", 1.0)]),
])
def test_mwr_so_is_a_homograph_alone(text, expected):
    assert sure(text, "mwr") == expected


@pytest.mark.parametrize("text, expected", [
    # the -ो spelling of the own ordinals: 4, 3, 6
    ("चौथो मास उतरियो।", [("चौथो", "4", O)]),
    ("तीजो ठाणो", [("तीजो", "3", O)]),
    ("छठो दिन", [("छठो", "6", O)]),
    # a 91-99 in -वै puts the suffix in place of -वै: अठाणवै 98, छियाणवै 96
    ("अठाणवों", [("अठाणवों", "98", O)]),
    ("अठाणवौ बरस", [("अठाणवौ", "98", O)]),
    ("छियाणवीं बरसी", [("छियाणवीं", "96", O)]),
    # 11 × 100 + 98
    ("इग्यारा सौ अठाणवों", [("इग्यारा सौ अठाणवों", "1198", O)]),
    ("इग्यारा गायां", [("इग्यारा", "11", C)]),
    # the cardinals तेंताळीस 43 and गुणंतर 69, and their ordinals
    ("तेंताळीसवों", [("तेंताळीसवों", "43", O)]),
    ("तेंतालीस रुपिया", [("तेंतालीस", "43", C)]),
    ("गुणंतरवों", [("गुणंतरवों", "69", O)]),
    ("गुणंतर गायां", [("गुणंतर", "69", C)]),
])
def test_mwr_ordinal_gaps(text, expected):
    assert read(text, "mwr") == expected


@pytest.mark.parametrize("text, expected", [
    # वारवौ, वारवो: the infinitive of वारणौ (to sacrifice), no ordinal of 12
    ("म्हैं थां पर वारवौ हूं", []),
    ("म्हैं थां पर वारवो हूं", []),
    # the idiom वीसवा-बीस (certainly) is no number
    ("विगडी वीसवा-बीस", []),
    # the ordinal of 12 and of 20 stays: बारवौ, वारवीं, वीसवौ
    ("बारवौ बरस", [("बारवौ", "12", O)]),
    ("वारवीं कक्षा", [("वारवीं", "12", O)]),
    ("वीसवौ बरस", [("वीसवौ", "20", O)]),
])
def test_mwr_verb_and_idiom_homographs_of_ordinals(text, expected):
    assert read(text, "mwr") == expected


@pytest.mark.parametrize("text, expected", [
    # पांचवौ and तेरवो are also verb infinitives: alone they keep the homograph confidence 0.4
    ("वो पांचवौ गयो", [("पांचवौ", "5", 0.4)]),
    ("म्हैं तेरवो सीखूं", [("तेरवो", "13", 0.4)]),
])
def test_mwr_verb_infinitives_are_homographs(text, expected):
    assert sure(text, "mwr") == expected


@pytest.mark.parametrize("text, expected", [
    # a lakh count before किरोड़: 2 × 10^5 × 10^7, 5 × 10^5 × 10^7, (5 × 10^5 + 50 × 10^3) × 10^7
    ("दो लाख किरोड़ रुपिया", [("दो लाख किरोड़", "2000000000000", C)]),
    ("पांच लाख किरोड़", [("पांच लाख किरोड़", "5000000000000", C)]),
    ("पांच लाख पचास हजार किरोड़", [("पांच लाख पचास हजार किरोड़", "5500000000000", C)]),
])
def test_mwr_a_lakh_count_before_kirod(text, expected):
    assert read(text, "mwr") == expected


@pytest.mark.parametrize("text, expected", [
    # 2 x 10^5 x 10^7 = 2 x 10^12
    ("दो लाख करोड़", [("दो लाख करोड़", "2000000000000", "cardinal")]),
    ("दो लाख किरोड़", [("दो लाख किरोड़", "2000000000000", "cardinal")]),
])
def test_mwr_a_count_of_lakhs_counts_kirod(text, expected):
    assert read(text, "mwr") == expected


def test_mwr_arab_and_baarai_stay_words_without_a_number_word():
    assert read("म्हैं अरब देस गयो हो", "mwr") == []
    assert read("वो बारै गयो", "mwr") == []

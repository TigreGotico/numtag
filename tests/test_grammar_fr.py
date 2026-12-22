"""French grammar rules. Each expected value is worked out by hand in the
comment beside it; sources are in numtag/lexicon/fr-FR.json, fr-BE.json and
fr-CH.json."""
import unittest

import pytest

from helpers import read
from numtag import tag_numbers

C, O, F = "cardinal", "ordinal", "fraction"


def fr(text: str, lang: str = "fr-FR") -> list[tuple[str, str, str]]:
    return read(text, lang)


def confidence(text: str, lang: str) -> list[tuple[str, float]]:
    return [(m.text, m.confidence) for m in tag_numbers(text, lang)]


class TestVigesimalTens(unittest.TestCase):
    def test_soixante_takes_the_teens(self):
        # 60 + 17 = 77; 60 + 11 = 71
        self.assertEqual(fr("soixante-dix-sept"), [("soixante-dix-sept", "77", C)])
        self.assertEqual(fr("soixante et onze"), [("soixante et onze", "71", C)])

    def test_quatre_vingt_takes_the_teens(self):
        # 4 x 20 + 19 = 99; 4 x 20 + 11 = 91
        self.assertEqual(fr("quatre-vingt-dix-neuf"), [("quatre-vingt-dix-neuf", "99", C)])
        self.assertEqual(fr("quatre-vingt-onze"), [("quatre-vingt-onze", "91", C)])

    def test_a_number_word_of_several_words_is_one_word(self):
        # "quatre-vingts" is 80, with a hyphen or a space; "dix-sept" is 17
        self.assertEqual(fr("quatre-vingts"), [("quatre-vingts", "80", C)])
        self.assertEqual(fr("quatre vingt dix"), [("quatre vingt dix", "90", C)])
        self.assertEqual(fr("dix sept"), [("dix sept", "17", C)])

    def test_an_ordinal_after_a_vigesimal_ten_takes_the_teens(self):
        # 60 + 10 = 70; 4 x 20 + 19 = 99
        self.assertEqual(fr("soixante-dixième"), [("soixante-dixième", "70", O)])
        self.assertEqual(fr("quatre-vingt-dix-neuvième"), [("quatre-vingt-dix-neuvième", "99", O)])
        self.assertEqual(fr("vingt et unième"), [("vingt et unième", "21", O)])


class TestRegionalTens(unittest.TestCase):
    TAGS = ("fr", "fr-FR", "fr-CA", "fr-BE", "fr-CH")

    def test_septante_and_nonante_read_under_every_french_tag(self):
        # 70 + 5 = 75; 90 + 1 = 91; 90 + 9 = 99; the ordinal 70; 1900 + 70 + 9 = 1979
        for lang in self.TAGS:
            with self.subTest(lang=lang):
                self.assertEqual(fr("septante-cinq", lang), [("septante-cinq", "75", C)])
                self.assertEqual(fr("nonante et un", lang), [("nonante et un", "91", C)])
                self.assertEqual(fr("nonante-neuf", lang), [("nonante-neuf", "99", C)])
                self.assertEqual(fr("septantième", lang), [("septantième", "70", O)])
                self.assertEqual(fr("mille neuf cent septante-neuf", lang),
                                 [("mille neuf cent septante-neuf", "1979", C)])

    def test_huitante_and_octante_read_under_every_french_tag(self):
        # 80 + 2 = 82; 80 + 3 = 83; the ordinal 80
        for lang in self.TAGS:
            with self.subTest(lang=lang):
                self.assertEqual(fr("huitante-deux", lang), [("huitante-deux", "82", C)])
                self.assertEqual(fr("octante", lang), [("octante", "80", C)])
                self.assertEqual(fr("octante-trois", lang), [("octante-trois", "83", C)])
                self.assertEqual(fr("octantième", lang), [("octantième", "80", O)])

    def test_a_regional_ten_is_a_sure_number(self):
        # no other meaning, so the full score
        for lang in ("fr-FR", "fr-CA"):
            self.assertEqual(confidence("Il a septante ans et elle nonante.", lang),
                             [("septante", 1.0), ("nonante", 1.0)])
            self.assertEqual(confidence("Il y a huitante personnes, octante selon lui.", lang),
                             [("huitante", 1.0), ("octante", 1.0)])

    def test_the_writer_keeps_the_tens_of_each_region(self):
        from numtag import spell
        def say(value, lang):
            return spell(value, lang)[0].text
        for lang in ("fr-FR", "fr-CA", "fr"):
            self.assertEqual([say(n, lang) for n in ("70", "80", "90", "91")],
                             ["soixante-dix", "quatre-vingts", "quatre-vingt-dix", "quatre-vingt-onze"])
        self.assertEqual([say(n, "fr-BE") for n in ("70", "80", "90")], ["septante", "quatre-vingts", "nonante"])
        self.assertEqual([say(n, "fr-CH") for n in ("70", "80", "90")], ["septante", "huitante", "nonante"])


class TestCentEtUn(unittest.TestCase):
    def test_cent_et_un_is_one_number(self):
        # 100 + 1 = 101, in the masculine and the feminine
        self.assertEqual(fr("cent et un"), [("cent et un", "101", C)])
        self.assertEqual(fr("Les Cent et Un"), [("Cent et Un", "101", C)])
        self.assertEqual(fr("Ma brochure vaut pour la pensée cent et une fois plus que celle de M. de Chateaubriand"),
                         [("cent et une", "101", C)])
        self.assertEqual(confidence("cent et une nuits", "fr-FR"), [("cent et une", 1.0)])

    def test_cent_et_un_reads_in_a_larger_number(self):
        # 1000 + 101 = 1101; 101 x 10^6
        self.assertEqual(fr("mille cent et un"), [("mille cent et un", "1101", C)])
        self.assertEqual(fr("cent et un millions"), [("cent et un millions", "101000000", C)])

    def test_cent_et_un_keeps_a_range_apart(self):
        # the limits 100 and 200; 100 and 10^6; 100 and 1000
        self.assertEqual(fr("entre cent et deux cents"), [("cent", "100", C), ("deux cents", "200", C)])
        self.assertEqual(fr("entre cent et un million de personnes"),
                         [("cent", "100", C), ("un million", "1000000", C)])
        self.assertEqual(fr("entre cent et un millier"), [("cent", "100", C), ("un millier", "1000", C)])
        # 100 and 2 x 1000; 100 and 3 x 1000; 2 x 100 and 3 x 1000; 100 and 2 x 10^6
        self.assertEqual(fr("entre cent et deux mille francs"), [("cent", "100", C), ("deux mille", "2000", C)])
        self.assertEqual(fr("entre cent et trois mille euros"), [("cent", "100", C), ("trois mille", "3000", C)])
        self.assertEqual(fr("entre deux cents et trois mille personnes"),
                         [("deux cents", "200", C), ("trois mille", "3000", C)])
        self.assertEqual(fr("entre cent et deux millions"), [("cent", "100", C), ("deux millions", "2000000", C)])

    def test_et_joins_only_un_to_the_hundreds(self):
        # TLFi: "À part cet emploi, un n'est pas relié à cent par et."
        rows = [("cent et deux", "fr-FR", [("cent", "100", C), ("deux", "2", C)]),
                ("cent et vingt", "fr-FR", [("cent", "100", C), ("vingt", "20", C)]),
                ("cent et dix ans", "fr-FR", [("cent", "100", C), ("dix", "10", C)]),
                ("deux cents et quatre-vingts", "fr-FR", [("deux cents", "200", C), ("quatre-vingts", "80", C)]),
                ("cent et deux mille personnes", "fr-FR", [("cent", "100", C), ("deux mille", "2000", C)]),
                ("cent et septante", "fr-CH", [("cent", "100", C), ("septante", "70", C)])]
        for text, lang, expected in rows:
            with self.subTest(text=text):
                self.assertEqual(fr(text, lang), expected)

    def test_et_joins_un_only_to_the_bare_word_cent(self):
        # TLFi attests "Cent et un" only: 2 x 100 and 1; 3 x 100 and 1
        self.assertEqual(fr("deux cent et un"), [("deux cent", "200", C), ("un", "1", C)])
        self.assertEqual(confidence("trois cents et une nuits", "fr-FR"), [("trois cents", 1.0), ("une", 0.3)])

    def test_a_fraction_after_cent_et_adds_to_the_hundreds(self):
        # 100 + 3/4; 200 + 3/4; 100 + 1/3 = 301/3; 100 + 2/3 = 302/3; 100 + 3/10; 100 + 5/8
        rows = [("cent et trois quarts", "100.75"), ("deux cents et trois quarts", "200.75"),
                ("cent et un tiers", "301/3"), ("cent et deux tiers", "302/3"),
                ("cent et trois dixièmes", "100.3"), ("cent et cinq huitièmes", "100.625")]
        for text, value in rows:
            with self.subTest(text=text):
                self.assertEqual([(m.text, m.value) for m in tag_numbers(text, "fr-FR")], [(text, value)])

    def test_un_before_a_singular_scale_noun_counts_it(self):
        # 100 and 10^6; 100 and 10^9; 200 and 10^6
        self.assertEqual(fr("cent et un million"), [("cent", "100", C), ("un million", "1000000", C)])
        self.assertEqual(fr("cent et un milliard"), [("cent", "100", C), ("un milliard", "1000000000", C)])
        self.assertEqual(fr("deux cents et un million"), [("deux cents", "200", C), ("un million", "1000000", C)])

    def test_a_long_run_of_cent_et_un_reads_without_deep_recursion(self):
        # 2000 times 100 + 1 = 101, one number between each pair of commas
        text = ", ".join(["cent et un"] * 2000)
        mentions = tag_numbers(text, "fr-FR")
        self.assertEqual({m.value for m in mentions}, {"101"})
        self.assertEqual(len(mentions), 2000)

    def test_the_writer_writes_cent_un(self):
        from numtag import spell
        self.assertEqual(spell("101", "fr-FR")[0].text, "cent un")


class TestScaleNouns(unittest.TestCase):
    def test_a_singular_scale_noun_takes_only_the_count_one(self):
        # "deux millions" is 2 x 1000000; "deux million" is no number of millions
        self.assertEqual(fr("deux millions"), [("deux millions", "2000000", C)])
        self.assertEqual(fr("deux million"), [("deux", "2", C)])

    def test_et_demi_adds_half_the_scale_noun(self):
        # 1000000 + 1000000 / 2 = 1500000
        self.assertEqual(fr("un million et demi"), [("un million et demi", "1500000", C)])

    def test_a_group_of_a_higher_scale_is_no_count_of_cent(self):
        # 2 x 1000000 + 3 x 1000 + 100 = 2003100; 4000000 + 4000 + 100 + 99 = 4004199
        self.assertEqual(fr("deux millions trois mille cent"), [("deux millions trois mille cent", "2003100", C)])
        self.assertEqual(fr("quatre millions quatre mille cent quatre-vingt-dix-neuf"),
                         [("quatre millions quatre mille cent quatre-vingt-dix-neuf", "4004199", C)])

    def test_un_demi_is_one_half(self):
        self.assertEqual(fr("un demi"), [("un demi", "0.5", F)])

    def test_a_count_and_a_plural_ordinal_are_a_fraction(self):
        # the denominator of a fraction is the ordinal, plural after a count above one: 3/11, 3/21, 5/101
        self.assertEqual(fr("trois onzièmes"), [("trois onzièmes", "3/11", F)])
        self.assertEqual(fr("trois vingt et unièmes"), [("trois vingt et unièmes", "1/7", F)])
        self.assertEqual(fr("cinq cent-unièmes"), [("cinq cent-unièmes", "5/101", F)])

    def test_a_singular_ordinal_and_a_first_are_no_fraction(self):
        self.assertEqual(fr("le vingt et unième"), [("vingt et unième", "21", O)])
        self.assertEqual(fr("les vingt et unièmes"), [("vingt et unièmes", "21", O)])
        self.assertEqual(fr("les trois premiers"), [("trois", "3", C), ("premiers", "1", O)])

    def test_issue_651_a_half_before_a_unit_with_a_hyphen(self):
        # Académie, DEMI: "Une demi-heure", "Une demi-livre de cerises"
        self.assertEqual(fr("une demi-heure"), [("une demi", "0.5", F)])
        self.assertEqual(fr("un demi-kilo de farine"), [("un demi", "0.5", F)])
        self.assertEqual(fr("une demi-livre de cerises", "fr-CH"), [("une demi", "0.5", F)])
        self.assertEqual(confidence("une demi-heure", "fr-FR"), [("une demi", 1.0)])

    def test_issue_651_a_half_before_another_noun_is_a_compound(self):
        # "demi-finale" is a semifinal, and a unit before the half is no measure
        self.assertEqual(confidence("une demi-finale", "fr-FR"), [("une", 0.3)])
        self.assertEqual(fr("heure-demi"), [])
        self.assertEqual(fr("deux-heure"), [])

    def test_tiers_is_the_same_in_the_plural(self):
        self.assertEqual(fr("deux tiers"), [("deux tiers", "2/3", F)])


TAGS = ("fr", "fr-FR", "fr-BE", "fr-CH")


def mention(text: str, lang: str = "fr-FR") -> list[tuple[str, str, str, float]]:
    return [(m.text, m.value, m.kind.value, m.confidence) for m in tag_numbers(text, lang)]


class TestFractionDenominators(unittest.TestCase):
    """OQLF BDL 25138: "un centième (1/100)", "un trois-centième (1/300)",
    "le trois centième candidat (300e)"."""

    def test_un_and_a_singular_ordinal_at_the_end_are_one_part(self):
        # 1/11, 1/17, 1/21, 1/25, 1/30, 1/40: the count may stand apart, so 0.4
        for text, value in (("un onzième", "1/11"), ("un dix-septième", "1/17"),
                            ("un vingt et unième", "1/21"), ("un vingt-cinquième", "0.04"),
                            ("un trentième", "1/30"), ("un quarantième", "0.025"),
                            ("1 onzième", "1/11")):
            for lang in TAGS:
                self.assertEqual(mention(text, lang), [(text, value, F, 0.4)], (text, lang))

    def test_punctuation_ends_the_fraction(self):
        # 1/21 before a full stop and a comma
        self.assertEqual(mention("il reste un vingt et unième."), [("un vingt et unième", "1/21", F, 0.4)])
        self.assertEqual(mention("un onzième, pas plus"), [("un onzième", "1/11", F, 0.4)])

    def test_regional_tens_in_a_singular_denominator(self):
        # 1/75, 1/81, 1/99
        self.assertEqual(fr("un septante-cinquième", "fr-BE"), [("un septante-cinquième", "1/75", F)])
        self.assertEqual(fr("un huitante et unième", "fr-CH"), [("un huitante et unième", "1/81", F)])
        self.assertEqual(fr("un nonante-neuvième", "fr-CH"), [("un nonante-neuvième", "1/99", F)])

    def test_a_count_and_a_plural_compound_ordinal_stay_sure(self):
        # 3/25 = 0.12, 3/75 = 0.04, 3/99 = 1/33, 2/3, 3/4
        self.assertEqual(mention("trois vingt-cinquièmes"), [("trois vingt-cinquièmes", "0.12", F, 1.0)])
        self.assertEqual(mention("trois septante-cinquièmes", "fr-BE"),
                         [("trois septante-cinquièmes", "0.04", F, 1.0)])
        self.assertEqual(mention("trois nonante-neuvièmes", "fr-CH"),
                         [("trois nonante-neuvièmes", "1/33", F, 1.0)])
        self.assertEqual(mention("deux tiers"), [("deux tiers", "2/3", F, 1.0)])
        self.assertEqual(mention("trois quarts"), [("trois quarts", "0.75", F, 1.0)])

    def test_the_named_denominators_stay_sure(self):
        # 1/3, 1/4, 1/2, 1/100, 1/1000
        self.assertEqual(mention("un tiers de la somme"), [("un tiers", "1/3", F, 1.0)])
        self.assertEqual(mention("un quart d'heure"), [("un quart", "0.25", F, 1.0)])
        self.assertEqual(mention("un demi"), [("un demi", "0.5", F, 1.0)])
        self.assertEqual(mention("un centième"), [("un centième", "0.01", F, 1.0)])
        self.assertEqual(mention("un millième"), [("un millième", "0.001", F, 1.0)])

    def test_an_ordinal_before_a_noun_or_de_stays_an_ordinal(self):
        # 11th, 21st, 25th: the noun or "de" keeps the rank
        self.assertEqual(fr("un onzième homme"), [("un", "1", C), ("onzième", "11", O)])
        self.assertEqual(fr("un vingt-cinquième anniversaire"), [("un", "1", C), ("vingt-cinquième", "25", O)])

    def test_un_and_a_scale_ordinal_after_an_article_stay_a_fraction(self):
        # "un" is also the article, so "le un centième" keeps 1/100 = 0.01 and 1/1000 = 0.001
        self.assertEqual(mention("le un centième"), [("un centième", "0.01", F, 1.0)])
        self.assertEqual(mention("le un millième"), [("un millième", "0.001", F, 1.0)])

    def test_an_ordinal_after_an_article_stays_an_ordinal(self):
        # 11th, 21st, 21st
        self.assertEqual(fr("le onzième jour"), [("onzième", "11", O)])
        self.assertEqual(fr("la vingt et unième fois"), [("vingt et unième", "21", O)])
        self.assertEqual(fr("le vingt et unième"), [("vingt et unième", "21", O)])

    def test_dates_and_hours_keep_their_numbers(self):
        # the 21st of May; the 1st of June; the hour 1
        self.assertEqual(fr("le vingt et un mai"), [("vingt et un", "21", C)])
        self.assertEqual(fr("le premier juin"), [("premier", "1", O)])
        self.assertEqual(fr("à une heure"), [("une", "1", C)])
        # two glasses of beer
        self.assertEqual(mention("deux demis de bière"), [("deux", "2", C, 1.0)])


class TestMinus(unittest.TestCase):
    def test_moins_after_a_is_a_minus(self):
        self.assertEqual(fr("descendue à moins cinq degrés"), [("moins cinq", "-5", C)])

    def test_au_moins_is_no_minus(self):
        self.assertEqual(fr("au moins trois"), [("trois", "3", C)])



class TestHomographs(unittest.TestCase):
    def test_an_article_before_a_hyphenated_noun_is_weak(self):
        self.assertEqual([(m.text, m.confidence) for m in tag_numbers("Prends un rendez-vous.", "fr-FR")],
                         [("un", 0.3)])

    def test_cent_after_pour_and_a_number_is_the_percent_sign(self):
        # six percent, not 6 and 100; "cent pour cent" is 100 once
        for lang in ("fr-FR", "fr-BE", "fr-CH"):
            with self.subTest(lang=lang):
                self.assertEqual(read("Augmentation de six pour cent.", lang), [("six", "6", "cardinal")])
                self.assertEqual(read("Il est cent pour cent pour Volange.", lang), [("cent", "100", "cardinal")])
        self.assertEqual(read("Il l'a vendu pour cent euros.", "fr-FR"), [("cent", "100", "cardinal")])

    def test_a_number_that_starts_with_cent_after_pour_stays_whole(self):
        # two for 100 + 20 = 120 euros; 1 per 100 x 1000 = 100000
        self.assertEqual(read("deux pour cent vingt euros", "fr-FR"),
                         [("deux", "2", "cardinal"), ("cent vingt", "120", "cardinal")])
        self.assertEqual(read("un pour cent mille", "fr-FR"),
                         [("un", "1", "cardinal"), ("cent mille", "100000", "cardinal")])

    def test_a_point_marks_decimals_but_three_digits_stay_unread(self):
        self.assertEqual(fr("3.5"), [("3.5", "3.5", "decimal")])
        # fr groups with a space, so "1.500" is 1.5 or 1500: no number
        self.assertEqual(fr("1.500"), [])
        # a day and a month with a period after them are a date
        self.assertEqual(fr("le 24.12."), [])

    def test_neuf_that_no_word_follows_may_be_new(self):
        self.assertEqual(confidence("un manteau neuf", "fr"), [("un", 0.3), ("neuf", 0.4)])
        self.assertEqual(confidence("Quoi de neuf ?", "fr"), [("neuf", 0.4)])
        self.assertEqual(confidence("les neuf Muses", "fr"), [("neuf", 1.0)])
        self.assertEqual(confidence("dix-neuf", "fr"), [("dix-neuf", 1.0)])
        self.assertEqual(confidence("neuf cents", "fr"), [("neuf cents", 1.0)])
        # a hyphenated noun gives no token, but a word follows "neuf" all the same
        self.assertEqual(confidence("mes neuf arrière-petits-enfants", "fr"), [("neuf", 1.0)])

    def test_neuf_as_the_whole_text_is_nine(self):
        # a one-word text with no punctuation is a spoken answer
        for text in ("neuf", "Neuf", " neuf "):
            with self.subTest(text=text):
                self.assertEqual(confidence(text, "fr"), [(text.strip(), 1.0)])
        self.assertEqual(confidence("Neuf.", "fr"), [("Neuf", 0.4)])
        self.assertEqual(confidence("C'est neuf", "fr"), [("neuf", 0.4)])


class TestStandaloneOrdinals(unittest.TestCase):
    def test_premier_and_second_end_no_longer_ordinal(self):
        # 10 and the noun "secondes"; 10 and 1st; 21st and 22nd take
        # "unième" and "deuxième"
        self.assertEqual(fr("dix secondes"), [("dix", "10", C)])
        self.assertEqual(fr("les dix premiers"), [("dix", "10", C), ("premiers", "1", O)])
        self.assertEqual(fr("vingt et unième"), [("vingt et unième", "21", O)])
        self.assertEqual(fr("vingt-deuxième"), [("vingt-deuxième", "22", O)])

    def test_premier_and_second_alone_stay_ordinals(self):
        self.assertEqual(fr("le premier"), [("premier", "1", O)])
        self.assertEqual(confidence("Il est arrivé second.", "fr"), [("second", 0.4)])

    def test_seconde_after_an_article_stays_an_ordinal(self):
        # only a sure cardinal counts the noun: "une" may be the article, so
        # "une seconde fois" keeps its ordinal
        self.assertEqual(read("Essaie une seconde fois.", "fr-FR"),
                         [("une", "1", "cardinal"), ("seconde", "2", O)])


class TestDigitOrdinalSuffixes(unittest.TestCase):
    """The abbreviations of the Académie ("1ers", "2d", "2es") and the forms in
    use ("2nde", "2èmes"), with the raised letters as modifier letters."""

    def test_each_suffix_makes_the_whole_token_an_ordinal(self):
        # 1er, 1re and their plurals are the 1st; 2d, 2de, 2nd and 2nde are
        # "second(e)", the 2nd; 2es and 2èmes are plurals of the 2nd
        for text, value, gender in (
            ("1ers", "1", "masculine"), ("1res", "1", "feminine"), ("1ères", "1", "feminine"),
            ("2es", "2", None), ("2èmes", "2", None), ("2d", "2", "masculine"), ("2de", "2", "feminine"),
            ("2ds", "2", "masculine"), ("2des", "2", "feminine"), ("2nd", "2", "masculine"),
            ("2nde", "2", "feminine"), ("2ndes", "2", "feminine"), ("2ᵉ", "2", None),
            ("1ᵉʳ", "1", "masculine"), ("1ʳᵉ", "1", "feminine"), ("10es", "10", None),
        ):
            with self.subTest(text=text):
                mentions = tag_numbers(f"les {text} places", "fr-FR")
                self.assertEqual([(m.text, m.value, m.kind.value, m.gender, m.confidence) for m in mentions],
                                 [(text, value, O, gender, 1.0)])

    def test_a_suffix_of_one_number_follows_only_that_number(self):
        # "er" and "re" abbreviate "premier", "première"; "d" and "nd" abbreviate "second"
        for text, spans in (("3er", [("3", "3", C)]), ("21re", [("21", "21", C)]),
                            ("3d", [("3", "3", C)]), ("12nd", [("12", "12", C)]),
                            ("1er", [("1er", "1", O)]), ("21e", [("21e", "21", O)])):
            with self.subTest(text=text):
                self.assertEqual(fr(text), spans)

    def test_no_mark_stands_between_the_digits_and_the_suffix(self):
        # "2.d" is figure 2, part d
        for text, spans in (("Voir la figure 2.d", [("2", "2", C)]), ("la figure 2.de", [("2", "2", C)]),
                            ("les figures 2.des", [("2", "2", C)]), ("le 2.e", [("2", "2", C)])):
            with self.subTest(text=text):
                self.assertEqual(fr(text), spans)

    def test_the_letters_of_second_stay_lower_case(self):
        # "2D" and "3D" are two and three dimensions, "2DS" a console
        for text, spans in (("le film en 2D", [("2", "2", C)]), ("les imprimantes 3D", [("3", "3", C)]),
                            ("la Nintendo 2DS", [("2", "2", C)]), ("la 2de partie", [("2de", "2", O)])):
            with self.subTest(text=text):
                self.assertEqual(fr(text), spans)


class TestENotation(unittest.TestCase):
    def test_a_number_in_e_notation_holds_no_ordinal(self):
        # "1e5" is 10^5 in E notation: neither the 1st nor 1 and 5
        for text in ("1e5", "1e309", "5e3", "2,5e-3", "1e-12", "1E5 cellules"):
            with self.subTest(text=text):
                self.assertEqual(fr(text), [])
        # the ordinal suffix with no digit after it stays
        self.assertEqual(fr("le 2e jour"), [("2e", "2", O)])
        self.assertEqual(fr("le 1er mai"), [("1er", "1", O)])

    def test_an_ordinal_range_is_no_exponent(self):
        # "2e-3e" is the 2nd to the 3rd: a letter after the digits ends the exponent
        two_three = [("2e", "2", O), ("3e", "3", O)]
        for text, lang in (("le 2e-3e rang", "fr-FR"), ("en 2e-3e année", "fr-BE"), ("de 2e-3e graad", "nl")):
            with self.subTest(text=text):
                self.assertEqual(read(text, lang), two_three)

    def test_an_ordinal_range_with_two_digits_is_no_exponent(self):
        for text, lang, spans in (
            ("du 10e-12e siècle", "fr-FR", [("10e", "10", O), ("12e", "12", O)]),
            ("du 10e-12e siècle", "fr-BE", [("10e", "10", O), ("12e", "12", O)]),
            ("le 11e-13e siècles", "fr-FR", [("11e", "11", O), ("13e", "13", O)]),
            ("les 2e-13e rangs", "fr-FR", [("2e", "2", O), ("13e", "13", O)]),
            ("de 10e-12e eeuw", "nl", [("10e", "10", O), ("12e", "12", O)]),
        ):
            with self.subTest(text=text, lang=lang):
                self.assertEqual(read(text, lang), spans)


class TestSwissDigits(unittest.TestCase):
    def test_an_apostrophe_groups_digits_in_switzerland(self):
        # 1 x 10^6 + 234 x 10^3 + 567.5 = 1234567.5
        self.assertEqual(read("1'234'567,5", "fr-CH"), [("1'234'567,5", "1234567.5", "decimal")])
        self.assertEqual(read("1 234 567,5", "fr-CH"), [("1 234 567,5", "1234567.5", "decimal")])
        self.assertEqual(read("1'234", "fr-FR"), [("1", "1", C), ("234", "234", C)])

    def test_the_typographic_apostrophe_groups_digits_too(self):
        # 1 x 10^3 + 234.50 = 1234.5; 1 x 10^6 + 234 x 10^3 + 567.5 = 1234567.5
        self.assertEqual(read("1’234.50", "fr-CH"), [("1’234.50", "1234.5", "decimal")])
        self.assertEqual(read("Prix : 1’234’567,5 francs", "fr-CH"), [("1’234’567,5", "1234567.5", "decimal")])
        self.assertEqual(read("1’234", "fr-FR"), [("1", "1", C), ("234", "234", C)])

    def test_an_apostrophe_before_no_group_of_three_separates_two_numbers(self):
        # 9"58 and 14h30 in Swiss notation, a score, minutes and seconds: each run is a number
        for text, spans in (("en 9’58", [("9", "9", C), ("58", "58", C)]),
                            ("à 14’30", [("14", "14", C), ("30", "30", C)]),
                            ("J’ai 2’3 ans", [("2", "2", C), ("3", "3", C)]),
                            ("1’23’’45", [("1", "1", C), ("23", "23", C), ("45", "45", C)]),
                            ("3'45", [("3", "3", C), ("45", "45", C)]),
                            ("1'2345", [("1", "1", C), ("2345", "2345", C)])):
            with self.subTest(text=text):
                self.assertEqual(read(text, "fr-CH"), spans)


class TestBillion(unittest.TestCase):
    def test_billion_carries_its_scale(self):
        # long: 10^12; short ("mille millions"): 10^9
        self.assertEqual(read("un billion", "fr"), [("un billion", "1000000000000", C)])
        self.assertEqual(read("un billion", "fr", scale="short"), [("un billion", "1000000000", C)])
        self.assertEqual([m.number_scale.value for m in tag_numbers("un billion", "fr")], ["long"])


class TestMinusAfterAnHour(unittest.TestCase):
    def test_moins_after_an_hour_counts_the_minutes(self):
        # "midi moins dix" is ten to noon: the minutes are 10, no -10
        self.assertEqual(read("Il est midi moins dix.", "fr"), [("dix", "10", C)])
        self.assertEqual(read("minuit moins 10", "fr"), [("10", "10", C)])
        self.assertEqual(read("Il est 9h moins 10.", "fr"), [("9", "9", C), ("10", "10", C)])
        self.assertEqual(read("Il est neuf heures moins dix.", "fr"), [("neuf", "9", C), ("dix", "10", C)])

    def test_a_tout_le_moins_is_no_sign(self):
        self.assertEqual(read("Il faut à tout le moins trois jours.", "fr"), [("trois", "3", C)])

    def test_moins_before_a_number_still_signs(self):
        # 0 - 3 = -3
        self.assertEqual(read("Il fait moins trois degrés.", "fr"), [("moins trois", "-3", C)])


class TestLonePoint(unittest.TestCase):
    def test_a_point_before_the_first_digit_marks_decimals(self):
        # 5/10 = 0.5, and the sign makes it -0.5
        self.assertEqual(read("-.5", "fr"), [("-.5", "-0.5", "decimal")])
        self.assertEqual(read("La taxe est de .5 pour cent.", "fr"), [(".5", "0.5", "decimal")])


class TestOpenIssues(unittest.TestCase):
    # Rows each open issue lists. The expected value is the issue's, worked out by hand.

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="https://github.com/TigreGotico/numtag/issues/273")
    def test_fr_digit_before_cents(self):
        self.assertEqual(read("2 cents", "fr-FR"), [("2 cents", "200", C)])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="https://github.com/TigreGotico/numtag/issues/275")
    def test_fr_e_notation_glued_to_a_unit(self):
        self.assertEqual(read("1e5km", "fr-FR"), [])


if __name__ == "__main__":
    unittest.main()


# A count of a thousand or more before a plural ordinal names parts, and the words also read as one
# plural ordinal, so the reading is a homograph (0.4). A whole value reads as a cardinal.
@pytest.mark.parametrize("text, lang, expected", [
    ("mille vingt-cinquièmes", "fr-FR", "40"),  # 1000/25
    ("trois cents vingt-cinquièmes", "fr-FR", "12"),  # 300/25
])
def test_a_count_of_a_thousand_before_a_plural_ordinal_is_a_homograph_fraction(text, lang, expected):
    from helpers import sure
    assert sure(text, lang) == [(text, expected, 0.4)]

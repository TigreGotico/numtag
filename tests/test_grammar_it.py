"""Italian grammar rules. Each expected value is worked out by hand in the
comment beside it; sources are in numtag/lexicon/it.json."""
import unittest

import pytest
from helpers import read
from numtag import tag_numbers
from numtag.writer import spell

C, O, F = "cardinal", "ordinal", "fraction"


def it(text: str) -> list[tuple[str, str, str]]:
    return read(text, "it")


def confidence(text: str, lang: str) -> list[tuple[str, float]]:
    return [(m.text, m.confidence) for m in tag_numbers(text, lang)]


class TestArticleBeforeAHalf(unittest.TestCase):
    # issue #537: the article before "mezzo" is the count of one half, as "un terzo" is one third.
    def test_un_mezzo_is_one_half(self):
        self.assertEqual(it("un mezzo"), [("un mezzo", "0.5", F)])
        self.assertEqual(it("Aggiungi un mezzo di zucchero."), [("un mezzo", "0.5", F)])
        self.assertEqual(it("mezzo"), [("mezzo", "0.5", F)])
        self.assertEqual(it("un mezzogiorno"), [("un", "1", C)])


class TestCompoundWords(unittest.TestCase):
    def test_a_word_splits_into_number_words(self):
        # 20 + 3 = 23; 2 x 1000 + 500 = 2500; 1000 + 100 + 1 = 1101
        self.assertEqual(it("ventitré"), [("ventitré", "23", C)])
        self.assertEqual(it("duemilacinquecento"), [("duemilacinquecento", "2500", C)])
        self.assertEqual(it("millecentouno"), [("millecentouno", "1101", C)])

    def test_a_ten_drops_its_vowel_before_uno_and_otto(self):
        # 20 + 1 = 21; 30 + 8 = 38; 100 + 8 = 108 with or without the "o"
        self.assertEqual(it("ventuno"), [("ventuno", "21", C)])
        self.assertEqual(it("trentotto"), [("trentotto", "38", C)])
        self.assertEqual(it("centootto"), [("centootto", "108", C)])
        self.assertEqual(it("centotto"), [("centotto", "108", C)])

    def test_a_piece_is_no_number_alone(self):
        self.assertEqual(it("vent"), [])
        self.assertEqual(it("cent"), [])

    def test_a_number_neither_starts_nor_ends_inside_a_word(self):
        # "uno" + "tre" splits, but no number is "unotre"
        self.assertEqual(it("unotre"), [])
        self.assertEqual(it("treuno"), [])

    def test_a_word_that_is_no_run_of_number_words_stays_whole(self):
        self.assertEqual(it("novella"), [])
        self.assertEqual(it("settembre"), [])
        self.assertEqual(it("ottobre"), [])


class TestOrdinalEnding(unittest.TestCase):
    def test_esimo_makes_the_cardinal_before_it_an_ordinal(self):
        # 20 + 3 = 23; 30 + 8 = 38
        self.assertEqual(it("ventitreesimo"), [("ventitreesimo", "23", O)])
        self.assertEqual(it("trentottesimo"), [("trentottesimo", "38", O)])
        self.assertEqual(it("centesimo"), [("centesimo", "100", O)])

    def test_11th_has_three_spellings(self):
        # Treccani, ordinale: "undicesimo o undecimo o decimoprimo"; 10 + 1 = 11
        for text in ("undicesimo", "undecimo", "decimoprimo"):
            with self.subTest(text=text):
                self.assertEqual(it(f"È il {text} capitolo."), [(text, "11", O)])
        self.assertEqual(it("un decimo"), [("un decimo", "0.1", "fraction")])

    def test_spell_offers_the_11th_variants_after_the_canonical(self):
        texts = [(s.text, s.reason.value) for s in spell("11", "it", form="ordinal")]
        self.assertEqual(texts, [("undicesimo", "standard"), ("decimoprimo", "variant_spelling"),
                                 ("undecimo", "variant_spelling")])
        self.assertEqual([s.text for s in spell("12", "it", form="ordinal")], ["dodicesimo"])

    def test_a_latin_unit_ordinal_ends_no_longer_ordinal(self):
        # 22nd is "ventiduesimo" and 103rd "centotreesimo": "dieci secondi"
        # is 10 and the time unit, never 12
        for text, count in [("cento terzo", "100"), ("venti primi", "20")]:
            with self.subTest(text=text):
                found = it(text)
                self.assertEqual(found[0][1:], (count, C))
                self.assertEqual(len(found), 2)
                self.assertEqual(found[1][2], O)
        # after a cardinal the plural "secondi" is the time unit and no ordinal
        for text, count in [("tra dieci secondi", "10"), ("trenta secondi", "30")]:
            with self.subTest(text=text):
                self.assertEqual([f[1:] for f in it(text)], [(count, C)])
        # "decimo" ends "centodecimo", so 100 + 10 = 110 still reads
        self.assertEqual(it("cento decimo"), [("cento decimo", "110", O)])


class TestScaleNouns(unittest.TestCase):
    def test_a_singular_scale_noun_takes_only_the_count_one(self):
        # 2 x 1000000 = 2000000
        self.assertEqual(it("due milioni di euro"), [("due milioni", "2000000", C)])
        self.assertEqual(it("due milione"), [("due", "2", C)])

    def test_a_group_of_a_higher_scale_is_no_count_of_cento(self):
        # 2 x 1000000 + 3 x 1000 + 100 = 2003100
        self.assertEqual(it("due milioni tremilacento"), [("due milioni tremilacento", "2003100", C)])

    def test_mila_needs_a_count(self):
        # 3 x 1000 = 3000
        self.assertEqual(it("tremila"), [("tremila", "3000", C)])
        self.assertEqual(it("mila"), [])


class TestScaleNounsAboveATrillion(unittest.TestCase):
    def test_a_quadrilione_is_a_million_trilioni(self):
        # long scale: quadrilione = 10^(6 x 4) = 10^24, written as 1 and 24 zeros
        self.assertEqual(it("un quadrilione"), [("un quadrilione", "1000000000000000000000000", C)])
        # 2 x 10^24
        self.assertEqual(it("due quadrilioni"), [("due quadrilioni", "2000000000000000000000000", C)])
        # a half of 10^24 = 5 x 10^23, written as 5 and 23 zeros
        self.assertEqual(it("mezzo quadrilione"), [("mezzo quadrilione", "500000000000000000000000", C)])

    def test_the_iardi_and_illioni_up_to_sistiliardo(self):
        # long scale: triliardo 10^21, quintilione 10^30, sistilione 10^36, sistiliardo 10^39
        for text, value in (("sette triliardi", "7" + "0" * 21), ("un quintilione", "1" + "0" * 30),
                            ("un sistilione", "1" + "0" * 36),
                            ("novecentonovantanove sistiliardi", "999" + "0" * 39)):
            with self.subTest(text=text):
                self.assertEqual(it(text), [(text, value, C)])


class TestMinus(unittest.TestCase):
    def test_meno_after_a_is_a_minus(self):
        self.assertEqual(it("scesa a meno tre gradi"), [("meno tre", "-3", C)])

    def test_piu_o_meno_is_no_minus(self):
        self.assertEqual(it("più o meno tre"), [("tre", "3", C)])


class TestHomographs(unittest.TestCase):
    def test_the_elided_article_un_is_weak(self):
        # "un'ora" is "una ora": the noun follows the apostrophe
        for text in ("un timer di un'ora", "un’altra volta", "fammi vedere un' altra foto"):
            with self.subTest(text=text):
                self.assertTrue(all(m.confidence == 0.3 for m in tag_numbers(text, "it")))
        # the elided "ventun" stays a number, and a digit after the apostrophe is no noun
        self.assertEqual([(m.text, m.confidence) for m in tag_numbers("ventun'ore", "it")], [("ventun", 1.0)])
        self.assertEqual([(m.text, m.confidence) for m in tag_numbers("un' 3", "it")], [("un", 1.0), ("3", 1.0)])

    def test_cento_after_per_and_a_number_is_the_percent_sign(self):
        self.assertEqual(read("il cinquanta per cento", "it"), [("cinquanta", "50", "cardinal")])
        self.assertEqual(read("20 per cento", "it"), [("20", "20", "cardinal")])
        # "per cento euro" is for a hundred euros
        self.assertEqual(read("l'ho venduto per cento euro", "it"), [("cento", "100", "cardinal")])

    def test_a_number_that_starts_with_cento_after_per_stays_whole(self):
        # 10 per 100 x 1000 = 100000 inhabitants; two for 100 + 20 = 120 euros
        self.assertEqual(read("dieci per centomila abitanti", "it"),
                         [("dieci", "10", "cardinal"), ("centomila", "100000", "cardinal")])
        self.assertEqual(confidence("due per cento venti euro", "it"), [("due", 1.0), ("cento venti", 1.0)])
        self.assertEqual(read("due per cento venti euro", "it"),
                         [("due", "2", "cardinal"), ("cento venti", "120", "cardinal")])

    def test_sei_and_venti_alone_may_be_words(self):
        # "sei" may be "you are", "venti" "winds"
        self.assertEqual(confidence("Sei sicuro?", "it"), [("Sei", 0.4)])
        self.assertEqual(confidence("venti forti", "it"), [("venti", 0.4)])
        self.assertEqual(confidence("ventisei", "it"), [("ventisei", 1.0)])
        self.assertEqual(confidence("seimila", "it"), [("seimila", 1.0)])

    def test_prima_with_di_is_before(self):
        # De Mauro, "prima", "prima di": «loc.prep., indica anteriorità nel tempo»; "prima di tutto": «anzitutto»
        for text in ("Il lavoro sarà pronto prima di domani.", "Rispondi prima degli altri.",
                     "La casa è prima dell'incrocio.", "La casa è prima dell’incrocio.", "Rifletti prima di parlare.",
                     "Prima di tutto pensiamo al lavoro.", "Prima d'ora non lo sapevo.", "Mangia prima d’andare via.",
                     "Parlò con loro prima di partire.", "La sera prima di partire."):
            with self.subTest(text=text):
                self.assertEqual(it(text), [])
        self.assertEqual(it("Arriva prima delle otto."), [("otto", "8", C)])

    def test_the_ordinal_prima_stays_a_number(self):
        for text in ("La prima domenica di maggio.", "È la prima di tre sorelle.", "Arrivò per prima di tutti.",
                     "Una prima del genere.", "prima domenica", "La mia prima di campionato.", "La tua prima di campionato.",
                     "La sua prima di campionato.", "La nostra prima di campionato.", "La vostra prima di campionato.",
                     "Ogni prima di stagione.", "Frequenta la prima D.", "È in prima D."):
            with self.subTest(text=text):
                prima = next(m for m in tag_numbers(text, "it") if m.text.lower() == "prima")
                self.assertEqual((prima.value, prima.kind.value), ("1", O))

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="#976: it: «prima» after a verb is lost before «di»")
    def test_prima_after_a_verb_is_an_ordinal(self):
        self.assertEqual(it("È prima della classe."), [("prima", "1", O)])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="#976: it: «prima» after an adjective is lost before «di»")
    def test_prima_after_an_adjective_is_an_ordinal(self):
        self.assertEqual(it("la grande prima di stasera"), [("prima", "1", O)])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="#976: it: «prima» after «loro» is lost before «di»")
    def test_prima_after_loro_is_an_ordinal(self):
        self.assertEqual(it("la loro prima di campionato"), [("prima", "1", O)])


class TestMinusIdioms(unittest.TestCase):
    def test_quanto_meno_is_no_sign(self):
        self.assertEqual(read("Ci vogliono quanto meno tre ore.", "it"), [("tre", "3", C)])
        self.assertEqual(read("quanto meno 3 ore", "it"), [("3", "3", C)])

    def test_meno_before_a_number_still_signs(self):
        self.assertEqual(read("Fuori ci sono meno tre gradi.", "it"), [("meno tre", "-3", C)])

    def test_a_point_before_the_first_digit_marks_decimals(self):
        self.assertEqual(read("-.5", "it"), [("-.5", "-0.5", "decimal")])


class TestOrdinalDenominators(unittest.TestCase):
    # Serianni via Crusca: "tre ventesimi, otto quinti"; 27/45 is "ventisette quarantacinquesimi"
    def test_a_count_before_a_plural_ordinal_is_one_fraction(self):
        # 3/20 = 0.15; 27/45 = 3/5 = 0.6; 8/5 = 1.6; 5/12 stays 5/12
        self.assertEqual(it("tre ventesimi"), [("tre ventesimi", "0.15", F)])
        self.assertEqual(it("ventisette quarantacinquesimi"), [("ventisette quarantacinquesimi", "0.6", F)])
        self.assertEqual(it("otto quinti"), [("otto quinti", "1.6", F)])
        self.assertEqual(it("cinque dodicesimi della torta"), [("cinque dodicesimi", "5/12", F)])

    def test_every_unit_after_a_ten_makes_a_denominator(self):
        # 3/(10 t + u) for each ten t in 20..90 and unit u in 1..9, from the words typed by hand
        tens = {"vent": "i", "trent": "a", "quarant": "a", "cinquant": "a", "sessant": "a", "settant": "a",
                "ottant": "a", "novant": "a"}
        units = {"unesimi": 1, "duesimi": 2, "treesimi": 3, "quattresimi": 4, "cinquesimi": 5, "seiesimi": 6,
                 "settesimi": 7, "ottesimi": 8, "novesimi": 9}
        for ten, vowel in tens.items():
            for unit, n in units.items():
                glue = "" if unit in ("unesimi", "ottesimi") else vowel
                text = f"tre {ten}{glue}{unit}"
                with self.subTest(text=text):
                    got = tag_numbers(text, "it")
                    self.assertEqual([(m.kind.value, m.char_span) for m in got], [(F, (0, len(text)))])

    def test_a_plural_ordinal_is_no_fraction_without_a_count_or_with_a_singular(self):
        self.assertEqual(it("il tre ventesimo"), [("tre", "3", C), ("ventesimo", "20", O)])
        self.assertEqual(it("tre cinquesimi"), [("tre", "3", C)])

    def test_a_bare_plural_ordinal_stays_an_ordinal(self):
        # 30 + 2, 60 + 4, 20, 40 + 5, 20, 20
        for text, word, value in [("Ai trentaduesimi di finale", "trentaduesimi", "32"),
                                  ("Ai sessantaquattresimi", "sessantaquattresimi", "64"),
                                  ("Ventesimi anniversari", "Ventesimi", "20"),
                                  ("i quarantacinquesimi", "quarantacinquesimi", "45"),
                                  ("ventesimi", "ventesimi", "20"),
                                  ("Ai ventesimi", "ventesimi", "20"),
                                  ("sedicesimi", "sedicesimi", "16")]:
            with self.subTest(text=text):
                self.assertEqual(it(text), [(word, value, O)])
                self.assertEqual(tag_numbers(text, "it")[0].gender, "masculine")

    def test_the_time_unit_and_the_quarters_read_as_before(self):
        # "secondi" is the time unit and the plural ordinal: no 2/2
        self.assertEqual(it("due secondi"), [("due", "2", C)])
        self.assertEqual(it("i primi tre secondi"), [("primi", "1", O), ("tre", "3", C)])
        self.assertEqual(it("tre quarti d'ora"), [("tre quarti", "0.75", F)])
        self.assertEqual(it("due terzi"), [("due terzi", "2/3", F)])


class TestLatinateOrdinals(unittest.TestCase):
    # Treccani, ordinale: "undecimo, duodecimo, vigesimo (= 20°), e quindi vigesimoprimo, vigesimosecondo,
    # ecc., trigesimo, sessagesimo, settuagesimo, nonagesimo"; Crusca: "diciannovesimo o decimonono",
    # "quarantesimo o quadragesimo"
    def test_a_latinate_ordinal_reads_with_its_agreement(self):
        for text, value in [("vigesimo", "20"), ("vigesima", "20"), ("vigesimi", "20"), ("vigesime", "20"),
                            ("trigesimo", "30"), ("quadragesimo", "40"), ("sessagesimo", "60"),
                            ("settuagesimo", "70"), ("nonagesimo", "90"), ("duodecimo", "12"),
                            ("undecima", "11"), ("decimonono", "19"), ("decimanona", "19")]:
            with self.subTest(text=text):
                self.assertEqual(it(text), [(text, value, O)])

    def test_a_decade_and_a_unit_ordinal_join_in_one_word(self):
        # Treccani: "decimoprimo, decimosecondo, ... decimonono, ventesimoprimo, trentesimosecondo,
        # quarantesimoterzo, centesimoprimo"; 10 + 2, 20 + 1, 30 + 2, 40 + 3, 100 + 1, 20 + 5 (vigesimo)
        for text, value in [("decimosecondo", "12"), ("ventesimoprimo", "21"), ("trentesimosecondo", "32"),
                            ("quarantesimoterzo", "43"), ("centesimoprimo", "101"),
                            ("vigesimoquinto", "25"), ("novantesimonono", "99"),
                            ("ventesimaprima", "21"), ("decimiterzi", "13")]:
            with self.subTest(text=text):
                self.assertEqual(it(text), [(text, value, O)])

    def test_dugento_and_secento_read_as_cardinals(self):
        # Crusca: "200: duecento, ma in Toscana si incontrano anche dugento"; "600: seicento, arcaico e non usato secento"
        self.assertEqual(it("dugento poltrone"), [("dugento", "200", C)])
        self.assertEqual(it("nel secento"), [("secento", "600", C)])

    def test_the_writer_keeps_its_standard_forms(self):
        self.assertEqual([s.text for s in spell("20", "it", form="ordinal")], ["ventesimo"])
        self.assertEqual([s.text for s in spell("200", "it")], ["duecento"])
        self.assertEqual([s.text for s in spell("600", "it")], ["seicento"])


class TestCountBeforePluralOrdinalDenominator(unittest.TestCase):
    # issue #625: a count before "centesimi" or "millesimi" is one fraction, as "tre decimi" is 3/10.
    # Treccani, virgola: "21,51 vuol dire 21 unità più 51 centesimi di unità".
    def test_a_count_before_centesimi_is_a_fraction(self):
        self.assertEqual(it("cinquanta centesimi"), [("cinquanta centesimi", "0.5", F)])  # 50/100
        self.assertEqual(it("Cinque centesimi di sconto"), [("Cinque centesimi", "0.05", F)])  # 5/100
        self.assertEqual(it("venticinque centesimi di millimetro"), [("venticinque centesimi", "0.25", F)])  # 25/100
        self.assertEqual(it("un centesimo di millimetro"), [("un centesimo", "0.01", F)])  # 1/100

    def test_money_keeps_the_euro_count_apart(self):
        self.assertEqual(it("due euro e venti centesimi"), [("due", "2", C), ("venti centesimi", "0.2", F)])  # 20/100

    def test_a_count_before_millesimi_is_a_fraction(self):
        self.assertEqual(it("Dieci millesimi di millimetro"), [("Dieci millesimi", "0.01", F)])  # 10/1000
        self.assertEqual(it("120 millesimi"), [("120 millesimi", "0.12", F)])  # 120/1000
        self.assertEqual(it("tre millesimi di secondo"), [("tre millesimi", "0.003", F), ("secondo", "2", O)])  # 3/1000
        self.assertEqual(it("un millesimo"), [("un millesimo", "0.001", F)])  # 1/1000

    def test_a_count_before_the_larger_denominators_is_a_fraction(self):
        self.assertEqual(it("dieci decimillesimi"), [("dieci decimillesimi", "0.001", F)])  # 10/10000
        self.assertEqual(it("dieci centomillesimi"), [("dieci centomillesimi", "0.0001", F)])  # 10/100000
        self.assertEqual(it("dieci milionesimi"), [("dieci milionesimi", "0.00001", F)])  # 10/1000000

    def test_the_ordinals_stay_ordinals(self):
        self.assertEqual(it("duecentesimo"), [("duecentesimo", "200", O)])
        self.assertEqual(it("tremillesimo"), [("tremillesimo", "3000", O)])
        self.assertEqual(it("il millesimo cliente"), [("millesimo", "1000", O)])
        self.assertEqual(it("la millesima volta"), [("millesima", "1000", O)])
        self.assertEqual(it("il centesimo anniversario"), [("centesimo", "100", O)])
        self.assertEqual(it("centesimi"), [("centesimi", "100", O)])
        self.assertEqual(it("due secondi"), [("due", "2", C)])
        self.assertEqual(it("tre ventesimi"), [("tre ventesimi", "0.15", F)])  # 3/20
        self.assertEqual(it("tre decimi"), [("tre decimi", "0.3", F)])


@pytest.mark.parametrize("text, expected", [
    ('novecentonovantanove sistiliardi', [('novecentonovantanove sistiliardi', '999000000000000000000000000000000000000000', C)]),
])
def test_it_sistiliardi_is_10_to_the_39(text, expected):
    # sistiliardo is 10^39; 999 x 10^39
    assert read(text, "it") == expected



if __name__ == "__main__":
    unittest.main()


# A count of a thousand or more before a plural ordinal names parts, and the words also read as one
# plural ordinal, so the reading is a homograph (0.4). A whole value reads as a cardinal.
@pytest.mark.parametrize("text, lang, expected", [
    ("mille venticinquesimi", "it", "40"),  # 1000/25
    ("tremilacento ventunesimi", "it", "3100/21"),  # 3100/21
    ("tremilacento venticinquesimi", "it", "124"),  # 3100/25
    ("tremilacento trentaduesimi", "it", "96.875"),  # 3100/32
])
def test_a_count_of_a_thousand_before_a_plural_ordinal_is_a_homograph_fraction(text, lang, expected):
    from helpers import sure
    assert sure(text, lang) == [(text, expected, 0.4)]


class TestDecimalCountOfParts(unittest.TestCase):
    def test_a_decimal_counts_the_parts_of_a_plural_part_word(self):
        # 2.5 x 1/3 = 5/6
        self.assertEqual(it("2,5 terzi"), [("2,5 terzi", "5/6", "fraction")])
        self.assertEqual(it("due virgola cinque terzi"), [("due virgola cinque terzi", "5/6", "fraction")])

"""Grammar rules of Spanish, Galician, Catalan, Asturian, Aragonese, Occitan
and Mirandese. Each expected value is worked out by hand in the comment
beside it; sources are in numtag/lexicon/<lang>.json."""
import unittest

import pytest

from helpers import read, sure
from numtag import Scale, tag_numbers

C, O, F, D = "cardinal", "ordinal", "fraction", "decimal"


class TestSpanish(unittest.TestCase):
    def test_an_article_before_a_number_in_digits_is_weak(self):
        # the number in digits is the article's noun
        self.assertEqual(sure("baja el brillo a un 20 por ciento", "es"), [("un", "1", 0.3), ("20", "20", 1.0)])
        self.assertEqual(sure("hay un 29 de febrero este año", "es"), [("un", "1", 0.3), ("29", "29", 1.0)])

    def test_a_lone_un_or_una_at_the_clause_end_is_weak(self):
        self.assertEqual(sure("muéstrame una", "es"), [("una", "1", 0.3)])
        self.assertEqual(sure("un", "es"), [("un", "1", 0.3)])
        # the counting form "uno" is a numeral there
        self.assertEqual(sure("quedó uno", "es"), [("uno", "1", 1.0)])

    def test_an_ordinal_before_parte_is_the_fraction(self):
        # issue #522, DPD «fraccionarios» §1: "la tercera parte de los presentes"; "1/3 tercio tercera (parte)"
        self.assertEqual(read("Votó una tercera parte de la sala.", "es-CO"), [("una tercera parte", "1/3", F)])
        self.assertEqual(read("dos quintas partes", "es"), [("dos quintas partes", "0.4", F)])
        # the half is "media", so the second part is an ordinal
        self.assertEqual(read("Es la segunda parte de la saga.", "es"), [("segunda", "2", O)])

    def test_veintiuno_is_one_word_in_its_three_forms(self):
        for text in ("veintiuno", "veintiún", "veintiuna"):
            with self.subTest(text=text):
                self.assertEqual(read(text, "es"), [(text, "21", C)])

    def test_the_feminine_hundreds_and_the_apocope_count(self):
        # 200 + 50 + 1 = 251; 21 x 1000 = 21000
        self.assertEqual(read("doscientas cincuenta y una personas", "es"),
                         [("doscientas cincuenta y una", "251", C)])
        self.assertEqual(read("veintiún mil euros", "es"), [("veintiún mil", "21000", C)])

    def test_y_joins_only_tens_and_units(self):
        # 1000 + 900 + 80 + 4 = 1984; 100 + 1 = 101
        self.assertEqual(read("mil novecientos ochenta y cuatro", "es"),
                         [("mil novecientos ochenta y cuatro", "1984", C)])
        self.assertEqual(read("ciento uno", "es"), [("ciento uno", "101", C)])

    def test_a_lone_ciento_is_the_noun_for_a_hundred(self):
        # DPD "ciento" §2: "Quien hace un cesto hace ciento"; the noun gets the homograph score
        self.assertEqual(sure("ciento", "es"), [("ciento", "100", 0.4)])
        self.assertEqual(sure("Éramos ciento y la madre.", "es"), [("ciento", "100", 0.4)])
        self.assertEqual(read("cien", "es"), [("cien", "100", C)])

    def test_un_ciento_is_a_hundred(self):
        # es.wikipedia "Puentedeume": 9, 100 and the year 2011
        self.assertEqual(read("Nueve restaurantes y casi un ciento de bares y cafeterías (datos de 2011).", "es"),
                         [("Nueve", "9", C), ("un ciento", "100", C), ("2011", "2011", C)])
        self.assertEqual(read("un ciento de platos", "es"), [("un ciento", "100", C)])

    def test_ciento_por_ciento_is_one_hundred_and_por_ciento_after_a_number_is_the_sign(self):
        # DPD "ciento" §3: totality is "ciento por ciento": 100, sure; "cinco por ciento" is 5
        self.assertEqual(sure("ciento por ciento", "es"), [("ciento", "100", 1.0)])
        self.assertEqual(sure("cinco por ciento", "es"), [("cinco", "5", 1.0)])
        self.assertEqual(sure("el noventa por ciento", "es"), [("noventa", "90", 1.0)])

    def test_cien_por_cien_is_one_hundred_once(self):
        # DPD "ciento" §3: totality is also "cien por cien": 100, sure, and "por cien" is the sign
        self.assertEqual(sure("cien por cien", "es"), [("cien", "100", 1.0)])
        self.assertEqual(sure("Al cien por cien.", "es"), [("cien", "100", 1.0)])
        self.assertEqual(sure("El calor es pegajoso, la humedad del cien por cien", "es"), [("cien", "100", 1.0)])
        # es.wikipedia "Nanobatería": 80, the article "un", 100 and 10
        text = ("Los prototipos fueron capaces de recobrar el ochenta por ciento de capacidad en un minuto "
                "y estaban recargadas al cien por cien después de 10 minutos.")
        ochenta, un, diez = text.index("ochenta"), text.index(" un ") + 1, text.index("10")
        cien = text.index("cien por cien")
        self.assertEqual([(m.char_span, m.value, round(m.confidence, 1)) for m in tag_numbers(text, "es")],
                         [((ochenta, ochenta + 7), "80", 1.0), ((un, un + 2), "1", 0.3),
                          ((cien, cien + 4), "100", 1.0), ((diez, diez + 2), "10", 1.0)])

    def test_a_number_after_a_percent_phrase_is_a_new_number(self):
        # "diez por ciento y cinco por ciento" is two percentages, 10 and 5, not 105
        self.assertEqual(sure("diez por ciento y cinco por ciento", "es"), [("diez", "10", 1.0), ("cinco", "5", 1.0)])

    def test_mil_cien_por_cien_is_one_number(self):
        # "mil cien por cien" is 1100 per cent, so "por cien" adds no 100
        self.assertEqual(sure("mil cien por cien", "es"), [("mil cien", "1100", 1.0)])

    def test_100_por_cien_is_one_percentage(self):
        # DPD "porcentajes" §1: «El 100 %» is "cien por cien", "cien por ciento" or "ciento por ciento": 100 once
        self.assertEqual(sure("el 100 por cien", "es"), [("100", "100", 1.0)])
        self.assertEqual(read("El 100 por cien de los votos y el 5 por ciento", "es"), [("100", "100", C), ("5", "5", C)])

    def test_por_cien_with_no_number_before_it_is_a_price(self):
        self.assertEqual(read("Lo vendió por cien euros.", "es"), [("cien", "100", C)])
        self.assertEqual(read("por ciento veinte votos", "es"), [("ciento veinte", "120", C)])
        self.assertEqual(read("cien por ciento", "es"), [("cien", "100", C)])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="#108: es: «por cien» after a number other than 100 reads a second 100")
    def test_por_cien_is_the_percent_sign_after_any_number(self):
        # DPD, 2.ª edición, "ciento" §3: «casi un tres por cien»: 3 per cent
        self.assertEqual(read("cayó casi tres por cien", "es"), [("tres", "3", C)])

    def test_y_between_mil_and_a_one_is_one_number(self):
        # 1000 + 1 = 1001, es.wikipedia "Las mil y una noches" and "Los mil y un días"
        self.assertEqual(read("Las mil y una noches", "es"), [("mil y una", "1001", C)])
        self.assertEqual(read("dentro de mil y un días", "es"), [("mil y un", "1001", C)])
        self.assertEqual(read("mil y uno", "es"), [("mil y uno", "1001", C)])
        # without "y" the same number stays whole
        self.assertEqual(read("mil uno", "es"), [("mil uno", "1001", C)])

    def test_y_after_mil_before_a_group_below_a_hundred_stays_two_numbers(self):
        # no source shows these as one number
        self.assertEqual(read("mil y veinte", "es"), [("mil", "1000", C), ("veinte", "20", C)])
        self.assertEqual(read("mil y dos", "es"), [("mil", "1000", C), ("dos", "2", C)])
        self.assertEqual(read("dos mil y uno", "es"), [("dos mil", "2000", C), ("uno", "1", C)])
        self.assertEqual(read("doscientos mil y uno", "es"), [("doscientos mil", "200000", C), ("uno", "1", C)])

    def test_older_texts_join_y_between_the_thousands_and_a_group_of_hundreds(self):
        # es.wikipedia "Puente del Obispo": 1000 + 500 + 5 = 1505; 1000 + 500 + 8 = 1508
        self.assertEqual(read("Comenzada el año mil y quinientos y cinco, y acabada el año mil y quinientos y ocho.", "es"),
                         [("mil y quinientos y cinco", "1505", C), ("mil y quinientos y ocho", "1508", C)])
        # es.wikipedia "Real Audiencia del Cuzco": 4 x 1000 + 500 = 4500
        self.assertEqual(read("el sueldo de cuatro mil y quinientos pesos", "es"),
                         [("cuatro mil y quinientos", "4500", C)])
        # 1000 + 500 + 80 + 8 = 1588; 3000 + 500 + 40 + 1 = 3541; 1000 + 100 = 1100
        self.assertEqual(read("desde el año de mil y quinientos ochenta y ocho", "es"),
                         [("mil y quinientos ochenta y ocho", "1588", C)])
        self.assertEqual(read("tres mil y quinientos y cuarenta y un reales", "es"),
                         [("tres mil y quinientos y cuarenta y un", "3541", C)])
        self.assertEqual(read("Ya hay mil y cien años", "es"), [("mil y cien", "1100", C)])
        # 1000 + 500 = 1500, then the second limit 2000
        self.assertEqual(read("de mil y quinientos a dos mil hombres", "es"),
                         [("mil y quinientos", "1500", C), ("dos mil", "2000", C)])

    def test_after_entre_y_after_mil_joins_the_two_limits(self):
        self.assertEqual(read("entre mil y quinientos", "es"), [("mil", "1000", C), ("quinientos", "500", C)])
        self.assertEqual(read("Entre cuatro mil y quinientos", "es"), [("cuatro mil", "4000", C), ("quinientos", "500", C)])
        self.assertEqual(read("entre mil y mil quinientos obreros", "es"), [("mil", "1000", C), ("mil quinientos", "1500", C)])

    def test_y_after_mil_joins_no_group_with_its_own_scale_word(self):
        # es.wikipedia "Análogo a la Tierra" and "Batalla del Puente de Calderón": two limits each
        self.assertEqual(read("entre mil y cien millones de civilizaciones", "es"),
                         [("mil", "1000", C), ("cien millones", "100000000", C)])
        self.assertEqual(read("entre ochenta mil y cien mil hombres", "es"),
                         [("ochenta mil", "80000", C), ("cien mil", "100000", C)])
        self.assertEqual(read("mil y quinientos millones", "es"), [("mil", "1000", C), ("quinientos millones", "500000000", C)])

    def test_no_y_joins_a_group_after_a_larger_scale(self):
        self.assertEqual(read("un millón y dos", "es"), [("un millón", "1000000", C), ("dos", "2", C)])
        self.assertEqual(read("un millón y quinientos", "es"), [("un millón", "1000000", C), ("quinientos", "500", C)])
        self.assertEqual(read("dos millones y quinientos mil", "es"),
                         [("dos millones", "2000000", C), ("quinientos mil", "500000", C)])

    def test_por_ciento_with_no_number_before_it_holds_no_hundred(self):
        # "tanto por ciento" is a percentage (es.wiktionary "ciento", sense 5)
        self.assertEqual(sure("el tanto por ciento", "es"), [])
        self.assertEqual(sure("¿qué tanto por ciento?", "es"), [])
        self.assertEqual(sure("un tanto por ciento elevado", "es"), [("un", "1", 0.3)])

    def test_an_ordinal_before_por_ciento_keeps_its_score(self):
        self.assertEqual(sure("segundo por ciento", "es"), [("segundo", "2", 0.4)])

    def test_the_old_spelling_diez_y_seis_to_nueve_is_one_number(self):
        # 10 + 6 = 16; 10 + 7 = 17; 10 + 9 = 19
        self.assertEqual(read("diez y seis", "es"), [("diez y seis", "16", C)])
        self.assertEqual(read("con diez y siete años", "es"), [("diez y siete", "17", C)])
        self.assertEqual(read("diez y nueve", "es"), [("diez y nueve", "19", C)])
        self.assertEqual(read("veinte y dos", "es"), [("veinte y dos", "22", C)])

    def test_lists_joined_with_y_stay_two_numbers(self):
        for text, first, second in (("uno y dos", "1", "2"), ("cinco y seis", "5", "6"), ("diez y uno", "10", "1"),
                                    ("diez y cinco", "10", "5"), ("diez y veinte", "10", "20"),
                                    ("once y doce", "11", "12"), ("quince y dieciséis", "15", "16")):
            with self.subTest(text=text):
                self.assertEqual([m[1] for m in read(text, "es")], [first, second])

    def test_the_one_word_tens_are_valid(self):
        # 30 + 1 = 31; 40 + 3 = 43
        self.assertEqual(read("treintaiuno", "es"), [("treintaiuno", "31", C)])
        self.assertEqual(read("cuarentaitrés", "es"), [("cuarentaitrés", "43", C)])

    def test_a_written_y_after_ciento_keeps_the_hundred(self):
        # 100 + 20 = 120 with or without "y"; -(100 + 2) = -102
        self.assertEqual(read("ciento y veinte personas", "es"), [("ciento y veinte", "120", C)])
        self.assertEqual(read("ciento veinte personas", "es"), [("ciento veinte", "120", C)])
        self.assertEqual(read("menos ciento y dos grados", "es"), [("menos ciento y dos", "-102", C)])
        # "y" after a round ten still joins only a unit: 120 and 30, never 150
        self.assertEqual(read("ciento veinte y treinta", "es"),
                         [("ciento veinte", "120", C), ("treinta", "30", C)])

    def test_billon_is_a_million_millions(self):
        # 2 x 10^12; short scale on request: 2 x 10^9
        self.assertEqual(read("dos billones", "es"), [("dos billones", "2000000000000", C)])
        self.assertEqual(read("dos billones", "es", scale=Scale.SHORT), [("dos billones", "2000000000", C)])

    def test_mil_millones_and_millardo_are_ten_to_the_ninth(self):
        self.assertEqual(read("mil millones", "es"), [("mil millones", "1000000000", C)])
        self.assertEqual(read("un millardo", "es"), [("un millardo", "1000000000", C)])

    def test_ordinals_in_one_or_two_words_and_their_abbreviations(self):
        self.assertEqual(read("vigesimoprimero", "es"), [("vigesimoprimero", "21", O)])
        self.assertEqual(read("la vigésima primera", "es"), [("vigésima primera", "21", O)])
        self.assertEqual(read("el 3.er piso", "es"), [("3.er", "3", O)])

    def test_the_avo_fractions(self):
        # 5 / 13
        self.assertEqual(read("cinco treceavos", "es"), [("cinco treceavos", "5/13", F)])

    def test_menos_in_an_idiom_holds_no_sign(self):
        self.assertEqual(read("al menos dos", "es"), [("dos", "2", C)])
        self.assertEqual(read("menos cinco grados", "es"), [("menos cinco", "-5", C)])

    def test_a_preposition_before_menos_keeps_the_sign(self):
        self.assertEqual(read("la temperatura es de menos tres grados", "es"), [("menos tres", "-3", C)])
        self.assertEqual(read("bajó a menos tres grados", "es"), [("menos tres", "-3", C)])

    def test_the_digit_marks(self):
        self.assertEqual(read("1.234,5 kilos", "es"), [("1.234,5", "1234.5", D)])


class TestArticleBeforeAHalf(unittest.TestCase):
    # issues #537 and #342: the article before the half word is the count of one half, as "un cuarto" is one quarter.
    def test_spanish_un_medio(self):
        self.assertEqual(read("un medio", "es"), [("un medio", "0.5", F)])
        self.assertEqual(read("Añade un medio de azúcar.", "es"), [("un medio", "0.5", F)])
        self.assertEqual(read("medio", "es"), [("medio", "0.5", F)])
        self.assertEqual(read("un mediodía", "es"), [("un", "1", C)])

    def test_galician_un_medio(self):
        self.assertEqual(read("un medio", "gl"), [("un medio", "0.5", F)])
        self.assertEqual(read("medio", "gl"), [("medio", "0.5", F)])
        self.assertEqual(read("un mediodía", "gl"), [("un", "1", C)])

    def test_catalan_and_valencian_un_mig(self):
        for lang in ("ca", "ca-ES-valencia"):
            with self.subTest(lang=lang):
                self.assertEqual(read("un mig", lang), [("un mig", "0.5", F)])
                self.assertEqual(read("Afegeix un mig de sucre.", lang), [("un mig", "0.5", F)])
                self.assertEqual(read("mig", lang), [("mig", "0.5", F)])
                self.assertEqual(read("mig dia", lang), [("mig", "0.5", F)])


class TestSpanishFusedOrdinals(unittest.TestCase):
    def test_every_fused_ordinal_from_the_thirties(self):
        # ten + unit, in the four forms and the apocope of 1 and 3
        for word, value in (("trigesimoprimero", "31"), ("trigesimoprimera", "31"), ("trigesimoprimer", "31"),
                            ("trigesimosegundo", "32"), ("trigesimotercer", "33"), ("trigesimocuarta", "34"),
                            ("trigesimoquinto", "35"), ("trigesimosexta", "36"), ("trigesimoséptimo", "37"),
                            ("trigesimoctavo", "38"), ("trigesimonovena", "39"), ("cuadragesimosegundas", "42"),
                            ("nonagesimonoveno", "99")):
            with self.subTest(word=word):
                self.assertEqual(read(f"el {word} mes", "es"), [(word, value, O)])

    def test_the_teens_and_twenties_that_lacked_a_form(self):
        # "decimonono" is "decimonoveno"; "vigesimotercer" before a masculine noun
        self.assertEqual(read("el decimonono mes", "es"), [("decimonono", "19", O)])
        self.assertEqual(read("la decimonona", "es"), [("decimonona", "19", O)])
        self.assertEqual(read("el vigesimotercer mes", "es"), [("vigesimotercer", "23", O)])


class TestGalician(unittest.TestCase):
    def test_e_joins_tens_and_units_and_cento_takes_no_e(self):
        # 200 + 30 + 4 = 234; 100 + 1 = 101
        self.assertEqual(read("douscentos trinta e catro", "gl"), [("douscentos trinta e catro", "234", C)])
        self.assertEqual(read("cento unha persoas", "gl"), [("cento unha", "101", C)])

    def test_a_written_e_after_cento_keeps_the_hundred_and_the_sign(self):
        # 100 + 20 = 120; 100 + 30 + 2 = 132; -(100 + 20 + 3 + 0.45) = -123.45
        self.assertEqual(read("cento e vinte persoas", "gl"), [("cento e vinte", "120", C)])
        self.assertEqual(read("cento e trinta e dous", "gl"), [("cento e trinta e dous", "132", C)])
        text = "menos cento e vinte e tres coma corenta e cinco"
        self.assertEqual(read(text, "gl"), [(text, "-123.45", D)])
        # "cen" stands alone: 100, then 20 from "vinte"
        self.assertEqual(read("cen persoas e vinte cans", "gl"), [("cen", "100", C), ("vinte", "20", C)])

    def test_a_written_e_after_mil_joins_the_next_group(self):
        # 2000 + 26 = 2026; 2000 + 1 = 2001; 1000 + 66 = 1066; 1000 + 990 = 1990
        self.assertEqual(read("en dous mil e vinte e seis", "gl"), [("dous mil e vinte e seis", "2026", C)])
        self.assertEqual(read("en dous mil e un", "gl"), [("dous mil e un", "2001", C)])
        self.assertEqual(read("mil e sesenta e seis", "gl"), [("mil e sesenta e seis", "1066", C)])
        # the normative form, with no "e", reads the same
        self.assertEqual(read("en dous mil vinte e seis", "gl"), [("dous mil vinte e seis", "2026", C)])
        self.assertEqual(read("mil novecentos e noventa", "gl"), [("mil novecentos e noventa", "1990", C)])
        # the joiner of a range still joins the limits
        self.assertEqual(read("entre mil e dous mil persoas", "gl"), [("mil", "1000", C), ("dous mil", "2000", C)])

    def test_the_feminine_forms(self):
        self.assertEqual(read("duascentas", "gl"), [("duascentas", "200", C)])
        self.assertEqual(read("vinte e unha", "gl"), [("vinte e unha", "21", C)])

    def test_billon_is_a_million_millions(self):
        self.assertEqual(read("dous billóns", "gl"), [("dous billóns", "2000000000000", C)])

    def test_gender_goes_on_the_last_word_of_an_ordinal(self):
        self.assertEqual(read("décimo primeira", "gl"), [("décimo primeira", "11", O)])

    def test_the_avo_partitive(self):
        # 1 / 16 = 0.0625
        self.assertEqual(read("un dezaseisavo", "gl"), [("un dezaseisavo", "0.0625", F)])

    def test_sexaxesimo_is_the_sixtieth(self):
        # 60 as the ordinal word; 60 + 4 = 64 with the feminine on the last word
        self.assertEqual(read("o sexaxésimo", "gl"), [("sexaxésimo", "60", O)])
        self.assertEqual(read("a sexaxésima cuarta vez", "gl"), [("sexaxésima cuarta", "64", O)])
        # the plural takes the same 60
        self.assertEqual(read("os sexaxésimos", "gl"), [("sexaxésimos", "60", O)])
        self.assertEqual(read("as sexaxésimas", "gl"), [("sexaxésimas", "60", O)])


class TestCatalan(unittest.TestCase):

    def test_a_number_that_starts_with_cent_after_per_stays_whole(self):
        # two for 100 + 20 = 120 euros; 1 per 100 x 1000 = 100000
        self.assertEqual(read("dos per cent vint euros", "ca"), [("dos", "2", C), ("cent vint", "120", C)])
        self.assertEqual(read("u per cent mil", "ca"), [("u", "1", C), ("cent mil", "100000", C)])

    def test_cent_after_per_and_a_number_is_the_percent_sign(self):
        # "per cent" is the percent sign: 50, not 50 and 100
        self.assertEqual(read("posa el volum al cinquanta per cent", "ca"), [("cinquanta", "50", C)])
        self.assertEqual(read("20 per cent", "ca"), [("20", "20", C)])
        self.assertEqual(read("el cent per cent", "ca"), [("cent", "100", C)])
        # a slot holds the number, and a vocabulary line holds the phrase alone
        self.assertEqual(read("baixa la brillantor al {brightness} per cent", "ca"), [])
        self.assertEqual(read("canvia els ulls al {brightness} per cent de brillantor", "ca"), [])
        self.assertEqual(read("per cent", "ca"), [])

    def test_cent_after_per_with_no_number_before_is_a_hundred(self):
        # "per" is "for": for a hundred euros, for 100 + 20 = 120
        self.assertEqual(read("Ho he venut per cent euros.", "ca"), [("cent", "100", C)])
        self.assertEqual(read("Ho he venut per cent.", "ca"), [("cent", "100", C)])
        self.assertEqual(read("per cent vint euros", "ca"), [("cent vint", "120", C)])

    def test_per_cent_with_no_number_before_is_weak(self):
        # "per cent" alone is the price "for a hundred" or the percent sign
        # with its number missing: "atenua la llum al per cent", "Tant per cent"
        self.assertEqual(sure("atenua la llum al per cent", "ca"), [("cent", "100", 0.4)])
        self.assertEqual(sure("Tant per cent.", "ca"), [("cent", "100", 0.4)])
        self.assertEqual(sure("Ho he venut per cent.", "ca"), [("cent", "100", 0.4)])
        # before a noun it is the price
        self.assertEqual(sure("Ho he venut per cent euros.", "ca"), [("cent", "100", 1.0)])
        # a number before the phrase or after "cent" makes the reading clear
        self.assertEqual(sure("El deu per cent dels guanys.", "ca"), [("deu", "10", 1.0)])
        self.assertEqual(sure("per cent vint euros", "ca"), [("cent vint", "120", 1.0)])

    def test_per_cent_before_de_and_the_article_is_weak(self):
        # "del" and "dels" are "de" and the article, so they read like "de"
        for text, lang, word in (("Calcula el tant per cent dels guanys.", "ca", "cent"),
                                 ("el tant per cent del total", "ca", "cent"),
                                 ("lo tant per cent dels vots", "oc", "cent"),
                                 ("Calcule le pour cent des voix.", "fr-FR", "cent"),
                                 ("Le pour cent du total.", "fr-FR", "cent"),
                                 ("calcola il per cento degli utenti", "it", "cento"),
                                 ("il per cento delle vendite", "it", "cento"),
                                 ("il per cento dell'anno", "it", "cento")):
            with self.subTest(text=text):
                self.assertEqual(sure(text, lang), [(word, "100", 0.4)])

    def test_nou_and_u_alone_are_weak(self):
        # "nou" is also "new" and "u" the name of a letter
        self.assertEqual(sure("crea un esdeveniment nou", "ca"), [("un", "1", 0.3), ("nou", "9", 0.4)])
        self.assertEqual(sure("tens ge pe u", "ca"), [("u", "1", 0.4)])
        # inside a longer number the reading is clear
        self.assertEqual(sure("vint-i-nou", "ca"), [("vint-i-nou", "29", 1.0)])
        self.assertEqual(sure("nou mil", "ca"), [("nou mil", "9000", 1.0)])
        self.assertEqual(sure("cent u", "ca"), [("cent u", "101", 1.0)])

    def test_nou_after_els_or_les_is_the_number(self):
        # the adjective after "les" is "noves" and after "els" "nous", so
        # "nou" there is nine: "les nou" is nine o'clock
        self.assertEqual(sure("avisa'm a les nou del matí", "ca"), [("nou", "9", 1.0)])
        self.assertEqual(sure("Els nou anys de la guerra.", "ca"), [("nou", "9", 1.0)])
        # "el nou" is also "the new one"
        self.assertEqual(sure("Ha arribat el nou.", "ca"), [("nou", "9", 0.4)])

    def test_un_before_nou_is_the_article(self):
        # "un" is the article of "nou" ("new") and its noun; "nou" is no number before a noun of cue_singular_noun
        self.assertEqual(sure("inicia un nou enregistrament d'àudio", "ca"), [("un", "1", 0.3)])
        self.assertEqual(sure("Ja hem fet un nou prosèlit.", "ca"), [("un", "1", 0.3), ("nou", "9", 0.4)])
        # "un" before a whole number keeps its reading
        self.assertEqual(sure("un milió", "ca"), [("un milió", "1000000", 1.0)])

    def test_the_twenties_take_i_and_the_rest_a_hyphen(self):
        for text, value in (("vint-i-u", "21"), ("vint-i-una", "21"), ("trenta-dos", "32"),
                            ("quaranta-un", "41")):
            with self.subTest(text=text):
                self.assertEqual(read(text, "ca"), [(text, value, C)])

    def test_a_count_before_cents_multiplies_the_hundred(self):
        # 2 x 100 + 20 + 5 = 225; 9 x 100 = 900
        self.assertEqual(read("dos-cents vint-i-cinc", "ca"), [("dos-cents vint-i-cinc", "225", C)])
        self.assertEqual(read("nou-centes", "ca"), [("nou-centes", "900", C)])

    def test_mil_milions_is_ten_to_the_ninth_and_bilio_the_twelfth(self):
        self.assertEqual(read("mil milions", "ca"), [("mil milions", "1000000000", C)])
        self.assertEqual(read("dos bilions", "ca"), [("dos bilions", "2000000000000", C)])

    def test_mil_lesim_reads_with_the_middle_dot_or_a_period(self):
        # 3 / 1000 = 0.003
        self.assertEqual(read("tres mil·lèsims", "ca"), [("tres mil·lèsims", "0.003", F)])
        self.assertEqual(read("un mil.lèsim", "ca"), [("un mil.lèsim", "0.001", F)])

    def test_only_the_last_word_of_an_ordinal_is_ordinal(self):
        # 40 + 2 = 42; 2 x 100 = 200
        self.assertEqual(read("quaranta-dosè", "ca"), [("quaranta-dosè", "42", O)])
        self.assertEqual(read("el dos-centè", "ca"), [("dos-centè", "200", O)])

    def test_a_middle_dot_is_inside_its_word(self):
        # "mil·límetres" is one word with no count: 3 and nothing else
        for text in ("Fa tres mil·límetres de gruix.", "Fa tres mil•límetres de gruix.",
                     "Fa tres mil∙límetres de gruix."):
            with self.subTest(text=text):
                self.assertEqual(read(text, "ca"), [("tres", "3", C)])
        self.assertEqual(read("El mil·lenni", "ca"), [])
        # a "mil" with no dot is still a thousand: 3 x 1000
        self.assertEqual(read("tres mil límits", "ca"), [("tres mil", "3000", C)])

    def test_mil_lesim_is_an_ordinal_and_a_fraction(self):
        # DIEC2 sense 1 is the 1000th; 2/1000 = 0.002; 4/1000 = 0.004
        self.assertEqual(read("el mil·lèsim aniversari", "ca"), [("mil·lèsim", "1000", O)])
        self.assertEqual(read("dues mil·lèsimes parts", "ca"), [("dues mil·lèsimes", "0.002", F)])
        self.assertEqual(read("quatre mil•lèsims", "ca"), [("quatre mil•lèsims", "0.004", F)])

    def test_a_hundreds_ordinal_after_mil_adds(self):
        # 1000 + 100 = 1100; 1000 + 5 x 100 = 1500; 2 x 1000 + 2 x 100 = 2200
        for text, value in [("mil centè", "1100"), ("mil centena", "1100"), ("mil cinc-centè", "1500"),
                            ("dos mil dos-centè", "2200"), ("dos-centè", "200"), ("nou centena", "900"),
                            ("centè", "100"), ("cinc mil set-centè", "5700")]:
            with self.subTest(text=text):
                self.assertEqual(read(text, "ca"), [(text, value, O)])

    def test_the_ordinal_abbreviations(self):
        self.assertEqual(read("el 4t i la 1a", "ca"), [("4t", "4", O), ("1a", "1", O)])

    def test_a_unit_ordinal_after_a_ten_makes_no_teen(self):
        # 12th is "dotzè"; "deu segons" is 10 and "segons", never 12
        found = read("Va esperar deu segons.", "ca")
        self.assertEqual(found[0], ("deu", "10", C))
        self.assertNotIn("12", [value for _, value, _ in found])
        # 100 + 10 = 110 and "segon"; 112th is "cent dotzè"
        self.assertEqual(read("cent deu segons", "ca")[0], ("cent deu", "110", C))

    def test_the_first_four_ordinals_end_no_longer_ordinal(self):
        # 22nd is "vint-i-dosè" and 101st "cent unè": "vint segons" is 20
        # and the time unit, never 22
        for text, count, unit in [("trenta primers", "30", "1"), ("cent tercer", "100", "3")]:
            with self.subTest(text=text):
                self.assertEqual([(value, kind) for _, value, kind in read(text, "ca")], [(count, C), (unit, O)])
        # after a cardinal the plural "segons" is the time unit and no ordinal
        self.assertEqual(read("vint segons", "ca"), [("vint", "20", C)])
        self.assertEqual(read("vint-i-dosè", "ca"), [("vint-i-dosè", "22", O)])
        # ICU 78 wrote 22nd with a hyphen: 20 + 2 = 22
        self.assertEqual(read("el vint-i-segon", "ca"), [("vint-i-segon", "22", O)])

    def test_menys_in_an_idiom_holds_no_sign(self):
        for text in ("al menys tres dies", "més o menys tres dies", "ni més ni menys tres dies"):
            with self.subTest(text=text):
                self.assertEqual(read(text, "ca"), [("tres", "3", C)])
        self.assertEqual(read("menys tres graus", "ca"), [("menys tres", "-3", C)])

    def test_the_valencian_forms(self):
        self.assertEqual(read("dèsset", "ca"), [("dèsset", "17", C)])
        self.assertEqual(read("huitanta-huit", "ca"), [("huitanta-huit", "88", C)])


class TestAsturian(unittest.TestCase):
    def test_cientu_needs_the_rest_and_cien_stands_alone(self):
        # 100 + 1 = 101
        self.assertEqual(read("cientu un", "ast"), [("cientu un", "101", C)])
        self.assertEqual(read("cientu", "ast"), [])
        self.assertEqual(read("cien", "ast"), [("cien", "100", C)])

    def test_the_feminine_hundreds_end_in_es(self):
        # 200 x 1000 = 200000
        self.assertEqual(read("doscientes mil", "ast"), [("doscientes mil", "200000", C)])

    def test_mil_takes_no_joiner(self):
        # 1000 + 30 + 9 = 1039
        self.assertEqual(read("mil trenta y nueve", "ast"), [("mil trenta y nueve", "1039", C)])

    def test_the_local_forms_of_eight(self):
        for text in ("oito", "otso"):
            with self.subTest(text=text):
                self.assertEqual(read(text, "ast"), [(text, "8", C)])

    def test_billon_is_a_million_millions(self):
        self.assertEqual(read("dos billones", "ast"), [("dos billones", "2000000000000", C)])


class TestSetsOfAThousand(unittest.TestCase):
    """ca "miler" and ast "millar": 1000 after a count. The plural with no count is "a great quantity"."""

    def test_a_count_before_the_noun_multiplies_it(self):
        for text, lang, mention, value in (
                ("2 milers", "ca", "2 milers", "2000"), ("2 milers", "ca-ES-valencia", "2 milers", "2000"),
                ("2 milers de milions", "ca", "2 milers de milions", "2000000000"),  # 2 x 10^3 x 10^6
                ("2,5 milers de persones", "ca", "2,5 milers", "2500"), ("un miler d'homes", "ca", "un miler", "1000"),
                ("dues desenes de milers", "ca", "dues desenes de milers", "20000"),  # 2 x 10 x 1000
                ("2 millares", "ast", "2 millares", "2000"), ("un millar de persones", "ast", "un millar", "1000")):
            with self.subTest(text, lang=lang):
                self.assertEqual(read(text, lang), [(mention, value, C)])

    def test_a_year_before_the_noun_is_no_count_of_it(self):
        # four digits with no group mark are a year, and the plural after it has no count
        for text, lang, values in (
                ("L'any 2010 milers de catalans van sortir al carrer", "ca", ["2010"]),
                ("El 11 de setembre de 2012 milers de persones", "ca", ["11", "2012"]),
                ("El 1714 milers de catalans", "ca", ["1714"]), ("En 2010 millares d'asturianos", "ast", ["2010"]),
                ("En 2010 millares de personas salieron", "es", ["2010"]), ("Em 2010 milhares de pessoas saíram", "pt-PT", ["2010"]),
                ("Em 2010 milhares de pessoas saíram", "pt-BR", ["2010"]),
                # French needs the article before the plural, so four digits right before it are a count: 1500 x 1000
                ("1500 milliers de tonnes", "fr", ["1500000"]), ("En 2024, des milliers de personnes", "fr", ["2024"]),
                # a group mark shows a count, as in the tables of a financial report: 1500 x 1000 and 12345 x 1000
                ("1.500 milhares de euros", "pt-PT", ["1500000"]), ("12 345 milliers d'euros", "fr", ["12345000"]),
                ("4500 milhares de euros", "pt-PT", ["4500000"]),
                ("999 milers de persones", "ca", ["999000"]), ("500 millares", "es", ["500000"]),
                ("200 milhares de euros", "pt-PT", ["200000"]), ("300 milliers d'euros", "fr", ["300000"]),
                # "mii" is the only word for thousands in Romanian
                ("1500 mii de lei", "ro", ["1500000"])):
            with self.subTest(text, lang=lang):
                self.assertEqual([m.value for m in tag_numbers(text, lang)], values)

    def test_the_plural_with_no_count_is_no_number(self):
        for text, lang in (("milers de persones", "ca"), ("milers de milions", "ca"), ("millares d'ocasiones", "ast")):
            with self.subTest(text):
                self.assertEqual(read(text, lang), [])


class TestAragonese(unittest.TestCase):
    def test_the_numbers_to_thirty_are_one_word(self):
        self.assertEqual(read("decinueu", "an"), [("decinueu", "19", C)])
        self.assertEqual(read("vintitrés", "an"), [("vintitrés", "23", C)])

    def test_the_hundreds_from_eleven_to_sixteen_are_one_word(self):
        self.assertEqual(read("oncecientos", "an"), [("oncecientos", "1100", C)])
        self.assertEqual(read("sececientos", "an"), [("sececientos", "1600", C)])

    def test_the_other_numbers_are_several_words(self):
        # 30 + 1 = 31; 100 + 10 = 110; 40 x 1000 = 40000
        self.assertEqual(read("trenta y uno", "an"), [("trenta y uno", "31", C)])
        self.assertEqual(read("ciento diez", "an"), [("ciento diez", "110", C)])
        self.assertEqual(read("cuaranta mil", "an"), [("cuaranta mil", "40000", C)])

    def test_quatre_and_its_academy_spelling(self):
        # 30 + 4 = 34; 4 x 100 = 400
        for text, value in (("quatre", "4"), ("cuatre", "4"), ("trenta y cuatre", "34"),
                            ("vintiquatre", "24"), ("cuatrecientos", "400")):
            with self.subTest(text=text):
                self.assertEqual(read(text, "an"), [(text, value, C)])

    def test_the_other_omniglot_forms(self):
        for text, value in (("cinc", "5"), ("set", "7"), ("nou", "9"), ("deu", "10"), ("setze", "16"),
                            ("vente", "20"), ("vintinou", "29")):
            with self.subTest(text=text):
                self.assertEqual(read(text, "an"), [(text, value, C)])

    def test_vintisiet_is_twenty_seven(self):
        # 20 + 7 = 27; 100 + 27 = 127
        self.assertEqual(read("vintisiet", "an"), [("vintisiet", "27", C)])
        self.assertEqual(read("ciento vintisiet", "an"), [("ciento vintisiet", "127", C)])

    def test_millons_is_the_plural(self):
        self.assertEqual(read("35 millons", "an"), [("35 millons", "35000000", C)])


class TestOccitan(unittest.TestCase):
    def test_cent_after_per_and_a_number_is_the_percent_sign(self):
        self.assertEqual(read("vint per cent", "oc"), [("vint", "20", C)])

    def test_a_number_that_starts_with_cent_after_per_stays_whole(self):
        # 20 per 100 x 1000 = 100000; two for 100 + 20 = 120 euros
        self.assertEqual(read("vint per cent mila", "oc"), [("vint", "20", C), ("cent mila", "100000", C)])
        self.assertEqual(read("dos per cent vint euros", "oc"), [("dos", "2", C), ("cent vint", "120", C)])

    def test_detz_e_set_reads_with_hyphens_or_spaces(self):
        for text, value in (("dètz-e-sèt", "17"), ("dètz e sèt", "17"), ("dètz-e-uèch", "18"),
                            ("dètz e nòu", "19")):
            with self.subTest(text=text):
                self.assertEqual(read(text, "oc"), [(text, value, C)])

    def test_e_joins_only_the_twenties(self):
        # 20 + 1 = 21; 30 + 2 = 32
        self.assertEqual(read("vint e un", "oc"), [("vint e un", "21", C)])
        self.assertEqual(read("trenta doas", "oc"), [("trenta doas", "32", C)])

    def test_segond_ends_no_longer_ordinal(self):
        # the compound unit is "dosen": "vint segondas" is 20 and 2nd, never 22
        self.assertEqual([(value, kind) for _, value, kind in read("vint segondas", "oc")], [("20", C), ("2", O)])
        self.assertEqual([(value, kind) for _, value, kind in read("cent primièr", "oc")], [("100", C), ("1", O)])

    def test_cent_and_cents_after_a_count(self):
        # 2 x 100 = 200; 2 x 100 + 20 = 220
        self.assertEqual(read("dos cents", "oc"), [("dos cents", "200", C)])
        self.assertEqual(read("dos cent vint", "oc"), [("dos cent vint", "220", C)])

    def test_the_forms_of_eight_from_the_occitan_reporter(self):
        for text, value in (("uòch", "8"), ("uechanta", "80"), ("uòchanta", "80")):
            with self.subTest(text=text):
                self.assertEqual(read(text, "oc"), [(text, value, C)])
        for text in ("lo uechen jorn", "la ueitena", "los oitens", "lo uòchen"):
            with self.subTest(text=text):
                self.assertEqual([value for _, value, _ in read(text, "oc")], ["8"])

    def test_each_form_of_eight_makes_an_eighteen(self):
        # 10 + 8 = 18, as "dètz-e-sèt" is 10 + 7
        for text in ("dètz e ueiten", "dètz-e-oiten", "dètz e uòchen", "dètz e uechen", "dètz e ueitena",
                     "dètz-e-uòchenas"):
            with self.subTest(text=text):
                self.assertEqual(read(text, "oc"), [(text, "18", O)])
        for text in ("dètz e uòch", "dètz-e-ueit"):
            with self.subTest(text=text):
                self.assertEqual(read(text, "oc"), [(text, "18", C)])
        # a ten with no "e" and a unit stays two numbers: 10 and 8
        self.assertEqual(read("dètz, uòch", "oc"), [("dètz", "10", C), ("uòch", "8", C)])

    def test_mens_after_mai_o_holds_no_sign(self):
        self.assertEqual(read("mai o mens tres jorns", "oc"), [("tres", "3", C)])

    def test_mila_and_miliard(self):
        self.assertEqual(read("dos mila", "oc"), [("dos mila", "2000", C)])
        self.assertEqual(read("un miliard", "oc"), [("un miliard", "1000000000", C)])

    def test_only_the_last_word_of_an_ordinal_is_ordinal(self):
        self.assertEqual(read("la vint e unena", "oc"), [("vint e unena", "21", O)])
        self.assertEqual(read("la dètz-e-setena", "oc"), [("dètz-e-setena", "17", O)])


class TestMirandese(unittest.TestCase):
    def test_bint_i_is_one_word_with_its_apostrophe(self):
        for text, value in (("bint'i un", "21"), ("Bint'i ũa", "21"), ("bint’i dues", "22"),
                            ("bint'i nuôbe", "29")):
            with self.subTest(text=text):
                self.assertEqual(read(text, "mwl"), [(text, value, C)])

    def test_bint_uito_and_the_apostrophe_signs(self):
        # the Convenção writes 28 as "Bint' uito"; 20 + 1 = 21 with each apostrophe sign
        self.assertEqual(read("Tengo bint' uito anhos.", "mwl"), [("bint' uito", "28", C)])
        self.assertEqual(read("Tengo bint'uito anhos.", "mwl"), [("bint'uito", "28", C)])
        for text in ("bint‘i un", "bintʼi un", "bint’i un", "bint'i un"):
            with self.subTest(text=text):
                self.assertEqual(read(text, "mwl"), [(text, "21", C)])
        # a space alone is no apostrophe: "bint uito" is 20 and 8
        self.assertEqual(read("bint uito", "mwl"), [("uito", "8", C)])

    def test_pul_menos_holds_no_sign(self):
        # "pul menos" is "at least": 8, never -8
        self.assertEqual(read("Ténen pul menos uito planetas.", "mwl"), [("uito", "8", C)])
        self.assertEqual(read("Fai menos dieç graus.", "mwl"), [("menos dieç", "-10", C)])

    def test_a_count_before_cientos_multiplies_the_hundred(self):
        # 2 x 100 + 30 + 4 = 234; 4 x 100 = 400
        self.assertEqual(read("dous cientos i trinta i quatro", "mwl"),
                         [("dous cientos i trinta i quatro", "234", C)])
        self.assertEqual(read("quatro ciêntos", "mwl"), [("quatro ciêntos", "400", C)])
        self.assertEqual(read("dues cientas", "mwl"), [("dues cientas", "200", C)])

    def test_the_hundreds_of_ferreira(self):
        # Ferreira, "Ls numarales", I.1: «quatrecientos / quatecientos / quatro cientos», «uitecientos / uito cientos»;
        # 1000 + 200 = 1200; 2 x 10^6 + 800 x 1000 + 97 = 2800097
        for text, value in (("quatrecientos", "400"), ("quatecientos", "400"), ("uitecientos", "800"),
                            ("uitecientas", "800"), ("mil i duzientos", "1200"), ("mil i uito cientos", "1800"),
                            ("mil i uitecientos", "1800"), ("mil uitecientos i nobenta i dous", "1892"),
                            ("mil cinco cientos", "1500"),
                            ("dous milhones uitecientos mil i nobenta i siete", "2800097")):
            with self.subTest(text=text):
                self.assertEqual(read(text, "mwl"), [(text, value, C)])

    def test_i_joins_after_the_hundred_and_may_join_after_mil(self):
        # 100 + 1 = 101; 1000 + 200 + 30 + 4 = 1234
        self.assertEqual(read("ciento i un", "mwl"), [("ciento i un", "101", C)])
        for text in ("mil dous cientos i trinta i quatro", "mil i duzientos i trinta i quatro"):
            with self.subTest(text=text):
                self.assertEqual(read(text, "mwl"), [(text, "1234", C)])

    def test_the_long_scale(self):
        # 2 x 10^6 + 500 = 2000500; 10^12
        self.assertEqual(read("dous milhones i quinhentos", "mwl"),
                         [("dous milhones i quinhentos", "2000500", C)])
        self.assertEqual(read("un bilion", "mwl"), [("un bilion", "1000000000000", C)])

    def test_purmeiro_and_purmerio(self):
        self.assertEqual(read("purmeiro", "mwl"), [("purmeiro", "1", O)])
        self.assertEqual(read("bigésimo purmerio", "mwl"), [("bigésimo purmerio", "21", O)])

    def test_birgula_marks_the_decimals(self):
        self.assertEqual(read("un bírgula cinco", "mwl"), [("un bírgula cinco", "1.5", D)])


class TestRanges(unittest.TestCase):
    def test_the_two_limits_of_a_range_are_two_numbers(self):
        for lang, text, low, high in (("es", "entre veinte y treinta personas", "veinte", "treinta"),
                                      ("gl", "entre vinte e trinta persoas", "vinte", "trinta"),
                                      ("ca", "entre vint i trenta persones", "vint", "trenta"),
                                      ("ast", "ente venti y trenta persones", "venti", "trenta"),
                                      ("an", "entre vinte y trenta presonas", "vinte", "trenta"),
                                      ("oc", "entre vint e trenta personas", "vint", "trenta"),
                                      ("mwl", "antre binte i trinta pessonas", "binte", "trinta")):
            with self.subTest(lang=lang):
                # 20 and 30, not 20 + 30 = 50
                self.assertEqual(read(text, lang), [(low, "20", C), (high, "30", C)])


class TestOpenIssues(unittest.TestCase):
    # Rows each open issue lists. The expected value is the issue's, worked out by hand.

    def test_asturian_millionth(self):
        self.assertEqual(read("millonésima", "ast"), [("millonésima", "1000000", O)])


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="https://github.com/TigreGotico/numtag/issues/342")
@pytest.mark.parametrize("text, lang, expected", [
    ("un dissetè", "ca", [("un dissetè", "1/17", F)]),
    ("un desseté", "ca-ES-valencia", [("un desseté", "1/17", F)]),
])
def test_an_article_before_a_denominator_above_ten_is_one_fraction(text, lang, expected):
    assert read(text, lang) == expected


@pytest.mark.parametrize("text, expected", [
    ('cien por cien y cinco por ciento', [('cien', '100', C), ('cinco', '5', C)]),
])
def test_es_a_number_after_a_percent_phrase_starts_a_new_number(text, expected):
    # "cien por cien" is 100 and "cinco por ciento" is 5, so "cien y cinco" does not join across them
    assert read(text, "es") == expected


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="https://github.com/TigreGotico/numtag/issues/111")
@pytest.mark.parametrize("text, expected", [
    ('Llegó a casa a las mil y quinientas.', []),
])
def test_es_las_mil_y_quinientas_is_an_idiom_with_no_number(text, expected):
    # DLE gives "las mil y quinientas" as "Hora demasiado tardía"
    assert read(text, "es") == expected


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="https://github.com/TigreGotico/numtag/issues/111")
@pytest.mark.parametrize("text, expected", [
    ('entre los mil y quinientos euros', [('mil', '1000', C), ('quinientos', '500', C)]),
])
def test_es_the_range_guard_skips_an_article_after_entre(text, expected):
    # "entre mil y quinientos" reads two numbers; an article between "entre" and "mil" changes nothing
    assert read(text, "es") == expected


@pytest.mark.parametrize("text, expected", [
    ('el decimonono mes', [('decimonono', '19', O)]),
    ('el decimonona mes', [('decimonona', '19', O)]),
    ('el vigesimotercer mes', [('vigesimotercer', '23', O)]),
    ('el trigesimoprimero mes', [('trigesimoprimero', '31', O)]),
    ('el trigesimoprimera mes', [('trigesimoprimera', '31', O)]),
    ('el trigesimoprimer mes', [('trigesimoprimer', '31', O)]),
    ('el trigesimosegundo mes', [('trigesimosegundo', '32', O)]),
    ('el trigesimosegunda mes', [('trigesimosegunda', '32', O)]),
    ('el trigesimotercero mes', [('trigesimotercero', '33', O)]),
    ('el trigesimotercera mes', [('trigesimotercera', '33', O)]),
    ('el trigesimotercer mes', [('trigesimotercer', '33', O)]),
    ('el trigesimocuarto mes', [('trigesimocuarto', '34', O)]),
    ('el trigesimocuarta mes', [('trigesimocuarta', '34', O)]),
    ('el trigesimoquinto mes', [('trigesimoquinto', '35', O)]),
    ('el trigesimoquinta mes', [('trigesimoquinta', '35', O)]),
    ('el trigesimosexto mes', [('trigesimosexto', '36', O)]),
    ('el trigesimosexta mes', [('trigesimosexta', '36', O)]),
    ('el trigesimoséptimo mes', [('trigesimoséptimo', '37', O)]),
    ('el trigesimoséptima mes', [('trigesimoséptima', '37', O)]),
    ('el trigesimoctavo mes', [('trigesimoctavo', '38', O)]),
    ('el trigesimoctava mes', [('trigesimoctava', '38', O)]),
    ('el trigesimonoveno mes', [('trigesimonoveno', '39', O)]),
    ('el trigesimonovena mes', [('trigesimonovena', '39', O)]),
])
def test_es_the_fused_ordinals_of_19_23_and_31_to_39(text, expected):
    assert read(text, "es") == expected


# 3/40 = 0.075, 3/32 = 0.09375, 3/2000 = 0.0015, 3/200 = 0.015; the other values have no finite decimal
@pytest.mark.parametrize("text, lang, expected", [
    # DPD «fraccionarios»: the -avo words are "una sola palabra: treceava, catorceava, cientounava"
    ("Le toca tres cuarentavos del total.", "es", [("tres cuarentavos", "0.075", F)]),
    ("un cuarentavo", "es", [("un cuarentavo", "0.025", F)]),
    ("tres treintaidosavos", "es", [("tres treintaidosavos", "0.09375", F)]),
    ("cinco veintidosavos", "es", [("cinco veintidosavos", "5/22", F)]),
    ("dos cientounavos", "es", [("dos cientounavos", "2/101", F)]),
    ("tres doscientosavos", "es", [("tres doscientosavos", "0.015", F)]),
    ("tres milunavos", "es", [("tres milunavos", "3/1001", F)]),
    ("tres dosmilavos", "es", [("tres dosmilavos", "0.0015", F)]),
    # 2345 = 5 x 7 x 67
    ("cuatro dosmiltrescientoscuarentaicincoavos", "es", [("cuatro dosmiltrescientoscuarentaicincoavos", "4/2345", F)]),
    # RAG Normas §16.4: "(1/16) un dezaseisavo, (2/29) dous vinte e noveavos"
    ("dous vinte e noveavos", "gl", [("dous vinte e noveavos", "2/29", F)]),
    ("tres trintaavos", "gl", [("tres trintaavos", "0.1", F)]),
    ("cinco cento onceavos", "gl", [("cinco cento onceavos", "5/111", F)]),
    ("tres dous milavos", "gl", [("tres dous milavos", "0.0015", F)]),
    # Gramática de la llingua asturiana p. 135: "ventiunavu", "trentavu"
    ("un trentaiunavu", "ast", [("un trentaiunavu", "1/31", F)]),
    ("tres trentaiunavos", "ast", [("tres trentaiunavos", "3/31", F)]),
    ("dos cientuventiunavos", "ast", [("dos cientuventiunavos", "2/121", F)]),
    ("tres dosmilavos", "ast", [("tres dosmilavos", "0.0015", F)]),
    ("un millonavu", "ast", [("un millonavu", "0.000001", F)]),
])
def test_issues_315_640_a_cardinal_with_a_denominator_suffix_in_one_word_is_a_fraction(text, lang, expected):
    assert read(text, lang) == expected


@pytest.mark.parametrize("text, lang, expected", [
    # no cardinal before the suffix
    ("dos centavos y tres pavos bravos", "es", [("dos", "2", C), ("tres", "3", C)]),
    ("los esclavos", "es", []),
    # the suffix is no word of its own in Galician and Asturian
    ("tres trinta avos", "gl", [("tres", "3", C), ("trinta", "30", C)]),
    ("tres trenta avos", "ast", [("tres", "3", C), ("trenta", "30", C)]),
    # a unit with the suffix is no fraction, and the unit inside the word is no number
    ("tres seisavos", "es", [("tres", "3", C)]),
    ("dos diezavos", "es", [("dos", "2", C)]),
    ("dos unavos", "gl", []),
    ("seisavo", "es", []),
    # no count before the scale word: no fraction, and no million that stops inside the word
    ("un millonavo", "es", []),
    # a word of the lexicon keeps its reading
    ("tres octavos", "es", [("tres octavos", "0.375", F)]),
    ("tres onceavos", "gl", [("tres onceavos", "3/11", F)]),
])
def test_a_word_that_is_no_cardinal_with_a_suffix_does_not_split(text, lang, expected):
    assert read(text, lang) == expected


@pytest.mark.parametrize("text, lang, expected", [
    ("tres dos mil avos", "es", [("tres dos mil avos", "0.0015", F)]),
    ("tres mil un avos", "es", [("tres mil un avos", "3/1001", F)]),
    ("um mil e um avos", "pt-PT", [("um mil e um avos", "1/1001", F)]),
    ("três dois mil avos", "pt-PT", [("três dois mil avos", "0.0015", F)]),
])
def test_the_particle_follows_a_denominator_of_a_thousand_or_more(text, lang, expected):
    assert read(text, lang) == expected


class TestHyphenatedHundredsAfterADecimal(unittest.TestCase):
    def test_a_unit_that_a_hyphen_joins_to_the_hundreds_counts_them(self):
        # "dos-cents" is 2 x 100 = 200, so the decimal is 1 + 2/10 = 1.2
        self.assertEqual(read("entre un coma vint i dos-cents euros", "ca"),
                         [("un coma vint", "1.2", D), ("dos-cents", "200", C)])

    def test_a_hyphenated_tens_and_unit_stay_decimal_digits(self):
        # 1 + 22/100 = 1.22
        self.assertEqual(read("un coma vint-i-dos", "ca"), [("un coma vint-i-dos", "1.22", D)])


if __name__ == "__main__":
    unittest.main()


# A count of a thousand or more before a plural ordinal names parts, and the words also read as one
# plural ordinal, so the reading is a homograph (0.4). A whole value reads as a cardinal.
@pytest.mark.parametrize("text, lang, expected", [
    ("mil centésimos", "es", "10"),  # 1000/100
    ("mil centésimos", "gl", "10"),  # 1000/100
    ("mil vint-i-cinquens", "ca", "40"),  # 1000/25
    ("mila vint-e-cinquens", "oc", "40"),  # 1000/25
])
def test_a_count_of_a_thousand_before_a_plural_ordinal_is_a_homograph_fraction(text, lang, expected):
    from helpers import sure
    assert sure(text, lang) == [(text, expected, 0.4)]


class TestSpanishDecimalCountOfParts(unittest.TestCase):
    def test_a_decimal_counts_the_parts_of_a_plural_part_word(self):
        # 2.5 x 1/10 = 0.25
        self.assertEqual(read("dos punto cinco décimas", "es"), [("dos punto cinco décimas", "0.25", D)])
        self.assertEqual(read("La diferencia fue de 2,5 décimas.", "es"), [("2,5 décimas", "0.25", D)])

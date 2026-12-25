"""Case forms of cs and pl: ordinals for dates and the clock, and the cs cardinals 1 to 4.

Every expected text is typed from a saved source. PRINTED rows are in the source; DERIVED rows follow its adjective
rule from the printed forms.
"""
import unittest

from numtag import Kind, SpokenForm, spell, tag_numbers

ORD = SpokenForm.ORDINAL
CARD = SpokenForm.CARDINAL
M, F = "masculine", "feminine"

# (value, case, gender, text)
CS_ORDINALS_PRINTED = [
    # Internetová jazyková příručka, entry první: "prvního (1.) ledna"
    ("1", "genitive", M, "prvního"),
    # czechonline, hodiny: "půl druhé, půl třetí, půl desáté"
    ("2", "genitive", F, "druhé"),
    ("3", "genitive", F, "třetí"),
    ("10", "genitive", F, "desáté"),
]
CS_ORDINALS_DERIVED = [
    ("2", "genitive", M, "druhého"),
    ("3", "genitive", M, "třetího"),
    ("9", "genitive", M, "devátého"),
    ("25", "genitive", M, "dvacátého pátého"),
    ("2000", "genitive", M, "dvoutisícího"),
    ("9", "genitive", F, "deváté"),
    ("1", "genitive", F, "první"),
    ("21", "genitive", F, "dvacáté první"),
    ("8", "prepositional", F, "osmé"),
    ("3", "locative", F, "třetí"),
]
# (value, case, gender, texts)
CS_CARDINALS_PRINTED = [
    ("1", "genitive", F, ["jedné"]),
    ("1", "dative", F, ["jedné"]),
    ("1", "accusative", F, ["jednu"]),
    ("1", "instrumental", F, ["jednou"]),
    ("1", "prepositional", F, ["jedné"]),
    ("1", "genitive", M, ["jednoho"]),
    ("1", "dative", M, ["jednomu"]),
    ("1", "accusative", M, ["jeden", "jednoho"]),
    ("1", "instrumental", M, ["jedním"]),
    ("1", "prepositional", M, ["jednom"]),
    ("2", "genitive", M, ["dvou"]),
    ("2", "dative", F, ["dvěma"]),
    ("2", "accusative", F, ["dvě"]),
    ("2", "accusative", M, ["dva"]),
    ("2", "instrumental", M, ["dvěma"]),
    ("2", "prepositional", F, ["dvou"]),
    ("3", "genitive", M, ["tří", "třech"]),
    ("3", "dative", F, ["třem"]),
    ("3", "accusative", M, ["tři"]),
    ("3", "instrumental", F, ["třemi"]),
    ("3", "prepositional", M, ["třech"]),
    ("4", "genitive", F, ["čtyř", "čtyřech"]),
    ("4", "dative", M, ["čtyřem"]),
    ("4", "accusative", F, ["čtyři"]),
    ("4", "instrumental", M, ["čtyřmi"]),
    ("4", "prepositional", F, ["čtyřech"]),
]

PL_ORDINALS_PRINTED = [
    # PWN Poradnia: "z pierwszego na drugiego", "z dwudziestego szóstego na dwudziestego siódmego"
    ("1", "genitive", M, "pierwszego"),
    ("2", "genitive", M, "drugiego"),
    ("20", "genitive", M, "dwudziestego"),
    ("26", "genitive", M, "dwudziestego szóstego"),
    ("27", "genitive", M, "dwudziestego siódmego"),
    # "trzydziestego czerwca dwa tysiące dwudziestego trzeciego roku"
    ("30", "genitive", M, "trzydziestego"),
    ("3", "genitive", M, "trzeciego"),
    ("2023", "genitive", M, "dwa tysiące dwudziestego trzeciego"),
    # "o ósmej", "wpół do dziewiątej"
    ("8", "prepositional", F, "ósmej"),
    ("9", "genitive", F, "dziewiątej"),
]
PL_ORDINALS_DERIVED = [
    ("4", "genitive", M, "czwartego"),
    ("12", "genitive", M, "dwunastego"),
    ("31", "genitive", M, "trzydziestego pierwszego"),
    ("100", "genitive", M, "setnego"),
    ("2000", "genitive", M, "dwutysięcznego"),
    ("1", "genitive", F, "pierwszej"),
    ("2", "genitive", F, "drugiej"),
    ("3", "genitive", F, "trzeciej"),
    ("11", "locative", F, "jedenastej"),
    ("20", "prepositional", F, "dwudziestej"),
]


def texts(lang, value, form, case, gender):
    return [s.text for s in spell(value, lang, form=form, case=case, gender=gender)]


class TestCzechCases(unittest.TestCase):
    def test_printed_ordinals(self):
        for value, case, gender, text in CS_ORDINALS_PRINTED:
            with self.subTest(value=value, case=case, gender=gender):
                self.assertEqual(texts("cs", value, ORD, case, gender), [text])

    def test_derived_ordinals(self):
        for value, case, gender, text in CS_ORDINALS_DERIVED:
            with self.subTest(value=value, case=case, gender=gender):
                self.assertEqual(texts("cs", value, ORD, case, gender), [text])

    def test_printed_cardinals(self):
        for value, case, gender, expected in CS_CARDINALS_PRINTED:
            with self.subTest(value=value, case=case, gender=gender):
                self.assertEqual(texts("cs", value, CARD, case, gender), expected)

    def test_nominative_is_the_reading_with_no_case(self):
        for form in (CARD, ORD):
            for gender in (None, M, F, "neuter"):
                for value in ("1", "2", "25", "2024"):
                    with self.subTest(form=form, gender=gender, value=value):
                        self.assertEqual(spell(value, "cs", form=form, case="nominative", gender=gender),
                                         spell(value, "cs", form=form, gender=gender))

    def test_a_count_above_four_has_no_case_form(self):
        with self.assertRaisesRegex(ValueError, "^cs: the lexicon writes no number above 4$"):
            spell("5", "cs", case="genitive", gender=M)

    def test_forms_with_no_printed_source_raise(self):
        for kw in (dict(case="genitive", gender="neuter"), dict(case="genitive")):
            with self.subTest(kw=kw), self.assertRaisesRegex(ValueError, "needs a gender"):
                spell("1", "cs", **kw)
        with self.assertRaisesRegex(ValueError, "needs a gender"):
            spell("2", "cs", form=ORD, case="locative", gender=M)
        with self.assertRaisesRegex(ValueError, "no case 'dative'"):
            spell("2", "cs", form=ORD, case="dative", gender=F)

    def test_a_decimal_has_only_the_nominative(self):
        with self.assertRaisesRegex(ValueError, "no case 'genitive' for decimals"):
            spell("1.5", "cs", case="genitive", gender=F)

    def test_every_written_form_reads_back_as_one_mention(self):
        for value in [str(n) for n in range(1, 32)] + ["2023"]:
            for case, gender in (("genitive", M), ("genitive", F), ("locative", F)):
                for text in texts("cs", value, ORD, case, gender):
                    with self.subTest(text=text):
                        self.assertEqual([(m.kind, m.value) for m in tag_numbers(text, "cs")], [(Kind.ORDINAL, value)])
        for value, case, gender, expected in CS_CARDINALS_PRINTED:
            for text in expected:
                with self.subTest(text=text):
                    self.assertEqual([(m.kind, m.value) for m in tag_numbers(text, "cs")], [(Kind.CARDINAL, value)])


class TestPolishCases(unittest.TestCase):
    def test_printed_ordinals(self):
        for value, case, gender, text in PL_ORDINALS_PRINTED:
            with self.subTest(value=value, case=case, gender=gender):
                self.assertEqual(texts("pl", value, ORD, case, gender), [text])

    def test_derived_ordinals(self):
        for value, case, gender, text in PL_ORDINALS_DERIVED:
            with self.subTest(value=value, case=case, gender=gender):
                self.assertEqual(texts("pl", value, ORD, case, gender), [text])

    def test_nominative_is_the_reading_with_no_case(self):
        for form in (CARD, ORD):
            for gender in (None, M, F, "neuter"):
                for value in ("1", "2", "25", "2024"):
                    with self.subTest(form=form, gender=gender, value=value):
                        self.assertEqual(spell(value, "pl", form=form, case="nominative", gender=gender),
                                         spell(value, "pl", form=form, gender=gender))

    def test_cases_with_no_printed_source_raise(self):
        with self.assertRaisesRegex(ValueError, "no case 'genitive'; it has \\['nominative'\\]"):
            spell("2", "pl", case="genitive", gender=M)
        with self.assertRaisesRegex(ValueError, "needs a gender"):
            spell("2", "pl", form=ORD, case="locative", gender=M)

    def test_every_written_form_reads_back_as_one_mention(self):
        for value in [str(n) for n in range(1, 32)] + ["2023"]:
            for case, gender in (("genitive", M), ("genitive", F), ("locative", F)):
                for text in texts("pl", value, ORD, case, gender):
                    with self.subTest(text=text):
                        self.assertEqual([(m.kind, m.value) for m in tag_numbers(text, "pl")], [(Kind.ORDINAL, value)])

import unittest
from dataclasses import replace

from numtag.lexicon import Entry, load
from numtag.tokenize import COMPOUND_MARK, Script, tokenize


def lexicon(*words: str, last: tuple[str, ...] = (), **facts):
    """The settings of en with these number words only; a word of ``last`` is the last part of a compound word."""
    readings = {word: (Entry("unit", "1", final=word in last),) for word in words}
    return replace(load("en"), **{"readings": readings, "joiners": frozenset(), "ordinal_suffixes": {},
                                  "ordinal_suffix_after": {}, "group_mark": ".",
                                  "compounds": frozenset(filter(COMPOUND_MARK.search, words)), **facts})


NO_WORDS = lexicon()


class TestTokenize(unittest.TestCase):
    def test_unspaced_text_cuts_at_number_words_and_listed_words(self):
        tokens = tokenize("我们二十五天，一共3天", lexicon("一", "二", "十", "五", word_spaces=False, unspaced_words=frozenset({"一共"})))
        self.assertEqual([(t.text, t.start, t.end, t.links_to_previous()) for t in tokens],
                         [("我", 0, 1, False), ("们", 1, 2, True), ("二", 2, 3, True), ("十", 3, 4, True),
                          ("五", 4, 5, True), ("天", 5, 6, True), ("一共", 7, 9, False), ("3", 9, 10, True),
                          ("天", 10, 11, True)])

    def test_spaced_text_drops_digits_glued_to_a_word(self):
        self.assertEqual([t.text for t in tokenize("mp3 3天", NO_WORDS)], ["mp", "3", "天"])

    def test_a_persian_word_that_does_not_split_at_its_non_joiner_keeps_its_text(self):
        token = tokenize("سه می\u200cشود", load("fa"))[1]
        self.assertEqual((token.text, token.start, token.end), ("می\u200cشود", 3, 9))

    def test_a_last_part_ends_a_compound(self):
        parts = {"joiners": frozenset({"en"}), "compound_words": True}
        split = tokenize("ienentweintich", lexicon("ien", "ienen", "tweintich", **parts))
        self.assertEqual([t.text for t in split], ["ienen", "tweintich"])
        split = tokenize("ienentweintich", lexicon("ien", "ienen", "tweintich", last=("ienen",), **parts))
        self.assertEqual([t.text for t in split], ["ien", "en", "tweintich"])

    def test_a_word_before_an_apostrophe_and_a_word_notes_the_noun(self):
        tokens = tokenize("di un'ora", lexicon("un"))
        self.assertEqual([(t.text, t.noun_after) for t in tokens], [("di", False), ("un", True), ("ora", False)])
        tokens = tokenize("un' 3", lexicon("un"))
        self.assertEqual([(t.text, t.noun_after) for t in tokens], [("un", False), ("3", False)])

    def test_a_word_next_to_a_dropped_compound_notes_the_noun(self):
        words = lexicon("um", "dois", "bat")
        tokens = tokenize("levar um guarda-chuva e dois", words)
        self.assertEqual([(t.text, t.noun_after, t.noun_before) for t in tokens],
                         [("levar", False, False), ("um", True, False), ("e", False, True), ("dois", False, False)])
        tokens = tokenize("liburu-denda bat", words)
        self.assertEqual([(t.text, t.noun_after, t.noun_before) for t in tokens], [("bat", False, True)])
        # punctuation between the word and the compound is no noun phrase
        tokens = tokenize("um, guarda-chuva", words)
        self.assertEqual([(t.text, t.noun_after) for t in tokens], [("um", False)])

    def test_offsets_slice_the_text(self):
        text = "Comprou duas dúzias, e mais 1.000,5!"
        tokens = tokenize(text, NO_WORDS)
        self.assertEqual([t.text for t in tokens], ["Comprou", "duas", "dúzias", "e", "mais", "1.000,5"])
        for token in tokens:
            self.assertEqual(text[token.start:token.end], token.text)

    def test_edge_punctuation_is_not_part_of_a_word(self):
        self.assertEqual([(t.text, t.start, t.end) for t in tokenize("(dois).", NO_WORDS)], [("dois", 1, 5)])

    def test_digit_strings_keep_their_marks(self):
        self.assertEqual([(t.text, t.start, t.end) for t in tokenize("1,000,000.5 e 2.5.", NO_WORDS)],
                         [("1,000,000.5", 0, 11), ("e", 12, 13), ("2.5", 14, 17)])

    def test_hyphenated_compounds_split_with_offsets(self):
        tokens = tokenize("twenty-one", lexicon("twenty", "one"))
        self.assertEqual([(t.text, t.start, t.end, t.gap) for t in tokens],
                         [("twenty", 0, 6, ""), ("one", 7, 10, "-")])
        self.assertTrue(tokens[1].links_to_previous())

    def test_punctuation_breaks_the_link(self):
        tokens = tokenize("dois, três", NO_WORDS)
        self.assertFalse(tokens[1].links_to_previous())

    def test_ordinal_suffix_glues_to_digits(self):
        tokens = tokenize("o 1.º e 21st", lexicon(ordinal_suffixes={"º": None, "st": None}))
        self.assertEqual([(t.text, t.suffix, t.digits) for t in tokens],
                         [("o", "", "o"), ("1.º", "º", "1"), ("e", "", "e"), ("21st", "st", "21")])

    def test_minus_sign_only_at_the_start_of_a_word(self):
        self.assertEqual([t.text for t in tokenize("-5 e 5-7", NO_WORDS)], ["-5", "e", "5", "7"])

    def test_only_ascii_digits_make_a_digit_string(self):
        # Arabic-Indic, fullwidth and Devanagari digits, alone or mixed with
        # ASCII digits, are no token and break the link between the words
        for text in ("٣", "３", "१२", "1٣", "٣1", "12３4"):
            with self.subTest(text=text):
                tokens = tokenize(f"tenho {text} maçãs", NO_WORDS)
                self.assertEqual([t.text for t in tokens], ["tenho", "maçãs"])
                self.assertFalse(tokens[1].links_to_previous())

    def test_digits_glued_to_a_word_are_dropped(self):
        self.assertEqual([t.text for t in tokenize("mp3 player", NO_WORDS)], ["mp", "player"])

    def test_a_listed_compound_is_one_token_with_any_mark_of_its_class(self):
        for text in ("dètz-e-sèt", "dètz e sèt", "Dètz-e sèt"):
            with self.subTest(text=text):
                tokens = tokenize(text, lexicon("dètz-e-sèt"))
                self.assertEqual([(t.text, t.start, t.end, t.norm) for t in tokens],
                                 [(text, 0, 10, "dètz-e-sèt")])

    def test_an_apostrophe_and_a_middle_dot_join_only_their_own_class(self):
        words = lexicon("bint'i un", "mil·lèsim", "bint", "i", "un")
        self.assertEqual([t.norm for t in tokenize("bint’i un", words)], ["bint'i un"])
        self.assertEqual([t.norm for t in tokenize("mil.lèsim", words)], ["mil·lèsim"])
        self.assertEqual([t.norm for t in tokenize("bint-i un", words)], ["bint", "i", "un"])

    def test_a_space_after_an_apostrophe_and_each_apostrophe_sign(self):
        words = lexicon("bint' uito", "bint'i un")
        self.assertEqual([t.norm for t in tokenize("bint' uito", words)], ["bint' uito"])
        self.assertEqual([t.norm for t in tokenize("bint‘i un", words)], ["bint'i un"])
        self.assertEqual([t.norm for t in tokenize("bintʼi un", words)], ["bint'i un"])
        # a space next to a hyphen or a dot is no part of the mark
        self.assertEqual([t.norm for t in tokenize("dètz - e - sèt", lexicon("dètz-e-sèt"))],
                         ["dètz", "e", "sèt"])

    def test_a_dot_sign_between_letters_holds_one_word(self):
        words = lexicon("tres", "mil")
        for text in ("tres mil·límetres", "tres mil•límetres", "tres mil∙límetres"):
            with self.subTest(text=text):
                self.assertEqual([t.text for t in tokenize(text, words)], ["tres"])
        self.assertEqual([t.text for t in tokenize("tres mil", words)], ["tres", "mil"])

    def test_a_compound_keeps_the_gap_before_it(self):
        tokens = tokenize("a dètz e sèt", lexicon("dètz-e-sèt"))
        self.assertEqual([(t.text, t.gap) for t in tokens], [("a", ""), ("dètz e sèt", " ")])

    def test_a_suffix_listed_with_a_hyphen_glues_after_one(self):
        tokens = tokenize("al 2-lea și 5-th", lexicon("th", ordinal_suffixes={"-lea": None, "th": None}))
        self.assertEqual([(t.text, t.suffix) for t in tokens],
                         [("al", ""), ("2-lea", "-lea"), ("și", ""), ("5", ""), ("th", "")])

    def test_a_word_splits_into_the_fewest_listed_pieces(self):
        parts = lexicon("venti", "tré", "tre", "e", "vent", compound_words=True)
        tokens = tokenize("ha ventitré anni", parts)
        self.assertEqual([(t.text, t.start, t.end, t.part, t.glued) for t in tokens],
                         [("ha", 0, 2, False, False), ("venti", 3, 8, True, False),
                          ("tré", 8, 11, True, True), ("anni", 12, 16, False, False)])
        self.assertTrue(tokens[2].links_to_previous())

    def test_a_number_word_or_a_word_with_a_rest_is_not_split(self):
        parts = lexicon("venti", "tre", compound_words=True)
        self.assertEqual([t.text for t in tokenize("venti ventitrex", parts)],
                         ["venti", "ventitrex"])

    def test_the_words_of_a_phrase_become_one_token(self):
        words = lexicon("quatre", "vingts", phrases=frozenset({("quatre", "vingts"), ("dix", "sept")}))
        for text in ("quatre-vingts", "quatre vingts"):
            with self.subTest(text=text):
                tokens = tokenize(text, words)
                self.assertEqual([(t.text, t.norm) for t in tokens], [(text, "quatre-vingts")])
        tokens = tokenize("quatre, vingts", words)
        self.assertEqual([t.text for t in tokens], ["quatre", "vingts"])

    def test_fold_gives_the_lexicon_letters(self):
        tokens = tokenize("Şase", lexicon(script=Script(letter_folds=(("ş", "ș"),))))
        self.assertEqual([(t.text, t.norm) for t in tokens], [("Şase", "șase")])


class TestGroupMarkForms(unittest.TestCase):
    """Each character of ``group_mark_forms`` groups digits as the group mark does, whatever the mark."""

    def test_a_form_joins_a_group_of_three_for_every_mark(self):
        for mark in ("'", ",", ".", " "):
            with self.subTest(mark=mark):
                [token] = tokenize("1’234", lexicon(group_mark=mark, group_mark_forms="’"))
                self.assertEqual((token.text, token.latin), ("1’234", f"1{mark}234"))

    def test_a_form_before_no_group_of_three_separates_the_digits(self):
        for mark in ("'", ",", " "):
            with self.subTest(mark=mark):
                self.assertEqual([t.text for t in tokenize("9’58", lexicon(group_mark=mark, group_mark_forms="’"))], ["9", "58"])


if __name__ == "__main__":
    unittest.main()

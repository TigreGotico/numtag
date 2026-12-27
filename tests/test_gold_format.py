import contextlib
import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path

import pytest

GOLD_DIR = Path(__file__).parent / "gold"
_spec = importlib.util.spec_from_file_location("check_gold", GOLD_DIR / "check_gold.py")
check_gold = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check_gold)

#: the fewest rows each language's gold file holds
MIN_ROWS = {"pt-PT": 400, "pt-BR": 400, "en": 400,
            "de": 150, "nl": 150, "fy": 150, "da": 150, "sv": 150, "nb": 150, "nn": 150}
GOLD_FILES = sorted(GOLD_DIR.glob("*.jsonl"))


def _row(text, *mentions, source="arithmetic"):
    return {"text": text, "mentions": list(mentions), "source": source}


def _m(start, end, value, kind="cardinal", **extra):
    return {"start": start, "end": end, "value": value, "kind": kind, **extra}


class TestGoldFiles(unittest.TestCase):
    def test_every_gold_file_passes(self):
        for path in GOLD_FILES:
            with self.subTest(file=path.name):
                n_in, errors = check_gold.check_file(path)
                self.assertEqual(errors, [])
                self.assertGreaterEqual(n_in, MIN_ROWS.get(path.stem, 1))

    def test_each_language_with_a_count_has_a_file(self):
        self.assertLessEqual(set(MIN_ROWS), {path.stem for path in GOLD_FILES})

    def test_the_checker_with_no_argument_passes_each_file(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            status = check_gold.main([])
        self.assertEqual(status, 0, out.getvalue())
        self.assertEqual([line.split(":")[0] for line in out.getvalue().splitlines()], [path.name for path in GOLD_FILES])


class TestPrefixedSpans(unittest.TestCase):
    """ar و and he ו are written as a prefix, so a span may start right after them."""

    def test_ar_and_he_gold_files_pass(self):
        for lang, rows in (("ar", 157), ("he", 160)):
            n_in, errors = check_gold.check_file(GOLD_DIR / f"{lang}.jsonl")
            self.assertEqual((n_in, errors), (rows, []))


class TestSpanInAScriptWithNoSpaces(unittest.TestCase):
    """ja writes no spaces, so a word may follow a span that starts with digits and ends in a scale word."""

    def test_a_word_may_follow_a_scale_word(self):
        check_gold.check_row(_row("予算は1.5兆円です。", _m(3, 7, "1500000000000")), "ja")

    def test_a_digit_run_may_not_go_on(self):
        for text, start, end in (("2024年", 0, 3), ("一2024", 2, 5)):
            with self.subTest(text=text), self.assertRaises(AssertionError):
                check_gold.check_row(_row(text, _m(start, end, "202")), "ja")


class TestPrefixInsideALexiconWord(unittest.TestCase):
    def test_a_span_inside_a_number_word_is_refused(self):
        for lang, text, start in (("ar", "واحد", 1), ("he", "שלוש", 1), ("he", "שמונה", 1)):
            with self.subTest(text=text), self.assertRaises(AssertionError):
                check_gold.check_row(_row(text, _m(start, len(text), "1")), lang)


class TestCheckerRefusesBadRows(unittest.TestCase):
    """The checker must fail on each kind of broken row, or a green run proves nothing."""

    def assertRefused(self, row):
        with self.assertRaises(AssertionError):
            check_gold.check_row(row)

    def test_a_good_row_passes(self):
        check_gold.check_row(_row("comprou duas dúzias de ovos", _m(8, 19, "24")))
        check_gold.check_row(_row("Estão -5 graus.", _m(6, 8, "-5")))
        check_gold.check_row(_row("Comprei uma casa.", _m(8, 11, "1", low_confidence=True, reasons=["article"])))
        check_gold.check_row(_row("Comeu um terço.", _m(6, 14, "1/3", "fraction")))
        check_gold.check_row(_row("Nada aqui."))

    def test_span_with_trailing_punctuation(self):
        self.assertRefused(_row("Saímos às 7, depois.", _m(10, 12, "7")))

    def test_span_with_leading_space(self):
        self.assertRefused(_row("Saímos às 7, depois.", _m(9, 11, "7")))

    def test_span_with_currency_sign(self):
        self.assertRefused(_row("Custa €10.", _m(6, 9, "10")))

    def test_span_outside_the_text(self):
        self.assertRefused(_row("dez", _m(0, 4, "10")))

    def test_empty_span(self):
        self.assertRefused(_row("dez", _m(1, 1, "10")))

    def test_overlapping_mentions(self):
        self.assertRefused(_row("vinte e um", _m(0, 5, "20"), _m(3, 10, "21")))

    def test_mentions_out_of_order(self):
        self.assertRefused(_row("dois e três", _m(7, 11, "3"), _m(0, 4, "2")))

    def test_non_canonical_values(self):
        for value in ("2.50", "007", "-0", "1,5"):
            with self.subTest(value=value):
                self.assertRefused(_row("dois vírgula cinco", _m(0, 18, value, "decimal")))

    def test_fraction_not_in_lowest_terms(self):
        self.assertRefused(_row("dois quartos", _m(0, 12, "2/4", "fraction")))

    def test_fraction_with_finite_decimal(self):
        self.assertRefused(_row("um meio", _m(0, 7, "1/2", "fraction")))

    def test_kind_that_contradicts_the_value(self):
        self.assertRefused(_row("dois e meio", _m(0, 11, "2.5", "cardinal")))
        self.assertRefused(_row("um milhão e meio", _m(0, 16, "1500000", "fraction")))

    def test_unknown_kind(self):
        self.assertRefused(_row("dez", _m(0, 3, "10", "number")))

    def test_empty_source(self):
        self.assertRefused(_row("dez", _m(0, 3, "10"), source=" "))

    def test_low_confidence_false(self):
        self.assertRefused(_row("uma casa", _m(0, 3, "1", low_confidence=False)))

    def test_low_confidence_needs_a_known_reason(self):
        self.assertRefused(_row("uma casa", _m(0, 3, "1", low_confidence=True)))
        self.assertRefused(_row("uma casa", _m(0, 3, "1", reasons=["article"])))
        self.assertRefused(_row("uma casa", _m(0, 3, "1", low_confidence=True, reasons=[])))
        self.assertRefused(_row("uma casa", _m(0, 3, "1", low_confidence=True, reasons=["noun"])))

    def test_number_scale_is_long_or_short(self):
        check_gold.check_row(_row("um bilião", _m(0, 9, "1" + "0" * 12, number_scale="long")))
        check_gold.check_row(_row("um bilhão", _m(0, 9, "1" + "0" * 9, number_scale="short")))
        for scale in ("LONG", "", None, True, "medium"):
            with self.subTest(scale=scale):
                self.assertRefused(_row("um bilião", _m(0, 9, "1" + "0" * 12, number_scale=scale)))

    def test_unknown_key(self):
        self.assertRefused(_row("dez", _m(0, 3, "10", gender="masculine")))

    def test_span_that_cuts_a_word(self):
        self.assertRefused(_row("comprou duas dúzias", _m(8, 18, "24")))

    def test_span_that_starts_inside_a_word(self):
        self.assertRefused(_row("Custa 125 euros.", _m(7, 9, "25")))

    def test_span_that_stops_before_a_digit_mark(self):
        self.assertRefused(_row("Pesava 3,5 quilos.", _m(7, 8, "3")))
        self.assertRefused(_row("It cost 1,000 dollars.", _m(8, 9, "1")))
        self.assertRefused(_row("It is 3.5 m.", _m(6, 7, "3")))

    def test_span_that_starts_after_a_digit_mark(self):
        self.assertRefused(_row("Pesava 3,5 quilos.", _m(9, 10, "5")))
        self.assertRefused(_row("Custa 1.000 euros.", _m(8, 11, "0")))
        self.assertRefused(_row("It is 3.5 m.", _m(8, 9, "5")))

    def test_a_mark_after_a_letter_is_no_digit_mark(self):
        check_gold.check_row(_row("Sala n.5", _m(7, 8, "5")))
        check_gold.check_row(_row("Ver p.12", _m(6, 8, "12")))

    def test_a_list_after_the_digits_is_no_digit_mark(self):
        check_gold.check_row(_row("1, 2 e 3", _m(0, 1, "1"), _m(3, 4, "2"), _m(7, 8, "3")))

    def test_a_file_with_no_known_decimal_marks_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "xx.jsonl"
            path.write_text('{"text": "dez", "mentions": [], "source": "arithmetic"}\n', encoding="utf-8")
            n_in, errors = check_gold.check_file(path)
        self.assertEqual(len(errors), 1)
        self.assertIn("no decimal marks", errors[0])

    def test_the_run_counts_good_rows_as_out(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "pt-PT.jsonl"
            path.write_text('{"text": "dez", "mentions": [], "source": "arithmetic"}\n', encoding="utf-8")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                status = check_gold.main([str(path)])
        self.assertEqual(status, 0)
        self.assertIn("pt-PT.jsonl: 1 in, 1 out", out.getvalue())

    def test_a_file_with_no_known_decimal_marks_reports_no_row_checked(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "xx.jsonl"
            path.write_text('{"text": "dez", "mentions": [], "source": "arithmetic"}\n' * 2, encoding="utf-8")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                status = check_gold.main([str(path)])
        self.assertEqual(status, 1)
        self.assertIn("xx.jsonl: 2 in, 0 out", out.getvalue())

    def test_a_unit_may_touch_the_digits(self):
        check_gold.check_row(_row("Pesava 3,5kg.", _m(7, 10, "3.5", "decimal")), "pt-PT")

    def test_decimal_kind_without_a_decimal_mark(self):
        with self.assertRaises(AssertionError):
            check_gold.check_row(_row("três quartos", _m(0, 12, "0.75", "decimal")), "pt-PT")

    def test_fraction_kind_with_a_decimal_mark(self):
        with self.assertRaises(AssertionError):
            check_gold.check_row(_row("dois vírgula cinco", _m(0, 18, "2.5", "fraction")), "pt-PT")

    def test_a_decimal_word_marks_a_decimal_and_no_fraction(self):
        for lang, text, value in (
                ("bn", "দুই দশমিক পাঁচ", "2.5"), ("mwr", "दो दसमलव पांच", "2.5"),
                ("gl", "dezaseis unidades e setecentas vinte e cinco milésimas", "16.725"),
                ("ru", "две целых пять десятых", "2.5"), ("ru", "одна целая три десятитысячных", "1.0003")):
            with self.subTest(text=text):
                check_gold.check_row(_row(text, _m(0, len(text), value, "decimal")), lang)
                with self.assertRaises(AssertionError):
                    check_gold.check_row(_row(text, _m(0, len(text), value, "fraction")), lang)

    def test_a_whole_part_before_a_common_fraction_is_no_decimal(self):
        for lang, text, value in (
                ("ru", "две целых три пятых", "2.6"), ("ru", "две целых одна треть", "7/3"),
                ("ru", "две целых три пятидесятых", "2.06"), ("gl", "tres unidades e tres cuartos", "3.75"),
                ("gl", "dúas unidades e media", "2.5"), ("gl", "dúas unidades e un terzo", "7/3"),
                ("uk", "дві цілих три п’ятих", "2.6"), ("pl", "dwie całe trzy piąte", "2.6"),
                ("cs", "dvě celé tři pětiny", "2.6"), ("cs", "dvě celé jedna třetina", "7/3"),
                ("cs", "dvě celé tři čtvrtě", "2.75"), ("cs", "dvě celé tři čtvrti", "2.75")):
            with self.subTest(text=text):
                check_gold.check_row(_row(text, _m(0, len(text), value, "fraction")), lang)
                if "/" not in value:
                    with self.assertRaises(AssertionError):
                        check_gold.check_row(_row(text, _m(0, len(text), value, "decimal")), lang)

    def test_a_whole_part_before_a_power_of_ten_is_a_decimal(self):
        for lang, text, value in (
                ("ru", "ноль целых пять триллионных", "0.000000000005"), ("gl", "dúas unidades e tres décimas", "2.3"),
                ("uk", "дві цілих три десятих", "2.3"), ("pl", "dwie całe trzy dziesiąte", "2.3"),
                ("cs", "dvě celé tři desetiny", "2.3"), ("cs", "dvě celé tři", "2.3")):
            with self.subTest(text=text):
                check_gold.check_row(_row(text, _m(0, len(text), value, "decimal")), lang)
                with self.assertRaises(AssertionError):
                    check_gold.check_row(_row(text, _m(0, len(text), value, "fraction")), lang)

    def test_a_repeated_text_is_reported_by_the_file_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "pt-PT.jsonl"
            line = '{"text": "dez", "mentions": [{"start": 0, "end": 3, "value": "10", "kind": "cardinal"}], "source": "arithmetic"}\n'
            path.write_text(line * 2, encoding="utf-8")
            n_in, errors = check_gold.check_file(path)
        self.assertEqual((n_in, len(errors)), (2, 1))
        self.assertIn("repeats line 1", errors[0])

    def test_invalid_json_line_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "pt-PT.jsonl"
            path.write_text('{"text": "dez", "mentions": [], "source": "arithmetic"}\n{not json\n', encoding="utf-8")
            n_in, errors = check_gold.check_file(path)
        self.assertEqual(n_in, 2)
        self.assertEqual(len(errors), 1)
        self.assertIn("pt-PT.jsonl:2", errors[0])


if __name__ == "__main__":
    unittest.main()


class TestHanGoldSpelling(unittest.TestCase):
    """scripts/gold_han.py rows, spelled by hand from CLDR 47 rbnf zh.xml and ja.xml."""

    def _rows(self, lang):
        return [json.loads(line) for line in (GOLD_DIR / f"{lang}.jsonl").read_text(encoding="utf-8").splitlines()]

    def test_zh_ordinal_gap_is_ling(self):
        # English Wikipedia, Chinese numerals: "Usually 零 is preferred"; 205 is 二百零五
        self.assertIn("他得了第二百零五名。", [r["text"] for r in self._rows("zh")])

    def test_zh_large_counts_are_populations_or_sums(self):
        texts = [r["text"] for r in self._rows("zh")]
        self.assertIn("这个城市有九千四百一十六万二千六百六十五人。", texts)
        self.assertIn("这家公司去年的收入是九十二亿四千五百四十四万六千六百零七元。", texts)

    def test_zh_two_before_a_measure_word_is_liang(self):
        rows = [r for r in self._rows("zh") if r["mentions"][0]["value"] == "2"]
        self.assertEqual([r["text"] for r in rows], ["教室里有两个学生。"])

    def test_zh_counts_take_a_measure_word(self):
        texts = [r["text"] for r in self._rows("zh")]
        self.assertFalse([t for t in texts if t.startswith("这个城市有") and len(t) < 12])
        self.assertIn("院子里有四只猫。", texts)

    def test_ja_counts_take_a_counter(self):
        texts = [r["text"] for r in self._rows("ja")]
        self.assertIn("鉛筆が三本あります。", texts)
        self.assertIn("切手が六枚あります。", texts)

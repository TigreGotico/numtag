"""Time grows linearly with the length of the text. Each shape is read at n
and at 8n copies; a linear reader takes about 8 times as long, so the ratio
must stay below 12. A quadratic split search took 17 to 18 times as long on
250 and 2000 copies of one number word, and more than 80 times as long on a
run with joiners. Load on the machine only makes a ratio larger, so the
lowest of up to ATTEMPTS measures counts."""
import subprocess
import sys
import time
import unittest
from unittest import mock

from numtag import tag_numbers
from numtag.grammar import Grammar

THRESHOLD = 12
ATTEMPTS = 3


def best_time(text: str, lang: str) -> float:
    best = float("inf")
    for _ in range(3):
        started = time.perf_counter()
        tag_numbers(text, lang)
        best = min(best, time.perf_counter() - started)
    return best


WORDS = "the quick brown fox jumps over a lazy dog while people read many books about history and science every day".split()


def prose(n: int) -> str:
    return " ".join(WORDS[i % len(WORDS)] for i in range(n))


class TestGrowth(unittest.TestCase):
    def assert_linear(self, unit: str, lang: str, n: int) -> None:
        ratios = []
        while len(ratios) < ATTEMPTS and min(ratios, default=THRESHOLD) >= THRESHOLD:
            ratios.append(best_time(unit * 8 * n, lang) / best_time(unit * n, lang))
        self.assertLess(min(ratios), THRESHOLD, f"{unit!r} x {n} in {lang}: {ratios} times as long at 8x")

    def test_a_table_of_numbers_with_three_digits_is_linear(self):
        for unit, lang in (("123 456 ", "it"), ("123\n456\n", "it"), ("100\u00a0", "en"), ("100 ", "en"), ("12 000 ", "nl")):
            with self.subTest(unit=unit, lang=lang):
                self.assert_linear(unit, lang, 100)

    def test_a_run_of_one_number_word_is_a_list(self):
        # every word is a number of its own
        self.assertEqual(len(tag_numbers("um " * 50, "pt-PT")), 50)
        self.assertEqual(len(tag_numbers("one " * 50, "en")), 50)
        self.assertEqual(len(tag_numbers("dois três " * 25, "pt-BR")), 50)
        # a coarse guard: copying the run for each signed number grows past
        # the threshold only from about 2000 numbers
        self.assertEqual(len(tag_numbers("-5 " * 50, "pt-PT")), 50)
        for unit, lang in (("um ", "pt-PT"), ("one ", "en"), ("-5 ", "pt-PT")):
            with self.subTest(unit=unit, lang=lang):
                self.assert_linear(unit, lang, 250)

    def test_each_position_is_read_once(self):
        # a run of number words with no joiner reads the numbers from each
        # word once, however often the split search and the reasons ask for them
        with mock.patch.object(Grammar, "fractions", autospec=True, side_effect=Grammar.fractions) as read:
            mentions = tag_numbers("um " * 200, "pt-PT")
        self.assertEqual(" ".join(m.text for m in mentions).split(), ["um"] * 200)
        self.assertEqual(read.call_count, 200)

    def test_a_run_of_number_words_and_joiners(self):
        for unit, lang in (("mil e ", "pt-PT"), ("one and ", "en"), ("dois milhões e ", "pt-PT")):
            with self.subTest(unit=unit, lang=lang):
                self.assert_linear(unit, lang, 25)

    def test_a_run_of_one_scale_word(self):
        # a chain of scale words after a vague word must not recurse or rescan the run;
        # 200 words keep the base time well above the timer noise
        for unit, lang in (("million ", "en"), ("mil ", "pt-PT"), ("tisuća ", "hr")):
            with self.subTest(unit=unit, lang=lang):
                self.assert_linear(unit, lang, 200)
        self.assertEqual(len(tag_numbers("tisuća " * 1500, "hr")), 1500)
        self.assertEqual(len(tag_numbers("mil " * 1500, "pt-PT")), 1500)
        self.assertEqual(tag_numbers("million " * 1500, "en"), [])

    def test_one_long_word(self):
        # a base64 string or a pasted link, and number words with no space between them
        for unit, lang in (("x", "he"), ("x", "ar"), ("x", "mt"), ("و\u0640", "ar"), ("만", "ko"), ("tre", "nb"), ("zwei", "de")):
            with self.subTest(unit=unit, lang=lang):
                self.assert_linear(unit, lang, 500 // len(unit))

    def test_a_run_of_words_linked_by_the_zero_width_non_joiner(self):
        # a split that folds the text to each later piece takes seconds for 400 words
        for unit in ("یک", "ویک", "صد"):
            with self.subTest(unit=unit):
                self.assert_linear(unit + "\u200c", "fa", 50)

    def test_forty_thousand_letters_beside_a_number(self):
        # he "ושלושה" is "and three", ar "وعشرون" is "and twenty", nb "fem" is 5, ko "3만" is 30000. A split that folds or
        # copies the word at each letter takes minutes, so another process reads the texts and the limit stops it
        code = "\n".join(("from numtag import tag_numbers",
                          "for lang, unit, word in (('he', 'x', 'ושלושה'), ('ar', 'x', 'وعشرون'), ('nb', 'x', 'fem'), ('ko', 'x', '3만')):",
                          "    long = unit * 40000",
                          "    for text in (word + ' ' + long, long + ' ' + word + ' ' + long, long + ' ' + word):",
                          "        print(lang, *[m.value for m in tag_numbers(text, lang)])"))
        run = subprocess.run([sys.executable, "-X", "utf8", "-c", code], capture_output=True, encoding="utf-8", timeout=60, check=True)
        self.assertEqual(run.stdout.splitlines(),
                         [f"{lang} {value}" for lang, value in (("he", 3), ("ar", 20), ("nb", 5), ("ko", 30000)) for _ in range(3)])

    def test_ordinary_text(self):
        for unit, lang in (("dois dias e três horas ", "pt-PT"), ("two days and three hours ", "en")):
            with self.subTest(unit=unit, lang=lang):
                self.assert_linear(unit, lang, 50)

    def test_plain_prose_reads_fast(self):
        # Measured on a quiet machine: 2,000 words of prose take under 20 ms.
        # The budget is 60 ms, times 3 for a loaded CI runner. A linear reader
        # gives a ratio of 2 and a quadratic one 4, so the ratio budget is 3.
        # Load on the 4,000-word run makes the ratio larger and load on the
        # 2,000-word run makes it smaller, so the lowest of up to ATTEMPTS counts.
        measures = []
        while len(measures) < ATTEMPTS and (not measures or min(m[0] for m in measures) >= 0.060 * 3
                                            or min(m[1] / m[0] for m in measures) >= 3.0):
            measures.append((best_time(prose(2000), "en"), best_time(prose(4000), "en")))
        self.assertLess(min(m[0] for m in measures), 0.060 * 3, f"2000 words, seconds: {measures}")
        self.assertLess(min(m[1] / m[0] for m in measures), 3.0, f"4000 words over 2000 words: {measures}")

    def test_a_long_number_run_and_a_long_digit_token(self):
        # Budgets are the dev times (224 ms and 201 ms), times 3: a reader
        # change must not make these slower.
        run = best_time("two hundred and thirty five thousand " * 60, "en")
        self.assertLess(run, 0.225 * 3, f"300-word number run: {run * 1000:.0f} ms")
        digits = best_time(("1234567890" * 400)[:4000], "en")
        self.assertLess(digits, 0.200 * 3, f"4000-digit token: {digits * 1000:.0f} ms")


if __name__ == "__main__":
    unittest.main()

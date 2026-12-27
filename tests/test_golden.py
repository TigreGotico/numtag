"""The readings of the shipped lexicons equal the golden files, row for row."""
import unittest

import golden


class TestGolden(unittest.TestCase):
    def test_readings_equal_the_golden_files(self):
        expected, found = golden.stored(), golden.rows()
        self.assertEqual({lang: len(lines) for lang, lines in found.items()},
                         {lang: len(lines) for lang, lines in expected.items()})
        for lang in found:
            for number, (want, got) in enumerate(zip(expected[lang], found[lang]), 1):
                with self.subTest(lang=lang, row=number):
                    self.assertEqual(got, want)

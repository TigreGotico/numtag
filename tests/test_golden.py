"""The readings of the shipped lexicons equal the golden files, row for row."""
import unittest

import golden


class TestGolden(unittest.TestCase):
    def test_no_two_files_differ_in_letter_case_alone(self):
        names = [path.name for path in golden.GOLDEN.iterdir()]
        self.assertGreater(len(names), 1)
        self.assertEqual(len({name.casefold() for name in names}), len(names))

    def test_readings_equal_the_golden_files(self):
        expected, found = golden.stored(), golden.rows()
        self.assertEqual({name: len(lines) for name, lines in found.items()},
                         {name: len(lines) for name, lines in expected.items()})
        for name in found:
            for number, (want, got) in enumerate(zip(expected[name], found[name]), 1):
                with self.subTest(lexicon=name, row=number):
                    self.assertEqual(got, want)

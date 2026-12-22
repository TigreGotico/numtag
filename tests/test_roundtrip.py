"""The committed round-trip result matches a fresh run, and no failure count moves off its ceiling."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import roundtrip  # noqa: E402

RESULT = json.loads(roundtrip.RESULT.read_text(encoding="utf-8"))
CEILING = json.loads((ROOT / "benchmarks" / "roundtrip_ceiling.json").read_text(encoding="utf-8"))


class TestRoundTrip(unittest.TestCase):
    def test_committed_result_matches_a_fresh_run(self):
        self.assertEqual(sorted(RESULT), sorted(roundtrip.read_back()))
        self.assertTrue({"af", "th"} <= set(roundtrip.writer_languages()) - set(RESULT))
        for lang in RESULT:
            for category in roundtrip.CATEGORIES:
                with self.subTest(lang=lang, category=category):
                    self.assertEqual(RESULT[lang][category], roundtrip.measure(lang, category))

    def test_failures_equal_the_ceiling(self):
        self.assertEqual(sorted(CEILING), sorted(RESULT))
        for lang, cells in RESULT.items():
            for category, cell in cells.items():
                with self.subTest(lang=lang, category=category):
                    ceiling = CEILING[lang][category]
                    self.assertLessEqual(cell["failures"], ceiling, "more failures than the ceiling")
                    self.assertGreaterEqual(cell["failures"], ceiling,
                                            "fewer failures: lower the ceiling in benchmarks/roundtrip_ceiling.json")


if __name__ == "__main__":
    unittest.main()

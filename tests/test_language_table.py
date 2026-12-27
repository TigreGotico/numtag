"""docs/languages/index.md and benchmarks/results.json match what scripts/language_table.py writes."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

import numtag

ROOT = Path(__file__).parents[1]
SCRIPT = ROOT / "scripts" / "language_table.py"
sys.path.insert(0, str(ROOT / "scripts"))
import language_table  # noqa: E402


class TestLanguageTable(unittest.TestCase):
    def test_page_matches_lexicons_and_results(self):
        run = subprocess.run([sys.executable, str(SCRIPT), "--check"], capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)

    def test_results_match_a_fresh_gold_run(self):
        committed = json.loads(language_table.RESULTS.read_text(encoding="utf-8"))
        self.assertEqual(language_table.measure(), committed,
                         "run python scripts/language_table.py --measure")

    def test_leader_rows(self):
        page = language_table.PAGE.read_text(encoding="utf-8")
        results = json.loads(language_table.RESULTS.read_text(encoding="utf-8"))

        def score(lang: str) -> str:
            rows, right = results[lang]["rows"], results[lang]["rows_right"]
            return f"{right} of {rows} ({100 * right / rows:.1f}%)"

        everything = "cardinals, ordinals, fractions | cardinals, ordinals, fractions"
        self.assertIn(f"| Marwari | `mwr` | {everything} | - | yes | no | {score('mwr')}[^mwr] | [mwr.md](mwr.md) |", page)
        self.assertIn(f"| Spanish | `es-CO` (reads `es`) | {everything} | long | no | no | {score('es')} |", page)
        self.assertIn(f"| Portuguese (Portugal) | `pt-PT` | {everything} | long | no | yes | {score('pt-PT')} |", page)
        self.assertIn(f"The score of `bn` rests on {results['bn']['rows']} rows.", page)

    def test_a_writer_only_lexicon_reads_nothing(self):
        self.assertIn("| Welsh | `cy` | no reader | cardinals | - | no | no | - | - |", language_table.PAGE.read_text(encoding="utf-8"))

    def test_each_kind_that_the_reader_reads_back_is_in_the_table(self):
        for lang in numtag.writer_languages():
            facts = language_table.facts(lang)
            for kind, value, options in (("ordinals", "3", {"form": "ordinal"}), ("fractions", "1/3", {})):
                if facts["reads cardinals"] and facts[f"writes {kind}"]:
                    text = numtag.spell(value, lang, **options)[0].text
                    read = [(m.value, m.kind.value + "s") for m in numtag.tag_numbers(text, lang)]
                    with self.subTest(lang=lang, text=text):
                        self.assertTrue(facts[f"reads {kind}"] or (value, kind) not in read)


if __name__ == "__main__":
    unittest.main()

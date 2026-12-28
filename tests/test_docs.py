"""Every example in README.md and docs/ runs and shows the output it gives.

A ```python block with ">>>" lines is a doctest session: each line after
">>>" runs, and the lines after it must equal the result. A ```python block
with no ">>>" line is a script: it runs, and the ```text block right after
it must equal what it prints. The blocks of one file share their names, in
file order. A ```json block parses, and a block that holds a lexicon entry,
setting or word list equals one in a lexicon file. Each quote in a block quote ("> ") of
docs/ is text from a source field of a lexicon or a gold file, so a quote in
the docs is never written from memory.
"""
import contextlib
import doctest
import functools
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from importlib import import_module
from operator import attrgetter
from pathlib import Path
from unittest import mock

import numtag
import numtag.tagger
from numtag.tagger import lexicon_name, lexicon_of
from numtag.writer import _writer

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import known_defects  # noqa: E402
from language_table import NAMES  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
#: DOCS_FILES="docs/a.md docs/b.md" checks only those pages: the verify command of an agent hint uses it.
FILES = ([ROOT / name for name in os.environ["DOCS_FILES"].split()] if os.environ.get("DOCS_FILES")
         else [ROOT / "README.md", *sorted((ROOT / "docs").rglob("*.md"))])
FENCE = re.compile(r"^```(\w*)\n(.*?)^```\n?", re.M | re.S)
QUOTE = re.compile(r'"([^"]+)"')
PARSER = doctest.DocTestParser()


def fenced(path: Path) -> list[tuple[int, str, str]]:
    """(line, language, body) of each fenced block, in file order."""
    text = path.read_text(encoding="utf-8")
    return [(text.count("\n", 0, m.start()) + 1, m.group(1), m.group(2)) for m in FENCE.finditer(text)]


def normalise(text: str) -> str:
    for mark in "“”„«»":
        text = text.replace(mark, '"')
    text = text.replace("–", "-").replace("—", "-").replace(" ", " ")
    return re.sub(r"\s+", " ", text).casefold().strip()


def source_fields() -> list[str]:
    fields = []

    def walk(item):
        if isinstance(item, dict):
            fields.extend([item["source"]] if isinstance(item.get("source"), str) else [])
            for value in item.values():
                walk(value)
        elif isinstance(item, list):
            for value in item:
                walk(value)

    for path in sorted((ROOT / "numtag" / "lexicon").glob("*.json")):
        walk(json.loads(path.read_text(encoding="utf-8")))
    for path in sorted((ROOT / "tests" / "gold").glob("*.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                walk(json.loads(line))
    return fields


def lexicons() -> list[dict]:
    return [json.loads(path.read_text(encoding="utf-8")) for path in sorted((ROOT / "numtag" / "lexicon").glob("*.json"))]


def quotes(path: Path) -> list[str]:
    """Each quoted piece of at least four characters in the block quotes of
    ``path``, split at "[...]"."""
    text = FENCE.sub("", path.read_text(encoding="utf-8"))
    quoted = " ".join(line[1:].strip() for line in text.splitlines() if line.startswith(">"))
    pieces = []
    for match in QUOTE.finditer(quoted.replace("“", '"').replace("”", '"')):
        pieces += [p.strip(" ,;:.") for p in match.group(1).split("[...]")]
    return [p for p in pieces if len(p) >= 4]


@functools.cache
def examples() -> tuple[tuple, tuple]:
    """Run every python block once, in file order. Return the outcome of each block, (place, examples run,
    failure text or ""), and each call of ``tag_numbers`` that the blocks make, (text, lang, options)."""
    calls = []
    original = numtag.tag_numbers

    def recorded(text, lang, **options):
        calls.append((text, lang, bool(options)))
        return original(text, lang, **options)

    outcomes = []
    with mock.patch.object(numtag, "tag_numbers", recorded), mock.patch.object(numtag.tagger, "tag_numbers", recorded):
        for path in FILES:
            blocks = fenced(path)
            names: dict = {}
            runner = doctest.DocTestRunner(optionflags=doctest.NORMALIZE_WHITESPACE)
            for index, (line, language, body) in enumerate(blocks):
                if language != "python":
                    continue
                where = f"{path.relative_to(ROOT)}:{line}"
                if ">>>" in body:
                    test = PARSER.get_doctest(body, names, where, str(path), line)
                    report = io.StringIO()
                    result = runner.run(test, out=report.write, clear_globs=False)
                    names.update(test.globs)
                    outcomes.append((where, result.attempted, report.getvalue() if result.failed else ""))
                    continue
                if not (index + 1 < len(blocks) and blocks[index + 1][1] == "text"):
                    outcomes.append((where, 0, f"{where}: a script block needs a ```text block with its output"))
                    continue
                printed = io.StringIO()
                with contextlib.redirect_stdout(printed):
                    exec(compile(body, where, "exec"), names)
                shown, expected = printed.getvalue().rstrip("\n"), blocks[index + 1][2].rstrip("\n")
                outcomes.append((where, 1, "" if shown == expected else f"{where}: printed\n{shown}\nnot\n{expected}"))
    return tuple(outcomes), tuple(calls)


def gold_name(lang: str) -> str | None:
    """The lexicon name of a language tag, or None for a tag that an example passes to show the error."""
    try:
        return lexicon_name(lang)
    except numtag.UnsupportedLanguageError:
        return None


def gold_rows() -> dict[tuple[str, str], dict]:
    """Each gold row by (lexicon name, text)."""
    return {(path.stem, row["text"]): row for path in sorted((ROOT / "tests" / "gold").glob("*.jsonl"))
            for row in map(json.loads, filter(str.strip, path.read_text(encoding="utf-8").splitlines()))}


class TestDocExamples(unittest.TestCase):
    def test_every_python_block_shows_its_output(self):
        outcomes, _ = examples()
        for where, _, failure in outcomes:
            with self.subTest(block=where):
                self.assertEqual(failure, "")
        self.assertGreater(sum(count for _, count, _ in outcomes), 0)

    def test_an_example_that_is_a_gold_row_gives_the_gold_reading(self):
        from test_gold import row_matches
        rows = gold_rows()
        checked = 0
        for text, lang, options in dict.fromkeys(examples()[1]):
            row = None if options else rows.get((gold_name(lang), text))
            if row:
                checked += 1
                with self.subTest(lang=lang, text=text):
                    matches, got = row_matches(row, lang)
                    self.assertTrue(matches, f"gold {row['mentions']}, got {got}")
        if not os.environ.get("DOCS_FILES"):  # a single page can hold no gold-row example
            self.assertGreater(checked, 0)

    def test_no_page_says_no_issue(self):
        for path in FILES:
            with self.subTest(file=str(path.relative_to(ROOT))):
                self.assertFalse("no issue" in path.read_text(encoding="utf-8").casefold(), "the words \"no issue\"")

    def test_every_json_block_parses_and_lexicon_items_are_real(self):
        files = lexicons()
        entries = [entry for data in files for entry in data.get("entries", [])]
        items = [{key: item} for data in files for part in ("settings", "words")
                 for key, item in data.get(part, {}).items()]
        for path in FILES:
            for line, language, body in fenced(path):
                if language != "json":
                    continue
                with self.subTest(block=f"{path.relative_to(ROOT)}:{line}"):
                    data = json.loads(body)
                    if isinstance(data, dict) and {"word", "role"} <= data.keys():
                        self.assertIn(data, entries)
                    elif isinstance(data, dict) and len(data) == 1 and isinstance(
                            item := next(iter(data.values())), dict) and item.keys() == {"value", "source"}:
                        self.assertIn(data, items)

    def test_every_quote_comes_from_a_source_field(self):
        corpus = normalise("\n".join(source_fields()))
        for path in (path for path in FILES if path.parent != ROOT):
            for piece in quotes(path):
                with self.subTest(file=path.name, quote=piece):
                    self.assertIn(normalise(piece), corpus)


class TestKnownDefects(unittest.TestCase):
    """Each xfail of tests/ is strict and names an issue in its reason, and docs/known-defects.md lists it. The check
    reads the reasons offline: it does not ask GitHub whether the issue is open."""

    def test_each_xfail_is_strict_names_an_issue_and_has_a_row(self):
        run = subprocess.run([sys.executable, str(ROOT / "scripts" / "known_defects.py"), "--collect"],
                             cwd=ROOT, capture_output=True, text=True)
        self.assertEqual([line for line in run.stdout.splitlines() if line.startswith("BAD")], [])
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        collected = Counter(line.split()[1].partition("[")[0] for line in run.stdout.splitlines()
                            if line.startswith("XFAIL "))
        page = (ROOT / "docs" / "known-defects.md").read_text(encoding="utf-8")
        listed = Counter(re.findall(r"\| `(tests/[^`]+)` \|$", page, re.M))
        self.assertGreater(sum(collected.values()), 0)
        self.assertEqual(collected, listed, "run python scripts/known_defects.py")

    def test_two_branches_that_add_a_row_merge_without_a_conflict(self):
        def row(issue, lang, text):
            return {"issues": [issue], "lang": lang, "input": text, "expected": "1", "actual": "2", "test": "tests/t.py::t"}
        base = [row(1, "de", "acht"), row(2, "de", "neun"), row(3, "de", "zwei"), row(1, "es", "dos"), row(2, "es", "tres")]
        with tempfile.TemporaryDirectory() as folder:
            files = {"base": base, "ours": [*base, row(8, "de", "drei")], "theirs": [*base, row(9, "de", "sieben"), row(9, "es", "uno")],
                     "both": [*base, row(8, "de", "drei"), row(9, "de", "sieben"), row(9, "es", "uno")]}
            for name, rows in files.items():
                (Path(folder) / name).write_text(known_defects.page(rows), encoding="utf-8")
            merged = subprocess.run(["git", "merge-file", "-p", "ours", "base", "theirs"], cwd=folder, capture_output=True)
            self.assertEqual(merged.returncode, 0, merged.stdout.decode()[-900:])
            self.assertEqual(merged.stdout, (Path(folder) / "both").read_bytes())


class TestContributorPages(unittest.TestCase):
    def test_the_map_of_agents_md_names_each_module_and_no_missing_file(self):
        rows = re.findall(r"^\| (`.+?) \|", (ROOT / "AGENTS.md").read_text(encoding="utf-8"), re.M)
        paths = [path.replace("<lang>", "es") for row in rows for path in re.findall(r"`([^`]+)`", row)]
        self.assertEqual([path for path in paths if not any(ROOT.glob(path))], [])
        modules = {path.relative_to(ROOT).as_posix() for path in (ROOT / "numtag").rglob("*.py")}
        self.assertEqual(modules - set(paths), {"numtag/version.py"})

    def test_each_function_that_design_md_names_is_in_the_code(self):
        names = re.findall(r"`([a-z]+)\.((?!py`)[\w.]+)`", (ROOT / "docs" / "design.md").read_text(encoding="utf-8"))
        self.assertEqual({module for module, _ in names}, {"convert", "digits", "grammar", "lexicon", "pynumber", "roman",
                                                           "tagger", "tokenize", "vague", "writer"})
        for module, name in names:
            with self.subTest(name=f"{module}.{name}"):
                attrgetter(name)(import_module(f"numtag.{module}"))


class TestReadingOrder(unittest.TestCase):
    """docs/index.md lists each page once, and the footer of each page links the pages before and after it there."""
    DOCS = ROOT / "docs"

    def test_the_index_lists_each_page(self):
        pages = [str(path.relative_to(self.DOCS)) for path in self.DOCS.rglob("*.md") if path != self.DOCS / "index.md"]
        self.assertEqual(sorted(self.rows()), sorted(pages))

    def test_each_footer_links_its_neighbours(self):
        order = self.rows()
        for before, page, after in zip([None, *order], order, [*order[1:], None]):
            with self.subTest(page=page):
                path = self.DOCS / page
                footer = path.read_text(encoding="utf-8").rstrip().rpartition("\n---\n")[2]
                links = [(path.parent / link).resolve() for link in re.findall(r"\]\(([^)]+)\)", footer)]
                self.assertEqual(links, [self.DOCS / name for name in (before, "index.md", after) if name])

    def rows(self) -> list[str]:
        return re.findall(r"^\| \[[^]]*\]\(([^)]+)\)", (self.DOCS / "index.md").read_text(encoding="utf-8"), re.M)


class TestPublicNames(unittest.TestCase):
    def test_the_reference_has_a_heading_or_an_error_row_for_each_name(self):
        page = (ROOT / "docs" / "api.md").read_text(encoding="utf-8")
        named = set(re.findall(r"\w+", " ".join(re.findall(r"^## (.*)$", page, re.M))))
        errors = {name for name in numtag.__all__ if name.endswith("Error")}
        self.assertEqual(set(numtag.__all__) - errors - named, set())
        guide = (ROOT / "docs" / "errors.md").read_text(encoding="utf-8")
        self.assertEqual({name for name in errors if f"| `{name}` |" not in guide}, set())


class TestLanguageLists(unittest.TestCase):
    """Each list of languages in the guides names the languages whose lexicon has the setting or the words."""
    #: (page, the text around the list, whether a lexicon belongs in the list)
    READER = [
        ("vague-quantities.md", "These languages have vague words: {}.", lambda lex: lex.vague_quantifiers),
        ("vague-quantities.md", '"een paar": {}.', lambda lex: len(lex.vague_quantifiers) == 1),
        ("other-views.md", '"2 e meio" | {} |', lambda lex: lex.fraction_words_kept),
        ("other-views.md", '"5 heures et demie" | {} |', lambda lex: lex.half_hour),
        ("other-views.md", '"um 13:30 Uhr" | {} |', lambda lex: lex.clock_colon_after),
        ("other-views.md", 'he "בשש" is "ב-6" | {} |', lambda lex: lex.prefix_mark_before_digits),
        ("other-views.md", "\n{} also read the digits of their own script", lambda lex: lex.script.digit_table),
        ("roman-numerals.md", "\n{} write every noun in title case", lambda lex: not lex.roman_title_case_cue),
        ("roman-numerals.md", "- Series nouns: {}.", lambda lex: lex.roman_series_nouns),
        ("roman-numerals.md", "- Regnal titles: {}.", lambda lex: lex.roman_titles),
        ("roman-numerals.md", "- Ordinal suffixes: {}.", lambda lex: lex.roman_ordinal_suffix),
        ("api.md", "In {}, a comma after a scale word", lambda lex: lex.comma_between_classes),
    ]
    WRITER = [
        ("writing-numbers.md", "These languages have year rules: {}.", lambda writer: "year" in writer.forms),
        ("writing-numbers.md", "In {} the default reading of decimals is a fraction",
         lambda writer: writer.decimal.get("read") == "fraction"),
    ]

    def test_each_list_names_the_languages_of_the_lexicons(self):
        for rows, tags, load in ((self.READER, numtag.languages(), lexicon_of), (self.WRITER, numtag.writer_languages(), _writer)):
            for page, around, belongs in rows:
                found = sorted({NAMES[tag].partition(" (")[0] for tag in tags if belongs(load(tag))})
                names = " and ".join(filter(None, [", ".join(found[:-1]), found[-1]]))
                with self.subTest(page=page, around=around):
                    sentence = around.replace("{}", names)
                    if sentence not in (ROOT / "docs" / page).read_text(encoding="utf-8"):
                        self.fail(f"docs/{page} does not hold: {sentence.strip()}")

    def test_every_writer_reads_three_decimals_by_default(self):
        self.assertEqual({_writer(tag).decimal["places"] for tag in numtag.writer_languages()}, {3})


class TestGoldCounts(unittest.TestCase):
    def test_each_language_page_gives_the_gold_score(self):
        from test_gold import score_file
        row = re.compile(r"lexicon/([\w-]+)\.json` \| \w+ \| (\d+) \| (\d+) \|")
        for path in sorted((ROOT / "docs" / "languages").glob("*.md")):
            text = path.read_text(encoding="utf-8")
            for lang, rows, correct in row.findall(text):
                with self.subTest(page=path.name, lang=lang):
                    score = score_file(ROOT / "tests" / "gold" / f"{lang}.jsonl")
                    self.assertEqual((int(rows), int(correct)), (score.rows, score.correct))


if __name__ == "__main__":
    unittest.main()

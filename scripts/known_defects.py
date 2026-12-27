"""Write docs/known-defects.md from the strict xfails of tests/.

usage: python scripts/known_defects.py [--check | --collect]

The script runs only the xfail tests of tests/. While a test runs, it records each outermost call of a public reader
or writer function, and the comparison that fails. A row of the page holds the issue numbers of the xfail reason,
the language and input of the last call before the failure, and the two sides of the comparison that fails. The language
is ``several`` when the calls name more than one. When the test compares a part of the output that leaves out a text of
it, the row also holds the output.
``--check`` writes nothing and exits 1 when the page differs. ``--collect`` runs no test: it lists each xfail that is
not strict or names no issue, and exits 1 when there is one. Every run prints the count of xfail tests in and of
rows out.
"""
import argparse
import contextlib
import functools
import io
import os
import re
import sys
import unittest
from enum import Enum
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import numtag  # noqa: E402
import numtag.tagger  # noqa: E402
import numtag.vague  # noqa: E402
import numtag.writer  # noqa: E402

PAGE = ROOT / "docs" / "known-defects.md"
ISSUE = re.compile(r"(?:#|/issues/)(\d+)\b")
REPO = "https://github.com/TigreGotico/numtag/issues/"
WIDTH = 160
# The functions whose calls give the input of a row, by module.
TRACED = {numtag: ("tag_numbers", "spell", "tag_vague_quantities", "tag_digit_runs", "tag_mixed_measures"),
          numtag.tagger: ("tag_numbers", "tag_digit_runs", "tag_mixed_measures"),
          numtag.writer: ("spell",), numtag.vague: ("tag_vague_quantities",)}
CHECKS = ("assertEqual", "assertIn", "assertNotIn", "assertTrue", "assertFalse", "assertIsNone", "assertCountEqual")

HEAD = """# Known defects

<!-- agent-hint
covers: Wrong readings and spellings, one row for each strict xfail, with the issue, input, expected and actual value.
source: the strict xfails of tests/, scripts/known_defects.py
generated: yes, the whole page, by scripts/known_defects.py
verify: python scripts/known_defects.py --check
see: round-trip.md, rulings.md
-->

This page lists wrong readings and spellings of numtag. Each row gives an input, the result that the test expects \
("Expected") and the result that numtag gives ("Actual"). The issue of the row describes the defect. \
The list is not complete: the [open issues](https://github.com/TigreGotico/numtag/issues) hold more defects.

## How to read a row

Each lexicon with a row has its own table, and the table "other" holds the rest. A lexicon with no table has no strict \
xfail, and it can still have open issues. A regional lexicon extends another lexicon, and most rows of that lexicon \
also hold for it: `fr-CH` extends `fr-BE`, and `fr-BE` extends `fr-FR`. The key `extends` of `numtag/lexicon/fr-CH.json` \
names the other lexicon.

"Language" is the second argument of the call. An input that is a plain text is the first argument of `tag_numbers`: for \
the language `eu` and the input `bi`, the call is `tag_numbers("bi", "eu")`. For `spell` and the other functions, the \
input shows the call without the language: add the language as the second argument. When a test makes more than one call, the row shows the last call before the check fails and \
the number of different calls.

"Expected" and "Actual" are the two sides of the comparison that fails. A test can compare a part of the output, such \
as the values, the variants or the number words that numtag reads. When that part leaves out a text of the output, \
"from" and the output of the call follow it. A mention shows as its text and value, with the kind and the confidence \
when the test compares them. In a mention with no text, a pair such as `[18, 42]` before the kind or the value is the \
start and the end of the mention.

| Notation | Meaning |
|---|---|
| `holds X`, `does not hold X` | The output must contain X, or must not contain X. The items in "Actual" can be \
correct, and the defect is only that X is missing |
| `True`, `False` | The test checks a condition on the output |
| `no error` | The call must give a result, and it raises the error in "Actual" |
| `no call`, with the language `-` | The test calls no public function |
| `several` | The test calls more than one language. "Actual" is the list of the failures, each with its language, and \
the cell can be cut before the last one. The command below shows the full list |
| `variant` | The language is a lexicon that the test makes |
| `\\xa0`, `\\u200c` | A no-break space and a zero width non-joiner, written as Python escapes |
| ` …` | The cell is cut |

## Run a row or add a defect

First install the tests as [AGENTS.md](../AGENTS.md) shows.

Each row is a strict xfail of `tests/`: a test that must fail while the defect is open. After a fix the test passes, \
and the test run reports an error until the xfail marker is removed. Then `python scripts/known_defects.py` removes \
the row from this page.

`python -m pytest -vv --runxfail "<test>"`, with the name in the "Test" column, shows the comparison that fails. A test \
with more than one row runs all its rows. `python -m pytest --collect-only -q "<test>"` lists the name of each case. When \
a fix covers only some of the cases, keep the marker on the cases that still fail.

To add a defect, write a test that fails in the `tests/` file of the language or of its group \
(`tests/test_grammar_germanic.py` holds `nb`) and mark it with \
`pytest.mark.xfail(strict=True, raises=AssertionError, reason="#<issue>: <what is wrong>")`. When the call raises an \
error, name that error in `raises`. The reason names the open issue.

Expect only a result that the issue states as correct and that agrees with the gold rows (`tests/gold/`), the \
[rulings](rulings.md), the [reading rules](reading-rules.md) and the other tests. When the correct result is not sure, \
write no xfail and leave the issue open.

Then run `python scripts/known_defects.py`. `tests/test_docs.py` checks that each xfail is strict, that it names an issue, and that this page lists it. \
No check asks GitHub if the issue is open.

## Defects

The rows of each table are in the order of their input."""
FOOT = "\n---\n[← Round trip](round-trip.md) · [Home](index.md) · [Supported languages →](languages/index.md)\n"


def plain(value):
    """A value with the enums, fractions, mentions and spellings replaced by the plain parts that a reader compares."""
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, Fraction):
        return str(value)
    if isinstance(value, numtag.NumberMention):
        return value.text, value.value
    if isinstance(value, numtag.Spelling):
        return value.text
    if isinstance(value, numtag.VagueQuantity):
        return value.text, value.kind.value
    if isinstance(value, (numtag.DigitRun, numtag.MixedMeasure)):
        return value.text
    if isinstance(value, dict):
        return {plain(k): plain(v) for k, v in value.items()}
    if isinstance(value, (set, frozenset)):
        return sorted((plain(v) for v in value), key=repr)
    if isinstance(value, (list, tuple)):
        return type(value)(plain(v) for v in value)
    return value


def cell(text: str, width: int | None = WIDTH) -> str:
    text = "".join(c if c.isprintable() else c.encode("unicode_escape").decode() for c in text)
    text = text if width is None or len(text) <= width else text[:width] + " …"
    return "`" + text.replace("`", "'").replace("|", "\\|") + "`"


def shown(value) -> str:
    return repr(plain(value))


class Recorder:
    """A pytest plugin that keeps the xfail tests, runs them, and records one row for each."""

    def __init__(self, run: bool):
        self.run = run
        self.items: list[tuple[str, bool, str]] = []
        self.rows: list[dict] = []
        self.xpassed: list[str] = []
        self.calls: list[tuple] = []
        self.failure: tuple | None = None
        self.depth = 0

    def trace(self, name, function):
        @functools.wraps(function)
        def traced(*args, **kwargs):
            self.depth += 1
            try:
                result = function(*args, **kwargs)
            except Exception as error:
                result = error
                raise
            finally:
                self.depth -= 1
                if not self.depth:
                    self.calls.append((name, args, kwargs, result))
            return result
        return traced

    def check(self, name, method):
        @functools.wraps(method)
        def checked(case, *args, **kwargs):
            try:
                return method(case, *args, **kwargs)
            except AssertionError:
                if self.failure is None:
                    self.failure = (name, args)
                raise
        return checked

    def pytest_configure(self, config):
        if not self.run:
            return
        for module, names in TRACED.items():
            for name in names:
                setattr(module, name, self.trace(name, getattr(module, name)))
        for name in CHECKS:
            setattr(unittest.TestCase, name, self.check(name, getattr(unittest.TestCase, name)))

    def pytest_collection_modifyitems(self, config, items):
        kept = []
        for item in items:
            mark = item.get_closest_marker("xfail")
            if mark:
                kept.append(item)
                self.items.append((item.nodeid, mark.kwargs.get("strict") is True, mark.kwargs.get("reason", "")))
        config.hook.pytest_deselected(items=[i for i in items if i not in kept])
        items[:] = kept if self.run else []

    def pytest_assertrepr_compare(self, config, op, left, right):
        if self.failure is None:
            self.failure = (op, (left, right))

    def pytest_runtest_setup(self, item):
        self.calls, self.failure = [], None

    def pytest_runtest_makereport(self, item, call):
        if call.when != "call":
            return
        if call.excinfo is None:
            self.xpassed.append(item.nodeid)
            return
        reason = item.get_closest_marker("xfail").kwargs.get("reason", "")
        issues = sorted({int(n) for n in ISSUE.findall(reason)})
        self.rows.append({"test": item.nodeid.partition("[")[0], "issues": issues,
                          **self.describe(call.excinfo.value)})

    def describe(self, error) -> dict:
        lang, given = "", "no call"
        if self.calls:
            name, args, kwargs, _ = self.calls[-1]
            lang = str(args[1] if len(args) > 1 else kwargs.get("lang", ""))
            options = "".join(f", {k}={shown(v)}" for k, v in sorted(kwargs.items())
                              if k != "lang" and v is not None)
            given = str(args[0]) if name == "tag_numbers" and not options else \
                f"{name}({shown(args[0]) if args else ''}{options})"
            distinct = len({(c[0], repr(c[1]), repr(c[2])) for c in self.calls})
            languages = {str(c[1][1] if len(c[1]) > 1 else c[2].get("lang", "")) for c in self.calls}
            if len(languages) > 1:
                lang, given = "several", f"{distinct} calls in {len(languages)} languages"
            elif distinct > 1:
                given += f" (the last of {distinct} calls)"
        expected, actual = self.values(error)
        output = self.calls[-1][3] if self.calls and lang != "several" else []
        if not isinstance(output, Exception):
            parts = output if isinstance(output, (list, tuple)) else [output]
            if any(part.text not in actual for part in parts):
                actual += f" from {shown(output)}"
        return {"lang": lang, "input": given, "expected": expected, "actual": actual}

    def values(self, error) -> tuple[str, str]:
        if not isinstance(error, AssertionError):
            return "no error", f"{type(error).__name__}: {error}"
        if self.failure is None:
            return "a true assertion", str(error).splitlines()[0] if str(error) else "false"
        op, args = self.failure
        if op in ("==", "assertEqual", "assertCountEqual"):
            return shown(args[1]), shown(args[0])
        if op in ("in", "assertIn"):
            return f"holds {shown(args[0])}", shown(args[1])
        if op in ("not in", "assertNotIn"):
            return f"does not hold {shown(args[0])}", shown(args[1])
        if op in ("assertTrue", "assertFalse"):
            return str(op == "assertTrue"), shown(args[0])
        if op == "assertIsNone":
            return "None", shown(args[0])
        return f"{op} {shown(args[1])}", shown(args[0])


def collect(run: bool) -> Recorder:
    """Run or only collect the xfail tests. Print the pytest output only when pytest reports an error."""
    import pytest
    recorder = Recorder(run)
    flags = ["-q", "-p", "no:cacheprovider", "--no-header", "-rN"] + ([] if run else ["--collect-only"])
    # No third-party plugin (pytest-randomly, xdist) may change which tests run or their order.
    os.environ["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        code = pytest.main([*flags, str(ROOT / "tests")], plugins=[recorder])
    if code not in (pytest.ExitCode.OK, pytest.ExitCode.TESTS_FAILED, pytest.ExitCode.NO_TESTS_COLLECTED):
        print(output.getvalue())
        sys.exit(f"pytest exit code {code}")
    return recorder


def page(rows: list[dict]) -> str:
    """The page: one table for each lexicon, and the rows that name no single lexicon of numtag last.

    Two branches add rows at the same time. So the page holds no total, and the order by input puts new rows apart,
    where the order by issue puts each one at the end of its table: git merges both.
    """
    lines = [HEAD]
    tables: dict[str, list[dict]] = {}
    for row in sorted(rows, key=lambda r: (r["input"], r["test"], r["issues"], r["expected"], r["actual"])):
        try:
            table = numtag.tagger.lexicon_name(row["lang"])
        except numtag.UnsupportedLanguageError:
            table = "other"
        tables.setdefault(table, []).append(row)
    for lang in sorted(tables, key=lambda name: (name == "other", name)):
        lines += [f"\n### {lang}\n", "| Issue | Language | Input | Expected | Actual | Test |",
                  "|---|---|---|---|---|---|"]
        for row in tables[lang]:
            links = ", ".join(f"[#{n}]({REPO}{n})" for n in row["issues"])
            lines.append(f"| {links} | {row['lang'] or '-'} | {cell(row['input'], None)} | {cell(row['expected'])} "
                         f"| {cell(row['actual'])} | {cell(row['test'])} |")
    return "\n".join(lines) + "\n" + FOOT


def bad_items(recorder: Recorder) -> list[str]:
    return [f"{nodeid}: " + ("not strict" if not strict else "names no issue")
            for nodeid, strict, reason in recorder.items if not strict or not ISSUE.search(reason)]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--check", action="store_true", help="change nothing; exit 1 when the page differs")
    parser.add_argument("--collect", action="store_true", help="run no test; list each xfail that is not strict or "
                                                                 "names no issue")
    args = parser.parse_args()
    recorder = collect(run=not args.collect)
    bad = bad_items(recorder) + [f"{nodeid}: passes" for nodeid in recorder.xpassed]
    if args.collect:
        for nodeid, _, _ in recorder.items:
            print(f"XFAIL {nodeid}")
    for line in bad:
        print(f"BAD {line}")
    print(f"{len(recorder.items)} xfail tests in, {len(recorder.rows)} rows out")
    if bad or args.collect:
        return int(bool(bad))
    text = page(recorder.rows)
    if args.check:
        if PAGE.read_text(encoding="utf-8") != text:
            print(f"STALE {PAGE.relative_to(ROOT)}")
            return 1
        return 0
    PAGE.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())

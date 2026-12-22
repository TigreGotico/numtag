"""Spell a fixed value set with ``spell`` and read each spelling back with ``tag_numbers``.

usage: python scripts/roundtrip.py [--check]

A spelling passes when the reader finds exactly one mention, the mention covers
the whole text, it has the same value and, for an ordinal, the ordinal kind. A value that ``spell``
refuses counts as "not written". A writer-only lexicon has no reader, so it has no round trip: the table marks
it "no reader". Writes benchmarks/roundtrip.json and the table of docs/round-trip.md. ``--check`` writes nothing and
exits 1 when a file differs.
"""
import json
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from numtag import (Kind, SpokenForm, UnsupportedLanguageError, capabilities, languages, spell, tag_numbers,  # noqa: E402
                    writer_languages)
from numtag.tagger import lexicon_name  # noqa: E402
from language_table import LEADERS  # noqa: E402

RESULT = ROOT / "benchmarks" / "roundtrip.json"
PAGE = ROOT / "docs" / "round-trip.md"
BEGIN, END = "<!-- roundtrip-table -->", "<!-- /roundtrip-table -->"
CATEGORIES = ("cardinal", "ordinal", "fraction", "decimal", "negative")
VALUES = {
    "cardinal": [str(n) for n in range(201)] + ["1000", "1001", "21000", str(10**6), str(10**9), str(10**12)],
    "ordinal": [str(n) for n in range(1, 32)] + ["100", "1000", "1001"],
    "fraction": [f"{n}/{d}" for n in (1, 3) for d in [*range(2, 41), 100, 1000]],
    "decimal": ["0.5", "3.14", "2.05", "1.50"],
    "negative": ["-1", "-5", "-21", "-100", "-3.5"],
}


# Hebrew Wikipedia «שמות מספרים»: from 11 on the ordinal is the cardinal with the article, so the reader reads a cardinal there.
CARDINAL_ORDINALS_ABOVE = {"he": 10}


def written(lang: str, category: str) -> bool:
    """Whether the lexicon has a writer for the category at all."""
    caps = capabilities(lang)
    return {"ordinal": "ordinal" in caps["forms"], "fraction": caps["fraction"],
            "decimal": bool(caps["decimals"])}.get(category, True)


def measure(lang: str, category: str) -> dict:
    cell = {"spellings": 0, "failures": 0, "not_written": 0, "examples": []}
    if not written(lang, category):
        cell["not_written"] = len(VALUES[category])
        return cell
    form = SpokenForm.ORDINAL if category == "ordinal" else SpokenForm.CARDINAL
    for value in VALUES[category]:
        try:
            spellings = spell(value, lang, form=form)
        except (UnsupportedLanguageError, ValueError):
            cell["not_written"] += 1
            continue
        for spelling in spellings:
            cell["spellings"] += 1
            mentions = tag_numbers(spelling.text, lang)
            if (len(mentions) == 1 and mentions[0].char_span == (0, len(spelling.text))
                    and Fraction(mentions[0].value) == Fraction(value)
                    and (category != "ordinal" or mentions[0].kind == (
                        Kind.CARDINAL if int(value) > CARDINAL_ORDINALS_ABOVE.get(lang, 10 ** 30) else Kind.ORDINAL))):
                continue
            cell["failures"] += 1
            if len(cell["examples"]) < 3:
                cell["examples"].append({"value": value, "text": spelling.text,
                                         "read": [f"{m.kind.value} {m.value}" for m in mentions]})
    return cell


def read_back() -> list[str]:
    """The writer languages that the reader reads: every writer but the writer-only lexicons."""
    return [lang for lang in writer_languages() if lang in languages()]


def run() -> dict:
    return {lang: {category: measure(lang, category) for category in CATEGORIES} for lang in read_back()}


def table(result: dict) -> str:
    """The Markdown table: leader languages first, then the others in code order."""
    rows, done = [], set()
    for tag in LEADERS:
        try:
            name = lexicon_name(tag)
        except UnsupportedLanguageError:
            name = None
        if name in done:
            continue
        if name not in result:
            rows.append(f"| {tag} | no writer | | | | |")
            continue
        rows.append(cells(name, result[name]))
        done.add(name)
    rows += [cells(lang, result[lang]) if lang in result else f"| {lang} | no reader | | | | |"
             for lang in writer_languages() if lang not in done]
    head = "| Language | " + " | ".join(c.capitalize() for c in CATEGORIES) + " |\n|---" + "|---" * len(CATEGORIES) + "|\n"
    return head + "\n".join(rows) + "\n"


def cells(lang: str, lang_cells: dict) -> str:
    parts = []
    for category in CATEGORIES:
        cell = lang_cells[category]
        text = f"{cell['spellings'] - cell['failures']}/{cell['spellings']}" if cell["spellings"] else "none"
        parts.append(text + (f" ({cell['not_written']} not written)" if cell["not_written"] else ""))
    return f"| {lang} | " + " | ".join(parts) + " |"


def page(result: dict) -> str:
    text = PAGE.read_text(encoding="utf-8")
    start, end = text.index(BEGIN) + len(BEGIN), text.index(END)
    return text[:start] + "\n" + table(result) + text[end:]


def main() -> int:
    result = run()
    dumped = json.dumps(result, indent=1, sort_keys=True, ensure_ascii=False) + "\n"
    every_cell = [cell for lang_cells in result.values() for cell in lang_cells.values()]
    spellings, failures = sum(c["spellings"] for c in every_cell), sum(c["failures"] for c in every_cell)
    print(f"languages in {len(read_back())}, out {len(result)}; spellings {spellings}, failures {failures}")
    if "--check" in sys.argv:
        stale = [p for p, fresh in ((RESULT, dumped), (PAGE, page(result))) if p.read_text(encoding="utf-8") != fresh]
        for path in stale:
            print(f"{path.relative_to(ROOT)} differs: run python scripts/roundtrip.py")
        return int(bool(stale))
    RESULT.write_text(dumped, encoding="utf-8")
    PAGE.write_text(page(result), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())

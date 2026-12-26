"""Write benchmarks/writers_summary.json: how often the writers agree with ovos-number-parser, per language.

usage: python scripts/writers_summary.py [--check] [--allow-fewer LANG ...]

Each row of the writer golden file is one call. ``n`` counts the rows of a language. A row
agrees when its stored ovos-number-parser output, casefolded, equals a spelling that ``spell``
gives, casefolded. It agrees first when that spelling is the first one. Some stored outputs
are integers, where the call returned its argument; they compare as their digit strings. A row
with a stored error, or whose ``spell`` call raises, agrees with nothing. ``--check`` writes nothing and exits
1 when the file differs from a fresh count. A language with fewer rows than the file has stops the script, unless
``--allow-fewer`` names it.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "scripts")]
import golden_writers as gw  # noqa: E402
from row_counts import refuse_fewer  # noqa: E402

OUT = ROOT / "benchmarks" / "writers_summary.json"


def rows_by_lang() -> list[dict]:
    counts: dict[str, dict] = {}
    for row in gw.stored():
        count = counts.setdefault(row["lang"], {"lang": row["lang"], "n": 0, "agree": 0, "first_form_agree": 0})
        count["n"] += 1
        if "out" not in row:
            continue
        try:
            spelled = [text.casefold() for text in gw.spellings(row)]
        except Exception:
            continue
        expected = str(row["out"]).casefold()
        count["agree"] += expected in spelled
        count["first_form_agree"] += spelled[:1] == [expected]
    return [counts[lang] for lang in sorted(counts)]


def document() -> str:
    source = gw.GOLDEN
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    summary = {"harness": "scripts/writers_summary.py", "source": str(source.relative_to(ROOT)),
               "source_sha256": digest, "rows": rows_by_lang()}
    return json.dumps(summary, indent=1, ensure_ascii=False) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--check", action="store_true", help="change nothing; exit 1 when the file differs")
    parser.add_argument("--allow-fewer", nargs="+", metavar="LANG", default=[], help="languages that may lose rows")
    args = parser.parse_args()
    text = document()
    rows = json.loads(text)["rows"]
    print(f"{sum(row['n'] for row in rows)} golden rows in, {len(rows)} languages out")
    if args.check:
        current = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
        if current != text:
            print(f"STALE {OUT.relative_to(ROOT)}")
            return 1
        print(f"{OUT.relative_to(ROOT)} is current")
        return 0
    stored = json.loads(OUT.read_text(encoding="utf-8"))["rows"]
    refuse_fewer({row["lang"]: row["n"] for row in stored}, {row["lang"]: row["n"] for row in rows}, args.allow_fewer)
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

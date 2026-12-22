"""Store what ovos-number-parser says for the RBNF writer languages in the writer golden file.

usage: python scripts/onp_rbnf_rows.py LANG ...

Run it in a venv with ovos-number-parser, which is no dependency of numtag. For each LANG, the rows of the language in
tests/golden/onp-writers.jsonl.gz become one ``pronounce_number`` call and, where ovos-number-parser has an ordinal of
1, one ``pronounce_ordinal`` call for each number of NUMBERS: 0 to 1000 and 300 seeded numbers from 1001 to 10^12.
A row holds the words or the name of the exception. The rows of the other languages stay as they are.
"""
import gzip
import json
import random
import sys
from pathlib import Path

from ovos_number_parser import pronounce_number, pronounce_ordinal

GOLDEN = Path(__file__).resolve().parents[1] / "tests" / "golden" / "onp-writers.jsonl.gz"


def numbers() -> list[int]:
    """0 to 1000, then 300 numbers: a seeded digit count from 4 to 13, then a seeded number of that many digits."""
    rng = random.Random(1215)
    seeded = []
    while len(seeded) < 300:
        digits = rng.randint(4, 13)
        number = rng.randrange(10 ** (digits - 1), 10 ** digits) if digits < 13 else 10 ** 12
        if number not in seeded:
            seeded.append(number)
    return list(range(1001)) + seeded


NUMBERS = numbers()


def call(fn, number: int, lang: str) -> dict:
    try:
        return {"out": fn(number, lang)}
    except Exception as error:
        return {"err": type(error).__name__}


def rows(lang: str) -> list[dict]:
    found = [{"lang": lang, "fn": "number", "arg": n, **call(pronounce_number, n, lang)} for n in NUMBERS]
    if "out" in call(pronounce_ordinal, 1, lang):
        found += [{"lang": lang, "fn": "ordinal", "arg": n, **call(pronounce_ordinal, n, lang)} for n in NUMBERS]
    return found


def main() -> None:
    langs = sys.argv[1:]
    with gzip.open(GOLDEN, "rt", encoding="utf-8") as file:
        kept = [line for line in file if json.loads(line)["lang"] not in langs]
    new = [json.dumps(row, ensure_ascii=False) + "\n" for lang in langs for row in rows(lang)]
    with gzip.GzipFile(GOLDEN, "wb", mtime=0) as file:
        file.write("".join(kept + new).encode("utf-8"))
    print(f"{len(kept)} rows kept, {len(new)} rows of {len(langs)} languages in, {len(kept) + len(new)} rows out")


if __name__ == "__main__":
    main()

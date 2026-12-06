"""Time ``spell`` per number and write benchmarks/perf.json, or check it.

usage: python scripts/perf.py [--check]

Each figure is the median of 5 runs over 2,000 seeded whole numbers from 0 to
10**7, in microseconds per number, for the default call and for ``first=True``.
``--check`` writes nothing. It fails when a figure is above 3 times the stored
figure: timings vary between machines, so the budget catches only a large slowdown.
"""
import json
import random
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from numtag import spell  # noqa: E402

PATH = ROOT / "benchmarks" / "perf.json"
LANGS = ("ar", "en", "pt-PT", "de", "hi", "bn", "ru")
BUDGET = 3


def per_number(lang: str, numbers: list[str], first: bool) -> float:
    runs = []
    for _ in range(5):
        start = time.perf_counter()
        for number in numbers:
            spell(number, lang, first=first)
        runs.append((time.perf_counter() - start) / len(numbers) * 1e6)
    return round(statistics.median(runs), 1)


def measure() -> dict:
    rng = random.Random(7)
    numbers = [str(rng.randint(0, 10**7)) for _ in range(2000)]
    for lang in LANGS:
        spell("1", lang)
    return {lang: {"default_us": per_number(lang, numbers, False), "first_us": per_number(lang, numbers, True)}
            for lang in LANGS}


def main() -> int:
    figures = measure()
    if "--check" not in sys.argv:
        PATH.write_text(json.dumps(figures, indent=2) + "\n", encoding="utf-8")
        print(f"wrote {PATH.relative_to(ROOT)}: {len(figures)} languages")
        return 0
    stored = json.loads(PATH.read_text(encoding="utf-8"))
    slow = [f"{lang} {key}: {value} us, stored {stored[lang][key]} us"
            for lang, row in figures.items() for key, value in row.items() if value > BUDGET * stored[lang][key]]
    print("\n".join(slow) or f"{len(figures)} languages within {BUDGET}x of {PATH.relative_to(ROOT)}")
    return 1 if slow else 0


if __name__ == "__main__":
    sys.exit(main())

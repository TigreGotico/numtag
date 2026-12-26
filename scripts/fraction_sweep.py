"""Count the fractions that ``spell`` writes and ``tag_numbers`` does not read back, by language and by cause.

usage: python scripts/fraction_sweep.py [LANG ...]

It spells each count of COUNTS over each denominator from 2 to 20, with every variant, and prints a markdown table.
A cell holds two counts: the spellings that read as one wrong number / those that read as several numbers or none.
A second table counts the mixed numbers ("öt és ezer harmad" is 5 + 1000/3) of each language that joins a count of
zero or of thousands to a part word.
"""
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from numtag import Kind, capabilities, spell, tag_numbers, writer_languages  # noqa: E402
from numtag.lexicon import load  # noqa: E402
from numtag.tagger import lexicon_name  # noqa: E402
from numtag.tokenize import tokenize  # noqa: E402

COUNTS = (1, 2, 3, 7, 11, 13, 20, 21, 34, 60, 99, 100, 101, 110, 125, 342, 700, 999, 1000, 1001, 1002, 1100, 2003, 2300,
          5000, 12000, 12013, 21000, 120700, 810842, 920700, 1000000, 2000001)
WHOLES = (*range(1, 21), 100)
MIXED_COUNTS = (0, 1000, 1002, 2000)
CAUSES = ("parts first", "ordinal", "million", "joiner", "thousand", "other")


def cause(text: str, count: int, parts: int, mentions: list, lexicon) -> str:
    if [m.value for m in mentions] == [str(parts), str(count)]:
        return "parts first"
    if any(m.kind is Kind.ORDINAL for m in mentions):
        return "ordinal"
    if count >= 10**6:
        return "million"
    if any(token.norm in lexicon.joiners for token in tokenize(text, lexicon)):
        return "joiner"
    return "thousand" if count >= 1000 else "other"


def sweep(lang: str) -> tuple[int, Counter]:
    """The number of spellings, and the failures by (cause, whether one wrong number came out)."""
    lexicon, spellings, failed = load(lexicon_name(lang)), 0, Counter()
    for parts in range(2, 21):
        for count in COUNTS:
            try:
                written = spell(f"{count}/{parts}", lang)
            except ValueError:
                continue
            for text in (s.text for s in written):
                spellings += 1
                mentions = tag_numbers(text, lang)
                value = Fraction(count, parts)
                # some languages give the value of a fraction as a rounded decimal
                if len(mentions) != 1 or mentions[0].text != text \
                        or abs(Fraction(mentions[0].value) - value) > value / 10**9:
                    failed[cause(text, count, parts, mentions, lexicon), len(mentions) == 1] += 1
    return spellings, failed


def mixed_numbers(lang: str) -> list[tuple[str, Fraction]]:
    """The text and the value of each whole number, joiner and count of zero or of thousands before a part word."""
    joiner, thousands = min(load(lexicon_name(lang)).joiners), spell(2000, lang)[0].text
    found = []
    for parts in range(3, 21):
        try:
            part_word = spell(f"2000/{parts}", lang)[0].text.removeprefix(thousands + " ")
        except ValueError:
            continue
        for count in MIXED_COUNTS:
            fraction = spell(f"{count}/{parts}", lang)[0].text if count else f"{spell(0, lang)[0].text} {part_word}"
            if joiner in fraction.split():  # nb "to og tusen og to tredeler" is also 2 and 1000 2/3
                continue
            found += [(f"{spell(whole, lang)[0].text} {joiner} {fraction}", whole + Fraction(count, parts))
                      for whole in WHOLES]
    return found


def print_mixed(langs: list[str]) -> None:
    print("\n| Language | Mixed numbers | One wrong number | Split or unread |")
    print("|---|---|---|---|")
    for lang in langs:
        if load(lexicon_name(lang)).whole_count_before_part:
            rows, failed = mixed_numbers(lang), Counter()
            for text, value in rows:
                mentions = tag_numbers(text, lang)
                if [Fraction(m.value) for m in mentions] != [value]:
                    failed[len(mentions) == 1] += 1
            print("|", lang, "|", len(rows), "|", failed[True], "|", failed[False], "|")


def main() -> None:
    langs = sys.argv[1:] or [lang for lang in writer_languages() if capabilities(lang)["reader"]]
    rows = [(lang, *sweep(lang)) for lang in langs]
    rows.sort(key=lambda row: (-sum(n for (_, one), n in row[2].items() if one), row[0]))
    print("| Language | Spellings | One wrong number | Split or unread |", " | ".join(CAUSES), "|")
    print("|---" * (4 + len(CAUSES)) + "|")
    total = Counter()
    for lang, spellings, failed in rows + [("All", sum(row[1] for row in rows), total)]:
        if failed is not total:
            total.update(failed)
        if failed:
            wrong = sum(n for (_, one), n in failed.items() if one)
            cells = [f"{failed[name, True]} / {failed[name, False]}" if failed[name, True] + failed[name, False] else ""
                     for name in CAUSES]
            print("|", lang, "|", spellings, "|", wrong, "|", failed.total() - wrong, "|", " | ".join(cells), "|")
    print_mixed(langs)
    print(f"\n{len(langs)} languages in, {len(rows)} out", file=sys.stderr)


if __name__ == "__main__":
    main()

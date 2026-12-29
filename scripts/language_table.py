"""Write docs/languages/index.md, the support table, from the lexicons and benchmarks/results.json.

usage: python scripts/language_table.py [--measure [--allow-fewer LANG ...]] [--check]
--measure  runs tag_numbers over tests/gold/*.jsonl and writes benchmarks/results.json. A gold set with fewer rows than
           the file has stops the script, unless --allow-fewer names its language.
--check    compares the files with what the script writes and changes nothing.
A row scores as in tests/test_gold.py.
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from numtag import capabilities  # noqa: E402
from numtag.tagger import lexicon_of  # noqa: E402
from row_counts import refuse_fewer  # noqa: E402

LEXICONS = ROOT / "numtag" / "lexicon"
GOLD = ROOT / "tests" / "gold"
RESULTS = ROOT / "benchmarks" / "results.json"
PAGE = ROOT / "docs" / "languages" / "index.md"
LEADERS = ["pt-PT", "pt-BR", "es-CO", "fr-FR", "it-IT", "de-DE", "nl-NL", "da-DK", "kab", "hi-IN", "bn-IN", "mwr"]
FEW_ROWS = 100
ORDINAL_ROLES = {"ordinal", "ordinal_scale", "ordinal_suffix", "ordinal_prefix"}
FRACTION_ROLES = {"half", "denominator", "denominator_prefix", "ablative_denominator", "fraction", "rational"}
FRACTION_LISTS = ("denominator_first_particle", "fraction_over", "fraction_part")  # zh "三分之一", eu "zati"
#: The name of the language of each lexicon, in the spelling of the pages.
NAMES = {
    "acw": "Arabic (Hijazi)", "aeb": "Arabic (Tunisian)", "af": "Afrikaans", "afb": "Arabic (Gulf)", "am": "Amharic",
    "an": "Aragonese", "apc": "Arabic (Levantine)", "ar": "Arabic", "arq": "Arabic (Algerian)", "ars": "Arabic (Najdi)",
    "ary": "Arabic (Moroccan)", "arz": "Arabic (Egyptian)", "ast": "Asturian", "az": "Azerbaijani", "be": "Belarusian", "bg": "Bulgarian",
    "bn": "Bengali", "bs": "Bosnian", "ca": "Catalan", "ca-ES-valencia": "Catalan (Valencian)", "cs": "Czech", "cy": "Welsh", "da": "Danish",
    "de": "German", "de-CH": "German (Switzerland)", "de-LI": "German (Liechtenstein)", "el": "Greek", "en": "English",
    "en-US": "English (United States)", "eo": "Esperanto", "es": "Spanish", "et": "Estonian", "eu": "Basque", "fa": "Persian",
    "fi": "Finnish", "fil": "Filipino", "fr-BE": "French (Belgium)", "fr-CH": "French (Switzerland)", "fr-FR": "French",
    "fy": "West Frisian", "ga": "Irish", "gl": "Galician", "he": "Hebrew", "hi": "Hindi", "hr": "Croatian", "hu": "Hungarian",
    "hy": "Armenian", "id": "Indonesian", "is": "Icelandic", "it": "Italian", "ja": "Japanese", "ka": "Georgian", "kab": "Kabyle", "kk": "Kazakh",
    "km": "Khmer", "ko": "Korean", "lb": "Luxembourgish", "lo": "Lao", "lt": "Lithuanian", "lv": "Latvian", "mk": "Macedonian", "ms": "Malay",
    "mt": "Maltese", "mwl": "Mirandese", "mwr": "Marwari", "my": "Burmese", "nb": "Norwegian Bokmål", "ne": "Nepali",
    "nl": "Dutch", "nn": "Norwegian Nynorsk", "oc": "Occitan", "pl": "Polish", "pt-BR": "Portuguese (Brazil)",
    "pt-PT": "Portuguese (Portugal)", "ro": "Romanian", "ru": "Russian", "sk": "Slovak", "sl": "Slovene", "sq": "Albanian",
    "sr": "Serbian", "sr-Latn": "Serbian (Latin script)", "sv": "Swedish", "sw": "Swahili", "ta": "Tamil", "th": "Thai", "tr": "Turkish",
    "uk": "Ukrainian", "vi": "Vietnamese", "zh": "Chinese"}

HEADER = """# Supported languages

<!-- agent-hint
covers: Per lexicon, what numtag reads and writes, and its score on the gold corpus.
source: numtag/lexicon/*.json, benchmarks/results.json
generated: yes, by scripts/language_table.py; do not edit by hand
verify: python scripts/language_table.py --check
see: ../adding-a-language.md, ../benchmarks.md
-->

Each row is one lexicon in `numtag/lexicon/`. The columns answer these questions:

- **Reads**: which numbers in words does `tag_numbers` find? Every reader also reads digits. "no reader" marks a [writer-only lexicon](../lexicon-format.md#writer-only-lexicons).
- **Writes**: which numbers does `spell` write in words?
- **Scale**: does a word such as "billion" have its long value or its short value by default ([number-scale.md](../number-scale.md))? A dash means that the reader has no word whose value depends on the scale.
- **Own digits**: does `tag_numbers` read the digits of the script of the language, without `native_digits=True`?
- **Vague words**: does `tag_vague_quantities` find amounts such as "several" ([vague-quantities.md](../vague-quantities.md))? "one" means one phrase only.
- **Gold rows right**: how many rows of `tests/gold/<tag>.jsonl` does numtag read right? A dash means that the language has no gold file. The rows are the tests of the project, so [benchmarks.md](../benchmarks.md) has the evidence from outside.

![{coverage_alt}](../img/coverage.png)

`img/plot_coverage.py` makes this figure from the lexicons.

![{share_alt}](../img/share.png)

`img/plot_share.py` makes this figure from `benchmarks/results.json`.

The leader languages are the languages that a native speaker of the project reviews. They come first, each named by its full tag and the lexicon that the tag reads. The other languages follow in the order of their tags.

| Language | Tag | Reads | Writes | Scale | Own digits | Vague words | Gold rows right | Page |
|---|---|---|---|---|---|---|---|---|
"""


def lexicon_data(lang: str) -> tuple[list[dict], dict, dict]:
    """The entries, the word lists and the settings of a lexicon file, with those of the file it extends."""
    data = json.loads((LEXICONS / f"{lang}.json").read_text(encoding="utf-8"))
    entries, words, settings = lexicon_data(data["extends"]) if "extends" in data else ([], {}, {})
    return (entries + data.get("entries", []), {**words, **data.get("words", {})}, {**settings, **data.get("settings", {})})


def facts(lang: str) -> dict:
    """What a lexicon reads and writes: the columns of the table and the rows of the coverage figure."""
    entries, words, settings = lexicon_data(lang)
    found, table = {entry["role"] for entry in entries}, capabilities(lang)
    reader = table["reader"]
    return {
        "reads cardinals": reader,
        "reads ordinals": bool(found & ORDINAL_ROLES or any(entry.get("ordinal") for entry in entries)),
        "reads fractions": bool(found & FRACTION_ROLES or any(words.get(name, {}).get("value") for name in FRACTION_LISTS)),
        "writes cardinals": "cardinal" in table["forms"],
        "writes ordinals": "ordinal" in table["forms"],
        "writes fractions": table["fraction"],
        "scale": settings["scale"]["value"] if any(entry.get("rank", 1) > 1 for entry in entries) else None,
        "own digits": reader and bool(lexicon_of(lang).script.digit_table),
        "vague words": len(lexicon_of(lang).vague_quantifiers) if reader else 0,
    }


def page_for(lang: str) -> str:
    base = lang.split("-")[0]
    for path in sorted(PAGE.parent.glob("*.md")):
        if path == PAGE:
            continue
        text = path.read_text(encoding="utf-8")
        if path.stem in (lang, base) or f"`{lang}`" in text or f"`{base}`" in text:
            return f"[{path.name}]({path.name})"
    return ""


def measure() -> dict:
    sys.path.insert(0, str(ROOT / "tests"))
    from test_gold import score_file
    results = {}
    for path in sorted(GOLD.glob("*.jsonl")):
        score = score_file(path)
        results[score.lang] = {"rows": score.rows, "rows_right": score.correct}
    return results


def render(results: dict) -> str:
    from numtag import UnsupportedLanguageError
    from numtag.tagger import lexicon_name
    langs = sorted(path.stem for path in LEXICONS.glob("*.json"))
    leaders = []
    for tag in LEADERS:
        try:
            leaders.append((tag, lexicon_name(tag)))
        except UnsupportedLanguageError:
            leaders.append((tag, None))
    order = leaders + [(lang, lang) for lang in langs if lang not in {lex for _, lex in leaders}]
    lines, notes = [], []
    for tag, lang in order:
        if lang is None:
            lines.append(f"| | `{tag}` | not supported | | | | | | |")
            continue
        fact, score = facts(lang), results.get(lang)
        reads, writes = (", ".join(kind for kind in ("cardinals", "ordinals", "fractions") if fact[f"{verb} {kind}"])
                         for verb in ("reads", "writes"))
        right = "-"
        if score:
            right = f"{score['rows_right']} of {score['rows']} ({100 * score['rows_right'] / score['rows']:.1f}%)"
            if score["rows"] < FEW_ROWS:
                notes.append(f"[^{lang}]: The score of `{lang}` rests on {score['rows']} rows.")
                right += f"[^{lang}]"
        lines.append("| " + " | ".join((
            NAMES[lang], f"`{tag}`" if lang == tag else f"`{tag}` (reads `{lang}`)", reads or "no reader", writes or "no writer",
            fact["scale"] or "-", "yes" if fact["own digits"] else "no",
            {0: "no", 1: "one"}.get(fact["vague words"], "yes"), right, page_for(lang) or "-")) + " |")
    footer = "\n\n" + "\n\n".join(notes) if notes else ""
    sys.path.insert(0, str(ROOT / "docs" / "img"))
    import plot_coverage
    import plot_share
    header = HEADER.replace("{coverage_alt}", plot_coverage.alt(plot_coverage.data())).replace("{share_alt}", plot_share.alt(plot_share.data()))
    return (header + "\n".join(lines) + footer + "\n\n---\n"
            "[← Known defects](../known-defects.md) · [Home](../index.md) · [Portuguese →](pt.md)\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--measure", action="store_true", help="count the gold rows again")
    parser.add_argument("--check", action="store_true", help="change nothing; exit 1 when a file differs")
    parser.add_argument("--allow-fewer", nargs="+", metavar="LANG", default=[], help="languages that may lose rows")
    args = parser.parse_args()
    outputs = {}
    results = json.loads(RESULTS.read_text(encoding="utf-8"))
    if args.measure:
        stored, results = results, measure()
        refuse_fewer({lang: row["rows"] for lang, row in stored.items()},
                     {lang: row["rows"] for lang, row in results.items()}, args.allow_fewer)
        outputs[RESULTS] = json.dumps(results, indent=1, sort_keys=True) + "\n"
    outputs[PAGE] = render(results)
    stale = [path for path, text in outputs.items()
             if not path.exists() or path.read_text(encoding="utf-8") != text]
    if args.check:
        for path in stale:
            print(f"{path.relative_to(ROOT)} differs from what scripts/language_table.py writes")
        return 1 if stale else 0
    for path, text in outputs.items():
        path.write_text(text, encoding="utf-8")
    print(f"{len(results)} gold sets in, {len(outputs)} files written")
    return 0


if __name__ == "__main__":
    sys.exit(main())

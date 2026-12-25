"""A tag reads the lexicon of its language or of a near macrolanguage, or the one in ``numtag/neighbours.json``."""
import json
from pathlib import Path
from string import ascii_lowercase

import pytest
from linguatag import macrolanguage_members

import numtag
from numtag import UnsupportedLanguageError, tagger
from numtag.lexicon import LEXICONS
from numtag.tagger import lexicon_name

READS = {
    # regions and scripts of one language
    "de-AT": "de", "de-LU": "de", "fr-LU": "fr-FR", "es-419": "es", "en-GB": "en", "pt-MZ": "pt-PT", "nn-NO": "nn",
    "sr-Latn-BA": "sr-Latn", "zh-Hant-TW": "zh",
    # codes that BCP 47 or CLDR replaces with the code of the lexicon
    "iw": "he", "in": "id", "mo": "ro", "tl": "fil", "no": "nb", "sh": "sr-Latn", "cnr": "sr-Latn",
    "deu": "de", "eng": "en", "fra": "fr-FR", "ron": "ro", "ekk": "et", "azj": "az", "pes": "fa",
    # Arabic lects with no lexicon
    "arb": "ar", "acm": "ar", "apd": "ar", "shu": "ar", "ayn": "ar",
    # members of the macrolanguage mwr
    "rwr": "mwr", "dhd": "mwr", "mtr": "mwr", "swv": "mwr", "wry": "mwr",
    # another language, listed in neighbours.json
    "bs": "hr", "bs-BA": "hr", "bos": "hr", "gsw": "de-CH", "gsw-CH": "de-CH", "gsw-FR": "de-CH", "zlm": "ms",
}
# linguatag puts lb at 8 from de. The members vro, dty and jak are at 10 from the macrolanguages et, ne and ms, and
# mve and acy do not write the script of the lexicon of mwr and ar.
REFUSED = ["lb", "ltz", "lb-LU", "lb_lu", "lb-DE", "vro", "vro-EE", "dty", "jak", "meo", "msi", "orn", "ors", "tmw",
           "zmi", "mve", "acy", "nds", "bar", "yue", "sgs", "scn", "vec", "nap", "lmo", "srd", "ext", "fro", "azb"]
# The members of a macrolanguage that read its lexicon. The other members have a lexicon of their own or are refused.
MEMBERS = {
    "ar": {"aao", "abh", "abv", "acm", "acq", "acx", "adf", "aec", "apd", "arb", "auz", "avl", "ayh", "ayl", "ayn",
           "ayp", "bbz", "shu", "ssh"},
    "az": {"azj"}, "et": {"ekk"}, "fa": {"pes", "prs"}, "lv": {"lvs"}, "ms": {"zlm", "zsm"},
    "mwr": {"dhd", "mtr", "rwr", "swv", "wry"}, "ne": {"npi"}, "sq": {"als"}, "zh": {"cmn"},
}
CALLS = {
    "tag_numbers": lambda lang: numtag.tag_numbers("einundzwanzig", lang),
    "numbers_to_digits": lambda lang: numtag.numbers_to_digits("einundzwanzig", lang),
    "tag_vague_quantities": lambda lang: numtag.tag_vague_quantities("ein paar Tage", lang),
    "tag_digit_runs": lambda lang: numtag.tag_digit_runs("null eins", lang),
    "tag_mixed_measures": lambda lang: numtag.tag_mixed_measures("zwei Stunden und eine halbe", lang),
    "spell": lambda lang: numtag.spell("21", lang),
    "revision": numtag.revision,
}


@pytest.mark.parametrize(("tag", "lexicon"), READS.items())
def test_a_tag_reads_the_lexicon_of_its_language(tag, lexicon):
    assert lexicon_name(tag) == lexicon


@pytest.mark.parametrize("tag", REFUSED)
def test_a_language_with_no_lexicon_is_refused(tag):
    with pytest.raises(UnsupportedLanguageError, match="no lexicon for language"):
        lexicon_name(tag)


def test_no_two_letter_code_reads_another_language():
    found = {}
    for tag in (a + b for a in ascii_lowercase for b in ascii_lowercase):
        try:
            name = lexicon_name(tag)
        except UnsupportedLanguageError:
            continue
        if name.partition("-")[0] != tag:
            found[tag] = name
    assert found == {tag: READS[tag] for tag in ("bs", "in", "iw", "mo", "no", "sh", "tl")}


def test_only_the_near_members_of_a_macrolanguage_read_its_lexicon():
    found = {}
    for language in {name.partition("-")[0] for name in LEXICONS}:
        for member in macrolanguage_members(language):
            try:
                name = lexicon_name(member)
            except UnsupportedLanguageError:
                continue
            if name.partition("-")[0] == language:
                found.setdefault(language, set()).add(member)
    assert found == {language: MEMBERS[language] for language in found}


@pytest.mark.parametrize("call", CALLS)
def test_every_public_function_refuses_luxembourgish(call):
    with pytest.raises(UnsupportedLanguageError, match="no lexicon for language 'lb'"):
        CALLS[call]("lb")


def test_capabilities_of_luxembourgish_are_empty():
    assert numtag.capabilities("lb") == {**numtag.capabilities("xx"), "lang": "lb"}


def test_latgalian_does_not_read_a_latvian_lexicon(monkeypatch):
    monkeypatch.setattr(tagger, "LEXICONS", tuple(sorted({*LEXICONS, "lv"})))
    find = lexicon_name.__wrapped__
    assert find("lv-LV") == "lv"
    with pytest.raises(UnsupportedLanguageError):
        find("ltg")


def test_each_neighbour_has_a_source_and_no_lexicon_of_its_own():
    neighbours = json.loads((Path(numtag.__file__).parent / "neighbours.json").read_text(encoding="utf-8"))
    for tag, row in neighbours.items():
        assert row["source"] and row["lexicon"] in LEXICONS
        assert tag not in {name.partition("-")[0] for name in LEXICONS}

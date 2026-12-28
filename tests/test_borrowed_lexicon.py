"""A tag reads the lexicon of its language or of a near macrolanguage, or the one in ``numtag/neighbours.json``."""
import json
from pathlib import Path
from string import ascii_lowercase

import pytest
from linguatag import macrolanguage_members

import numtag
from numtag import UnsupportedLanguageError
from numtag.lexicon import LEXICONS
from numtag.tagger import lexicon_name

READS = {
    # regions and scripts of one language
    "de-AT": "de", "de-LU": "de", "fr-LU": "fr-FR", "es-419": "es", "en-GB": "en", "pt-MZ": "pt-PT", "nn-NO": "nn",
    "sr-Latn-BA": "sr-Latn", "zh-Hant-TW": "zh",
    "cy": "cy", "cy-GB": "cy", "cym": "cy", "ko": "ko", "ko-KR": "ko", "ko-KP": "ko", "kor": "ko", "vi": "vi",
    "vi-VN": "vi", "vie": "vi", "ga-IE": "ga", "sw-KE": "sw", "sw-TZ": "sw",
    "be-BY": "be", "bel": "be", "is-IS": "is", "isl": "is", "mk-MK": "mk", "mkd": "mk", "ta-IN": "ta", "ta-LK": "ta", "tam": "ta",
    "lb": "lb", "ltz": "lb", "lb-LU": "lb", "lb_lu": "lb", "lb-DE": "lb",
    # codes that BCP 47 or CLDR replaces with the code of the lexicon
    "iw": "he", "in": "id", "mo": "ro", "tl": "fil", "no": "nb", "sh": "sr-Latn", "cnr": "sr-Latn",
    "deu": "de", "eng": "en", "fra": "fr-FR", "ron": "ro", "ekk": "et", "azj": "az", "pes": "fa", "lvs": "lv",
    # Arabic lects with no lexicon
    "arb": "ar", "acm": "ar", "apd": "ar", "shu": "ar", "ayn": "ar",
    # members of the macrolanguage mwr
    "rwr": "mwr", "dhd": "mwr", "mtr": "mwr", "swv": "mwr", "wry": "mwr",
    # another language, listed in neighbours.json
    "bs": "hr", "bs-BA": "hr", "bos": "hr", "gsw": "de-CH", "gsw-CH": "de-CH", "gsw-FR": "de-CH", "zlm": "ms",
}
# The members vro, dty, ltg and jak are at 10 from the macrolanguages et, ne, lv
# and ms, and mve and acy do not write the script of the lexicon of mwr and ar.
REFUSED = ["vro", "vro-EE", "dty", "ltg", "jak", "meo", "msi", "orn", "ors",
           "tmw", "zmi", "mve", "acy", "nds", "bar", "yue", "sgs", "scn", "vec", "nap", "lmo", "srd", "ext", "fro",
           "azb"]
# The members of a macrolanguage that read its lexicon. The other members have a lexicon of their own or are refused.
MEMBERS = {
    "ar": {"aao", "abh", "abv", "acm", "acq", "acx", "adf", "aec", "apd", "arb", "auz", "avl", "ayh", "ayl", "ayn",
           "ayp", "bbz", "shu", "ssh"},
    "az": {"azj"}, "et": {"ekk"}, "fa": {"pes", "prs"}, "lv": {"lvs"}, "ms": {"zlm", "zsm"},
    "mwr": {"dhd", "mtr", "rwr", "swv", "wry"}, "ne": {"npi"}, "sq": {"als"}, "sw": {"swc", "swh"}, "zh": {"cmn"},
}
CALLS = {
    "tag_numbers": lambda lang: numtag.tag_numbers("kakskümmend üks", lang),
    "numbers_to_digits": lambda lang: numtag.numbers_to_digits("kakskümmend üks", lang),
    "tag_vague_quantities": lambda lang: numtag.tag_vague_quantities("mõni päev", lang),
    "tag_digit_runs": lambda lang: numtag.tag_digit_runs("null üks", lang),
    "tag_mixed_measures": lambda lang: numtag.tag_mixed_measures("kaks tundi ja pool", lang),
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
    assert found == MEMBERS


@pytest.mark.parametrize("call", CALLS)
def test_every_public_function_refuses_voro(call):
    with pytest.raises(UnsupportedLanguageError, match="no lexicon for language 'vro'"):
        CALLS[call]("vro")


def test_capabilities_of_voro_are_empty():
    assert numtag.capabilities("vro") == {**numtag.capabilities("xx"), "lang": "vro"}


def test_each_neighbour_has_a_source_and_no_lexicon_of_its_own():
    neighbours = json.loads((Path(numtag.__file__).parent / "neighbours.json").read_text(encoding="utf-8"))
    for tag, row in neighbours.items():
        assert row["source"] and row["lexicon"] in LEXICONS
        assert tag not in {name.partition("-")[0] for name in LEXICONS}

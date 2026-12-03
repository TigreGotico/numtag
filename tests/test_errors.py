import json
from pathlib import Path

import pytest

import numtag
from numtag import UnsupportedLanguageError, writer, tag_numbers
from numtag.lexicon import load

LEXICONS = Path(numtag.__file__).parent / "lexicon"
# Chinese 〇 and 零 are also the digit 0, so after a number each reads as its own 0.
CHINESE_ZERO_WORDS = {"〇", "零"}


def test_a_language_with_no_lexicon_raises_unsupported_language_error():
    with pytest.raises(UnsupportedLanguageError, match="no lexicon for language 'ko'"):
        tag_numbers("나는 책 두 권이 있다", "ko")


def test_unsupported_language_error_is_a_value_error():
    with pytest.raises(ValueError):
        tag_numbers("two", "ko")


def test_a_bad_scale_is_no_unsupported_language():
    with pytest.raises(ValueError) as raised:
        tag_numbers("one", "en", scale="medium")
    assert not isinstance(raised.value, UnsupportedLanguageError)


def test_the_package_exports_the_error():
    assert "UnsupportedLanguageError" in numtag.__all__


def _three(lexicon):
    """The plainest word for 3, or the digit where no word stands alone."""
    words = [word for word, entries in lexicon.readings.items()
             if any(e.role == "unit" and e.value == "3" and not (e.ambiguous or e.bound or e.part or e.final)
                    for e in entries)]
    return min(words, key=len) if words else "3"


@pytest.mark.parametrize("lang", sorted(path.stem for path in LEXICONS.glob("*.json")))
def test_a_joiner_or_a_marker_word_at_the_edge_of_the_text(lang):
    # nothing follows the joiner or the marker: the number before it stays
    # a number of its own ("Ich habe drei und")
    lexicon = load(lang)
    three = _three(lexicon)
    for word in sorted(lexicon.joiners | lexicon.decimal_markers):
        values = [m.value for m in tag_numbers(f"{three} {word}", lang)]
        assert values == (["3", "0"] if word in CHINESE_ZERO_WORDS else ["3"]), word
    for marker in sorted(lexicon.decimal_markers):
        assert tag_numbers(marker, lang) == []
        assert [(m.text, m.value) for m in tag_numbers(f"{marker} {three}", lang)] == [(three, "3")]


# (language, digits of the largest value its scale words name): hand-typed from the first value past it.
WRITER_MAXIMA = [("eu", 24), ("en", 33), ("cs", 18), ("ru", 42), ("it", 30), ("id", 18), ("ms", 18), ("mwr", 14)]


@pytest.mark.parametrize(("lang", "figures"), WRITER_MAXIMA)
def test_a_whole_number_above_the_scale_words_raises_and_names_the_maximum(lang, figures):
    for above in ("1" + "0" * figures, "1" + "0" * (figures - 1) + "1", "1" * (figures + 36)):
        with pytest.raises(ValueError, match=f"{lang}: no words name a number above {'9' * figures}$"):
            numtag.spell(above, lang)


def test_a_maximum_of_the_scale_words_still_spells_in_full():
    assert numtag.spell("9" * 24, "eu")[0].text.startswith("bederatziehun eta laurogeita hemeretzi mila bederatziehun")
    assert numtag.spell("1" + "0" * 21, "eu")[0].text == "mila trilioi"


def test_scientific_notation_stays_available_on_request():
    assert numtag.spell("1" + "0" * 24, "eu", scientific=True)[0].text == "bat bider hamar ber hogeita lau"


def test_every_writer_maximum_reads_back_as_one_mention():
    checked = 0
    for path in sorted(LEXICONS.glob("*.json")):
        if not json.loads(path.read_text()).get("writer"):
            continue
        maximum = writer._writer(path.stem).spec(numtag.SpokenForm.CARDINAL, None)["maximum"]
        text = numtag.spell(maximum, path.stem)[0].text
        mentions = tag_numbers(text, path.stem)
        assert [str(m.value) for m in mentions] == [maximum], path.stem
        checked += 1
    assert checked == 38

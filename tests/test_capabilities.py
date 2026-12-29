"""The capability table agrees with what spell does, for each writer."""
import json
import unittest
from pathlib import Path

import pytest

import numtag
from numtag import (NoWriterError, UnsupportedFormError, UnsupportedLanguageError, capabilities, languages, spell,
                    tag_numbers, writer_languages)

# The writer-only lexicons: CLDR RBNF writers with no reader (scripts/writer_rbnf.py).
WRITER_ONLY = {"af", "am", "cy", "fil", "ga", "hy", "is", "ka", "kk", "km", "lo", "my", "ta", "th"}


def test_the_language_lists():
    assert "pt-PT" in languages() and "mt" in languages()
    assert "pt-PT" in writer_languages() and "mt" in writer_languages()
    assert set(writer_languages()) - set(languages()) == WRITER_ONLY
    assert list(languages()) == sorted(languages())


def test_a_writer_only_language_writes_and_reads_nothing():
    for lang in sorted(WRITER_ONLY):
        table = capabilities(lang)
        assert (table["lang"], table["reader"], table["writer"]) == (lang, False, True)
        with pytest.raises(UnsupportedLanguageError, match=f"no reader for language '{lang}'"):
            tag_numbers("1", lang)
    assert capabilities("pt-PT")["reader"] is True


class TestNoWriter(unittest.TestCase):
    def test_a_language_with_no_writer(self):
        # every reader has a writer, so the test drops the writer block of a copy of mt
        from test_writer import Variants
        data = json.loads((Path(numtag.__file__).parent / "lexicon" / "mt.json").read_text(encoding="utf-8"))
        del data["writer"]
        Variants(self).write("mt", data)
        assert capabilities("mt") == {"lang": "mt", "reader": True, "writer": False, "negative": False}
        with pytest.raises(NoWriterError):
            spell("1", "mt")


def test_the_second_call_reads_no_lexicon(monkeypatch):
    read, seen = numtag.lexicon._read, []
    monkeypatch.setattr(numtag.lexicon, "_read", lambda lang: seen.append(lang) or read(lang))
    numtag.writer._capabilities.cache_clear()
    first = capabilities("de")
    assert "de" in seen
    seen.clear()
    assert capabilities("de") == capabilities("de-AT") == first
    assert seen == []


def test_a_caller_that_changes_the_table_changes_its_own_copy():
    before = repr(capabilities("ar"))
    table = capabilities("ar")
    table["forms"]["cardinal"]["cases"].clear()
    table["forms"]["cardinal"]["maximum"] = "0"
    del table["forms"]["ordinal"], table["reader"]
    assert repr(capabilities("ar")) == before


def test_an_unknown_language_raises_each_time():
    for _ in range(3):
        assert capabilities("xx")["writer"] is False
        with pytest.raises(UnsupportedLanguageError):
            spell("1", "xx")
        with pytest.raises(UnsupportedLanguageError):
            tag_numbers("1", "xx")


def test_a_tag_resolves_to_its_lexicon():
    assert capabilities("pt")["lang"] == "pt-PT"
    assert capabilities("en-GB")["lang"] == "en"


def test_a_language_with_no_lexicon_has_the_empty_answer():
    assert capabilities("xx") == {"lang": "xx", "reader": False, "writer": False, "forms": {}, "fraction": False,
                                  "scientific": False, "scales": (), "decimals": (), "negative": False}


def test_hand_typed_rows():
    it = capabilities("it")
    assert it["writer"] and set(it["forms"]) == {"cardinal", "ordinal"}
    assert it["forms"]["cardinal"]["maximum"] == "9" * 30
    assert it["decimals"] == ("digits", "number")
    ar = capabilities("ar")
    assert set(ar["forms"]["cardinal"]["cases"]) == {"nominative", "genitive", "accusative"}
    assert ar["forms"]["cardinal"]["names"] == ("alif", "fuel", "joined", "yaa")
    assert ar["fraction"] is True
    eu = capabilities("eu")["forms"]["cardinal"]["cases"]
    assert "inessive-plural" in eu and eu["inessive-plural"] == (None,)
    assert capabilities("an")["forms"].keys() == {"cardinal"}
    assert capabilities("oc")["forms"].keys() == {"cardinal", "ordinal"} and capabilities("oc")["fraction"]
    assert capabilities("gl")["decimals"] == ("digits", "number", "fraction")
    assert "long" in capabilities("en")["scales"]
    assert capabilities("zh")["decimals"] == ()
    maximum = {lang: capabilities(lang)["forms"]["cardinal"]["maximum"] for lang in ("pt-BR", "pt-PT")}
    assert len(maximum["pt-BR"]) < len(maximum["pt-PT"])
    ru = capabilities("ru")["forms"]["cardinal"]["cases"]["genitive"]
    assert None not in ru and "feminine" in ru


def test_scientific_is_not_true_for_each_language():
    assert capabilities("it")["scientific"] is True
    assert capabilities("ja")["scientific"] is False


# The cells that a writer refuses until its reader gap is fixed: he writes no masculine ordinal 2 (#782).
REFUSED_CELLS = {("he", "ordinal", None), ("he", "ordinal", "masculine")}


@pytest.mark.xfail(strict=True, raises=UnsupportedFormError, reason="#782: the masculine ordinal 2 of he reads as the cardinal 2")
def test_the_refused_cells_spell():
    for lang, form, gender in sorted(REFUSED_CELLS, key=str):
        assert spell("2", lang, form=form, **({"gender": gender} if gender else {}))


@pytest.mark.parametrize("lang", writer_languages())
def test_each_cell_of_the_table_spells_and_each_missing_cell_raises(lang):
    table = capabilities(lang)
    for form in ("cardinal", "ordinal"):
        if form not in table["forms"]:
            with pytest.raises(UnsupportedFormError):
                spell("2", lang, form=form)
            continue
        spec = table["forms"][form]
        if (lang, form, None) not in REFUSED_CELLS:
            assert spell("2", lang, form=form)
        for gender in spec["genders"]:
            if (lang, form, gender) not in REFUSED_CELLS:
                assert spell("2", lang, form=form, gender=gender)
        for case, genders in spec["cases"].items():
            for gender in genders:
                assert spell("2", lang, form=form, case=case, gender=gender), (form, case, gender)
            if None not in genders:
                with pytest.raises(ValueError):
                    spell("2", lang, form=form, case=case)
        with pytest.raises(ValueError):
            spell("2", lang, form=form, case="no-such-case")
        assert spell(spec["maximum"], lang, form=form)
        with pytest.raises(ValueError):
            spell(str(int(spec["maximum"]) + 1), lang, form=form)
    if not table["fraction"]:
        with pytest.raises(UnsupportedFormError):
            spell("1/3", lang)
    if table["scientific"]:
        assert spell("1500", lang, scientific=True)
    else:
        with pytest.raises(UnsupportedFormError):
            spell("1500", lang, scientific=True)
    for mode in ("digits", "number", "fraction"):
        if mode in table["decimals"]:
            assert spell("0.25", lang, decimals=mode)
        else:
            with pytest.raises(ValueError):
                spell("0.25", lang, decimals=mode)

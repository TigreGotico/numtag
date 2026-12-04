"""The capability table agrees with what spell does, for each writer."""
import pytest

import numtag
from numtag import (NoWriterError, UnsupportedFormError, UnsupportedLanguageError, capabilities, languages, spell,
                    writer_languages)


def test_the_language_lists():
    assert "pt-PT" in languages() and "fi" in languages()
    assert "pt-PT" in writer_languages() and "fi" not in writer_languages()
    assert set(writer_languages()) < set(languages())
    assert list(languages()) == sorted(languages())


def test_a_language_with_no_writer():
    assert capabilities("fi") == {"lang": "fi", "writer": False}
    with pytest.raises(NoWriterError):
        spell("1", "fi")


def test_a_tag_resolves_to_its_lexicon():
    assert capabilities("pt")["lang"] == "pt-PT"
    assert capabilities("en-GB")["lang"] == "en"
    with pytest.raises(numtag.UnsupportedLanguageError):
        capabilities("xx")


def test_hand_typed_rows():
    it = capabilities("it")
    assert it["writer"] and set(it["forms"]) == {"cardinal", "ordinal"}
    assert it["forms"]["cardinal"]["maximum"] == "9" * 30
    assert it["decimals"] == ("digits", "number")
    ar = capabilities("ar")
    assert set(ar["forms"]["cardinal"]["cases"]) == {"nominative", "genitive", "accusative"}
    assert ar["forms"]["cardinal"]["names"] == ("alif", "joined")
    assert ar["fraction"] is False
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


@pytest.mark.parametrize("lang", writer_languages())
def test_each_cell_of_the_table_spells_and_each_missing_cell_raises(lang):
    table = capabilities(lang)
    for form in ("cardinal", "ordinal"):
        if form not in table["forms"]:
            with pytest.raises(UnsupportedFormError):
                spell("2", lang, form=form)
            continue
        spec = table["forms"][form]
        assert spell("2", lang, form=form)
        for gender in spec["genders"]:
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


def test_a_tag_with_no_lexicon_raises():
    with pytest.raises(UnsupportedLanguageError, match="no lexicon for language 'xx'"):
        capabilities("xx")

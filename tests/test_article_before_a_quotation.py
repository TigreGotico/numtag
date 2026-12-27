"""The article before its noun in quotation marks is the article: pt "um «site»" is no sure 1 (#1088)."""
import pytest

from numtag import Reason, tag_numbers


def read(text, lang):
    return [(m.text, m.value, m.confidence, m.reasons) for m in tag_numbers(text, lang)]


@pytest.mark.parametrize("lang, text, word", [
    ("pt", "Selecionamos um \"site\" neste pequeno chinês", "um"),
    ("pt", "um 'lambareirozinho' judeu", "um"),
    ("pt", "o reflexo de uma “preocupação moral”.", "uma"),
    ("fr", "ce qu'il appelle un « Sabbath d'Internet »", "un"),
    ("fr", "les exportations sont une « bonne » chose", "une"),
    ("fr", "un «vote-marathon»", "un"),
    ("de", "May will einen „klaren Bruch“ mit dem Gesetz", "einen"),
    ("de", "Man kann sie quasi eine \"fettarme\" Fabrik nennen", "eine"),
    ("de", "eine »Bank«", "eine"),
    ("it", "favorevole ad una “vigilanza” da parte del Consiglio", "una"),
    ("it", "è un ''moltiplicatore di rischio''", "un"),
    ("nl", "de betogers noemen de revolutie een 'crisis', geen goed begin", "een"),
    ("da", "for en 'kælling' og påpegede", "en"),
    ("tr", "bir \"gıda çölü\" gibi", "bir"),
    ("hi", "ऐप में मौजूद एक \"रंबल मैप\"", "एक"),
    ("sv", "det är en \"bubbla\"", "en"),
    ("ca", "és un “error” greu", "un"),
    ("eu", "«liburu» bat", "bat"),
])
def test_the_article_before_a_quoted_noun(lang, text, word):
    assert read(text, lang) == [(word, "1", 0.3, frozenset({Reason.ARTICLE}))]


@pytest.mark.parametrize("lang, text, word", [
    ("pt", "o número um \"segura\" a bola", "um"),  # a noun that names a number stands before it
    ("de", "Die Antwort ist \"eins\" oder nichts", "eins"),
    ("fr", "un pour cent \"officiel\"", "un"),
])
def test_a_number_beside_a_quotation_stays(lang, text, word):
    assert [(t, c) for t, _, c, _ in read(text, lang)] == [(word, 1.0)]


@pytest.mark.parametrize("lang, text, word, score", [
    ("en", "one \"small\" pizza", "one", 1.0), ("nl", "één \"kleine\" pizza", "één", 1.0),
    ("pt", "só um", "um", 1.0), ("de", "genau eins", "eins", 1.0), ("fr", "un « grand » café", "un", 0.3),
    ("fr", "un grand café", "un", 0.3), ("de", "ein „kleines“ Bier", "ein", 0.3), ("de", "ein kleines Bier", "ein", 0.3),
])
def test_the_quotation_marks_change_no_score(lang, text, word, score):
    """A word that is only the number keeps 1.0. An article gets the score that it has with no quotation marks."""
    assert [(t, v, c) for t, v, c, _ in read(text, lang)] == [(word, "1", score)]


def test_a_number_of_two_words_stays():
    assert read("trinta e um \"sites\"", "pt") == [("trinta e um", "31", 1.0, frozenset())]

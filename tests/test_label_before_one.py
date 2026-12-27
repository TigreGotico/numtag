"""The word for one after a noun that labels a thing by its number is the number ("capítulo um")."""
import pytest

from numtag import Reason, tag_numbers


@pytest.mark.parametrize("lang, text, one", [
    ("pt", "O capítulo um vai de 1949 a 1991", "um"),
    ("pt", "Nível um de treino activado.", "um"),
    ("pt-BR", "o capítulo um «O início»", "um"),
    ("pt", "Lição um: Os nossos funcionários", "um"),
    ("it", "i nemici numero uno dello stato", "uno"),
    ("it", "siamo passati sul capitolo uno troppo velocemente", "uno"),
    ("it", "Livello uno completato, passiamo", "uno"),
    ("it", "capitolo uno «L'inizio»", "uno"),
    ("fr", "le Chapitre Un commence vraiment", "Un"),
    ("fr", "chapitre un « Le début »", "un"),
    ("sv", "Efter kapitel ett hoppade man direkt", "ett"),
    ("sv", 'kapitel ett "Början"', "ett"),
])
def test_the_word_after_a_label_is_the_number(lang, text, one):
    mention = tag_numbers(text, lang)[0]
    assert (mention.text, mention.value, mention.confidence) == (one, "1", 1.0)


@pytest.mark.parametrize("lang, text, article", [
    ("pt", "publicou em sua primeira página um retrato", "um"),
    ("pt", "concedeu o episódio um certificado", "um"),
    ("pt", "um capítulo", "um"),
    ("it", "mette in scena un concerto", "un"),
    ("it", "dargli una lezione una volta", "una"),
    ("fr", "mettant en scène un rétablissement miraculeux", "un"),
    ("fr", "un chapitre de ce livre", "un"),
    ("sv", "vilken nivå en lag är skriven på", "en"),
])
def test_the_article_keeps_its_low_score(lang, text, article):
    mention = tag_numbers(text, lang)[-1]
    assert (mention.text, mention.confidence, mention.reasons) == (article, 0.3, {Reason.ARTICLE})

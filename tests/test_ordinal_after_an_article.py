"""it "un terzo mandato", nl "een vijfde termijn" and fr "un sixième album" are ordinals, no fractions (#1089)."""
import pytest

from numtag import Kind, tag_numbers


def read(text, lang):
    return [(m.text, m.value, m.kind) for m in tag_numbers(text, lang) if m.confidence >= 0.4]


@pytest.mark.parametrize("lang, text, word, value", [
    ("it", "Beveridge scrisse un terzo rapporto", "terzo", "3"),
    ("it", "la sua candidatura per un terzo mandato", "terzo", "3"),
    ("it", "strettamente correlato a un quarto punto: le prospettive", "quarto", "4"),
    ("it", "ha pubblicato un quinto album", "quinto", "5"),
    ("nl", "Er is nog een vierde oplossing die controversieel is", "vierde", "4"),
    ("nl", "haar nog een vijfde termijn zouden gunnen", "vijfde", "5"),
    ("nl", "behaalde hij in een derde plaats", "derde", "3"),
    ("fr", "le Qatar a ajouté un huitième chiffre à tous les numéros", "huitième", "8"),
    ("fr", "au studio pour enregistrer un sixième album.", "sixième", "6"),
])
def test_before_its_noun_the_word_is_the_ordinal(lang, text, word, value):
    assert read(text, lang) == [(word, value, Kind.ORDINAL)]


@pytest.mark.parametrize("lang, text, span, value", [
    ("it", "Più di un terzo delle ragazze", "un terzo", "1/3"), ("it", "un quinto della fornitura", "un quinto", "0.2"),
    ("it", "superano di un terzo tale bilancio di carbonio", "un terzo", "1/3"),
    ("it", "Ne ha speso un terzo.", "un terzo", "1/3"), ("it", "un terzo è già pronto", "un terzo", "1/3"),
    ("nl", "een vijfde van de biermarkt", "een vijfde", "0.2"), ("nl", "een achtste liter slagroom", "een achtste", "0.125"),
    ("nl", "een tiende seconde", "een tiende", "0.1"), ("nl", "een derde deel", "een derde", "1/3"),
    ("nl", "dat een derde werd bedreigd met uitsterven", "een derde", "1/3"),
    ("nl", "we dan een derde meer monden te voeden hebben", "een derde", "1/3"),
    ("nl", "een kwart eeuw", "een kwart", "0.25"), ("nl", "een half uur", "een half", "0.5"),
    ("fr", "un cinquième des dons", "un cinquième", "0.2"), ("fr", "un dixième", "un dixième", "0.1"),
    ("fr", "élus à un cinquième des sièges", "un cinquième", "0.2"),
    ("fr", "un tiers plus cher", "un tiers", "1/3"), ("fr", "un quart d'heure", "un quart", "0.25"),
])
def test_the_part_stays_a_fraction(lang, text, span, value):
    assert read(text, lang) == [(span, value, Kind.FRACTION)]

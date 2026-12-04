"""A number, a unit and a half or a quarter: synthetic rows. Expected values are typed by hand."""
import pytest

from numtag import MixedMeasure, tag_mixed_measures, tag_numbers

ROWS = [
    # text, lang, [(text of the measure, value, unit)]
    ("due centimetri e mezzo", "it", [("due centimetri e mezzo", "2.5", "centimetri")]),
    ("misura due centimetri e mezzo di diametro", "it", [("due centimetri e mezzo", "2.5", "centimetri")]),
    ("una bottiglia e mezza", "it", [("una bottiglia e mezza", "1.5", "bottiglia")]),
    ("due ore e un quarto", "it", [("due ore e un quarto", "2.25", "ore")]),
    ("due ore e tre quarti", "it", [("due ore e tre quarti", "2.75", "ore")]),
    ("due metri e un terzo", "it", [("due metri e un terzo", "7/3", "metri")]),
    ("venti tre millimetri e mezzo", "it", [("venti tre millimetri e mezzo", "23.5", "millimetri")]),
    ("dois metros e meio", "pt-PT", [("dois metros e meio", "2.5", "metros")]),
    ("dos metros y medio", "es", [("dos metros y medio", "2.5", "metros")]),
    ("deux mètres et demi", "fr-FR", [("deux mètres et demi", "2.5", "mètres")]),
    ("two meters and a half", "en", [("two meters and a half", "2.5", "meters")]),
    # the unit is not checked: a caller compares it with its own list
    ("due cani e mezzo litro", "it", [("due cani e mezzo", "2.5", "cani")]),
    # no measure
    ("due centimetri", "it", []),
    ("due e mezzo", "it", []),                               # tag_numbers reads this as one number already
    ("due centimetri, e mezzo", "it", []),                   # a comma ends it
    ("due centimetri di diametro e mezzo", "it", []),        # more than one word between
    ("due centimetri mezzo", "it", []),                      # no joiner
    ("due centimetri e cinque", "it", []),                   # the second number is no fraction
    ("tre virgola cinque centimetri e mezzo", "it", []),     # the first number is no whole number
    ("meno due gradi e mezzo", "it", []),                    # a negative whole is not joined
    ("il secondo piano e mezzo", "it", []),                  # an ordinal is no count
    ("due metri e otto quinti", "it", []),                   # 8/5 is not below one
    ("due metri o mezzo", "it", []),                         # «o» is no joiner
    ("due metri e poi mezzo", "it", []),                     # a word after the joiner
    ("due metri e zero virgola cinque", "it", []),           # a decimal is no fraction word
    ("due gradi e meno mezzo", "it", []),                    # a negative fraction
    ("two degrees and minus one twelfth", "en", []),
    ("dos grados y menos un doceavo", "es", []),
]


@pytest.mark.parametrize("text, lang, expected", ROWS)
def test_a_whole_number_a_unit_and_a_fraction_join(text, lang, expected):
    measures = tag_mixed_measures(text, lang)
    assert [(m.text, m.value, m.unit) for m in measures] == expected
    for measure in measures:
        assert text[slice(*measure.char_span)] == measure.text
        assert text[slice(*measure.unit_span)] == measure.unit


def test_a_measure_holds_the_two_mentions_it_joins():
    text = "misura due centimetri e mezzo"
    (measure,) = tag_mixed_measures(text, "it")
    assert isinstance(measure, MixedMeasure)
    assert measure.char_span == (7, 29) and measure.unit_span == (11, 21)
    assert measure.mentions == tuple(tag_numbers(text, "it"))
    assert [m.value for m in measure.mentions] == ["2", "0.5"]

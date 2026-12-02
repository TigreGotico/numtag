"""A whole number in units and a decimal fraction is one number.

Eduscol, fiche d'intervention CM2 (Papers: Languages/Romance/French/
eduscol_cm2_2026_fiche_nombres_dictes_decimaux.pdf), p. 4: "il ne dit pas
« deux virgule quinze », mais « deux unités et quinze centièmes »".
Xunta de Galicia, «Números racionais», unidade 8, sec. 1.1: "16,725 → dezaseis
unidades e setecentas vinte e cinco milésimas". The 0,x row is SILVER.
Expected values are typed by hand."""
import pytest

from numtag import tag_numbers


def values(text: str, lang: str) -> list[tuple[str, str]]:
    return [(m.text, str(m.value)) for m in tag_numbers(text, lang)]


@pytest.mark.parametrize("text, lang, expected", [
    # 2 + 15/100
    ("deux unités et quinze centièmes", "fr-FR", [("deux unités et quinze centièmes", "2.15")]),
    # SILVER: 0 + 5/10
    ("zéro unité et cinq dixièmes", "fr-FR", [("zéro unité et cinq dixièmes", "0.5")]),
    # 16 + 725/1000
    ("dezaseis unidades e setecentas vinte e cinco milésimas", "gl",
     [("dezaseis unidades e setecentas vinte e cinco milésimas", "16.725")]),
    # the whole number alone and the fraction alone read as before
    ("deux unités", "fr-FR", [("deux", "2")]),
    ("quinze centièmes", "fr-FR", [("quinze centièmes", "0.15")]),
    ("dezaseis unidades", "gl", [("dezaseis", "16")]),
    ("setecentas vinte e cinco milésimas", "gl", [("setecentas vinte e cinco milésimas", "0.725")]),
    # the unit word is no decimal marker: no noun, bare number or digit string joins it
    ("deux unités et quatre boîtes", "fr-FR", [("deux", "2"), ("quatre", "4")]),
    ("il reste trois unités quinze minutes", "fr-FR", [("trois", "3"), ("quinze", "15")]),
    ("dúas unidades e catro caixas", "gl", [("dúas", "2"), ("catro", "4")]),
    ("deux unités et quinze", "fr-FR", [("deux", "2"), ("quinze", "15")]),
    # cinquième is no power of ten
    ("trois unités et deux cinquièmes", "fr-FR", [("trois", "3"), ("deux cinquièmes", "0.4")]),
    # the decimal marker is unchanged
    ("deux virgule quinze", "fr-FR", [("deux virgule quinze", "2.15")]),
])
def test_units_and_decimal_fraction(text, lang, expected):
    assert values(text, lang) == expected

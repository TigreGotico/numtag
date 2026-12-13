"""Strict xfails for the French gold rows of TigreGotico/numtag-benchmark at
b01447864268edd519fc7d5a2fcc4af9a0809788 that fail on dev. Each row is typed from
the benchmark: text, span, value, surface, gender and case. A row passes when the
reader gives exactly one mention with the row's span, kind and value, and when the
writer's spellings of the value contain the surface (compared casefolded). A class
checks only the half that fails on dev: r reads, s speaks."""
from fractions import Fraction

import pytest
from numtag import SpokenForm, tag_numbers
from numtag.writer import spell

LANG = "fr"


def check(row):
    surface, value, kind, gender, case, text, span, halves = row
    if "r" in halves:
        mentions = tag_numbers(text, LANG)
        assert [(list(m.char_span), m.kind.value, Fraction(m.value)) for m in mentions] == [
            (span, kind, Fraction(value))
        ]
    if "s" in halves:
        form = SpokenForm.ORDINAL if kind == "ordinal" else SpokenForm.CARDINAL
        spellings = {x.text.casefold() for x in spell(value, LANG, form=form, gender=gender, case=case)}
        assert surface.casefold() in spellings


HYPHEN = [
    ('cent-trois', '103', 'cardinal', None, None,
     "Ma voisine fête aujourd'hui ses cent-trois ans.",
     [32, 42], 's'),
    ('cent-quatre-vingt-quatre', '184', 'cardinal', None, None,
     'La tortue du zoo aurait cent-quatre-vingt-quatre ans.',
     [24, 48], 's'),
    ('quatre-mille-deux-cent-quatre-vingt-dix-huit', '4298', 'cardinal', None, None,
     "Le total de la facture s'élève à quatre-mille-deux-cent-quatre-vingt-dix-huit euros.",
     [33, 77], 's'),
    ('vingt-et-un', '21', 'cardinal', 'masculine', None,
     "Elle a vingt-et-un ans et vient d'obtenir son diplôme.",
     [7, 18], 's'),
    ('quarante-et-un', '41', 'cardinal', 'masculine', None,
     'Le dossier concerne quarante-et-un candidats.',
     [20, 34], 's'),
    ('soixante-et-onze', '71', 'cardinal', None, None,
     'Le vieux chêne a soixante-et-onze ans.',
     [17, 33], 's'),
    ('cent-trente-cinq', '135', 'cardinal', None, None,
     'Le colis pèse cent-trente-cinq kilos.',
     [14, 30], 's'),
    ('deux-mille-huit-cent-vingt-quatre', '2824', 'cardinal', None, None,
     'Le stade peut accueillir deux-mille-huit-cent-vingt-quatre spectateurs.',
     [25, 58], 's'),
    ('vingt-et-un-mille-six-cent-deux', '21602', 'cardinal', None, None,
     'La ville compte vingt-et-un-mille-six-cent-deux habitants.',
     [16, 47], 's'),
    ('un-million-cent', '1000100', 'cardinal', 'masculine', None,
     "Le fonds s'élève à un-million-cent euros.",
     [19, 34], 's'),
    ('quatre-centième', '400', 'ordinal', None, None,
     'Nous fêtons le quatre-centième anniversaire de la ville.',
     [15, 30], 's'),
    ('trente-et-un-mille-huit-cent-vingt-deux', '31822', 'cardinal', None, None,
     'Il a compté trente-et-un-mille-huit-cent-vingt-deux pas.',
     [12, 51], 's'),
    ('deux-millions-sept-cent-mille', '2700000', 'cardinal', None, None,
     'La collection vaut deux-millions-sept-cent-mille euros.',
     [19, 48], 's'),
    ('cent-deuxième', '102', 'ordinal', None, None,
     'Elle a fini cent-deuxième de la course.',
     [12, 25], 's'),
    ('cent-deux', '102', 'cardinal', None, None,
     'Notre doyenne a cent-deux ans.',
     [16, 25], 's'),
    ('deux-cents', '200', 'cardinal', None, None,
     'Cette maison a deux-cents ans.',
     [15, 25], 's'),
    ('deux-cent-soixante-et-onze', '271', 'cardinal', None, None,
     'Lisez la page deux-cent-soixante-et-onze.',
     [14, 40], 's'),
]


# The writer offers the hyphen spelling of an ordinal (OQLF BDL 23163), not yet that of a cardinal.
XFAIL_603 = pytest.mark.xfail(strict=True, raises=AssertionError,
                              reason="#603: all-hyphen cardinals (rectifications of 1990) are not offered by the writer")
@pytest.mark.parametrize("row", [pytest.param(r, marks=[] if r[2] == "ordinal" else XFAIL_603) for r in HYPHEN],
                         ids=[f"{r[0]}-{i}" for i, r in enumerate(HYPHEN)])
def test_hyphen(row):
    check(row)


INVARIABLE = [
    ('mille neuf cent', '1900', 'cardinal', None, None,
     "La vieille horloge date de l'an mille neuf cent.",
     [32, 47], 's'),
    ('deux cent', '200', 'cardinal', None, None,
     'Ouvrez votre livre à la page deux cent.',
     [29, 38], 's'),
    ('quatre-vingt', '80', 'cardinal', None, None,
     "L'exemple se trouve à la page quatre-vingt.",
     [30, 42], 's'),
    ('trois cent quatre-vingt', '380', 'cardinal', None, None,
     'La page trois cent quatre-vingt contient la réponse.',
     [8, 31], 's'),
    ('quatre-vingt', '80', 'cardinal', None, None,
     'Le paragraphe quatre-vingt précise cette règle.',
     [14, 26], 's'),
]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#591: cent and vingt without the plural s (ordinal use) are not offered")
@pytest.mark.parametrize("row", INVARIABLE, ids=[f"{r[0]}-{i}" for i, r in enumerate(INVARIABLE)])
def test_invariable(row):
    check(row)


CENTS = [
    ('onze cents', '1100', 'cardinal', None, None,
     'Le loyer était de onze cents francs.',
     [18, 28], 's'),
    ('seize cents', '1600', 'cardinal', None, None,
     'Il a payé son billet seize cents euros.',
     [21, 32], 's'),
    ('seize cent trente-cinq', '1635', 'cardinal', None, None,
     'Le traité a été signé en seize cent trente-cinq.',
     [25, 47], 's'),
    ('mille cinq cent cinquante-cinq millions', '1555000000', 'cardinal', None, None,
     'Le fonds gère mille cinq cent cinquante-cinq millions de dollars.',
     [14, 53], 's'),
]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#596: «onze cents», «seize cents» and «mille ... millions» are not offered")
@pytest.mark.parametrize("row", CENTS, ids=[f"{r[0]}-{i}" for i, r in enumerate(CENTS)])
def test_cents(row):
    check(row)


DECIMALSCALE = [
    ('un milliard virgule neuf', '1900000000', 'decimal', None, None,
     "Le budget atteint un milliard virgule neuf d'euros.",
     [18, 42], 'rs'),
    ('trois virgule cinq millions', '3500000', 'cardinal', None, None,
     "Le projet coûte trois virgule cinq millions d'euros.",
     [16, 43], 's'),
]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#597: a decimal before a scale word (un milliard virgule neuf) is not read or written")
@pytest.mark.parametrize("row", DECIMALSCALE, ids=[f"{r[0]}-{i}" for i, r in enumerate(DECIMALSCALE)])
def test_decimalscale(row):
    check(row)


FRACTION = [
    ('un trois-centième', '1/300', 'fraction', 'masculine', None,
     "Il ne reste qu'un trois-centième de la somme.",
     [15, 32], 'rs'),
    ('cinq cents millièmes', '1/2', 'fraction', None, None,
     'Il a versé cinq cents millièmes de la somme.',
     [11, 31], 's'),
]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#592: «un trois-centième» reads two numbers and «cinq cents millièmes» is not offered")
@pytest.mark.parametrize("row", FRACTION, ids=[f"{r[0]}-{i}" for i, r in enumerate(FRACTION)])
def test_fraction(row):
    check(row)


DECIMAL = [
    ('zéro virgule onze', '0.11', 'decimal', None, None,
     'Le résultat de la mesure est zéro virgule onze.',
     [29, 46], 's'),
    ('zéro virgule cent trois', '0.103', 'decimal', None, None,
     'Le résultat de la mesure est zéro virgule cent trois.',
     [29, 52], 's'),
    ('un virgule quatre-vingt-dix-neuf', '1.99', 'decimal', None, None,
     'Le rapport vaut un virgule quatre-vingt-dix-neuf.',
     [16, 48], 's'),
]


@pytest.mark.parametrize("row", DECIMAL, ids=[f"{r[0]}-{i}" for i, r in enumerate(DECIMAL)])
def test_decimal(row):
    check(row)

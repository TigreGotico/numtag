"""Strict xfails for the Italian gold rows of TigreGotico/numtag-benchmark at
b01447864268edd519fc7d5a2fcc4af9a0809788 that fail on dev. Each row is typed from
the benchmark: text, span, value, surface, gender and case. A row passes when the
reader gives exactly one mention with the row's span, kind and value, and when the
writer's spellings of the value contain the surface (compared casefolded). A class
checks only the half that fails on dev: r reads, s speaks."""
from fractions import Fraction

import pytest
from numtag import SpokenForm, tag_numbers
from numtag.writer import spell

LANG = "it"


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


JOINED = [
    ('centuno', '101', 'cardinal', None, None,
     'Il numero della stanza è centuno.',
     [25, 32], 's'),
    ('centoottanta', '180', 'cardinal', None, None,
     'La strada è lunga centoottanta metri.',
     [18, 30], 's'),
    ('mille e uno', '1001', 'cardinal', None, None,
     'Il negozio ha mille e uno articoli in vendita.',
     [14, 25], 's'),
    ('mille e cento', '1100', 'cardinal', None, None,
     'Il museo conserva mille e cento monete antiche.',
     [18, 31], 's'),
    ('ventunmila', '21000', 'cardinal', None, None,
     'La banca ha ventunmila clienti.',
     [12, 22], 's'),
    ('milleunesimo', '1001', 'ordinal', 'masculine', None,
     'È il milleunesimo giorno di viaggio.',
     [5, 17], 's'),
    ('millenovecentoottantanove', '1989', 'cardinal', None, None,
     "Il contratto è datato l'undici ottobre millenovecentoottantanove.",
     [39, 64], 's'),
]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#588: joined and spaced cardinal and ordinal forms are not offered by the writer")
@pytest.mark.parametrize("row", JOINED, ids=[f"{r[0]}-{i}" for i, r in enumerate(JOINED)])
def test_joined(row):
    check(row)


LATINATE = [
    ('decimonono', '19', 'ordinal', 'masculine', None,
     "Il decimonono secolo fu l'epoca dei grandi romanzi.",
     [3, 13], 'rs'),
    ('quadragesimo', '40', 'ordinal', 'masculine', None,
     'Oggi festeggia il quadragesimo compleanno.',
     [18, 30], 'rs'),
    ('vigesimoprimo', '21', 'ordinal', 'masculine', None,
     'È stato eletto per il vigesimoprimo anno consecutivo.',
     [22, 35], 'rs'),
    ('decimosecondo', '12', 'ordinal', 'masculine', None,
     'Ha conquistato il decimosecondo titolo.',
     [18, 31], 'rs'),
    ('vigesimo', '20', 'ordinal', 'masculine', None,
     'Il vigesimo premio va al più giovane.',
     [3, 11], 'rs'),
    ('trigesimo', '30', 'ordinal', 'masculine', None,
     'È il trigesimo giorno dalla morte.',
     [5, 14], 'rs'),
]


DUGENTO = [
    ('dugento', '200', 'cardinal', None, None,
     "Nel Salone de' Dugento a Firenze c'erano dugento poltrone.",
     [41, 48], 'rs'),
]


# A cue sees only the words of its own run, and the apostrophe of «de'» ends the run,
# so «Dugento» in the hall name cannot be told from the number.
@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#601: the hall name «Salone de' Dugento» reads as 200")
@pytest.mark.parametrize("row", DUGENTO, ids=[f"{r[0]}-{i}" for i, r in enumerate(DUGENTO)])
def test_dugento_hall_name(row):
    check(row[:-1] + ("r",))


@pytest.mark.parametrize("row", LATINATE, ids=[f"{r[0]}-{i}" for i, r in enumerate(LATINATE)])
def test_latinate(row):
    check(row[:-1] + ("r",))


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#601: the writer gives no archaic or Latinate form (dugento, vigesimo, decimonono)")
@pytest.mark.parametrize("row", LATINATE + DUGENTO, ids=[f"{r[0]}-{i}" for i, r in enumerate(LATINATE + DUGENTO)])
def test_latinate_speak(row):
    check(row[:-1] + ("s",))


JOINEDORD = [
    ('ventesimoprimo', '21', 'ordinal', 'masculine', None,
     'Era il ventesimoprimo capitolo del romanzo.',
     [7, 21], 'rs'),
    ('trentesimosecondo', '32', 'ordinal', 'masculine', None,
     'Ha vinto il trentesimosecondo torneo.',
     [12, 29], 'rs'),
    ('quarantesimoterzo', '43', 'ordinal', 'masculine', None,
     'È arrivato quarantesimoterzo alla maratona.',
     [11, 28], 'rs'),
    ('centesimoprimo', '101', 'ordinal', 'masculine', None,
     "Oggi è il centesimoprimo giorno dell'anno.",
     [10, 24], 'rs'),
]


@pytest.mark.parametrize("row", JOINEDORD, ids=[f"{r[0]}-{i}" for i, r in enumerate(JOINEDORD)])
def test_joinedord(row):
    check(row[:-1] + ("r",))


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#589: the writer gives no joined compound ordinal (ventesimoprimo)")
@pytest.mark.parametrize("row", JOINEDORD, ids=[f"{r[0]}-{i}" for i, r in enumerate(JOINEDORD)])
def test_joinedord_speak(row):
    check(row[:-1] + ("s",))


FRACTION = [
    ('tre ventesimi', '3/20', 'fraction', None, None,
     'Hanno risposto tre ventesimi degli intervistati.',
     [15, 28], 'r'),
    ('ventisette quarantacinquesimi', '27/45', 'fraction', None, None,
     'La frazione è ventisette quarantacinquesimi.',
     [14, 43], 'r'),
]


@pytest.mark.parametrize("row", FRACTION, ids=[f"{r[0]}-{i}" for i, r in enumerate(FRACTION)])
def test_fraction(row):
    check(row)


MEZZO = [
    ('mezzo', '1/2', 'fraction', 'masculine', None,
     'Mi darebbe mezzo chilo di patate?',
     [11, 16], 's'),
    ('mezza', '1/2', 'fraction', 'feminine', None,
     'Mi darebbe mezza lattuga?',
     [11, 16], 's'),
]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#602: the half is written «un mezzo» where the source gives bare «mezzo» and «mezza»")
@pytest.mark.parametrize("row", MEZZO, ids=[f"{r[0]}-{i}" for i, r in enumerate(MEZZO)])
def test_mezzo(row):
    check(row)


DECIMAL = [
    ('tre virgola quattordici', '3.14', 'decimal', None, None,
     'Il test ha dato come risultato tre virgola quattordici.',
     [31, 54], 's'),
    ('nove virgola novanta', '9.90', 'decimal', None, None,
     'Il prezzo è di nove virgola novanta euro.',
     [15, 35], 's'),
    ('cento virgola venticinque', '100.25', 'decimal', None, None,
     'Il saldo è di cento virgola venticinque euro.',
     [14, 39], 's'),
]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#590: decimals are written digit by digit where the source gives the grouped reading")
@pytest.mark.parametrize("row", DECIMAL, ids=[f"{r[0]}-{i}" for i, r in enumerate(DECIMAL)])
def test_decimal(row):
    check(row)

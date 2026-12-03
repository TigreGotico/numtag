"""Strict xfails for the German gold rows of TigreGotico/numtag-benchmark at
b01447864268edd519fc7d5a2fcc4af9a0809788 that fail on dev. Each row is typed from
the benchmark: text, span, value, surface, gender and case. A row passes when the
reader gives exactly one mention with the row's span, kind and value, and when the
writer's spellings of the value contain the surface (compared casefolded). A class
checks only the half that fails on dev: r reads, s speaks."""
from fractions import Fraction

import pytest
from numtag import SpokenForm, tag_numbers
from numtag.writer import spell

LANG = "de"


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


UNDEIN = [
    ('hunderteins', '101', 'cardinal', None, None,
     'Beim Versteckspiel zählte der Junge langsam bis hunderteins, bevor er suchte.',
     [48, 59], 's'),
    ('hundertundeinen', '101', 'cardinal', 'masculine', 'accusative',
     'Im Urlaub las sie hundertundeinen Krimi, einen nach dem anderen.',
     [18, 33], 'rs'),
    ('tausendundeine', '1001', 'cardinal', 'feminine', 'accusative',
     'Für das Fest hatte er tausendundeine Idee, aber kein Geld.',
     [22, 36], 'rs'),
    ('Tausendundeiner', '1001', 'cardinal', 'feminine', 'dative',
     'Sie las den Kindern Geschichten aus Tausendundeiner Nacht vor.',
     [36, 51], 'rs'),
    ('hundertste', '100', 'ordinal', 'masculine', 'nominative',
     'Der hundertste Besucher der Ausstellung bekam einen Blumenstrauß geschenkt.',
     [4, 14], 's'),
]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#598: hundert and tausend with «und ein» and «ein» are not read or offered")
@pytest.mark.parametrize("row", UNDEIN, ids=[f"{r[0]}-{i}" for i, r in enumerate(UNDEIN)])
def test_undein(row):
    check(row)


YEARS = [
    ('neunzehnhundertachtundachtzig', '1988', 'cardinal', None, None,
     'Mein Vater wurde im Jahr neunzehnhundertachtundachtzig in Köln geboren.',
     [25, 54], 's'),
    ('neunzehnhundertneunundneunzig', '1999', 'cardinal', None, None,
     'Die Zeitung berichtete im Jahr neunzehnhundertneunundneunzig über die Eröffnung.',
     [31, 60], 's'),
    ('neunzehnhundertdreiundsechzig', '1963', 'cardinal', None, None,
     'Die Brücke wurde im Jahr neunzehnhundertdreiundsechzig feierlich eingeweiht.',
     [25, 54], 's'),
    ('elfhundertfünfzig', '1150', 'cardinal', None, None,
     'Das alte Kloster stammt aus dem Jahr elfhundertfünfzig und ist gut erhalten.',
     [37, 54], 's'),
    ('sechzehnhundertachtundvierzig', '1648', 'cardinal', None, None,
     'Der Krieg endete im Jahr sechzehnhundertachtundvierzig mit einem Friedensvertrag.',
     [25, 54], 's'),
    ('siebzehnhundertneunundachtzig', '1789', 'cardinal', None, None,
     'Die Revolution begann im Jahr siebzehnhundertneunundachtzig in Paris.',
     [30, 59], 's'),
    ('neunzehnhunderteinundsiebzig', '1971', 'cardinal', None, None,
     'Im Jahr neunzehnhunderteinundsiebzig kam ihre Schwester zur Welt.',
     [8, 36], 's'),
    ('achtzehnhunderteinundsiebzig', '1871', 'cardinal', None, None,
     'Das Dorf wurde im Jahr achtzehnhunderteinundsiebzig von einem Brand zerstört.',
     [23, 51], 's'),
    ('zwölfhundert', '1200', 'cardinal', None, None,
     'Die Kirche wurde erst im Jahr zwölfhundert fertiggestellt, sagt die Chronik.',
     [30, 42], 's'),
    ('neunzehnhundertneunzig', '1990', 'cardinal', None, None,
     'Im Jahr neunzehnhundertneunzig fiel die Grenze, und viele zogen um.',
     [8, 30], 's'),
    ('neunzehnhundertdreiundachtzig', '1983', 'cardinal', None, None,
     'Der Bau der Mauer endete neunzehnhundertdreiundachtzig nach langer Arbeit.',
     [25, 54], 's'),
]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#593: the year form «neunzehnhundert...» is not offered by the writer")
@pytest.mark.parametrize("row", YEARS, ids=[f"{r[0]}-{i}" for i, r in enumerate(YEARS)])
def test_years(row):
    check(row)


HALB = [
    ('halbe', '1/2', 'fraction', 'feminine', 'accusative',
     'Zum Essen bestellte er eine halbe Flasche Wein und ein Glas Wasser.',
     [28, 33], 'rs'),
    ('halber', '1/2', 'fraction', 'masculine', 'nominative',
     'Auf dem Tisch lag ein halber Laib Brot, der noch ganz frisch war.',
     [22, 28], 'rs'),
    ('halbe', '1/2', 'fraction', 'feminine', 'nominative',
     'Die halbe Klasse war krank, deshalb fiel der Unterricht aus.',
     [4, 9], 's'),
    ('halben', '1/2', 'fraction', 'masculine', 'accusative',
     'Der Händler wollte am Ende nur den halben Preis berechnen, weil die Ware beschädigt war.',
     [35, 41], 's'),
    ('halbe', '1/2', 'fraction', 'feminine', 'accusative',
     'Das Kind wollte noch eine halbe Portion Eis bestellen, bevor wir gingen.',
     [26, 31], 'rs'),
    ('halben', '1/2', 'fraction', 'masculine', 'accusative',
     'Die Sängerin sang das Lied einen halben Ton höher als sonst.',
     [33, 39], 'rs'),
]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="no issue yet: halbe, halber and halben (inflected half) are not read or offered")
@pytest.mark.parametrize("row", HALB, ids=[f"{r[0]}-{i}" for i, r in enumerate(HALB)])
def test_halb(row):
    check(row)


DREIVIERTEL = [
    ('dreiviertel', '3/4', 'fraction', None, None,
     'Für die Soße nehme ich ein dreiviertel Liter Milch und etwas Mehl.',
     [27, 38], 's'),
    ('dreiviertel', '3/4', 'fraction', None, None,
     'In einer dreiviertel Stunde fährt der nächste Zug nach Hamburg ab.',
     [9, 20], 's'),
]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="no issue yet: dreiviertel is written «drei Viertel»")
@pytest.mark.parametrize("row", DREIVIERTEL, ids=[f"{r[0]}-{i}" for i, r in enumerate(DREIVIERTEL)])
def test_dreiviertel(row):
    check(row)

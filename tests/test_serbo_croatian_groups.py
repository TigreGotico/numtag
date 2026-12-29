"""Groups of tens and hundreds, and a quarter, before a scale word in hr, bs, sr and sr-Latn."""
import pytest

from numtag import tag_numbers, tag_vague_quantities


def read(text, lang):
    return [(m.text, str(m.value)) for m in tag_numbers(text, lang)]


@pytest.mark.parametrize("text, lang, vague", [
    ("stotine tisuća ljudi", "hr", "stotine tisuća"),
    ("desetine tisuća ljudi", "hr", "desetine tisuća"),
    ("deseci tisuća ljudi", "hr", "deseci tisuća"),
    ("stotinama tisuća ljudi", "hr", "stotinama tisuća"),
    ("stotine milijuna eura", "hr", "stotine milijuna"),
    ("stotine hiljada ljudi", "bs", "stotine hiljada"),
    ("stotine miliona eura", "bs", "stotine miliona"),
    ("desetine hiljada ljudi", "bs", "desetine hiljada"),
    ("stotine hiljada ljudi", "sr-Latn", "stotine hiljada"),
    ("desetine hiljada ljudi", "sr-Latn", "desetine hiljada"),
    ("стотине хиљада људи", "sr", "стотине хиљада"),
    ("десетине хиљада људи", "sr", "десетине хиљада"),
    ("стотине милиона евра", "sr", "стотине милиона"),
])
def test_a_group_with_no_count_before_a_scale_word(text, lang, vague):
    assert read(text, lang) == []
    assert [q.text for q in tag_vague_quantities(text, lang)] == [vague]


@pytest.mark.parametrize("text, lang, vague", [
    ("It lost millions, thousands of people left.", "en", ["millions", "thousands"]),
    ("It costs hundreds-thousands of dollars.", "en", ["hundreds", "thousands"]),
    ("A empresa perdeu milhões, milhares de pessoas ficaram sem emprego.", "pt",
     ["milhões", "milhares"]),
    ("milhões, centenas de milhares", "pt", ["milhões", "centenas de milhares"]),
    # "tisuće" and "hiljade" alone are no vague words
    ("stotine, tisuće ljudi", "hr", ["stotine"]),
    ("stotine, tisuća ljudi", "hr", ["stotine"]),
    ("stotine-tisuća ljudi", "hr", ["stotine"]),
    ("stotine, hiljade ljudi", "bs", ["stotine"]),
])
def test_two_quantities_in_a_list(text, lang, vague):
    assert [q.text for q in tag_vague_quantities(text, lang)] == vague


def test_the_scale_of_hundreds_of_thousands():
    # more than one hundred thousand: at least two
    [quantity] = tag_vague_quantities("stotine tisuća ljudi", "hr")
    assert (quantity.scale, quantity.lower_bound) == ("100000", "200000")


@pytest.mark.parametrize("text, lang, number, value", [
    ("stotina tisuća ljudi", "hr", "stotina tisuća", "100000"),
    ("stotina hiljada ljudi", "bs", "stotina hiljada", "100000"),
    ("stotina hiljada ljudi", "sr-Latn", "stotina hiljada", "100000"),
    ("стотина хиљада људи", "sr", "стотина хиљада", "100000"),
    ("stotina dvadeset ljudi", "hr", "stotina dvadeset", "120"),
    ("stotina ljudi", "hr", "stotina", "100"),
    ("dvije stotine tisuća ljudi", "hr", "dvije stotine tisuća", "200000"),
    ("pet stotina hiljada ljudi", "bs", "pet stotina hiljada", "500000"),
    ("dve stotine hiljada ljudi", "sr-Latn", "dve stotine hiljada", "200000"),
    # a quarter: 2.25 x 10^6, 3.25 x 10^3
    ("dva i četvrt milijuna eura", "hr", "dva i četvrt milijuna", "2250000"),
    ("dva i četvrt miliona eura", "bs", "dva i četvrt miliona", "2250000"),
    ("tri i četvrt hiljade", "bs", "tri i četvrt hiljade", "3250"),
    ("2 i četvrt miliona eura", "bs", "2 i četvrt miliona", "2250000"),
    ("dva i četvrt miliona evra", "sr-Latn", "dva i četvrt miliona", "2250000"),
    ("два и четврт милиона евра", "sr", "два и четврт милиона", "2250000"),
    # a quarter with no scale word: "u dva i četvrt" is also 2:15
    ("u dva i četvrt", "hr", "dva", "2"),
])
def test_a_number_with_a_group_or_a_quarter(text, lang, number, value):
    assert read(text, lang) == [(number, value)]


@pytest.mark.parametrize("text, lang", [
    ("nekoliko stotina tisuća ljudi", "hr"),
    ("više stotina tisuća ljudi", "hr"),
    ("mnogo stotina hiljada", "bs"),
    ("nekoliko stotina hiljada ljudi", "sr-Latn"),
])
def test_a_vague_count_of_hundreds_of_thousands_is_no_number(text, lang):
    assert read(text, lang) == []

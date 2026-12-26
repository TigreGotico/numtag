"""Context cues: the word before and the word after a lone homograph decide
it (issue 407). Each expected value is the meaning of the sentence, worked
out by hand; the sources of each cue are in numtag/lexicon/<lang>.json."""
import re

import pytest

from helpers import sure
from numtag.lexicon import FORMAT_VERSION, _check, _read, load

C = "cardinal"


@pytest.mark.parametrize("text, lang, expected", [
    # "segundo"/"secondo" before an article or a determiner is "according to" (#311)
    ("Segundo o último relatório, a cooperativa vendeu.", "pt-PT", []),
    ("Segundo a polícia, ninguém ficou ferido.", "pt-PT", []),
    ("Segundo este estudo, o consumo caiu.", "pt-BR", []),
    ("Secondo il rapporto, la cooperativa ha venduto.", "it", []),
    ("Secondo questa ricerca, i prezzi salgono.", "it", []),
    # before a personal pronoun it is "according to" too (#434)
    ("Segundo ele, choveu.", "pt-PT", []),
    ("Segundo eles, choveu.", "pt-PT", []),
    ("Segundo ela, o comboio atrasou.", "pt-PT", []),
    ("Segundo você, quem ganhou?", "pt-BR", []),
    ("Secondo me è tardi.", "it", []),
    ("Secondo lui, la cooperativa ha venduto.", "it", []),
    ("Secondo te, cosa dovrei fare?", "it", []),
    # the plural time unit after a cardinal: 66 seconds, no ordinal 2 (#313)
    ("Esperou sessenta e seis segundos.", "pt-PT", [("sessenta e seis", "66", 1.0)]),
    ("A cozinha ficou pronta em 30 segundos.", "pt-BR", [("30", "30", 1.0)]),
    ("Esperó sesenta segundos.", "es", [("sesenta", "60", 1.0)]),
    ("Ha aspettato sessanta secondi.", "it", [("sessanta", "60", 1.0)]),
    ("Va esperar seixanta segons.", "ca", [("seixanta", "60", 1.0)]),
    ("Agardou sesenta segundos.", "gl", [("sesenta", "60", 1.0)]),
])
def test_a_cue_decides_the_lone_word(text, lang, expected):
    assert sure(text, lang) == expected


@pytest.mark.parametrize("text, lang, expected", [
    # no cue decides "segundo lugar": the word stays a homograph
    ("Chegou em segundo lugar.", "pt-PT", [("segundo", "2", 0.4)]),
    # after its determiner the ordinal stays, also before the article "a"
    ("Foi o segundo a chegar.", "pt-PT", [("segundo", "2", 0.4)]),
    ("Leu o segundo relatório.", "pt-PT", [("segundo", "2", 0.4)]),
    # a cue has no effect inside a longer number: 20 + 2 = 22
    ("Chegou no vigésimo segundo lugar.", "pt-PT", [("vigésimo segundo", "22", 1.0)]),
    # the article with no restrictive adverb before it stays weak
    ("Comprei um livro.", "pt-PT", [("um", "1", 0.3)]),
    ("Compré un libro.", "es", [("un", "1", 0.3)]),
    # a restrictive adverb before an article in a predicate does not make
    # it a count: "only an example", "only a child"
    ("É só um exemplo.", "pt-PT", [("um", "1", 0.3)]),
    ("Ela é apenas uma criança.", "pt-PT", [("uma", "1", 0.3)]),
    ("Es solo un ejemplo.", "es", [("un", "1", 0.3)]),
    # the singular after the article: unit or ordinal, no cue decides
    ("Espera um segundo.", "pt-PT", [("um", "1", 0.3), ("segundo", "2", 0.4)]),
])
def test_no_cue_keeps_the_old_reading(text, lang, expected):
    assert sure(text, lang) == expected


# az and tr "for": "+ genitive pronoun or nominative noun" (Wiktionary, "üçün", "için"); a cardinal stands before its noun.
# ca: nine counts a plural noun (AVL, 18.3.1). hu "a múlt héten": last week (Wiktionary, "múlt"). ko: 이만 "이 정도로 하고"
# (표준국어대사전), 만 the particle of 꽃으로만 (한글 맞춤법 제41항). lv "viens otru":
# "savstarpēju sakaru" (Tēzaurs.lv, "viens", 9.1).
@pytest.mark.parametrize("text, lang", [
    ("mənim üçün taksi çağır", "az"), ("sabah üçün hava proqnozu", "az"), ("evə getmək üçün taksi lazımdır", "az"),
    ("bu gün üçün bütün görüşləri göstər", "az"), ("onun üçün aldım", "az"), ("Bunu onun için aldım", "tr"),
    ("comprova si hi ha cap nou correu", "ca"), ("aquest nou telèfon", "ca"), ("el nou robot", "ca"),
    ("mi lesz a héten", "hu"), ("jövő héten esik", "hu"), ("minden héten úszom", "hu"),
    ("음악 만 틀어줘", "ko"), ("클래식 만 선택해서 재생", "ko"), ("이만 갈게요", "ko"), ("이만 끊을게요", "ko"),
    ("Viņi pazina viens otru", "lv"), ("viņi palīdz viens otram", "lv"), ("cienīt vienam otru", "lv"),
])
def test_a_common_word_beside_its_cue_is_no_number(text, lang):
    assert sure(text, lang) == []


@pytest.mark.parametrize("text, lang, expected", [
    # half past two, the product of 2 and 3, the difference of 2 and 3, the half of three
    ("saat üçün yarısı", "az", [("üçün", "3", 0.4)]), ("iki vur üçün cavabı", "az", [("iki", "2", 1.0), ("üçün", "3", 0.4)]),
    ("iki ilə üçün fərqi", "az", [("iki", "2", 1.0), ("üçün", "3", 0.4)]), ("ədəd üçün yarısı", "az", [("üçün", "3", 0.4)]),
    ("iyirmi üçün yarısı", "az", [("iyirmi üçün", "23", 1.0)]), ("saat üçə", "az", [("üçə", "3", 1.0)]),
    ("on üçün kökü", "az", [("on üçün", "13", 1.0)]), ("onun yarısı beş", "az", [("onun", "10", 0.4), ("beş", "5", 1.0)]),
    ("onun yarısı beş", "tr", [("onun", "10", 0.4), ("beş", "5", 1.0)]), ("on için", "tr", [("on", "10", 0.4)]),
    ("a les nou del matí", "ca", [("nou", "9", 1.0)]), ("tinc nou correus", "ca", [("nou", "9", 0.4)]),
    ("els nou missatges", "ca", [("nou", "9", 1.0)]), ("el canal nou", "ca", [("nou", "9", 0.4)]),
    ("Ha tret un nou de matemàtiques", "ca", [("un", "1", 0.3), ("nou", "9", 0.4)]),
    ("un nou per cent", "ca", [("un", "1", 0.3), ("nou", "9", 1.0)]),
    ("este hétkor", "hu", [("hétkor", "7", 0.4)]), ("este hétre", "hu", [("hétre", "7", 0.4)]),
    ("tizenhét héten át", "hu", [("tizenhét", "17", 1.0)]), ("két héten belül", "hu", [("két", "2", 1.0)]),
    ("만 원", "ko", [("만", "10000", 1.0)]), ("이만 명", "ko", [("이만", "20000", 1.0)]), ("이만 원 줄게요", "ko", [("이만", "20000", 1.0)]),
    ("상금 만 달러", "ko", [("만", "10000", 0.4)]), ("노래 만 곡", "ko", [("만", "10000", 0.4)]),
    ("một người", "vi", [("một", "1", 1.0)]), ("tháng một mình đi Đà Lạt", "vi", [("một", "1", 1.0)]),
    ("Tôi ở phòng một mình", "vi", [("một", "1", 0.4)]), ("mùng một mình đi chùa", "vi", [("một", "1", 0.4)]), ("ba lô hàng", "vi", [("ba", "3", 0.4)]),
    ("viens gads", "lv", [("viens", "1", 1.0)]), ("otru reizi", "lv", [("otru", "2", 0.4)]),
    ("viens otrajā stāvā", "lv", [("viens", "1", 1.0), ("otrajā", "2", 1.0)]),
])
def test_the_number_beside_the_same_word_stays(text, lang, expected):
    assert sure(text, lang) == expected


# The cases of a possessed noun: yarısı, yarısının, yarısına, yarısını, yarısında, yarısından (Wiktionary, "yarı").
@pytest.mark.parametrize("noun", """
    yarısı yarısının yarısına yarısını yarısında yarısından  kökü kökünün kökünə kökünü kökündə kökündən
    kvadratı kvadratının kvadratına kvadratını kvadratında kvadratından  kubu kubunun kubuna kubunu kubunda kubundan
    hasili hasilinin hasilinə hasilini hasilində hasilindən  cəmi cəminin cəminə cəmini cəmində cəmindən
    fərqi fərqinin fərqinə fərqini fərqində fərqindən  qüvvəti qüvvətinin qüvvətinə qüvvətini qüvvətində qüvvətindən
    faizi faizinin faizinə faizini faizində faizindən
    faktorialı faktorialının faktorialına faktorialını faktorialında faktorialından  kvadrat""".split())
def test_az_the_genitive_of_three_before_its_part_stays(noun):
    assert sure(f"hesabla üçün {noun}", "az") == [("üçün", "3", 0.4)]


@pytest.mark.parametrize("text", ["məni üçün yarısında oyat", "görüşü üçün yarısına qoy", "hesabla üçün kvadrat kökünü"])
def test_az_a_time_and_a_root_of_three_stay(text):
    assert sure(text, "az") == [("üçün", "3", 0.4)]


@pytest.mark.xfail(strict=True, raises=AssertionError,
                   reason="https://github.com/TigreGotico/numtag/issues/312: a restrictive adverb before the "
                          "article makes a count only in some clauses, and no cue tells them apart")
@pytest.mark.parametrize("text, lang, expected", [
    ("Apareceu apenas um aluno.", "pt-PT", [("um", "1", 1.0)]),
    ("Só falta um dia.", "pt-BR", [("um", "1", 1.0)]),
    ("Solo queda un día.", "es", [("un", "1", 1.0)]),
])
def test_a_restrictive_adverb_before_the_article_counts(text, lang, expected):
    assert sure(text, lang) == expected


def _file(**entry) -> dict:
    return {"format_version": FORMAT_VERSION, "extends": "pt-PT",
            "entries": [{"word": "x", "role": "unit", "value": "1", "source": "s", **entry}]}


NEEDS_SIDE = ("x: a cue of entry 'x' needs 'prev' or 'next', a 'source', and a 'then' of "
              "'number', 'word', 'homograph'")


STARTS = "x: 'starts' in a cue of entry 'x' is true, and only with a 'then' of 'word'"


@pytest.mark.parametrize("cue, message", [
    ({"prev": ["a"], "then": "word"}, NEEDS_SIDE),  # no source
    ({"prev": ["a"], "then": "maybe", "source": "s"}, NEEDS_SIDE),  # unknown verdict
    ({"then": "word", "source": "s"}, NEEDS_SIDE),  # no side
    ({"prev": ["a"], "then": "word", "source": "s", "after": ["b"]},
     "x: unknown key 'after' in a cue of entry 'x'"),
    ({"prev": ["a"], "then": "number", "source": "s", "starts": True}, STARTS),
    ({"prev": ["a"], "then": "word", "source": "s", "starts": False}, STARTS),
])
def test_the_loader_refuses_a_bad_cue(cue, message):
    with pytest.raises(ValueError, match=re.escape(message)):
        _check("x", _file(context=[cue]))


def test_the_loader_refuses_a_cue_word_that_is_no_form_of_the_entry(monkeypatch):
    data = _read("pt-PT")
    entries = [*data["entries"], *_file(context=[{"words": ["y"], "prev": ["a"], "then": "word", "source": "s"}])["entries"]]
    monkeypatch.setattr("numtag.lexicon._read", lambda lang: {**data, "entries": entries})
    with pytest.raises(ValueError, match="the cue words 'y' are no forms of entry 'x'"):
        load.__wrapped__("pt-PT")

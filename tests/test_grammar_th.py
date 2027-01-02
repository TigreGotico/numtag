"""Thai grammar rules: numbers in text with no spaces.

Each value is worked out by hand. The sources are in numtag/lexicon/th.json. "RS" is the Royal Society of Thailand,
«การอ่านตัวเลขต่างๆ», and "RID" is its dictionary of 2554.
"""
import json
from pathlib import Path

import pytest
from helpers import read

from numtag import spell, tag_vague_quantities

C, O, F, D = "cardinal", "ordinal", "fraction", "decimal"
OPEN = Path(__file__).parent / "gold" / "open" / "th.jsonl"


def th(text: str) -> list[tuple[str, str, str]]:
    return read(text, "th")


WHOLE = {
    "ศูนย์": "0", "หนึ่ง": "1", "สิบ": "10", "สิบเอ็ด": "11", "สิบหก": "16", "ยี่สิบ": "20", "ยี่สิบเอ็ด": "21",
    "ห้าสิบเอ็ด": "51", "เก้าสิบเก้า": "99",
    # RS: ๑๐๑ "หฺนึ่ง-ร้อย-เอ็ด", ๑๐๐๑ "พัน-เอ็ด, หฺนึ่ง-พัน-เอ็ด", ๒๕๐๑ "สอง-พัน-ห้า-ร้อย-เอ็ด"
    "หนึ่งร้อยเอ็ด": "101", "พันเอ็ด": "1001", "หนึ่งพันเอ็ด": "1001", "สองพันห้าร้อยเอ็ด": "2501",
    # RS: ๕๐๑,๗๔๑,๒๒๒ and ๕๖,๐๐๐,๐๐๐,๐๐๐,๐๐๑
    "ห้าร้อยเอ็ดล้านเจ็ดแสนสี่หมื่นหนึ่งพันสองร้อยยี่สิบสอง": "501741222", "ห้าสิบหกล้านล้านเอ็ด": "56000000000001",
    # a bare place word counts one of that place: 10000 + 5000, 1000 + 500, 1000 + 100
    "หมื่นห้าพัน": "15000", "พันห้าร้อย": "1500", "พันหนึ่งร้อย": "1100",
    # หนึ่ง counts the place after it: 30000 + 6000 + 100, 100000 + 10000 + 1000 + 100 + 11
    "สามหมื่นหกพันหนึ่งร้อย": "36100", "หนึ่งแสนหนึ่งหมื่นหนึ่งพันหนึ่งร้อยสิบเอ็ด": "111111", "สองล้านหนึ่งแสน": "2100000",
    "ห้าร้อยหนึ่งล้าน": "501000000",  # CLDR 44 th.xml "100: ←←ร้อย[→→];" before ล้าน
    # a count up to 999999 before ล้าน: 350000 x 10^6
    "สามแสนห้าหมื่นล้าน": "350000000000",
    # RID: ซาว ๒ "(ถิ่น-พายัพ, อีสาน) ว. ยี่สิบ."
    "ซาว": "20", "ซาวห้า": "25", "ซาวเอ็ด": "21",
    "๕๐๑": "501", "๑,๒๓๔": "1234", "สองล้านครึ่ง": "2500000", "ลบห้า": "-5",
}


@pytest.mark.parametrize("text, value", WHOLE.items())
def test_whole_number(text, value):
    assert th(text) == [(text, value, C)]


@pytest.mark.parametrize("text, mentions", [
    ("ที่หนึ่ง", [("ที่หนึ่ง", "1", O)]), ("ศตวรรษที่ยี่สิบเอ็ด", [("ที่ยี่สิบเอ็ด", "21", O)]), ("ที่หกสิบ", [("ที่หกสิบ", "60", O)]),
    ("สามจุดหนึ่งสี่", [("สามจุดหนึ่งสี่", "3.14", D)]), ("ศูนย์จุดห้า", [("ศูนย์จุดห้า", "0.5", D)]), ("๑.๕", [("๑.๕", "1.5", D)]),
    ("เศษสองส่วนสาม", [("สองส่วนสาม", "2/3", F)]), ("สามส่วนสี่", [("สามส่วนสี่", "0.75", F)]),
    ("ร้อยละห้า", [("ห้า", "5", C)]), ("หนึ่งคน", [("หนึ่ง", "1", C)]), ("วันละหนึ่งพันบาท", [("หนึ่งพัน", "1000", C)]),
    ("ภายในสามร้อยปี", [("สามร้อย", "300", C)]),
])
def test_number_with_its_mark(text, mentions):
    assert th(text) == mentions


# The word after the number starts with letters that also end a longer word.
@pytest.mark.parametrize("text, word, value", [
    ("ห้าวันก่อน", "ห้า", "5"), ("ห้าวินาที", "ห้า", "5"), ("ห้ามกราคม", "ห้า", "5"), ("ห้างวด", "ห้า", "5"),
    ("สามแสนยูโร", "สามแสน", "300000"), ("แสนกล่อง", "แสน", "100000"), ("สองล้านนาที", "สองล้าน", "2000000"),
    ("สิบเอกสาร", "สิบ", "10"), ("สิบโทรศัพท์", "สิบ", "10"), ("ทั้งสองสามารถ", "สอง", "2"), ("มือสองข้าง", "สอง", "2"),
    ("น้ำหกแก้ว", "หก", "6"), ("นกหกตัว", "หก", "6"), ("สองพันปี", "สองพัน", "2000"), ("ทั้งหมดที่ห้าประเทศ", "ห้า", "5"),
])
def test_number_before_a_word(text, word, value):
    assert th(text) == [(word, value, C)]


@pytest.mark.parametrize("text", [
    "ห้ามเข้า", "ห้างสรรพสินค้า", "สามารถ", "สามีภรรยา", "อุตสาหกรรม", "ความสัมพันธ์", "เรียบร้อย", "เก้าอี้", "ยี่ห้อ", "หกล้ม", "น้ำหก",
    "ล้านนา", "ล้านช้าง", "ซาวข้าว", "สิบเอก", "พันเอก", "ร้อยตรี", "สิบตำรวจโท", "กรมหมื่น", "หัวล้าน",  # the ranks, and a bald head
    "เอ็ดล้าน", "เอ็ดตะโร", "ที่ศูนย์", "ศูนย์วัฒนธรรม", "ศูนย์กลาง", "พื้นที่หนึ่ง", "หนึ่งสิบ", "สองสิบ", "หลายร้อยคน",
])
def test_no_number(text):
    assert th(text) == []


# The questions to a native speaker in #1175. The number is open, so the reader gives none and never part of one.
OPEN_FORMS = {
    1: ["หมื่นหนึ่ง", "พันหนึ่ง", "ร้อยหนึ่ง"],
    2: ["หกพันหนึ่งร้อยหนึ่งบาท", "สองหมื่นหนึ่ง", "ยี่สิบหนึ่ง", "สามหมื่นหกพันหนึ่งร้อยหนึ่งบาท", "สองล้านหนึ่ง"],
    3: ["สองสามวัน", "สี่ห้าคน", "สองสามร้อยคน", "สิบสองสามคน"],
    4: ["คนหนึ่ง", "วันหนึ่ง"],
    5: ["หนึ่งในสามของประชากรโลก", "หนึ่งในร้อยมหาวิทยาลัยที่ดีที่สุด", "สองในสาม", "หนึ่งในห้าร้อย"],
    6: ["ร้อยเอ็ด", "จังหวัดร้อยเอ็ด"],
    7: ["น้ำที่หกบนแผ่นดิน", "ประเภทที่หก"],
    8: ["ของมือสอง", "สี่แยก", "สามเหลี่ยม", "ปัจจัยสี่"],
}


@pytest.mark.parametrize("text", [text for texts in OPEN_FORMS.values() for text in texts])
def test_an_open_form_gives_no_number(text):
    assert th(text) == []


def test_the_open_gold_rows_give_no_number_for_the_open_words():
    """tests/gold/open/th.jsonl holds the rows that wait for an answer. Every mention that the reader gives there is one
    that the row lists, so an open form never gives another value."""
    rows = [json.loads(line) for line in OPEN.read_text(encoding="utf-8").splitlines()]
    assert len(rows) == 29
    for row in rows:
        listed = [(row["text"][m["start"]:m["end"]], m["value"], m["kind"]) for m in row["mentions"]]
        assert [m for m in th(row["text"]) if m not in listed] == [], row["text"]


@pytest.mark.parametrize("text, values", [
    pytest.param("เก้าสิบสี่ล้านห้าแสนหกหมื่นเจ็ดพันห้าร้อยเอ็ดล้านหกแสนห้าหมื่นสี่พันสามร้อยหก", ["94567501654306"],  # RS
                 marks=pytest.mark.xfail(strict=True, reason="#1180: ล้าน inside the count of ล้าน")),
    pytest.param("ไอศกรีมหกเลอะบ้าน", [], marks=pytest.mark.xfail(strict=True, reason="#1181: หก is also to spill")),
    pytest.param("ใช้เทปกาวพันข้อมือ", [], marks=pytest.mark.xfail(strict=True, reason="#1181: พัน is also to wrap")),
    pytest.param("ลบสองไฟล์", ["2"], marks=pytest.mark.xfail(strict=True, reason="#1181: ลบ is also to delete")),
    pytest.param("คุมไพร่หมื่นหนึ่ง", ["10000"],  # Thai Wikisource, ประชุมพงศาวดาร ภาคที่ 14
                 marks=pytest.mark.xfail(strict=True, reason="#1175: a last หนึ่ง waits for a speaker")),
    pytest.param("หกพันหนึ่งร้อยหนึ่งบาท", ["6101"],  # Thai Wikipedia, page 308113: 6,101.90 บาท
                 marks=pytest.mark.xfail(strict=True, reason="#1175: a last หนึ่ง waits for a speaker")),
    pytest.param("แสนมหัศจรรย์", [], marks=pytest.mark.xfail(strict=True, reason="#1181: แสน is also an adverb, very")),
    pytest.param("ห้ามด", ["5"], marks=pytest.mark.xfail(strict=True, reason="#1185: ห้าม ends in the next word")),
    pytest.param("สามเงา", ["3"], marks=pytest.mark.xfail(strict=True, reason="#1185: also a place name")),
    pytest.param("ทั้งหกล้มเหลว", ["6"], marks=pytest.mark.xfail(strict=True, reason="#1185: หกล้ม ends in the next word")),
    pytest.param("ไม่กี่ร้อยคน", [], marks=pytest.mark.xfail(strict=True, reason="#1183: a few hundred")),
])
def test_known_wrong_readings(text, values):
    assert [m[1] for m in th(text)] == values


@pytest.mark.parametrize("text, mention", [("วันที่ 12 ตุลาคม", ("ที่ 12", "12", O)), ("ครั้งที่ ๕", ("ที่ ๕", "5", O))])
@pytest.mark.xfail(strict=True, reason="#1186: an ordinal prefix, a space and digits")
def test_ordinal_prefix_before_a_space_and_digits(text, mention):
    assert th(text) == [mention]


@pytest.mark.xfail(strict=True, reason="#1184: the span holds the zero-width space beside the number")
def test_a_zero_width_space_is_outside_the_span():
    assert th("มี\u200bสอง\u200bคน") == [("สอง", "2", C)]


@pytest.mark.parametrize("value", ["101", "1001", "1000001"])
@pytest.mark.xfail(strict=True, reason="#1182: the writer spells a last หนึ่ง, and the standard form is เอ็ด")
def test_reads_what_the_writer_spells_with_a_last_one(value):
    assert [m[1] for m in th(spell(value, "th")[0].text)] == [value]


@pytest.mark.parametrize("value", ["0", "7", "11", "20", "21", "99", "100", "110", "2513", "111111", "1000000", "21000000", "501741222", "-5"])
def test_reads_what_the_writer_spells(value):
    assert [m[1] for m in th(spell(value, "th")[0].text)] == [value]


def test_several_thousand_is_a_vague_quantity():
    assert th("ในอีกหลายพันปีข้างหน้า") == []
    assert [(q.text, q.scale) for q in tag_vague_quantities("ในอีกหลายพันปีข้างหน้า", "th")] == [("หลายพัน", "1000")]

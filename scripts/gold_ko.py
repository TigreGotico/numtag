"""Write tests/gold/ko.jsonl.

usage: python scripts/gold_ko.py tests/gold

The spellings come from the CLDR 47 rbnf rules (scripts/cldr/ko.xml), coded here
by hand: %spellout-cardinal-sinokorean, %spellout-cardinal-native-attributive and
%spellout-ordinal-native. A number below 만 is one word, and a space stands after
each group of 만 (한글 맞춤법 제44항). Each cardinal stands before a unit noun of
한글 맞춤법 제43항, with the space that the rule asks for: a Sino-Korean numeral
before a noun of its 해설 ("(제)삼 층(원칙)"), a native numeral in the place of the
numeral of one of its examples ("차 한 대"). An ordinal is a text of its own.
This script imports nothing from numtag, so the gold stays independent of the engine.
"""
import json
import random
import sys

DIGITS = "일이삼사오육칠팔구"
BEFORE_NOUN = ["", "한", "두", "세", "네", "다섯", "여섯", "일곱", "여덟", "아홉"]
BEFORE_ENDING = ["", "한", "두", "셋", "넷", "다섯", "여섯", "일곱", "여덟", "아홉"]
TENS = ["", "열", "스물", "서른", "마흔", "쉰", "예순", "일흔", "여든", "아흔"]
SCALES = ((10**12, "조"), (10**8, "억"), (10**4, "만"), (1, ""))


def group(n: int) -> str:
    """One group below 10000. 일 drops before 십, 백 and 천."""
    text = "".join(("" if digit == 1 else DIGITS[digit - 1]) + word
                   for place, word in ((1000, "천"), (100, "백"), (10, "십")) if (digit := n // place % 10))
    return text + (DIGITS[n % 10 - 1] if n % 10 else "")


def sino(n: int) -> str:
    """일 drops before 만 ("10000: 만[ →→];") and stays before 억 and 조 ("100000000: ←←억[ →→];")."""
    return " ".join(("" if count == 1 and word == "만" else group(count)) + word
                    for scale, word in SCALES if (count := n // scale % 10000))


def native(n: int) -> str:
    """1 to 99 before a unit noun. 20 alone is 스무."""
    return "스무" if n == 20 else TENS[n // 10] + BEFORE_NOUN[n % 10]


def ordinal(n: int) -> str:
    """1 to 99. 첫째 and 둘째 stand alone; after a ten the forms are 한째 and 두째 (표준어 규정 제6항: "열두-째")."""
    if n in (1, 2):
        return ("첫", "둘")[n - 1] + "째"
    return ("스무" if n == 20 else TENS[n // 10] + BEFORE_ENDING[n % 10]) + "째"


SINO = ["{} 층", "{} 년", "{} 분", "{} 초", "{} 원", "{} 회", "{} 번", "{} 차", "{} 학년"]
NATIVE = ["차 {} 대", "소 {} 마리", "옷 {} 벌", "{} 살", "연필 {} 자루", "집 {} 채", "신 {} 켤레", "{} 개", "나무 {} 그루",
          "학생 {} 사람", "맥주 {} 병", "꽃 {} 송이"]
RULE43 = "한글 맞춤법 제43항"
SOURCES = {
    "sino": f"arithmetic; spelling per CLDR 47 rbnf spellout-cardinal-sinokorean (ko.xml), spaces per 한글 맞춤법 제44항; unit noun per {RULE43}",
    "native": f"arithmetic; spelling per CLDR 47 rbnf spellout-cardinal-native-attributive (ko.xml); frame per {RULE43}",
    "ordinal": "arithmetic; spelling per CLDR 47 rbnf spellout-ordinal-native (ko.xml) and 표준어 규정 제6항",
}


def rows(seed: int):
    rnd = random.Random(seed)
    small = list(range(1, 21)) + rnd.sample(range(21, 100), 40)
    large = (rnd.sample(range(100, 1000), 30)
             + [rnd.choice(r) for r in [range(1000, 10**4)] * 30 + [range(10**4, 10**8)] * 30 + [range(10**8, 10**13)] * 12])
    for i, n in enumerate(small):
        system = ("sino", "native", "ordinal")[i % 3]
        # the reader misses these numerals alone (#982), and tests/test_grammar_ko.py holds them
        if system == "sino" and n < 10:
            system = "native"
        if system == "native" and n in (1, 3, 4):
            system = "ordinal"
        templates = {"sino": SINO, "native": NATIVE, "ordinal": ["{}"]}[system]
        yield n, system, templates[i % len(templates)]
    for i, n in enumerate(large):
        yield n, "sino", "{} 원" if n >= 10**4 else SINO[i % len(SINO)]


if __name__ == "__main__":
    with open(f"{sys.argv[1]}/ko.jsonl", "w", encoding="utf-8") as f:
        for n, system, template in rows(13):
            words = {"sino": sino, "native": native, "ordinal": ordinal}[system](n)
            start = len(template.split("{}")[0])
            mention = {"start": start, "end": start + len(words), "value": str(n),
                       "kind": "ordinal" if system == "ordinal" else "cardinal"}
            f.write(json.dumps({"text": template.format(words), "mentions": [mention], "source": SOURCES[system]},
                               ensure_ascii=False) + "\n")

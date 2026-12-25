"""Write the writer block of ko from CLDR 47 RBNF.

usage: python scripts/writer_ko.py ko [--check]

scripts/cldr/ko.xml is common/rbnf/ko.xml of the CLDR release-47 tag. The rule
sets are copied rule by rule, without the decimal rules and the digit fallback.
One rule differs from the XML: the native cardinal writes the ten and its unit
as one word, as the rule of 한글 맞춤법 says.
"""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import splice

CLDR = "Unicode CLDR 47 (release-47), common/rbnf/ko.xml"
PAPERS = "Papers/Languages/Koreanic/Korean"
RULESETS = ["spellout-cardinal-sinokorean", "spellout-cardinal-native",
            "spellout-cardinal-native-attributive", "spellout-ordinal-native", "spellout-ordinal-native-priv",
            "spellout-ordinal-native-smaller", "spellout-ordinal-native-smaller-x02", "spellout-ordinal-native-count",
            "spellout-ordinal-native-count-smaller", "spellout-ordinal-native-count-larger"]
NORM44 = (f"한글 맞춤법 제44항 (National Institute of Korean Language, {PAPERS}/kornorms_hangeul_matchumbeop.txt): "
          "\"수를 적을 적에는 ‘만(萬)’ 단위로 띄어 쓴다.\"")
# (rule set, base value): (text, source)
REPLACE = {
    ("spellout-cardinal-native", "10"): (
        "열[→→];",
        f"The XML writes a space, \"10: 열[ →→];\". {NORM44}, so a number below 만 is one word. 표준어 규정 제6항 "
        f"({PAPERS}/kornorms_pyojuneo_gyujeong.txt) writes \"열둘째\", and {CLDR}, spellout-cardinal-native-attributive "
        "writes \"10: 열[→→];\"."),
}
# The rule for the numeral of an order, with its examples: Sino-Korean numerals.
ORDER = (f"한글 맞춤법 제43항, 해설 (National Institute of Korean Language, {PAPERS}/kornorms_hangeul_matchumbeop.txt): "
         "\"수 관형사 뒤에 단위 명사가 붙어서 차례를 나타내는 경우\", \"제일 편(원칙) / 제일편(허용)\", "
         "\"(제)육십칠 번(원칙) / 육십칠번(허용)\": the numerals of these examples of an order are Sino-Korean.")
MAXIMUM = "9" * 18


def variant(name: str, reason: str, names: list[str], source: str) -> dict:
    return {"ruleset": name, "reason": reason, **({"names": names} if names else {}), "source": source}


def write(check: bool) -> None:
    xml = Path(__file__).parent / "cldr" / "ko.xml"
    found = {rs.get("type"): rs for rs in ET.parse(xml).getroot().iter("ruleset")}
    rulesets = {}
    for name in RULESETS:
        rules, notes = [], []
        for rule in found[name].iter("rbnfrule"):
            value, text = rule.get("value"), rule.text
            if value in ("x.x", "0.x") or "#" in text:
                continue
            if (name, value) in REPLACE:
                text, note = REPLACE[name, value]
                notes.append(note)
            rules.append({"value": value, "text": re.sub(r"%%?([\w-]+)", r"%\1", text)})
        source = f"{CLDR} %{name}, without the decimal rules and the digit fallback."
        rulesets[name] = {"source": " ".join([source, *notes]), "rules": rules}

    cardinal = [
        variant("spellout-cardinal-sinokorean", "standard", [],
                f"{CLDR}, %spellout-numbering: \"1: =%spellout-cardinal-sinokorean=;\": the Sino-Korean words number the "
                f"items of a list. {ORDER}"),
        variant("spellout-cardinal-native", "variant_spelling", ["native"],
                f"{CLDR}, %spellout-cardinal-native: \"1: 하나;\", \"100: =%spellout-cardinal-sinokorean=;\": the native "
                "words count to 99."),
    ]
    attributive = [
        variant("spellout-cardinal-native-attributive", "standard", [],
                f"{CLDR}, %spellout-cardinal-native-attributive: \"1: 한;\", \"20: 스무;\". 표준국어대사전 "
                f"({PAPERS}/stdict/stdict_search_한.txt), «한»1: \"그 수량이 하나임을 나타내는 말.\": the form before a "
                "unit noun."),
    ]
    ordinal = [
        variant("spellout-ordinal-native", "standard", [],
                f"{CLDR}, %spellout-ordinal-native: \"0: =%%spellout-ordinal-native-priv=째;\". 표준국어대사전 "
                f"({PAPERS}/stdict/stdict_search_둘째.txt), «둘째»: \"순서가 두 번째가 되는 차례.\""),
        variant("spellout-ordinal-native-count", "variant_spelling", ["count"],
                f"{CLDR}, %spellout-ordinal-native-count: \"0: =%%spellout-ordinal-native-count-smaller= 번째;\". "
                f"표준국어대사전 ({PAPERS}/stdict/stdict_search_번째.txt), «번째»: \"차례나 횟수를 나타내는 말.\""),
    ]
    block = {
        "source": f"{CLDR}. The forms stop below 10^18, where the rule sets write digits.",
        "rulesets": rulesets,
        "forms": {"cardinal": {"variants": cardinal, "case": {"attributive": attributive}, "maximum": MAXIMUM},
                  "ordinal": {"variants": ordinal, "maximum": MAXIMUM, "minimum": "1"}},
        "decimal": {"word": "점", "places": 3, "joined": True, "ruleset": "spellout-cardinal-sinokorean",
                    "source": f"{CLDR}, %spellout-cardinal-sinokorean: \"x.x: ←←점→→→;\" writes the decimals with no space. "
                              "%spellout-cardinal-native: \"x.x: =%spellout-cardinal-sinokorean=;\"."},
        "fraction": None,  # with no key, the writer reads the denominator as an ordinal
    }
    splice(Path("numtag/lexicon/ko.json"), block, check=check)


if __name__ == "__main__":
    assert sys.argv[1] == "ko"
    write("--check" in sys.argv)

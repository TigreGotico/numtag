"""Write the writer block of vi from CLDR 47 RBNF.

usage: python scripts/writer_vi.py vi [--check]

scripts/cldr/vi.xml is common/rbnf/vi.xml of the CLDR release-47 tag. The rule
sets are copied rule by rule, without the decimal rules and the digit fallback.
Each regional variant is a copy of the cardinal rule sets with one word changed.
"""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import splice

CLDR = "Unicode CLDR 47 (release-47), common/rbnf/vi.xml"
PAPERS = "Papers/Languages/Austroasiatic/Vietnamese"
ENWIKI = f"English Wikipedia, Vietnamese numerals, revision 1372304692 ({PAPERS}/enwiki_Vietnamese_numerals_rev1372304692.txt)"
SOHA = "Soha Tra Từ, Từ điển Việt - Việt"
RULESETS = ["spellout-cardinal", "teen", "x-ty", "after-hundred", "after-thousand-or-more", "spellout-ordinal"]
FAMILY = ["spellout-cardinal", "x-ty", "after-hundred", "after-thousand-or-more"]
NORTH = (f"{ENWIKI}: \"{{{{lang|vi|Một trăm linh một}}}} ({{{{vi-nom|𠬠𤾓零𠬠}}}}) is the Northern form\". {SOHA} "
         f"({PAPERS}/soha_linh.txt), «linh»: \"một trăm linh tám (108)\".")
SOUTH = (f"{ENWIKI}: \"{{{{lang|vi|Nghìn}}}} is the standard word in Northern Vietnam, whilst {{{{lang|vi|ngàn}}}} is the "
         "word used in the South.\"; \"{{lang|vi|một trăm lẻ một}} ({{vi-nom|𠬠𤾓𥘶𠬠}}) is commonly used in the Southern "
         "and Central dialect groups of Vietnam.\"")
BON = f"{SOHA} ({PAPERS}/soha_tư.txt), «tư»: \"bốn tư (bốn mươi bốn)\": the dictionary writes 44 with bốn after the ten."
HAI = (f"{ENWIKI}: \"two is occasionally rendered using the Sino-Vietnamese {{{{lang|vi|nhì}}}}\"; "
       "\"{{lang|vi|thứ hai • thứ nhì}}\".")
# variant name: (word in the XML, word of the variant, rule that the variant drops)
CHANGES = {"north": ("lẻ", "linh", None), "south": ("nghìn", "ngàn", None), "bon": (None, None, ("x-ty", "4"))}
MAXIMUM = "9" * 18


def variant(name: str, reason: str, names: list[str], source: str) -> dict:
    return {"ruleset": name, "reason": reason, **({"names": names} if names else {}), "source": source}


def write(check: bool) -> None:
    xml = Path(__file__).parent / "cldr" / "vi.xml"
    found = {rs.get("type"): rs for rs in ET.parse(xml).getroot().iter("ruleset")}
    rulesets = {}
    for name in RULESETS:
        rules = [{"value": rule.get("value"), "text": re.sub(r"%%?([\w-]+)", r"%\1", rule.text)}
                 for rule in found[name].iter("rbnfrule") if rule.get("value") != "x.x" and "#" not in rule.text]
        rulesets[name] = {"source": f"{CLDR} %{name}, without the decimal rules and the digit fallback.", "rules": rules}
    family = re.compile("%(" + "|".join(FAMILY) + r")(?![\w-])")
    for suffix, (old, new, dropped) in CHANGES.items():
        for name in FAMILY:
            rules = [{"value": rule["value"],
                      "text": family.sub(rf"%\1-{suffix}", rule["text"].replace(old, new) if old else rule["text"])}
                     for rule in rulesets[name]["rules"] if (name, rule["value"]) != dropped]
            change = f"«{new}» for «{old}»" if old else f"no rule for {dropped[1]} in %{dropped[0]}"
            rulesets[f"{name}-{suffix}"] = {"source": f"{CLDR} %{name}, with {change}.", "rules": rules}
    rulesets["spellout-ordinal-hai"] = {
        "source": f"{CLDR} %spellout-ordinal, with the cardinal for 2. {HAI}",
        "rules": [{"value": rule["value"], "text": "thứ =%spellout-cardinal=;" if rule["value"] == "2" else rule["text"]}
                  for rule in rulesets["spellout-ordinal"]["rules"]]}

    cardinal = [
        variant("spellout-cardinal", "standard", [],
                f"{CLDR}, %spellout-numbering: \"0: =%spellout-cardinal=;\": the rule set that numbers the items of a list."),
        variant("spellout-cardinal-north", "variant_spelling", ["north"], NORTH),
        variant("spellout-cardinal-south", "variant_spelling", ["south"], SOUTH),
        variant("spellout-cardinal-bon", "variant_spelling", ["bon"], BON),
    ]
    ordinal = [
        variant("spellout-ordinal", "standard", [],
                f"{CLDR}, %spellout-ordinal: \"1: thứ nhất;\", \"2: thứ nhì;\", \"4: thứ tư;\"."),
        variant("spellout-ordinal-hai", "variant_spelling", ["hai"], HAI),
    ]
    block = {
        "source": f"{CLDR}. The forms stop below 10^18, where the rule sets write digits.",
        "rulesets": rulesets,
        "forms": {"cardinal": {"variants": cardinal, "maximum": MAXIMUM},
                  "ordinal": {"variants": ordinal, "maximum": MAXIMUM, "minimum": "1"}},
        "decimal": {"word": "phẩy", "places": 3,
                    "source": f"{CLDR}, %spellout-cardinal: \"x.x: ←← phẩy →→;\". {SOHA} ({PAPERS}/soha_phẩy.txt), "
                              "«phẩy»: \"một phẩy năm (1,5)\"."},
        "fraction": None,  # with no key, the writer reads the denominator as an ordinal
    }
    splice(Path("numtag/lexicon/vi.json"), block, check=check)


if __name__ == "__main__":
    assert sys.argv[1] == "vi"
    write("--check" in sys.argv)

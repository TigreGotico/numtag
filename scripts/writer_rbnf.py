"""Write the writer block of each language of TABLE from its CLDR RBNF rules, scripts/cldr/<lang>.xml.

usage: python scripts/writer_rbnf.py [LANG ...] [--check]

With no LANG, the script writes every language of TABLE. A language with no reader lexicon gets a writer-only
lexicon, numtag/lexicon/<lang>.json: format_version, the settings scale, decimal_mark and group_mark, and the
writer block. A language with a reader lexicon gets its writer block spliced in.

The block holds the rule sets that the forms reach, with no decimal rule (x.x), no other special rule and no digit
fallback (a rule with "#"). The conversion follows ICU4J RuleBasedNumberFormat:
- A rule text that starts with an apostrophe keeps the text after it, with its spaces.
- The private rule set "%%name" is the rule set "name".
- A rule with two substitutions whose base value is not an even multiple of its divisor rolls back: a number that is an
  even multiple of the divisor reads with the rule before it. That rule text is the "round" text of the rule, so the
  rule before it has no substitution or the same divisor.
- The maximum of a form is one less than the base value of the first digit fallback that its rule sets reach.
The block has no fraction reading: CLDR RBNF has no fraction rules. Each entry of TABLE names the rule set of each form, the scale with its reason, and the choices that the XML does
not give, each with its source.
"""
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import render, splice  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from numtag.lexicon import FORMAT_VERSION  # noqa: E402

XML = Path(__file__).parent / "cldr"
LEXICONS = ROOT / "numtag" / "lexicon"
ICU = ("ICU4J 79 API documentation, class com.ibm.icu.text.RuleBasedNumberFormat "
       "(Papers/Reference/Standards/icu4j79_RuleBasedNumberFormat.html)")
ROLLBACK = (ICU + ": \"If that rule has two substitutions, its base value is not an even multiple of its divisor, and the "
            "number is an even multiple of the rule's divisor, use the rule that precedes it in the rule list.\"")
APOSTROPHE = (ICU + ": \"If a rule body begins with an apostrophe, the apostrophe is ignored, but all text after it becomes "
              "significant (this is how you can have a rule's rule text begin with whitespace).\"")
SYMBOLS = ("Unicode CLDR release-44, common/main/{lang}.xml, <symbols numberSystem=\"latn\"> "
           "(Papers/Reference/Standards/cldr44_main_number_symbols.json)")
ROOT_SYMBOLS = "common/main/root.xml, <symbols numberSystem=\"latn\">: \"{root}\""
# The marks of each language: (decimal, group), as common/main/<lang>.xml gives them; "↑↑↑" inherits root.
MARKS = {"root": (".", ","), "af": (",", " "), "am": ("↑↑↑", "↑↑↑"), "fil": ("↑↑↑", "↑↑↑"), "hy": (",", " "),
         "ka": (",", " "), "kk": (",", " "), "km": ("↑↑↑", "↑↑↑"), "lo": (",", "."), "my": ("↑↑↑", "↑↑↑"),
         "th": ("↑↑↑", "↑↑↑")}
MARK_ATTRIBUTES = {"my": ' draft="contributed"'}

LAO_FILE = "Papers/Languages/Tai-Kadai/Lao/wiktionary_lao_number_words.json"
LAO = f"en.wiktionary ({LAO_FILE})"
LAO_MODULE = f"en.wiktionary, Module:number list/data/lo ({LAO_FILE})"
NO_SCALE = "the rule sets name no word for 10^9 or 10^12 of their own, so the scale changes no value"
# lang: CLDR version of the XML, the rule set of each form ("ordinal" None where the XML has no spellout-ordinal),
# the scale and its reason, word replacements {CLDR word: (word, source)}, and notes on the conversion.
TABLE = {
    "af": {"cldr": 44, "cardinal": "spellout-cardinal", "ordinal": "spellout-ordinal",
           "scale": ("long", "«miljard» is 10^9 and «biljoen» 10^12, the long scale")},
    "am": {"cldr": 44, "cardinal": "spellout-cardinal", "ordinal": "spellout-ordinal",
           "scale": ("short", "«ቢሊዮን» is 10^9 and «ቲሪሊዮን» 10^12, the short scale")},
    "fil": {"cldr": 44, "cardinal": "spellout-cardinal", "ordinal": "spellout-ordinal",
            "scale": ("short", "«bilyón» is 10^9 and «trilyón» 10^12, the short scale")},
    "hy": {"cldr": 44, "cardinal": "spellout-cardinal", "ordinal": None,
           "scale": ("long", "«միլիար» is 10^9 and «բիլիօն» 10^12, the long scale")},
    "ka": {"cldr": 44, "cardinal": "spellout-cardinal", "ordinal": None,
           "scale": ("long", "«მილიარდ» is 10^9 and «ბილიონ» 10^12, the long scale")},
    "kk": {"cldr": 45, "cardinal": "spellout-cardinal", "ordinal": "spellout-ordinal",
           "scale": ("short", "«миллиард» is 10^9 and «триллион» 10^12, the short scale"),
           "decimal": ("The x.x rule reads the decimals as a count after a word of their power of ten, "
                       "\"←← бүтін →%%fractions→;\" and %fractions \"100: жүзден ←%spellout-cardinal←;\". The writer "
                       "block has no reading in that order, so the lexicon has no decimal word, and a number with "
                       "decimals raises UnsupportedFormError.")},
    "km": {"cldr": 44, "cardinal": "spellout-numbering", "ordinal": "spellout-ordinal", "scale": ("short", NO_SCALE),
           "note": ("The cardinal form reads %spellout-numbering: %spellout-cardinal is \"0: =%spellout-numbering=;\" "
                    "alone, with no -x rule and no x.x rule.")},
    "lo": {"cldr": 44, "cardinal": "spellout-cardinal", "ordinal": "spellout-ordinal", "scale": ("short", NO_SCALE),
           "replace": {
               "ศูนย์": ("ສູນ", LAO + ", «ສູນ», Etymology 3, Numeral: \"# [[zero]].\"; " + LAO_MODULE
                         + ": 'numbers[0] = { cardinal = \"ສູນ\", }'"),
               "ลบ": ("ລົບ", f"lo.wikipedia, «ຈຳນວນຖ້ວນ» ({LAO_FILE}): \"[[ຈຳນວນທຳມະຊາດ]]ລົບ ([[−1]], −2, −3, "
                      "...)\": the negative numbers are the natural numbers with «ລົບ»"),
               "จุด": ("ຈຸດ", LAO + ", «ຈຸດ»: \"# [[point]] (location, position)\", the derived term "
                       "\"ຈຸດທົດສະນິຍົມ<t:[[decimal point]]>\""),
               "ร้อย": ("ຮ້ອຍ", LAO + ", «ຮ້ອຍ», Numeral: \"# [[hundred]]\"; " + LAO_MODULE
                        + ": 'numbers[100] = { cardinal = { \"ຮ້ອຍ\", \"ຮ້ອຽ\" } }'"),
               "พัน": ("ພັນ", LAO + ", «ພັນ», Numeral: \"# [[thousand]]\"; " + LAO_MODULE
                       + ": 'numbers[1000] = { cardinal = { \"ພັນ\" } }'"),
               "หมื่น": ("ໝື່ນ", LAO + ", «ໝື່ນ», Numeral: \"# {{cln|lo|cardinal numbers}} [[ten thousand]]\""),
               "แสน": ("ແສນ", LAO + ", «ແສນ», Numeral: \"# {{cln|lo|cardinal numbers}} [[hundred thousand]]\""),
               "ล้าน": ("ລ້ານ", LAO + ", «ລ້ານ», Etymology 1, Number: \"# [[million]]\""),
               "ที่": ("ທີ່", LAO_MODULE + ": 'num.ordinal = { \"ທີ່\" .. (num.cardinal[1] or num.cardinal) }'"),
           },
           "note": ("CLDR lo.xml writes the zero, the minus word, the decimal word, the words of 100 to 10^6 and the "
                    "ordinal prefix in the Thai script (ศูนย์, ลบ, จุด, ร้อย, พัน, หมื่น, แสน, ล้าน, ที่). The writer "
                    "replaces each with the Lao word; the source of each replacement is in the rule set source.")},
    "my": {"cldr": 44, "cardinal": "spellout-cardinal", "ordinal": "spellout-ordinal", "scale": ("short", NO_SCALE)},
    "th": {"cldr": 44, "cardinal": "spellout-cardinal", "ordinal": "spellout-ordinal", "scale": ("short", NO_SCALE)},
}


def cldr_name(lang: str) -> str:
    return f"CLDR RBNF {lang}.xml (CLDR version {TABLE[lang]['cldr']})"


def read_xml(lang: str) -> dict[str, list[dict]]:
    """Each rule set of the XML: its rules as {"value", "text"} and "radix" where the rule has one."""
    root = ET.parse(XML / f"{lang}.xml").getroot()
    grouping = next(g for g in root.iter("rulesetGrouping") if g.get("type") == "SpelloutRules")
    return {rs.get("type"): [{"value": r.get("value"), "text": r.text or "", **({"radix": r.get("radix")} if r.get("radix") else {})}
                             for r in rs.iter("rbnfrule")] for rs in grouping.iter("ruleset")}


def calls(text: str) -> set[str]:
    return set(re.findall(r"%%?([\w-]+)", text))


def is_number_rule(rule: dict) -> bool:
    return rule["value"].isdigit() and "#" not in rule["text"]


def reached(xml: dict, start: list[str]) -> list[str]:
    """The rule sets that ``start`` reaches through its number rules and its -x rule, in XML order."""
    seen, todo = set(), list(start)
    while todo:
        name = todo.pop()
        if name in seen:
            continue
        seen.add(name)
        for rule in xml[name]:
            if is_number_rule(rule) or rule["value"] == "-x":
                todo += sorted(calls(rule["text"]))
    return [name for name in xml if name in seen]


def convert_text(lang: str, text: str) -> str:
    if text.startswith("'"):
        text = text[1:]
    text = re.sub(r"%%?([\w-]+)", r"%\1", text)
    for old, (new, _) in TABLE[lang].get("replace", {}).items():
        text = text.replace(old, new)
    return text


def divisor(rule: dict) -> int:
    radix, base, value = int(rule.get("radix", 10)), int(rule["value"]), 1
    while value * radix <= base:
        value *= radix
    return value


def rolls_back(numbers: list[dict], k: int) -> bool:
    """Whether a number that the rule k reads can roll back: the rule has a quotient and a remainder, its base value
    is no even multiple of its divisor, and an even multiple lies below the base value of the next rule."""
    rule, d = numbers[k], divisor(numbers[k])
    base = int(rule["value"])
    if not k or "←" not in rule["text"] or "→" not in rule["text"] or not base % d:
        return False
    first = base + d - base % d
    return k + 1 == len(numbers) or first < int(numbers[k + 1]["value"])


def convert_rules(lang: str, rules: list[dict]) -> list[dict]:
    """The number rules and the -x rule, converted; a rule that rolls back gets the text of the rule before it as "round"."""
    kept = [rule for rule in rules if rule["value"] == "-x" or is_number_rule(rule)]
    numbers = [rule for rule in kept if rule["value"] != "-x"]
    out = []
    for rule in kept:
        new = {"value": rule["value"], "text": convert_text(lang, rule["text"])}
        if "radix" in rule:
            new["radix"] = int(rule["radix"])
        sources = [APOSTROPHE] if rule["text"].startswith("'") else []
        if rule["value"] != "-x" and rolls_back(numbers, numbers.index(rule)):
            before = numbers[numbers.index(rule) - 1]
            if ("←" in before["text"] or "→" in before["text"]) and divisor(before) != divisor(rule):
                sys.exit(f"{lang}: the rule {rule['value']} rolls back to a rule with another divisor")
            new["round"] = convert_text(lang, before["text"])
            sources.append(ROLLBACK)
        if sources:
            new["source"] = " ".join(sources)
        out.append(new)
    return out


def maximum(xml: dict, names: list[str]) -> str:
    """One less than the smallest digit fallback base among the rule sets."""
    bases = [int(rule["value"]) for name in names for rule in xml[name] if rule["value"].isdigit() and "#" in rule["text"]]
    if not bases:
        sys.exit(f"no digit fallback in {names}: the maximum of the form is unknown")
    return str(min(bases) - 1)


def scale_rule_texts(xml: dict, cardinal: str) -> str:
    texts = [f"\"{rule['value']}: {rule['text']}\"" for rule in xml[cardinal]
             if rule["value"] in ("1000000000", "1000000000000")]
    return ", ".join(texts)


def decimal_block(lang: str, xml: dict, cardinal: str) -> dict:
    rule = next((r for r in xml[cardinal] if r["value"] == "x.x"), None)
    where = f"{cldr_name(lang)}, %{cardinal}"
    if "decimal" in TABLE[lang]:
        return {"word": None, "places": 3, "source": f"{where}. {TABLE[lang]['decimal']}"}
    match = re.fullmatch(r"←←([\s\u200b]*)(\S+?)([\s\u200b]*)→→→?;", rule["text"]) if rule else None
    if not match:
        sys.exit(f"{lang}: the x.x rule {rule and rule['text']!r} is not «←← word →→»")
    word = convert_text(lang, match.group(2))
    source = (f"{where} \"x.x: {rule['text']}\": the whole part, the word, then each decimal digit. The writer "
              "puts a space between the parts")
    if word != match.group(2):
        source += f"; «{match.group(2)}» is «{word}»: {TABLE[lang]['replace'][match.group(2)][1]}"
    if " " not in match.group(1) + match.group(3):
        source += "; the rule joins them with " + ("U+200B" if "\u200b" in rule["text"] else "no space")
    return {"word": word, "places": 3, "read": "digits", "source": source + "."}


def form(lang: str, xml: dict, name: str) -> dict:
    return {"variants": [{"ruleset": name, "reason": "standard", "source": f"{cldr_name(lang)}, %{name}"}],
            "maximum": maximum(xml, reached(xml, [name]))}


def block(lang: str) -> dict:
    entry, xml = TABLE[lang], read_xml(lang)
    roots = [entry["cardinal"]] + ([entry["ordinal"]] if entry["ordinal"] else [])
    names = reached(xml, roots)
    rulesets = {}
    for name in names:
        source = f"{cldr_name(lang)}, %{name}, without the decimal rule, the special rules and the digit fallback"
        words = [(old, new, why) for old, (new, why) in entry.get("replace", {}).items()
                 if any(old in rule["text"] for rule in xml[name])]
        if words:
            source += ". " + "; ".join(f"«{old}» is «{new}»: {why}" for old, new, why in words)
        rulesets[name] = {"source": source, "rules": convert_rules(lang, xml[name])}
    forms = {"cardinal": form(lang, xml, entry["cardinal"])}
    if entry["ordinal"]:
        forms["ordinal"] = form(lang, xml, entry["ordinal"])
    note = f". {entry['note'].rstrip('.')}" if "note" in entry else ""
    return {"source": f"{cldr_name(lang)} (scripts/cldr/{lang}.xml){note}. CLDR RBNF has no fraction rules, so the "
                      "block has no fraction reading", "rulesets": rulesets, "forms": forms,
            "decimal": decimal_block(lang, xml, entry["cardinal"]), "fraction": None}


def settings(lang: str) -> dict:
    entry, xml = TABLE[lang], read_xml(lang)
    value, reason = entry["scale"]
    rules = scale_rule_texts(xml, entry["cardinal"])
    out = {"scale": {"value": value, "source": f"{cldr_name(lang)}, %{entry['cardinal']}"
                     + (f" {rules}: {reason}." if rules else f": {reason}.")}}
    attribute = MARK_ATTRIBUTES.get(lang, "")
    for key, k, tag in (("decimal_mark", 0, "decimal"), ("group_mark", 1, "group")):
        mark = MARKS[lang][k]
        quote = f"\"<{tag}{attribute}>{mark}</{tag}>\""
        if mark == "↑↑↑":
            mark = MARKS["root"][k]
            quote += " inherits root, " + ROOT_SYMBOLS.format(root=f"<{tag}>{mark}</{tag}>")
        out[key] = {"value": mark, "source": SYMBOLS.format(lang=lang) + ": " + quote}
    return out


def write(lang: str, check: bool) -> None:
    path = LEXICONS / f"{lang}.json"
    data = block(lang)
    if path.exists() and "words" in json.loads(path.read_text(encoding="utf-8")):
        splice(path, data, check=check)
        return
    head = json.dumps({"format_version": FORMAT_VERSION, "settings": settings(lang)}, ensure_ascii=False, indent=2)
    head = head.replace('{\n      "value"', '{"value"').replace('",\n      "source"', '", "source"').replace('"\n    }', '"}')
    text = render(head + "\n", data)
    assert json.loads(text)["writer"] == data
    if check:
        if not path.exists() or path.read_text(encoding="utf-8") != text:
            sys.exit(f"{path}: the writer-only lexicon differs from the generator")
        return
    path.write_text(text, encoding="utf-8")


def main() -> None:
    check = "--check" in sys.argv
    langs = [arg for arg in sys.argv[1:] if not arg.startswith("--")] or sorted(TABLE)
    for lang in langs:
        write(lang, check)
    print(f"{len(langs)} languages in, {len(langs)} lexicons {'checked' if check else 'written'}")


if __name__ == "__main__":
    main()

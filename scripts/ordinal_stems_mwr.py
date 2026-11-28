"""Give the mwr cardinals the ordinal stems of the -वौ, -वों, -वीं and -वा forms.

The class goes in "inflection", and each cardinal from 5 up gets a "stems" line.
A teen that ends in a vowel sign drops it (इग्यारै gives इग्यार-), as before -मौ
(Bahal §5.2.3: "इगियारै इगियारमौ"). Every other cardinal is its own stem.

usage: python scripts/ordinal_stems_mwr.py [--check]
"""
import json
import re
import sys
from pathlib import Path

LEXICON = Path(__file__).parents[1] / "numtag/lexicon/mwr.json"
CLASS = "mwr.ord.v"
L = "Lalas, Sitaram (ed.), Rājasthānī Sabad Kos (Papers/Languages/Indo-Aryan/Marwari/"
SOURCE = (
    L + "lalas_rajasthani_sabad_kos_pt4-3_djvu.txt, OCR text, lines 26921-26923): \"सताईसमोौं, सताईसवौं-वि-->जो क्रम में "
    "छाईस के बाद श्राता हो ! रू भे --सत्ताईतमौ, सत्ताईसवौ\"; " + L + "lalas_rajasthani_sabad_kos_pt2-1_djvu.txt, OCR text, "
    "lines 91170-91172): \"तेईसमों, तेईसवॉ-वि०--२३ वा, तेवीसवाँ । (स्थरी० तेईसमी तेईसवी ) रूण्मे०--तेइसमौं, तेइसवौं, तेवीसमउ\"; "
    "line 87489: \"तिरेपनमोँ, तिरेपनवौं-वि०--५ ३ वा\"; " + L + "lalas_rajasthani_sabad_kos_pt2-2_djvu.txt, OCR text, line 10431): "
    "\"दसवौं-- देखो 'दद्यमों' (रू,भे.)\"; " + L + "lalas_rajasthani_sabad_kos_pt3-1_djvu.txt, OCR text, lines 2441 and 2452): "
    "\"वि०स्त्री ०--जिसका स्थान क्रमशः चार के बाद पड़े, पाँचवीं\", \"रू०मे०--पांचमि, पांचमी, पांचवीं\": -वौ, -वौं masculine, "
    "-वीं feminine; Swami, Narottamdas, Rājasthānī Vyākaraṇ (Papers/Languages/Indo-Aryan/Marwari/swami_narottamdas_rajasthani_"
    "vyakaran_djvu.txt), §100: \"पैलो, दूजो, दसवो, हजारबो\"; line 6908: \"पाचवो, सातवो, दसवों\". SILVER: -वा, which Lalas "
    "prints only in the Hindi glosses (\"२३ वा\", \"चौबीसवा वर्ष\"); every stem past the printed ones, by the pattern of the "
    "examples; 1, 2, 3, 4 and 6 have their own ordinals (Bahal §5.2.3: \"पैलौ दूजौ~बीजौ तीजौ चौथौ पांचमौ छठौ\") and get no stem. "
    "The verb infinitives in -वौ and -वो share forms with the ordinals of 5 and 13, which read as homographs: " + L +
    "lalas_rajasthani_sabad_kos_pt3-1_djvu.txt, OCR text, line 24010): \"पांचणो, पांचवौ-दिखो 'पाणों, पावौ' (रू.भे.)\"; " + L +
    "lalas_rajasthani_sabad_kos_pt2-1_djvu.txt, OCR text, line 87284): \"तरणी, तरबो, ते रणो, तेरवो -- रू० मे०\""
)
AMBIGUOUS = {"पांचवौ", "पांचवो", "तेरवौ", "तेरवो"}
SUFFIXES = ["वौ", "वौं", "वों", "वो", "वीं", "वा"]
OWN_ORDINAL = {"0", "1", "2", "3", "4", "6"}
# नव + वौ is the infinitive नववौ (to bow, Lalas "विनववौ"); 9 takes the stem नौ.
NO_STEM = {"नव"}
DROP = "ैेा"


def stem(word: str, value: str) -> str | None:
    if value in OWN_ORDINAL or word in NO_STEM:
        return None
    if 11 <= int(value) <= 18 and word[-1] in DROP:
        return word[:-1]
    return word


def render(text: str) -> str:
    text = re.sub(r'\n {3}"stems": \{"[^"]+": \["' + re.escape(CLASS) + r'"\]\},', "", text)
    text = re.sub(r'\n {3}"ambiguous_forms": \[[^\]]*\],(?=\n {3}"source")', "", text)
    text = re.sub(r'\n "inflection": \{\n  "' + re.escape(CLASS) + r'": .*\n \},', "", text)
    entry = re.compile(r'(\n {2}\{\n {3}"word": "([^"]+)",\n {3}"role": "(unit|ten)",\n {3}"value": "(\d+)",)')

    def add(match: re.Match) -> str:
        s = stem(match.group(2), match.group(4))
        if s is None:
            return match.group(1)
        keys = {"stems": {s: [CLASS]}}
        ambiguous = sorted(s + x for x in SUFFIXES if s + x in AMBIGUOUS)
        if ambiguous:
            keys["ambiguous_forms"] = ambiguous
        return match.group(1) + "".join(f"\n   {json.dumps({k: v}, ensure_ascii=False)[1:-1]}," for k, v in keys.items())

    text = entry.sub(add, text)
    block = {"value": SUFFIXES, "source": SOURCE, "ordinal": True}
    line = f'\n "inflection": {{\n  "{CLASS}": {json.dumps(block, ensure_ascii=False)}\n }},'
    return text.replace('\n "entries": [', line + '\n "entries": [', 1)


def main() -> None:
    text = LEXICON.read_text(encoding="utf-8")
    new = render(text)
    json.loads(new)
    if "--check" in sys.argv:
        if new != text:
            sys.exit(f"{LEXICON}: the ordinal stems differ from the generator")
        return
    LEXICON.write_text(new, encoding="utf-8")
    print(f"stems: {new.count(CLASS) - 1}")


main()

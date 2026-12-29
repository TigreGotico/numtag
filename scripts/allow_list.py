"""Rebuild the allow-list entries of one language from the writer golden file: each row where the
writer differs from ovos-number-parser gets the output of numtag and the source of its category.

usage: python scripts/allow_list.py LANG [--check]
A row with no category stops the script, so every entry has a source.
"""
import unicodedata, sys, json, collections, os, re, difflib
from fractions import Fraction
from pathlib import Path
os.chdir(Path(__file__).parents[1])
sys.path.insert(0, "tests"); import golden_writers as gw
from numtag import spell, SpokenForm, tag_numbers
from numtag.lexicon import writer_block
lang = sys.argv[1]
rows = gw.stored(lang)
CIB = "https://ciberduvidas.iscte-iul.pt/consultorio/perguntas/"
SRC = {
 "quadringentesimo": "Priberam, \"quadringentésimo\": \"Que ou o que ocupa o último lugar numa série de quatrocentos\"; \"quadrigentésimo\" has no definition in Priberam.",
 "whole_float": "numtag docs/values.md: a value is a canonical digit string, and the float 2.0 of the row is the digit string \"2\", with no decimals to read.",
 "scientific": "ovos-number-parser 0.30.1a1 numbers_pt.py, pronounce_number_pt: the function has no scientific parameter, so the row reads the plain number." if lang.startswith("pt") else f"ovos-number-parser 0.31.5a2 numbers_{lang}.py: the writer has no scientific parameter, so the row reads the plain number.",
 "zero_denominator": "numtag docs/values.md: \"A fraction with a zero denominator has no value\"; spell raises ValueError.",
 "negative": "Ciberdúvidas 11493 (" + CIB + "numeros-fraccionarios/11493): «um meio», «um terço»; Ciberdúvidas 4181 (" + CIB + "um-doze-avos/4181): «Avo, no singular, só em um avo e meio avo». A numerator of one takes the singular, and the minus word leads, as for a negative cardinal.",
 "avos": "Ciberdúvidas 35323 (" + CIB + "denominadores-multiplos-de-1000-10-000-100-000-1000-000/35323), after Celso Cunha: «Quando o ordinal é expresso por mais que uma palavra, usa-se … o cardinal seguido do termo avos … 10 000 → dez mil avos»; Ciberdúvidas 4181: «escreve-se um doze avos, dois treze avos, sempre com avos no plural».",
 "ordinal_denominator": "Ciberdúvidas 35323, after Celso Cunha: «pode ser usada a mesma designação para o fracionário que para ordinal, se expresso numa só palavra … 1/1000000 → milionésimo»; Ciberdúvidas 38878 (" + CIB + "a-leitura-de-15000/38878), citing Cunha & Cintra p. 375: «pelo ordinal correspondente: quarto, quinto, centésimo»; Priberam, \"quadragésimo\", sense 2: «Um quarenta avos».",
 "big_ordinal": "numtag/lexicon/pt-PT.json, the scale_noun entries: the rank-th -illion is 10^(6 x rank) in the long scale, so \"sedecilião\" (rank 16) is 10^96 and 10^100 is \"dez mil sedecilionésimo\". No entry names 10^300, so its ordinal has no words.",
 "short_ordinal": "numtag/lexicon/pt-BR.json, the scale_noun entries and the short scale of pt-BR (Priberam, \"bilião\", sense 2: \"[Brasil] Mil milhões (10^9)\"): the rank-th -illion is 10^(3 x rank + 3), so \"nonilhão\" (rank 9) is 10^30.",
 "class_e": "Gramática do Português (Fundação Calouste Gulbenkian, 2013-2020, p. 932/933), quoted in Ciberdúvidas 8981: the conjunction «Liga também as duas classes mais à direita do numeral que contenham valores expressos» when the second ends in two zeros or «começa por zero», «2 007 000 – dois milhões e sete mil»; CLDR RBNF pt_PT and pt (unicode-rbnf 2.5.1) read 1000001000000 with the conjunction too. ovos-number-parser omits it between two scale words.",
 "ducentesimo": "Priberam, \"ducentésimo\": «cada uma das partes da unidade dividida em 200 partes iguais»; Ciberdúvidas 11493: «1/200 designar-se por um ducentésimo»; Priberam has no entry \"duocentésimo\".",
}
BIG_BR = 'numtag/lexicon/pt-BR.json, the scale_noun entries and the short scale of pt-BR: the -illions run with no gap to "vigintilhão" (rank 20, 10^63), so an ordinal above 10^69 - 1 has no words.'
if lang == "pt-BR":
    SRC["big_ordinal"] = BIG_BR
DPD_UNO = "RAE, Diccionario panhispánico de dudas, 2.ª ed., «uno»: before a masculine noun the numeral takes the form «un», in compounds too: «Tengo veintiún años»."
SRC.update({
 "es_neutral": "Spanish has no neuter numeral. A call with no noun gender reads the bare number: CLDR RBNF es (unicode-rbnf 2.5.1), %spellout-numbering, 1 «uno», 21 «veintiuno».",
 "es_millardo": "CLDR RBNF es (unicode-rbnf 2.5.1), %spellout-numbering: 10^9 reads «mil millones», a count of millions. The lexicon reads «millardo» too.",
 "es_apocope": DPD_UNO,
 "es_short": "numtag/lexicon/es.json, the setting scale: Spanish counts in the long scale only («billón» is a million millions), so a call for the short scale reads the long one.",
 "es_improper": "RAE, Diccionario panhispánico de dudas, 2.ª ed., «fraccionarios»: the denominator word is «una sola palabra: treceava, catorceava, cientounava» after the numerator, so 3/2 reads «tres medios».",
 "onp_error": "ovos-number-parser raises NotImplementedError for this number; numtag reads it from the scale_noun entries of the lexicon, or raises ValueError past the last of them.",
 "digits_number": f"ovos-number-parser numbers_{lang}.py reads each decimal digit whatever `digits` says; numtag.spell(decimals=\"number\") reads the decimals as one number, as the call asks.",
})
def category_es(row, got):
    kw, out, mine = row.get("kw", {}), str(row.get("out", row.get("err"))), str(got.get("out", got.get("err")))
    if row["fn"] == "number" and isinstance(row["arg"], float) and row["arg"] == int(row["arg"]): return "whole_float"
    if kw.get("scientific"): return "scientific"
    if out == "NotImplementedError": return "onp_error"
    head, _, last = mine.rpartition(" ")
    if kw.get("gender") == "masculine" and last in ("un", "veintiún") and out == f"{head} {last}o".strip().replace("veintiúno", "veintiuno"): return "es_apocope"
    if kw.get("gender") == "neutral" and mine.replace("uno", "un").replace("veintiun", "veintiún") == out: return "es_neutral"
    if "millardo" in out: return "es_millardo"
    if kw.get("scale") == "short" and re.search(r"(?:b|tr|cuatr|quint|sext|sept|oct|non|dec)illon", out): return "es_short"
    if row["fn"] == "fraction":
        top, bottom = (t.lstrip("-") for t in row["arg"].split("/"))
        if bottom == "0": return "zero_denominator" if got == {"err": "ValueError"} else None
        if int(top) >= int(bottom) and " y " in out: return "es_improper"
    return None
EU_N = "Euskaltzaindia (Papers/Languages/Iberian/Basque/)"
SRC.update({
 "eu_eta": EU_N + ", 7. araua: \"mila eta berrehun, baina mila berrehun eta bi\"; 203. araua: \"1 647 413 milioi bat seiehun eta berrogeita zazpi mila laurehun eta hamahiru\", \"60 200 001 hirurogei milioi berrehun mila eta bat\": \"eta\" stands before a rest only when the rest has no \"eta\" of its own; ovos-number-parser writes \"eta\" after every scale word.",
 "eu_scale_ordinal": EU_N + ", 203. araua, the ordinal table: \"1 000 000. milioigarren\"; ovos-number-parser writes \"milioi batgarren\".",
 "eu_fraction": EU_N + ", 203. araua: \"1/3 heren23 heren bat\", \"2/3: bi heren\", \"3/2 = hiru erdi\", \"13/47 hamahiru zati berrogeita zazpi\": a part is the cardinal with -(r)en, and a part of more than one word reads \"zati\"; ovos-number-parser writes the ordinal (\"bat hogeita laugarren\") and a mixed number (\"bat eta erdi\").",
 "eu_decimal": EU_N + ", 203. araua: \"0,27: zero koma hogeita zazpi edo zero koma bi zazpi\": the first form reads the decimals as one number; ovos-number-parser reads each digit.",
 "eu_ordinals": "numtag.spell(form=SpokenForm.ORDINAL) reads the ordinal that the call asks for (" + EU_N + ", 203. araua: \"-garren atzizkia atxikitzen zaio zenbatzaile kardinalari\"); ovos-number-parser ignores ordinals=True and reads the cardinal.",
 "eu_first": EU_N + ", 203. araua, the ordinal table: \"1. lehen/lehenengo lehenbiziko/lehendabiziko\": the writer uses the first form; 18. araua: \"ez du Euskaltzaindiak horietako batere hobesten\".",
 "eu_range": "numtag/lexicon/eu.json, the eu writer: a number goes up to 10^24 - 1, the last scale word of this lexicon (trilioi), and outside it raises ValueError.",
 "eu_short": "numtag/lexicon/eu.json, the setting scale: " + EU_N + ", 203. araua: \"Euskaraz, eskala luzea erabiltzen da\", so a call for the short scale reads the long one.",
})
def category_eu(row, got):
    kw, out, mine = row.get("kw", {}), str(row.get("out", row.get("err"))), str(got.get("out", got.get("err")))
    if row["fn"] == "number" and isinstance(row["arg"], float) and row["arg"] == int(row["arg"]): return "whole_float"
    if kw.get("scientific"): return "scientific"
    if kw.get("digits") == "number": return "digits_number"
    if "bider hamar ber" in mine or got == {"err": "ValueError"} and row["fn"] != "fraction": return "eu_range"
    if row["fn"] == "ordinal" and out == "lehenengo" and mine == "lehen": return "eu_first"
    if row["fn"] == "fraction":
        top, bottom = (t.lstrip("-") for t in row["arg"].split("/"))
        if bottom == "0": return "zero_denominator" if got == {"err": "ValueError"} else None
        norm = re.search(r"(ren|en|erdi|heren|laurden)( bat)?$", mine) or " zati " in mine
        return "eu_fraction" if norm and (re.search(r"garren$", out) or " eta " in out) else None
    if kw.get("ordinals") and re.search(r"(garren|lehen)$", mine) and not re.search(r"(garren|lehen)$", out): return "eu_ordinals"
    if row["fn"] == "number" and isinstance(row["arg"], float) and " koma " in mine: return "eu_decimal"
    flat = lambda t: re.sub(r"\b(milioi|bilioi|trilioi) bat(garren)", r"\1\2", t).replace(" eta ", " ")
    if flat(out) == flat(mine):
        return "eu_scale_ordinal" if out.replace(" eta ", " ") != mine.replace(" eta ", " ") else "eu_eta"
    if kw.get("scale") == "short" and category_eu({**row, "kw": {k: v for k, v in kw.items() if k != "scale"}}, got) is None:
        return "eu_short" if re.search(r"(bilioi|trilioi|miliar)", out + mine) else None
    if kw.get("scale") == "short": return category_eu({**row, "kw": {k: v for k, v in kw.items() if k != "scale"}}, got)
    return None
CLDR_IT = "CLDR RBNF it (unicode-rbnf 2.5.1), %spellout-ordinal-masculine: an ordinal is one word, the cardinal and \"-esimo\" (1001 \"milleunesimo\", 110 \"centodecimo\")."
TRECCANI_FRAZIONARI = "Enciclopedia dell'Italiano (Treccani, 2010-11), «numerali», § 2.3 Frazionari: \"formati da un aggettivo numerale cardinale e da un ordinale (un terzo, due quinti, quattro decimi, ecc.)\": the numerator is a cardinal, \"un\" before the denominator, and the denominator agrees with it."
SRC.update({
 "it_joined": "Enciclopedia dell'Italiano (Treccani, 2010-11), «numerali» (Papers/Languages/Romance/Italian/treccani_enciclopedia_italiano_numerali.html): \"di milione , miliardo , bilione , ecc., che hanno un regolare plurale e che, per indicare una quantità determinata, devono essere necessariamente preceduti da un altro cardinale\", with \"cinquanta milioni\" and \"quattro miliardi di persone\": the scale word is a noun and stands as a word of its own; ovos-number-parser joins it to the count (\"seicentoventottomilioni\").",
 "it_one_plural": "Enciclopedia dell'Italiano (Treccani, 2010-11), «numerali» (Papers/Languages/Romance/Italian/treccani_enciclopedia_italiano_numerali.html): \"di milione , miliardo , bilione , ecc., che hanno un regolare plurale\": a count of one takes the singular (\"un miliardo\"); ovos-number-parser writes the plural (\"unomiliardi\", \"bilioni\").",
 "it_short": "numtag/lexicon/it.json, the setting scale: Italian counts in the long scale only (CLDR RBNF it (unicode-rbnf 2.5.1): \"1000000000000: un bilione\"), so a call for the short scale reads the long one.",
 "it_apocope": "Enciclopedia dell'Italiano (Treccani, 2010-11), «numerali», ex. 24-25: in a compound before a noun «uno» \"può essere apocopato ... ottantun votanti ... quarantun anni\"; gender=masculine reads the form before a noun, as CLDR RBNF it (unicode-rbnf 2.5.1) %spellout-cardinal-masculine.",
 "it_ordinal": CLDR_IT,
 "it_split": "Vocabolario Treccani, «ordinale»: \"centesimo decimo, millesimo primo, millesimo secondo, millesimo decimo, millesimo undecimo o undicesimo, ecc. (in questi casi la grafia staccata è preferita)\"; the last round hundred and 10 of a larger ordinal is spaced in the same way.",
 "it_mille": "CLDR RBNF it (unicode-rbnf 2.5.1), %spellout-numbering: \"1000: mille\"; \"mila\" is the plural after a count (\"2000: ←←mila\"), so -1000 is \"meno mille\".",
 "it_count": "Accademia della Crusca, consulenza 1077: \"21.000: ventunomila o ventunmila: entrambe le forme vanno bene\", the full form first; Enciclopedia dell'Italiano (Treccani, 2010-11), «numerali», ex. 24-25: «uno» in a compound \"può essere apocopato\", so the apocope is optional and the full form \"ventuno\" is the unmarked one.",
 "it_mezzi": "SILVER: no saved source names the plural fraction \"mezzi\". Enciclopedia dell'Italiano (Treccani, 2010-11), «numerali», § 2.3 gives the pattern \"un terzo, due quinti, quattro decimi\" and says \"discorso a parte va fatto per mezzo\"; the writer applies the pattern to the half (\"tre mezzi\") until a source names the form.",
 "it_fraction": TRECCANI_FRAZIONARI,
 "it_big": "numtag/lexicon/it.json, the scale_noun entries: milione 10^6, miliardo 10^9, bilione 10^12, biliardo 10^15, trilione 10^18, quadrilione 10^24 (CLDR RBNF it (unicode-rbnf 2.5.1) names up to biliardo). The lexicon has no \"triliardo\" or \"quintilione\", so 10^21 reads \"mille trilioni\" and 10^30 raises ValueError.",
})
def category_it(row, got):
    kw, out, mine = row.get("kw", {}), str(row.get("out", row.get("err"))), str(got.get("out", got.get("err")))
    if row["fn"] == "number" and isinstance(row["arg"], float) and row["arg"] == int(row["arg"]): return "whole_float"
    if kw.get("scientific"): return "scientific"
    if kw.get("digits") == "number": return "digits_number"
    if out == "NotImplementedError": return "onp_error"
    if re.search(r"triliard|quadriliard|quintilion", out): return "it_big"
    if out == "meno mila" and mine == "meno mille": return "it_mille"
    if row["fn"] == "fraction":
        top, bottom = (t.lstrip("-") for t in row["arg"].split("/"))
        if bottom == "0": return "zero_denominator" if got == {"err": "ValueError"} else None
        return "it_mezzi" if bottom == "2" and top not in ("0", "1") else "it_fraction"
    if kw.get("scale") == "short" and out != mine:  # the long-scale reason of the row, else spacing, else the scale
        long = category_it({**row, "kw": {k: v for k, v in kw.items() if k != "scale"}}, got)
        if long: return long
        flat = lambda t: t.replace(" ", "").replace("uno", "un").replace("tré", "tre")
        if flat(out) == flat(mine): return "it_joined"
        one = lambda t: re.sub(r"(milion|miliard|bilion|biliard|trilion)[ieo]", r"\1", flat(t)).replace("unun", "un")
        return "it_one_plural" if one(out) == one(mine) or one("un" + out) == one(mine) else "it_short"
    if out != mine and out.replace(" ", "") == mine.replace(" ", "") and re.search(r"(milion|miliard|bilion|biliard|trilion)[ei]", mine): return "it_joined"
    if kw.get("gender") == "masculine" and re.sub(r"un\b", "uno", mine) == out: return "it_apocope"
    if row["fn"] == "ordinal" and " " not in mine.removeprefix("meno ") and " " in out.removeprefix("meno "): return "it_ordinal"
    if row["fn"] == "ordinal" and re.search(r"centesim[oa] decim[oa]$", mine) and mine.replace("esimo decimo", "odecimo").replace("esima decima", "odecima") == out: return "it_split"
    if mine.replace("uno", "un") == out.replace("uno", "un"): return "it_count"
    return None
FR_ACADEMIE = "Académie française, «Questions de langue: nombres»: the traditional spelling links with a space the \"et\" of 21, 31 ... 71 (\"vingt et un\"), and \"il est également possible, en accord avec les Rectifications de l'orthographe ... de lier par un trait d'union tous les éléments\". The writer prints the traditional spelling; ovos-number-parser joins only \"-et-\", which neither spelling does."
SRC.update({
 "fr_et": FR_ACADEMIE,
 "fr_fraction": "OQLF, Banque de dépannage linguistique 23494, «Pluriel des fractions»: the denominator is a noun that \"prend la marque du pluriel comme tout autre nom\" (\"deux cinquièmes\"), so \"trois demis\" and \"cinq onzièmes\"; ovos-number-parser reads an improper fraction as a mixed number. SILVER: the plural after \"zéro\".",
 "fr_big": "numtag/lexicon/fr-FR.json, the scale_noun entries: million 10^6, milliard 10^9, billion 10^12, billiard 10^15, trillion 10^18 (long scale), so 10^15 reads \"un billiard\" and a number above the last scale word raises ValueError.",
 "fr_zero": "CLDR RBNF fr, %spellout-ordinal-masculine: \"0: zéroième\"; the call asks for the ordinal, and ovos-number-parser reads the cardinal.",
 "fr_scale_count": "Académie française, «vingt et cent»: \"Ils restent également invariables lorsqu’ils sont employés comme adjectifs numéraux ordinaux\": \"quatre-vingt millionième\"; ovos-number-parser writes the plural s before the ordinal of a scale.",
 "fr_scale_one": "CLDR RBNF fr, %spellout-ordinal-masculine reads the ordinal of 10^6 as \"millionième\" with no \"un\"; numtag reads every scale ordinal so, \"billiardième\".",
 "fr_et_unieme": "Dictionnaire de l’Académie française, 9e éd., «unième»: \"Ne s’emploie qu’avec les nombres vingt, trente, quarante, cinquante, soixante, quatre-vingts, cent et mille, souvent précédé de et\", example \"la mille et unième nuit\"; ovos-number-parser writes \"cent unième\".",
 "fr_short": "numtag/lexicon/fr-FR.json, the setting scale: French counts in the long scale only, so a call for the short scale reads the long one.",
})
RO_DOOM = "DOOM 3 (2021), as quoted by dexonline (Papers/Languages/Romance/Romanian/)"
KAB = "Papers/Languages/Berber/Kabyle/"
KAB_WP = f"en.wikipedia, «Kabyle grammar», Numerotation ({KAB}kabyle_grammar_enwiki_oldid1383353682.html)"
KAB_WT = f"fr.wiktionary, «Modèle:cardinaux/kab» ({KAB}cardinaux_kab_frwiktionary_template.html)"
SRC.update({
 "kab_arabic": KAB_WP + ": \"Only the first two numbers are Berber; for higher numbers, Arabic is used.\"; " + KAB_WT + ": \"3 tlata\", \"10 ɛecṛa\"; ovos-number-parser writes the learned Berber forms (\"kṛaḍ\", \"kuẓ\", \"mraw\").",
 "kab_form": "Mokraoui (2026), native answers on Kabyle numbers (" + KAB + "athmanemokraoui_2026_kabyle_number_answers.md): \"8. 80: tmanyin | 13: telṭac | 90: tesɛin | 400: ṛebɛ-mya | 3,000: telt-alaf\", \"2. 102: mya u tnayn = mya d sin (the same)\", \"200,000: mitin n alef\"; the writer takes these forms, and ovos-number-parser writes the other spellings of the same words (\"tlat-alaf\", \"tmanyina\", \"meyya\", \"juǧ alaf\").",
 "kab_half": f"fr.wiktionary, «azgen» ({KAB}azgen_frwiktionary.html): \"Moitié\"; ovos-number-parser writes \"yiwen wis sin\" (one second).",
 "kab_fraction": "Mokraoui (2026), native answers on Kabyle numbers (" + KAB + "athmanemokraoui_2026_kabyle_number_answers.md): \"3. 1/3: afkraḍ ; 1/4: afkuẓ ; 2/3: sin ifekṛad\"; ovos-number-parser writes the count and the ordinal (\"yiwen wis kṛaḍ\").",
 "kab_range": "numtag/lexicon/kab.json, the kab writer: a number goes up to 10^12 - 1, the last scale word of this lexicon (amelyaṛ); ovos-number-parser raises OverflowError from 10000, and past 10^12 - 1 numtag raises ValueError.",
})
KAB_ARABIC = {"kṛaḍ": "tlata", "kraḍ": "tlata", "kuẓ": "ṛebɛa", "semmus": "xemsa", "sḍis": "setta", "sa": "sebɛa", "tam": "tmanya",
              "tẓa": "tesɛa", "mraw": "ɛecṛa", "kṛaḍet": "tlata", "kuẓet": "ṛebɛa", "semmuset": "xemsa", "sḍiset": "setta",
              "sat": "sebɛa", "tamet": "tmanya", "tẓat": "tesɛa", "mrawet": "ɛecṛa"}
KAB_FORM = {"ṛebɛ-mya": "ṛebɛa-mya", "tesɛ-mya": "tesɛa-mya", "tlat-alaf": "telt-alaf", "tmany-alaf": "temn-alaf",
            "tmanyina": "tmanyin", "tsɛin": "tesɛin", "mya": "meyya", "mitin": "miṭin",
            "mya-alaf": "meyya-alaf", "mitin-alaf": "miṭin-alaf", "tleṭṭac": "telṭac", "sebeɛṭac": "sbeɛṭac", "temmenṭac": "tmenṭac"}
def category_kab(row, got):
    kw = row.get("kw", {})
    out, mine = str(row.get("out", row.get("err"))), str(got.get("out", got.get("err")))
    if kw.get("scientific"): return "scientific"
    if kw.get("digits") == "number": return "digits_number"
    if row["fn"] == "fraction" and row["arg"].split("/")[1].lstrip("-") == "0":
        return "zero_denominator" if got == {"err": "ValueError"} else None
    if row["fn"] == "number" and isinstance(row["arg"], float) and row["arg"] == int(row["arg"]): return "whole_float"
    if out == "OverflowError" and not str(row["arg"]).startswith("-"): return "kab_range"
    if row["fn"] == "fraction" and row["arg"].split("/")[1] == "2" and mine.endswith("zgen"): return "kab_half"
    if row["fn"] == "fraction" and mine in ("afkraḍ", "afkuẓ", "sin ifekṛad"): return "kab_fraction"
    words = lambda t, table: " ".join(table.get(w, w) for w in re.sub(r"(\S+)-(mya|alaf)", lambda m: table.get(m[0], m[0]), t).split())
    form = lambda t: words(t.replace("juǧ alaf", "alfin"), KAB_FORM)
    if form(out) == form(mine): return "kab_form"
    if form(words(out, KAB_ARABIC)) == form(mine): return "kab_arabic"
    return None
SRC.update({
 "ro_ordinal": RO_DOOM + ": \"sutălea (al o ~) ... f. a suta/a o suta\", \"mielea (al ~/al o ~) ... f. a mia/a o mia\", \"miilea (al + num. + ~)\", \"milioanelea (al + num. + ~) (referitor la milioane)\" (dexonline_milioanelea.html), \"milionulea (al ~/al un ~) (referitor la un milion)\" (dexonline_milionulea.html); ovos-number-parser writes \"al sutălea primul\" for 101 and \"al doi miliardulea\".",
 "ro_article": RO_DOOM + ": \"locul doi, parcela doi = al doilea/a doua\"; the article \"al\" is part of the ordinal, and ovos-number-parser drops it in the neuter.",
 "ro_zero": "numtag/lexicon/ro.json, the ro writer: an ordinal starts at 1, and no saved source gives an ordinal of 0.",
 "ro_gender": RO_DOOM + ": \"doi2 num. m., f. două\", \"!unu2 num. m., g.-d. unuia; f. una\"; the last word agrees with the gender of the call, also after a scale word (\"o mie una\", \"două milioane două\"); ovos-number-parser writes the masculine there.",
 "ro_range": "numtag/lexicon/ro.json, the ro writer: an ordinal goes from 1 to 10^21 - 1, and outside it spell() raises; ovos-number-parser writes these numbers.",
 "ro_fraction": "numtag/lexicon/ro.json, the ro fraction block: DOOM 3 lists jumătate, treime, pătrime and cincime as nouns; the count agrees with the feminine noun (\"o jumătate\"). ovos-number-parser writes \"una jumătăți\" and \"trei douăzeci și cinci părți\". SILVER: the reading \"trei pe douăzeci și cinci\".",
 "ro_decimal": "SILVER: CLDR RBNF ro x.x \"←← virgulă →→\" and numtag read each decimal digit; ovos-number-parser reads the digits as one number. No saved source.",
 "ro_big": "numtag/lexicon/ro.json, the ro writer: the scale words stop at trilion (10^18), so a whole number from 10^21 raises ValueError.",
})
def category_ro(row, got):
    kw, out, mine = row.get("kw", {}), str(row.get("out", row.get("err"))), str(got.get("out", got.get("err")))
    if row["fn"] == "number" and isinstance(row["arg"], float) and row["arg"] == int(row["arg"]): return "whole_float"
    if kw.get("scientific"): return "scientific"
    if kw.get("digits") == "number": return "digits_number"
    if row["fn"] == "fraction":
        if row["arg"].split("/")[1].lstrip("-") == "0": return "zero_denominator" if got == {"err": "ValueError"} else None
        return "ro_fraction"
    if row["fn"] == "number" and isinstance(row["arg"], float): return "ro_decimal"
    if row["fn"] == "ordinal" or kw.get("ordinals"):
        if str(row["arg"]) == "0": return "ro_zero"
        if got == {"err": "ValueError"}: return "ro_range"
        if kw.get("gender") == "neutral" and "al " + out == mine: return "ro_article"
        return "ro_ordinal" if mine.startswith(("al ", "a ", "primul", "prima")) else None
    if kw.get("gender") in ("feminine", "neutral") and out != mine:
        last = {"unu": "una" if kw["gender"] == "feminine" else "unu", "doi": "două", "doisprezece": "douăsprezece"}
        if re.sub(r"\b(unu|doi|doisprezece)$", lambda m: last[m.group(1)], out) == mine: return "ro_gender"
    if "ori zece la puterea" in mine:
        return "ro_decimal" if "ori zece la puterea" in out else "ro_big"
    return None
RU_CLDR = "CLDR RBNF ru (common/rbnf/ru.xml as shipped in unicode-rbnf 2.5.1)"
RU_ROSENTAL = "Д. Э. Розенталь, Справочник по правописанию и литературной правке (1985), § 45 (Papers/Languages/Slavic/rozental1985_spravochnik_pravopisanie_literaturnaya_pravka_ocr.pdf)"
SRC.update({
 "ru_one_scale": "Русская грамматика (1980), § 1378: \"И. тысяча двести восемьдесят семь\"; Розенталь (1985), § 164, п. 2: \"в тысячу пятьсот тонн\": a number starts with a bare scale word (\"тысяча\", \"триллион\"). After a higher scale word the count one stays, as in " + RU_CLDR + ", %spellout-cardinal-masculine: \"1000: ←%spellout-cardinal-feminine← $(cardinal,one{тысяча}…)$\" (\"триллион один миллион\"); ovos-number-parser drops it.",
 "ru_decimal_fraction": RU_CLDR + ", %spellout-cardinal-feminine: \"x.x: [←← $(cardinal,one{целая}other{целых})$ ]→%%fractions-feminine→;\"; Русская грамматика (1980), §§ 1366–1383: \"одна целая шесть десятых, три целых и двадцать пять сотых\": a decimal reads as whole units and a fraction of a power of ten; ovos-number-parser writes \"точка\" and one word for each decimal.",
 "ru_decimal": "SILVER: the decimal word \"запятая\" (CLDR ru numbers write the decimal sign \",\"); ovos-number-parser writes \"точка\" and pads the decimals with \"ноль\".",
 "ru_long": "numtag/lexicon/ru.json, the setting scale: Russian counts in the short scale (CLDR RBNF ru: \"миллиард\", \"триллион\"); the writer has no long-scale reading, and ovos-number-parser writes \"биллион\".",
 "ru_fraction": RU_ROSENTAL + ", п. 3: \"Д р о б н ы е числительные пишутся раздельно, например: две пятых ( 2/ 5)\": the numerator in the feminine and the denominator an ordinal, -ая after one and -ых after other counts; ovos-number-parser writes the masculine (\"один миллионный\"), the nominative plural (\"две девятые\") or a mixed number.",
 "ru_idiom_fraction": "Русская грамматика (1980), § 1377 (Papers/Languages/Slavic/russkaya_grammatika_1980_rusgram_html.zip, 1366-1383.html): \"полтора (один с половиной)\": the writer reads 3/2 \"полтора\" first and \"один с половиной\" after it; ovos-number-parser writes the form with \"с половиной\" for the fraction.",
 "ru_range": "numtag/lexicon/ru.json, the ru writer: a cardinal goes up to 10^42 - 1 and an ordinal up to 10^15 - 1; past it both raise ValueError.",
 "ru_negative": "numtag/lexicon/ru.json, the ru writer: a negative ordinal reads the minus word, as a negative cardinal; ovos-number-parser returns the digits.",
})
def category_ru(row, got):
    kw = row.get("kw", {})
    if kw.get("scale") == "long":
        if "биллион" in str(row.get("out")): return "ru_long"
        return category_ru({**row, "kw": {k: v for k, v in kw.items() if k != "scale"}}, got)
    out, mine = str(row.get("out", row.get("err"))), str(got.get("out", got.get("err")))
    if row["fn"] == "number" and isinstance(row["arg"], float) and row["arg"] == int(row["arg"]): return "whole_float"
    if kw.get("scientific"): return "scientific"
    if kw.get("digits") == "number": return "digits_number"
    if row["fn"] == "fraction" and row["arg"].split("/")[1].lstrip("-") == "0":
        return "zero_denominator" if got == {"err": "ValueError"} else None
    if row["fn"] in ("ordinal", "number") and str(row["arg"]).startswith("-") and re.fullmatch(r"-\d+", out): return "ru_negative"
    if "умножить на десять" in mine or got == {"err": "ValueError"}: return "ru_range"
    flat = lambda t: re.sub(r"\b(один|одна) (?=(тысяч|миллион|миллиард|триллион|квадриллион))", "", t.replace("ё", "е"))
    if row["fn"] == "fraction" and mine.removeprefix("минус ") == "полтора": return "ru_idiom_fraction"
    if row["fn"] == "fraction":
        return "ru_fraction" if re.search(r"(ая|ых|ьих|ья)$", mine) else None
    if re.search(r" цел(ая|ых) ", mine): return "ru_decimal_fraction"
    if " запятая " in mine and flat(re.sub(r"( ноль)+$", "", out.replace(" точка ", " запятая "))) == flat(mine): return "ru_decimal"
    if flat(out) == flat(mine): return "ru_one_scale"
    return None
GL_NORMAS = "RAG e ILG, Normas ortográficas e morfolóxicas do idioma galego, 23.ª ed. (2012), §16 (Papers/Languages/Iberian/Galician/)"
SRC.update({
 "gl_cento": GL_NORMAS + ", p. 98: \"cento un, cento unha etc.\": no \"e\" after the hundreds; ovos-number-parser writes \"cento e un\" and \"novecentos e noventa\".",
 "gl_gender": GL_NORMAS + ", p. 98: \"un/unha\", \"dous/dúas\", \"douscentos / duascentas\", and one form for the other numerals (\"catro\", \"cinco\"); ovos-number-parser writes the masculine there or a feminine of an invariable numeral (\"catra\").",
 "gl_ordinal": GL_NORMAS + ", §16.2, p. 100: \"sétimo\", \"undécimo / décimo primeiro\", \"duodécimo / décimo segundo\", the first form of each pair; ovos-number-parser writes \"séptimo\" and leaves the ordinals of 200 to 900 empty. SILVER: \"ducentésimo\" and the other hundreds.",
 "gl_zero": "numtag/lexicon/gl.json, the gl writer: an ordinal starts at 1, and no saved source gives an ordinal of 0.",
 "gl_fraction": GL_NORMAS + ", §16.4, p. 101: \"a partir de 1/11 ... o partitivo faise engadindo ao cardinal o sufixo -avo: (1/16) un dezaseisavo, (2/29) dous vinte e noveavos\"; ovos-number-parser writes \"un medios\" and \"un trinta\".",
 "gl_short": "numtag/lexicon/gl.json, the setting scale: Galician counts in the long scale only (RAG, Dicionario, «billón»: \"Un millón de millóns.\"), so a call for the short scale reads the long one.",
 "gl_big": "numtag/lexicon/gl.json, the gl writer: the scale words stop at trillón (10^18), so a whole number from 10^24 raises ValueError; ovos-number-parser writes words such as \"sexdecillóns\".",
 "gl_range": "numtag/lexicon/gl.json, the gl writer: an ordinal goes from 1 to 10^24 - 1, and outside it spell() raises; ovos-number-parser writes these numbers.",
 "gl_decimal": "Xunta de Galicia, Matemáticas, unidade 8, sec. 1.1 (Papers: Languages/Iberian/Galician/xunta_edu_matematicas_unidade8_numeros_racionais_decimais.pdf): \"Exemplo: 16,725 → dezaseis unidades e setecentas vinte e cinco milésimas.\" numtag reads the whole part in units and the decimals as a fraction of a power of ten, and ovos-number-parser reads the digits as one number. SILVER: a whole part of 0 read as the fraction alone.",
})
GL_PAIRS = {("un", "unha"), ("dous", "dúas")}
def gl_tokens_agree(out, mine):
    a, b = out.split(), mine.split()
    return len(a) == len(b) and all(x == y or (x, y) in GL_PAIRS or (x.endswith(("centos", "centas")) and y.endswith("centas"))
                                    or (y.endswith("o") and x == y[:-1] + "a") for x, y in zip(a, b))
def category_gl(row, got):
    if row.get("kw", {}).get("scale") == "short":  # the reason of the same row in the long scale, else the scale
        long = category_gl({**row, "kw": {k: v for k, v in row["kw"].items() if k != "scale"}}, got)
        return long or ("gl_short" if re.search(r"illón|illóns", str(row.get("out"))) else None)
    kw, out, mine = row.get("kw", {}), str(row.get("out", row.get("err"))), str(got.get("out", got.get("err")))
    if row["fn"] == "number" and isinstance(row["arg"], float) and row["arg"] == int(row["arg"]): return "whole_float"
    if kw.get("scientific"): return "scientific"
    if kw.get("digits") == "number": return "digits_number"
    if row["fn"] == "fraction":
        if row["arg"].split("/")[1].lstrip("-") == "0": return "zero_denominator" if got == {"err": "ValueError"} else None
        return "gl_fraction"
    if row["fn"] == "number" and isinstance(row["arg"], float): return "gl_decimal"
    if row["fn"] == "ordinal" or kw.get("ordinals"):
        if str(row["arg"]) == "0": return "gl_zero"
        if got == {"err": "ValueError"}: return "gl_range"
        return "gl_ordinal" if got.get("out") else None
    bare = re.sub(r"\b(cento|mil|\w+centos|\w+centas|\w+llóns?) e ", r"\1 ", out)
    if bare == mine: return "gl_cento"
    if gl_tokens_agree(bare, mine): return "gl_gender"
    if "por dez elevado a" in mine: return "gl_big"
    return None
CA_GIEC = "IEC, Gramàtica de la llengua catalana (2016), §17.2 (Papers/Languages/Iberian/Catalan/giec_17_2_numerals.html)"
SRC.update({
 "ca_ordinal": CA_GIEC + ", §17.2.5: the ordinals past 4 \"es formen d’una manera general a partir dels nombres cardinals i el sufix ‑è / ‑en(a), com els fraccionaris (vint-i-dosè, cent vint-i-cinquè, centè, dos-centè, milè)\", and \"cent dosè, cent tresè, dos milè\"; ovos-number-parser writes \"cent primer\" and \"milè primer\".",
 "ca_short": "numtag/lexicon/ca.json, the setting scale: Catalan counts in the long scale only (DIEC2, «bilió»: \"Milió de milions.\"), so a call for the short scale reads the long one.",
 "ca_range": "numtag/lexicon/ca.json, the ca writer: an ordinal goes from 1 to 10^36 - 1, and outside it spell() raises.",
 "ca_zero": "numtag/lexicon/ca.json, the ca writer: an ordinal starts at 1.",
 "ca_gender": CA_GIEC + ", quadre 17.1: \"1 un una 2 dos dues 21 vint-i-un vint-i-una\", \"200 dos-cents dues-centes\", and the other numerals have one form; ovos-number-parser writes \"seta\", \"vinta i una\" and the masculine after mil.",
 "ca_fraction": CA_GIEC + ", §17.2.2: the fractions take the ordinal form, with mig, meitat and terç, \"dos quarts\"; ovos-number-parser writes \"un migs\", \"un trentens\" and \"un deu mil\".",
 "ca_big": "numtag/lexicon/ca.json, the scale_noun entries: milió, miliard (10^9), bilió, trilió, quadrilió, quintilió; there is no \"biliard\", so 10^15 reads \"mil bilions\", and a whole number from 10^36 raises ValueError.",
})
CA_PAIRS = {("un", "una"), ("dos", "dues"), ("cents", "centes")}
def ca_tokens(text):
    return [t for t in re.split(r"[ -]", text) if t != "i"]
def category_ca(row, got):
    if row.get("kw", {}).get("scale") == "short":  # the reason of the same row in the long scale, else the scale
        long = category_ca({**row, "kw": {k: v for k, v in row["kw"].items() if k != "scale"}}, got)
        return long or ("ca_short" if re.search(r"ili(ó|ons|ard)", str(row.get("out"))) else None)
    kw, out, mine = row.get("kw", {}), str(row.get("out", row.get("err"))), str(got.get("out", got.get("err")))
    if row["fn"] == "number" and isinstance(row["arg"], float) and row["arg"] == int(row["arg"]): return "whole_float"
    if kw.get("scientific"): return "scientific"
    if kw.get("digits") == "number": return "digits_number"
    if row["fn"] == "fraction":
        if row["arg"].split("/")[1].lstrip("-") == "0": return "zero_denominator" if got == {"err": "ValueError"} else None
        last = mine.split()[-1]
        one = row["arg"].lstrip("-").split("/")[0] == "1"
        named = {"mig", "terç", "quart"} if one else {"migs", "terços", "quarts"}
        return "ca_fraction" if last in named or last.endswith("è" if one else "ens") else None
    if row["fn"] == "ordinal" or kw.get("ordinals"):
        if str(row["arg"]) == "0": return "ca_zero"
        if got == {"err": "ValueError"}: return "ca_range"
        if " " not in mine and "-" not in mine and re.fullmatch(r"(primer|segon|tercer|quart)a?", mine): return "ca_ordinal"
        return "ca_ordinal" if re.search(r"(è|ena)$", mine) else None
    if kw.get("gender") == "feminine":
        a, b = ca_tokens(out), ca_tokens(mine)
        if len(a) == len(b) and all(x == y or (x, y) in CA_PAIRS or x == y + "a" for x, y in zip(a, b)): return "ca_gender"
    if re.search(r"biliard|triliard", out) or "per deu elevat a" in out + mine: return "ca_big"
    return None
NL_TA = "Taaladvies.net, «Aaneenschrijven van telwoorden (algemeen)» (Papers/Languages/Germanic/Dutch/taaladvies-aaneenschrijven-telwoorden.html)"
SRC.update({
 "nl_one_scale": "SILVER: a round scale ordinal has no count, \"miljoenste\", as \"honderdste\" and \"duizendste\", by the pattern of \"vier miljoenste\" (Taaladvies.net, «Aaneenschrijven van telwoorden (algemeen)»); ovos-number-parser writes \"één miljoenste\" after a higher scale word.",
 "nl_een": "Taaladvies.net, «Eén / een van de» (Papers/Languages/Germanic/Dutch/taaladvies-een-of-een-van-de.html): \"komen er bijvoorbeeld uitspraaktekens op een als men een precies aantal bedoelt: Hij heeft nog één rekening (en geen twee rekeningen) te betalen\"; numtag writes \"één\" for a 1 that is a word of its own and \"een\" inside a word; ovos-number-parser places the accent elsewhere.",
 "nl_decimal": "numtag docs/values.md: a value is a canonical digit string, so 2.25 has two decimals; ovos-number-parser pads the decimals with \"nul\" to three places.",
 "nl_negative": "numtag/lexicon/nl.json, the nl writer: a negative ordinal reads the minus word, as a negative cardinal; ovos-number-parser returns the digits.",
 "nl_range": "numtag/lexicon/nl.json, the nl writer: a number goes up to 10^24 - 1, the last scale word of this lexicon (triljard), and outside it spell() raises.",
 "nl_ordinals": "ovos-number-parser 0.31.5a2 numbers_nl.py: pronounce_number reads ordinals=True as a cardinal; numtag reads the ordinal.",
 "nl_improper": NL_TA + ": \"Bij breuken is de teller een hoofdtelwoord en de noemer een rangtelwoord.\", so 4/3 reads \"vier derde\"; ovos-number-parser reads an improper fraction as a mixed number (\"één en één derde\").",
 "nl_half": "SILVER: numtag reads n/2 with \"halve\" (\"vier halve\"), ovos-number-parser with the ordinal \"tweede\"; no saved rule for either.",
 "nl_short": "numtag/lexicon/nl.json, the setting scale: Dutch counts in the long scale only (Onze Taal 70 (2001): \"duizend miljoen is een miljard\"), so a call for the short scale reads the long one.",
})
def nl_fixed(out):
    """ovos-number-parser's text with its known differences undone: "één", decimals padded with "nul"."""
    return re.sub(r"(komma( \w+)*?)( nul)+$", r"\1", out.replace("één", "een"))
def category_nl(row, got):
    if row.get("kw", {}).get("scale") == "short":  # the reason of the same row in the long scale, else the scale
        long = category_nl({**row, "kw": {k: v for k, v in row["kw"].items() if k != "scale"}}, got)
        return long or ("nl_short" if re.search(r"iljo|iljar", str(row.get("out"))) else None)
    kw, out, mine = row.get("kw", {}), str(row.get("out", row.get("err"))), str(got.get("out", got.get("err")))
    if row["fn"] == "number" and isinstance(row["arg"], float) and row["arg"] == int(row["arg"]): return "whole_float"
    if kw.get("scientific"): return "scientific"
    if kw.get("digits") == "number": return "digits_number"
    if row["fn"] == "fraction" and row["arg"].split("/")[1].lstrip("-") == "0":
        return "zero_denominator" if got == {"err": "ValueError"} else None
    if row["fn"] == "ordinal" and str(row["arg"]).startswith("-") and re.fullmatch(r"-\d+", out): return "nl_negative"
    if row["fn"] == "ordinal" and got == {"err": "ValueError"}: return "nl_range"
    if kw.get("ordinals") and not re.search(r"(de|ste)$", out) and re.search(r"(de|ste)$", mine): return "nl_ordinals"
    fixed = nl_fixed(out)
    if row["fn"] == "fraction" and " en " in fixed:  # "een en een derde" for 4/3: the word of the denominator agrees
        top, bottom = (int(x.lstrip("-")) for x in row["arg"].split("/"))
        whole, rest = divmod(top, bottom)
        sign = "min " if row["arg"].startswith("-") else ""
        word = mine.split()[-1].replace("halve", "half")
        mixed = f"{sign}{spell(str(whole), 'nl')[0].text} en {spell(str(rest), 'nl')[0].text} {word}"
        if top > bottom and rest and fixed == mixed.replace("één", "een"): return "nl_improper"
    if re.sub(r"\been (?=\w+(joen|jard)ste\b)", "", fixed) == mine.replace("één", "een") and re.search(r"\been \w+(joen|jard)ste\b", fixed): return "nl_one_scale"
    if fixed == mine.replace("één", "een"): return "nl_decimal" if row["fn"] == "number" and isinstance(row["arg"], float) else "nl_een"
    if row["fn"] == "fraction" and fixed.endswith(" tweede") and fixed[:-len("tweede")] + "halve" == mine.replace("één", "een"): return "nl_half"
    return None
NN_NO = "Nynorskordboka (ord.uib.no; Papers/Languages/Germanic/Norwegian Nynorsk/)"
NN_CLDR = "CLDR RBNF nn (common/rbnf/nn.xml as shipped in unicode-rbnf 2.5.1)"
NN_SR = "Språkrådet, «Tredjedel, tredel, fjerdedel, firedel og så vidare» (Papers/Languages/Germanic/Norwegian Nynorsk/sprakradet_tredjedel-tredel-fjerdedel-firedel.html)"
SRC.update({
 "nn_accent": "Språkrådet, «Aksentteikn» (Papers/Languages/Germanic/Norwegian Nynorsk/sprakradet_aksentteikn.html): \"Vi kan bruke aksentteikn for å skilje den ubundne artikkelen ein/en frå talordet éin/én.\"; " + NN_CLDR + ", %spellout-cardinal-reale: \"1: éin;\", \"1000000: éin million[ →→];\"; ovos-number-parser writes \"ein\".",
 "nn_groups": NN_CLDR + ", %spellout-cardinal-reale: \"1000: ←%spellout-cardinal-neuter← tusen[ og →→];\": \"og\" after \"tusen\" before every rest; ovos-number-parser drops it before a rest of 100 or more, or puts \"og\" after a scale word.",
 "nn_decimal": "numtag docs/values.md: a value is a canonical digit string, so 2.25 has two decimals; ovos-number-parser pads the decimals with \"null\".",
 "nn_fraction": NN_SR + ": \"Åttedel og åttandedel er heilt jamstilte former, som tredel og tredjedel, firedel og fjerdedel\"; " + NN_NO + ", «tredel»: plural \"tredelar\"; the writer takes the cardinal form; ovos-number-parser writes the ordinal form.",
 "nn_trilliard": "numtag/lexicon/nn.json, the nn writer: «trilliard» is 10^21 (nn.wikipedia, «Trilliard»; wiki tier; the ordinal is SILVER); ovos-number-parser returns the digits or raises NotImplementedError.",
 "nn_range": "numtag/lexicon/nn.json, the nn writer: a number goes up to 10^24 - 1, the last scale word of this lexicon (trilliard), and outside it raises ValueError.",
 "nn_negative": "numtag/lexicon/nn.json, the nn writer: a negative ordinal reads the minus word, as a negative cardinal; ovos-number-parser returns the digits.",
 "nn_tusende": NN_NO + ", «tusende» (article 82574): \"rekkjetal til 1000\"; Nynorskordboka has no «tusande»; ovos-number-parser writes \"tusande\".",
 "nn_ordinal_one": NN_CLDR + ", %spellout-cardinal-reale: \"1000000: éin million[ →→]\": the count stands before the scale word. SILVER: the ordinal keeps that count after a larger scale word, as the cardinal «ein billion ein million» does; ovos-number-parser drops it.",
 "nn_ordinal": NN_NO + ", «tjuande»: \"rekkjetal til 20\"; «tjueførste»: \"rekkjetal til 21\"; «hundrede»: \"rekkjetal til 100\"; SILVER past 100: the groups follow the cardinal (\"tusen og første\"); ovos-number-parser puts \"og\" before a last group of 100 or more, and writes \"tusande\" for «tusende».",
 "nn_short": "numtag/lexicon/nn.json, the setting scale: Nynorsk counts in the long scale (" + NN_NO + ", «billion»: \"ein million millionar\"); the writer has no short-scale reading.",
})
def category_nn(row, got):
    kw = row.get("kw", {})
    if kw.get("scale") == "short":
        long = category_nn({**row, "kw": {k: v for k, v in kw.items() if k != "scale"}}, got)
        return long or ("nn_short" if re.search(r"illi|illiard", str(row.get("out"))) else None)
    out, mine = str(row.get("out", row.get("err"))), str(got.get("out", got.get("err")))
    if row["fn"] == "number" and isinstance(row["arg"], float) and row["arg"] == int(row["arg"]): return "whole_float"
    if kw.get("scientific"): return "scientific"
    if kw.get("digits") == "number": return "digits_number"
    if row["fn"] == "fraction" and row["arg"].split("/")[1].lstrip("-") == "0":
        return "zero_denominator" if got == {"err": "ValueError"} else None
    if "ti opphøgd i" in mine or got == {"err": "ValueError"}: return "nn_range"
    if "trilliard" in mine and out in (str(row["arg"]), "NotImplementedError"): return "nn_trilliard"
    if row["fn"] in ("ordinal", "number") and str(row["arg"]).startswith("-") and re.fullmatch(r"-\d+", out): return "nn_negative"
    if out.replace("tusande", "tusende") == mine: return "nn_tusende"
    out = out.replace("tusande", "tusende")
    if row["fn"] == "fraction":
        top, bottom = (int(x.lstrip("-")) for x in row["arg"].split("/"))
        theirs = out.removeprefix("minus ")
        same = top > bottom or mine.removeprefix("minus ").split()[0] in (theirs.split() or [""])[0:1] + ["ein", "éin"]
        return "nn_fraction" if same and re.search(r"(del|delar|halv|halve)$", mine) else None
    flat = lambda t: re.sub(r"\b(éin|ein|éi|ei|eitt|eit)\b", "1", t)
    plain = lambda t: flat(re.sub(r"( null)+$", "", t)).replace(" og ", " ")
    if flat(re.sub(r"( null)+$", "", out)) == flat(mine) and " komma " in mine: return "nn_decimal"
    if flat(out) == flat(mine): return "nn_accent"
    if plain(out) == plain(mine):
        return "nn_ordinal" if row["fn"] == "ordinal" or kw.get("ordinals") else "nn_groups"
    if row["fn"] == "ordinal" and plain(re.sub(r" (\w+illi(?:on|ard)te)$", r" ein \1", " " + out).strip()) == plain(mine): return "nn_ordinal_one"
    return None

EN_GPO = "U.S. Government Publishing Office, Style Manual (2016) (Papers/Languages/Germanic/English/GPO-STYLEMANUAL-2016.pdf)"
SRC.update({
 "en_hyphen": EN_GPO + ", 6.36: \"Print a hyphen between the elements of compound numbers from twenty-one to ninety-nine\"; ovos-number-parser writes \"twenty one\".",
 "en_ordinal_and": "numtag/lexicon/en.json, the en writer: the first ordinal variant is British, with \"and\" and the comma of the cardinal (Oxford Advanced Learner's Dictionary, «and»: \"two thousand, two hundred and sixty-four\"); ovos-number-parser writes the American ordinal, the second variant.",
 "en_and_last": "CLDR RBNF en (common/rbnf/en.xml as shipped in unicode-rbnf 2.5.1), %%commas: \"1: ' and =%spellout-cardinal-verbose=;\", so a last group below 100 follows \"and\" (\"ten thousand and one\"); ovos-number-parser writes a comma.",
 "en_long_ordinal": "numtag/lexicon/en.json, the en writer: an ordinal counts in the scale of the call, as the cardinal (Oxford Advanced Learner's Dictionary, «billion»: \"(British English, old-fashioned) 1 000 000 000 000; one million million\"); ovos-number-parser reads an ordinal in the short scale only.",
 "en_long_fraction": "numtag/lexicon/en.json, the en writer: the part word of a fraction is in the scale of the call, as the cardinal (Oxford Advanced Learner's Dictionary, «billion»: \"(British English, old-fashioned) 1 000 000 000 000; one million million\"); ovos-number-parser writes a fraction in the short scale only.",
 "en_no_comma": "numtag/lexicon/en.json, the en writer writes the spoken form: a comma is no word, so the groups are joined by a space (OALD «and» prints \"two thousand, two hundred and sixty-four\"; the comma is print punctuation); ovos-number-parser writes the comma.",
 "en_range": "numtag/lexicon/en.json, the en writer: a number goes up to 10^33 - 1, the last scale word of this lexicon (nonillion), and outside it raises ValueError; ovos-number-parser raises NotImplementedError for an ordinal from 10^18 or writes scale words this lexicon does not list.",
 "en_round_ordinal": "Oxford Advanced Learner's Dictionary (Papers/Languages/Germanic/English/oald_hundredth.txt), «hundredth»: \"hundredth ordinal number\", with no count; numtag reads \"one hundredth\" as the fraction 1/100, so the ordinal of a bare power is written with no count; ovos-number-parser's ordinal() writes \"one hundredth\".",
 "en_one_hundredth": "CLDR RBNF en (common/rbnf/en.xml as shipped in unicode-rbnf 2.5.1), %spellout-ordinal: \"100: ←%spellout-numbering← hundred→%%th→;\", so 100th reads \"one hundredth\"; ovos-number-parser writes \"hundredth\".",
 "en_fraction_scale": "SILVER: a denominator 10^n drops its count (\"seven millionths\"; CLDR RBNF en %spellout-ordinal: \"1000000: ←%spellout-numbering← million→%%th→;\" gives the ordinal \"one millionth\"); no saved example; ovos-number-parser writes \"seven one millionths\".",
})
SRC["en_and_last_hyphen"] = "Both rules: " + SRC["en_and_last"] + " " + SRC["en_hyphen"]
def category_en(row, got, out=None):
    if row["fn"] in ("ordinal", "fraction") and row.get("kw", {}).get("scale") == "long":
        try: short = spell(str(row["arg"]), "en", form=SpokenForm.ORDINAL if row["fn"] == "ordinal" else SpokenForm.CARDINAL, scale="short")[0].text
        except ValueError: short = None
        default = {**row, "kw": {k: v for k, v in row["kw"].items() if k != "scale"}}
        if short and short != str(got.get("out")) and category_en(default, {"out": short}): return f"en_long_{row['fn']}"
    kw, mine = row.get("kw", {}), str(got.get("out", got.get("err")))
    out = out or str(row.get("out", row.get("err")))
    if row["fn"] == "number" and isinstance(row["arg"], float) and row["arg"] == int(row["arg"]): return "whole_float"
    if kw.get("scientific"): return "scientific"
    if kw.get("digits") == "number": return "digits_number"
    if row["fn"] == "fraction" and row["arg"].split("/")[1].lstrip("-") == "0":
        return "zero_denominator" if got == {"err": "ValueError"} else None
    if out == "NotImplementedError" or "times ten to the power of" in mine or got == {"err": "ValueError"}: return "en_range"
    if row["fn"] == "number" and kw.get("ordinals") and mine == "one " + out: return "en_one_hundredth"
    if row["fn"] == "ordinal" and re.sub(r"\bone (?=(hundred|thousand|\w+illion|\w+illiard)th$)", "", out) == mine: return "en_round_ordinal"
    flat = mine.replace("-", " ")
    if flat == out.replace("-", " ") and "-" in mine: return "en_hyphen"
    theirs = out.replace("-", " ")
    if re.sub(r", (?=((twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)( \w+)?|\w+)( \w+ths?)?$)", " and ", theirs).replace(",", "") == flat \
            and not re.search(r"hundred", flat.rsplit(" and ", 1)[-1]):
        return "en_and_last_hyphen" if "-" in mine and "-" not in out else "en_and_last"
    if "," in out:
        reason = category_en(row, {"out": mine}, out.replace(",", ""))
        return reason or ("en_no_comma" if out.replace(",", "") == mine else None)
    if row["fn"] != "number" and re.sub(r",| and(?= )", "", flat) == out.replace("-", " "): return "en_ordinal_and"
    if row["fn"] == "fraction" and re.sub(r" one (?=(hundred|thousand|\w+illion)ths?$)", " ", out.replace("-", " ")) == flat:
        return "en_fraction_scale"
    return None
NB_BM = "Bokmålsordboka (ord.uib.no; Papers/Languages/Germanic/Norwegian Bokmål/)"
NB_CLDR = "CLDR RBNF no (common/rbnf/no.xml as shipped in unicode-rbnf 2.5.1)"
NB_SR = "Språkrådet, «Tall, tid og dato» (Papers/Languages/Germanic/Norwegian Bokmål/sprakradet_tall-tid-dato.html)"
CLDR_CS = "CLDR RBNF cs (common/rbnf/cs.xml as shipped in unicode-rbnf 2.5.1)"
CS_IJP = "Internetová jazyková příručka (ÚJČ AV ČR), «Členění čísel, víceslovné číslovkové výrazy» (Papers/Languages/Slavic/ijc_prirucka_791_viceslovne_cislovkove_vyrazy.html)"
SRC.update({
 "cs_words": CS_IJP + ": \"píšeme každé slovo zvlášť, např. … dva tisíce dvě stě třicet jedna, jeden milion tři sta tisíc sedm set osmdesát tři\": the words of a number have no comma, and 10^6 is \"jeden milion\"; ovos-number-parser writes a comma after each group and a bare \"bilion\".",
 "cs_ordinal": CS_IJP + ": \"čtyřstý sedmdesátý osmý, tisící devítistý padesátý šestý\": each word of the ordinal is a separate word; ovos-number-parser joins a count and a scale word into one word (\"dvousetdvacetijednamiliontý\"). SILVER: above the thousands, the scale words stay cardinals before a rest (\"jeden milion první\").",
 "cs_fraction": "Internetová jazyková příručka (ÚJČ AV ČR), «Členění čísel»: \"tisíc celých pět setin\", \"nula celá jedna (desetina)\": a fraction is a feminine count and the part in \"-ina\", \"-iny\", \"-in\"; ovos-number-parser drops \"jedna\" (\"šestnáctina\"), writes a masculine ordinal (\"dva dvacátý první\") or the part of another value (\"jedna setina\" for 1/500).",
 "cs_minus": CLDR_CS + ", %spellout-cardinal-masculine: \"-x: minus →→;\"; ovos-number-parser writes \"mínus\".",
 "cs_decimal": CS_IJP + ": \"2,3 – dvě celé tři (desetiny)\", \"5,1 – pět celých jedna (desetina)\", \"1000,05 – tisíc celých pět setin\": a decimal reads as a feminine whole part, \"celá\", \"celé\" or \"celých\", and the decimals as one feminine count with its part word; ovos-number-parser writes \"tečka\" and one word for each digit.",
 "cs_zero": "CLDR RBNF cs has no ordinal; the ordinal \"nultý\" of the reader entries of numtag/lexicon/cs.json; ovos-number-parser writes nothing for the ordinal 0.",
 "cs_compound_one": CS_IJP + ": \"dvacet jedna\", \"dva tisíce dvě stě třicet jedna\": 1 after a number word is \"jedna\" in each gender; ovos-number-parser writes the neuter \"dvacet jedno\".",
 "cs_ordinal_367": "The cs writer (\"jeden bilion miliontý\", SILVER as cs_ordinal); the reader multiplies the second scale word (#367), so the round trip of this row waits for that fix.",
 "cs_negative": "numtag/lexicon/cs.json, the cs writer: a negative ordinal reads the minus word, as a negative cardinal; ovos-number-parser raises ValueError.",
 "cs_range": "numtag/lexicon/cs.json, the cs writer: a number goes up to 10^18 - 1, the last scale word of this lexicon (biliarda), and outside it raises ValueError.",
 "cs_short": "numtag/lexicon/cs.json, the setting scale: Czech counts in the long scale (CLDR RBNF cs: 10^9 \"miliarda\"); ovos-number-parser writes English short-scale words (\"million\", \"billion\").",
})
def category_cs(row, got):
    kw = row.get("kw", {})
    out, mine = str(row.get("out", row.get("err"))), str(got.get("out", got.get("err")))
    if kw.get("scale") == "short":
        long = category_cs({**row, "kw": {k: v for k, v in kw.items() if k != "scale"}}, got)
        return long or ("cs_short" if re.search(r"(million|billion|trillion)", out) else None)
    if row["fn"] == "number" and isinstance(row["arg"], float) and row["arg"] == int(row["arg"]): return "whole_float"
    if kw.get("scientific"): return "scientific"
    if kw.get("digits") == "number": return "digits_number"
    if row["fn"] == "fraction" and row["arg"].split("/")[1].lstrip("-") == "0":
        return "zero_denominator" if got == {"err": "ValueError"} else None
    if "krát deset" in mine or got == {"err": "ValueError"}: return "cs_range"
    if str(row["arg"]).startswith("-") and out == "ValueError" and mine.startswith("minus "): return "cs_negative"
    if out in ("", "ValueError") and mine.startswith("nult"): return "cs_zero"
    if out.startswith("mínus ") and mine.startswith("minus "):
        return category_cs({**row, "out": out.replace("mínus", "minus", 1)}, got) or "cs_minus"
    if row["fn"] == "number" and " tečka " in out and re.search(" (celá|celé|celých) ", mine): return "cs_decimal"
    if row["fn"] == "number":
        bare = re.sub(r"\b(jeden|jedna) (?=(milion|miliard|bilion|biliard))", "", mine)
        flat = out.replace(",", "")
        if flat in (mine, bare): return "cs_words"
        return "cs_compound_one" if re.sub(r"(?<=\S )jedn[oa]\b", "jedna", flat) in (mine, bare) else None
    if row["fn"] == "ordinal":
        read = tag_numbers(mine, "cs")
        same = len(read) == 1 and read[0].text == mine and read[0].value == str(row["arg"]).lstrip("-")
        if out != mine and not same and re.search(r"(lion|liard[ay]?|lionů|liard) (mil|bil|tis)", mine): return "cs_ordinal_367"
        return "cs_ordinal" if out != mine and same and re.search(r"(ý|á|é|í)$", mine) else None
    if row["fn"] == "fraction":
        top = row["arg"].split("/")[0].lstrip("-")
        return "cs_fraction" if mine.removeprefix("minus ").startswith(spell(top, "cs", gender="feminine")[0].text + " ") and re.search(r"in[ay]?$|á$|é$|í$", mine) else None
    return None
PL_JG = "G. Jagodziński, «Tworzenie i składnia liczebników» (Papers/Languages/Slavic/Polish/jagodzinski-liczebniki.html)"
SRC.update({
 "pl_fraction": PL_JG + ": \"z dwoma trzecimi bochenka, w jednej czwartej miast\", \"trzy czwarte pizzy\": the numerator is a feminine cardinal and the part a feminine ordinal that agrees with it (\"-a\", \"-e\" after 2 to 4, SILVER \"-ych\" after 5 or more); ovos-number-parser writes the masculine singular ordinal (\"jeden pięćdziesiąty\", \"dwa drugi\").",
 "pl_improper": "SILVER: numtag reads a fraction above 1 as counted parts (\"trzy drugie\", the pattern of \"trzy czwarte\" in G. Jagodziński); ovos-number-parser writes a mixed number (\"jedna i jedna druga\"), with the whole in the feminine. Both are readings of the value; no saved rule ranks them.",
 "pl_negative": "numtag/lexicon/pl.json, the pl writer: a negative ordinal reads the minus word, as a negative cardinal; ovos-number-parser raises ValueError.",
 "pl_zero": "CLDR RBNF pl, the ordinal \"zerowy\" of the reader entries of numtag/lexicon/pl.json; ovos-number-parser writes nothing or raises ValueError for the ordinal 0.",
 "pl_range": "numtag/lexicon/pl.json, the pl writer: a number goes up to 10^21 - 1, the last scale word of this lexicon (trylion), and outside it raises ValueError; ovos-number-parser writes scale words that the lexicon does not hold (\"sekstilion\", \"kwintylion\").",
 "pl_short": "numtag/lexicon/pl.json, the setting scale: Polish counts in the long scale (CLDR RBNF pl: 10^9 \"miliard\", 10^12 \"bilion\"); the writer has no short-scale reading.",
})
def category_pl(row, got):
    kw = row.get("kw", {})
    if kw.get("scale") == "short":
        long = category_pl({**row, "kw": {k: v for k, v in kw.items() if k != "scale"}}, got)
        return long or ("pl_short" if re.search(r"(lion|liard)", str(row.get("out"))) else None)
    out, mine = str(row.get("out", row.get("err"))), str(got.get("out", got.get("err")))
    if row["fn"] == "number" and isinstance(row["arg"], float) and row["arg"] == int(row["arg"]): return "whole_float"
    if kw.get("scientific"): return "scientific"
    if kw.get("digits") == "number": return "digits_number"
    if row["fn"] == "fraction" and row["arg"].split("/")[1].lstrip("-") == "0":
        return "zero_denominator" if got == {"err": "ValueError"} else None
    if "do potęgi" in mine or got == {"err": "ValueError"}: return "pl_range"
    if row["fn"] in ("ordinal", "number") and str(row["arg"]).startswith("-") and out == "ValueError" and mine.startswith("minus "): return "pl_negative"
    if out in ("", "ValueError") and mine.startswith("zerow"): return "pl_zero"
    if row["fn"] == "fraction":  # the numerator agrees; the part is the feminine ordinal of the case
        top, bottom = (x.lstrip("-") for x in row["arg"].split("/"))
        if int(top) > int(bottom) and " i " in out: return "pl_improper"
        theirs, ours = out.removeprefix("minus "), mine.removeprefix("minus ")
        same = theirs.startswith(spell(top, "pl")[0].text + " ") and ours.startswith(spell(top, "pl", gender="feminine")[0].text + " ")
        return "pl_fraction" if same and re.search(r"(a|e|ych|ich)$", ours) else None
    return None
SRC.update({
 "nb_decimal": "numtag docs/values.md: a value is a canonical digit string, so 2.25 has two decimals; ovos-number-parser pads the decimals with \"null\".",
 "nb_accent": NB_BM + ", «million»: \"én million\"; " + NB_CLDR + ", %spellout-cardinal-reale: \"1000000: én million[ →→];\"; ovos-number-parser writes \"en million\" or no count.",
 "nb_groups": NB_CLDR + ", %spellout-cardinal-reale: \"2000000: ←← millioner[ →→];\" and %%and-small: \"100: =%%spellout-cardinal-reale=;\": \"og\" comes only after \"hundre\" and before a last group below 100 after \"tusen\"; ovos-number-parser writes \"og\" before every group.",
 "nb_fraction": NB_SR + ": \"Hovedregelen er at vi bruker grunntall i nevneren i brøker. åtte trettendeler ni trettifiredeler\", \"en tredel eller en tredjedel\"; ovos-number-parser writes the ordinal (\"ni tredje\", \"en åttendedel\").",
 "nb_trilliard": "numtag/lexicon/nb.json, the nb writer: «trilliard» is 10^21 (no.wikipedia, «Trilliard»; wiki tier; the ordinal is SILVER); ovos-number-parser returns the digits or raises NotImplementedError.",
 "nb_range": "numtag/lexicon/nb.json, the nb writer: a number goes up to 10^24 - 1, the last scale word of this lexicon (trilliard), and outside it raises ValueError.",
 "nb_gender": NB_CLDR + ", %spellout-cardinal-feminine: \"100: hundre[ og →→];\" with \"1: ei;\", and %spellout-cardinal-neuter: \"1: ett;\", \"20: tjue[­→→];\": a compound after \"hundre og\" ends in the 1 of its gender (\"hundre og ei\"), and after a ten the 1 is \"en\" in each gender (\"tjueen\"); ovos-number-parser writes \"en\" after \"hundre og\".",
 "nb_negative": "numtag/lexicon/nb.json, the nb writer: a negative ordinal reads the minus word, as a negative cardinal; ovos-number-parser returns the digits.",
 "nb_zero": NB_CLDR + ", %spellout-ordinal-masculine: \"0: nullte;\"; ovos-number-parser writes \"nulte\".",
 "nb_thousand": NB_CLDR + ", %spellout-cardinal-reale: \"2000: ←%spellout-cardinal-neuter← tusen[ →%%and-small→];\", and %spellout-cardinal-neuter: \"1: ett;\", \"20: tjue[­→→];\": the count of \"tusen\" ends in the neuter 1 (\"tjueett tusen\"); ovos-number-parser writes \"en\".",
 "nb_short": "numtag/lexicon/nb.json, the setting scale: Norwegian counts in the long scale (" + NB_BM + ", «billion»: \"grunntallet 1 000 000 000 000\"); the writer has no short-scale reading.",
})
def category_nb(row, got):
    kw = row.get("kw", {})
    if kw.get("scale") == "short":
        long = category_nb({**row, "kw": {k: v for k, v in kw.items() if k != "scale"}}, got)
        return long or ("nb_short" if re.search(r"illi|illiard", str(row.get("out"))) else None)
    out, mine = str(row.get("out", row.get("err"))), str(got.get("out", got.get("err")))
    if row["fn"] == "number" and isinstance(row["arg"], float) and row["arg"] == int(row["arg"]): return "whole_float"
    if kw.get("scientific"): return "scientific"
    if kw.get("digits") == "number": return "digits_number"
    if row["fn"] == "fraction" and row["arg"].split("/")[1].lstrip("-") == "0":
        return "zero_denominator" if got == {"err": "ValueError"} else None
    if row["fn"] in ("ordinal", "number") and str(row["arg"]).startswith("-") and re.fullmatch(r"-\d+", out): return "nb_negative"
    if out == "nulte" and mine == "nullte": return "nb_zero"
    if "ti opphøyd i" in mine or got == {"err": "ValueError"}: return "nb_range"
    if "trilliard" in mine and out in (str(row["arg"]), "NotImplementedError"): return "nb_trilliard"
    if row["fn"] == "fraction":  # the numerator agrees, and the part is the cardinal and "del": "to tredeler"
        top, bottom = (int(x.lstrip("-")) for x in row["arg"].split("/"))
        theirs = out.removeprefix("minus ").split(" og ")[0] if top < bottom else out.removeprefix("minus ")
        same = mine.removeprefix("minus ").split()[0] == theirs.split()[0] or top > bottom
        return "nb_fraction" if same and re.search(r"(del|deler|halv|halve)$", mine) else None
    if (plain := re.sub(r"ett tusen\b", "en tusen", mine)) != mine:
        return "nb_thousand" if plain == out or category_nb(row, {"out": plain}) else None
    if kw.get("gender") in ("feminine", "neutral") and (plain := re.sub(r"(ei|ett)\b", "en", mine)) != mine:
        return "nb_gender" if plain == out or category_nb(row, {"out": plain}) else None
    flat = lambda t: re.sub(r"\b(én|en) (?=\w*(illion|illiard))", "", t)
    if flat(re.sub(r"( null)+$", "", out)) == flat(mine) and " komma " in mine: return "nb_decimal"
    if flat(out) == flat(mine): return "nb_accent"
    if flat(out).replace(" og ", " ") == flat(mine).replace(" og ", " "): return "nb_groups"
    return None
DA_SN = "Dansk Sprognævn, sproget.dk «Et eller flere ord» (Papers/Languages/Germanic/Danish/sproget-dk-et-eller-flere-ord.html)"
DA_ART = "sproget.dk «Den 101. dalmatiner møder den 101. stryger» (Papers/Languages/Germanic/Danish/sproget-dk-den-101-dalmatiner.html)"
SRC.update({
 "da_tusind": DA_SN + ": \"fire tusind(e) (og) tre hundred(e) (og) treoghalvfems\": \"tusind\" and \"tusinde\" are both correct; numtag writes the first, ovos-number-parser the second.",
 "da_fraction": DA_ART + ": \"de talord, der står som førsteled i brøkangivelser med -del som andetled, er ordenstal, f.eks. i syvendedel, syttendedel og syvogtyvendedel\"; Den Danske Ordbog, «tredjedel»: \"fx to tredjedele = 2/3\"; ovos-number-parser drops \"del\" or writes \"trediedele\".",
 "da_decimal": "numtag docs/values.md: a value is a canonical digit string, so 2.25 has two decimals; ovos-number-parser pads the decimals with \"nul\".",
 "da_negative": "numtag/lexicon/da.json, the da writer: a negative ordinal reads the minus word, as a negative cardinal; ovos-number-parser returns the digits.",
 "da_range": "numtag/lexicon/da.json, the da writer: a number goes up to 10^24 - 1, the last scale word of this lexicon (trilliard), and outside it raises ValueError.",
 "da_neuter": "CLDR RBNF da, %spellout-cardinal-common: \"2000: ←%spellout-cardinal-neuter← tusinde[ →%%and-small→];\" and %spellout-cardinal-neuter: \"1: et;\", \"100: hundrede[ og →→];\": the count of tusind and a neuter number end in \"et\"; ovos-number-parser writes \"en\".",
 "da_ordinals": "numtag/lexicon/da.json, the da writer: ordinals=True reads the ordinal (\"første\", Den Danske Ordbog «anden»: \"som er nr. 2 i en rækkefølge\"); ovos-number-parser returns the cardinal.",
 "da_short": "numtag/lexicon/da.json, the setting scale: Danish counts in the long scale (Den Danske Ordbog, «billion»: \"(an)tallet 10 12\"); the writer has no short-scale reading.",
})
def category_da(row, got):
    kw = row.get("kw", {})
    if kw.get("scale") == "short":
        long = category_da({**row, "kw": {k: v for k, v in kw.items() if k != "scale"}}, got)
        return long or ("da_short" if re.search(r"illi|illiard", str(row.get("out"))) else None)
    out, mine = str(row.get("out", row.get("err"))), str(got.get("out", got.get("err")))
    if row["fn"] == "number" and isinstance(row["arg"], float) and row["arg"] == int(row["arg"]): return "whole_float"
    if kw.get("scientific"): return "scientific"
    if kw.get("digits") == "number": return "digits_number"
    if row["fn"] == "fraction" and row["arg"].split("/")[1].lstrip("-") == "0":
        return "zero_denominator" if got == {"err": "ValueError"} else None
    if row["fn"] in ("ordinal", "number") and str(row["arg"]).startswith("-") and re.fullmatch(r"-\d+", out): return "da_negative"
    if " i " in mine and "gange ti" in mine or got == {"err": "ValueError"}: return "da_range"
    if kw.get("ordinals") and re.search(r"(de|te|je|en|et)$", mine) and mine != out: return "da_ordinals"
    if row["fn"] == "fraction":  # the numerator agrees, and the part is the ordinal and "del": "to tredjedele"
        top, bottom = (int(x.lstrip("-")) for x in row["arg"].split("/"))
        theirs = out.removeprefix("minus ")
        same = mine.removeprefix("minus ").split()[0] == theirs.split()[0] or top > bottom
        return "da_fraction" if same and re.search(r"(del|dele|halv|halve)$", mine) else None
    flat = lambda t: t.replace("tusinde", "tusind")
    if flat(re.sub(r"( nul)+$", "", out)) == flat(mine) and " komma " in mine: return "da_decimal"
    if flat(out) == flat(mine): return "da_tusind"
    # The writers agree on "og" (numtag#726); a row that differs only there needs a new sourced category.
    if flat(out).replace(" og ", " ") == flat(mine).replace(" og ", " "): return None
    neuter = lambda t: re.sub(r"\bet\b", "en", flat(t)).replace(" og ", " ")
    if neuter(out) == neuter(mine): return "da_neuter"
    return None
DE_RR = "Rat für deutsche Rechtschreibung, Amtliches Regelwerk (2024) (Papers/Languages/Germanic/German/rechtschreibrat_amtliches_regelwerk_2024.pdf)"
DE_CLDR = "CLDR RBNF de (common/rbnf/de.xml as shipped in unicode-rbnf 2.5.1)"
SRC.update({
 "de_ordinal": DE_RR + ", § 36(1.6), p. 61: one word for \"allgemein um Ordinalzahlen\": \"der einhundertste Geburtstag, der fünfhunderttausendste Fall, der zweimillionste Besucher\"; ovos-number-parser writes \"zwei Millionenste\" and reads ordinals=True as a cardinal.",
 "de_negative": "numtag/lexicon/de.json, the de writer: a negative ordinal reads the minus word, as a negative cardinal; ovos-number-parser returns the digits.",
 "de_fraction": DE_RR + ", § 56(6) E5, p. 87: \"In allen übrigen Fällen schreibt man Bruchzahlen auf -tel und -stel entsprechend § 55 groß: ein Drittel, das erste Fünftel, neun Zehntel des Umsatzes\"; ovos-number-parser writes \"ein drittel\" and \"eins dreißigste\".",
 "de_decimal": "numtag docs/values.md: a value is a canonical digit string, so 2.25 has two decimals; ovos-number-parser pads the decimals with \"null\" to three places.",
 "de_gender": DE_CLDR + ", %spellout-cardinal-masculine: \"1: ein\" and \"100: ←%spellout-cardinal-masculine←hundert[→→]\", so a count before a masculine or neuter noun ends in \"ein\" (\"eintausendein\"); ovos-number-parser writes \"eins\".",
 "de_count": DE_CLDR + ", %spellout-numbering: \"2000000: ←%spellout-cardinal-feminine← Millionen[ →→]\": \"Million\" is a feminine noun, so the count before it ends in \"eine\" (\"einhunderteine Millionen\"); ovos-number-parser writes \"einhunderteins Millionen\".",
 "de_tausend": DE_CLDR + ", %spellout-numbering: \"1000: ←%spellout-cardinal-masculine←tausend[→→]\", so the count before \"tausend\" ends in \"ein\" (\"siebenhunderteintausend\"); ovos-number-parser writes \"siebenhunderteinstausend\".",
 "de_range": "numtag/lexicon/de.json, the de writer: a number goes up to 10^24 - 1, the last scale word of this lexicon (Trilliarde), and outside it spell() raises.",
 "de_improper": DE_RR + ", § 56(6) E5, p. 87: a fraction is the count and the -tel noun (\"um drei Viertel größer\"), so 3/2 reads \"drei Halbe\"; ovos-number-parser reads an improper fraction as a mixed number (\"eins und ein halb\").",
 "de_short": "numtag/lexicon/de.json, the setting scale: German counts in the long scale only (Duden, «Milliarde»: \"tausend Millionen\"; «Billion»: \"eine Million Millionen\"), so a call for the short scale reads the long one.",
})
def de_joined(out):
    """ovos-number-parser's ordinal as one lowercase word, with its count fixed: "zwei Millionenste" is "zweimillionste"."""
    out = re.sub(r"\beine (\w)", r"ein\1", out)
    out = re.sub(r"eins?e? (?=\w+illi)|einstausend", lambda m: "eintausend" if "t" in m[0] else "ein", out)
    out = re.sub(r"eins (?=\w)", "ein", out)
    return re.sub(r"\s+", "", re.sub(r"(illion|illiard)e?n?ste$", r"\1ste", out)).lower()
def category_de(row, got):
    if row.get("kw", {}).get("scale") == "short":  # the reason of the same row in the long scale, else the scale
        long = category_de({**row, "kw": {k: v for k, v in row["kw"].items() if k != "scale"}}, got)
        return long or ("de_short" if re.search(r"illi", str(row.get("out"))) else None)
    kw, out, mine = row.get("kw", {}), str(row.get("out", row.get("err"))), str(got.get("out", got.get("err")))
    if row["fn"] == "number" and isinstance(row["arg"], float) and row["arg"] == int(row["arg"]): return "whole_float"
    if kw.get("scientific"): return "scientific"
    if kw.get("digits") == "number": return "digits_number"
    if row["fn"] == "fraction":
        if row["arg"].split("/")[1].lstrip("-") == "0": return "zero_denominator" if got == {"err": "ValueError"} else None
        if not re.search(r" (Halbe?|[A-ZÄÖÜ]\w*s?tel)$", mine): return None
        top, bottom = (int(x.lstrip("-")) for x in row["arg"].split("/"))
        if " und " in out and top > bottom: return "de_improper"
        count, word = mine.rsplit(" ", 1)
        count, word = count.replace(" ", "").lower(), word.lower()
        words = {word, re.sub(r"^halbe?$", "zweitel", word)}  # "zwei zweite"
        ours = {count + w for w in words} | {count + "ein" + w for w in words}  # "ein Hundertstel", "eins einhundertste"
        ours |= {o.removesuffix("l") for o in ours}  # "Drittel" against "dritte"
        return "de_fraction" if de_joined(out) in ours else None
    if row["fn"] == "ordinal" or kw.get("ordinals"):
        if str(row["arg"]).startswith("-") and re.fullmatch(r"-\d+", out): return "de_negative"
        if got == {"err": "ValueError"}: return "de_range"
        if not re.fullmatch(r"(minus )?\w+te", mine): return None
        spaced = de_joined(out)
        return "de_ordinal" if spaced == mine.lower() or kw.get("ordinals") and not out.endswith("te") else None
    if row["fn"] == "number" and isinstance(row["arg"], float):
        return "de_decimal" if re.sub(r"( null)+$", "", out) == mine else None
    if re.sub(r"eins( \w+illi)", r"eine\1", out) == mine: return "de_count"
    if out.replace("einstausend", "eintausend") == mine: return "de_tausend"
    if kw.get("gender") in ("masculine", "neutral") and re.sub(r"eins\b", "ein", out) == mine: return "de_gender"
    return None
def category_fr(row, got):
    kw, out, mine = row.get("kw", {}), str(row.get("out", row.get("err"))), str(got.get("out", got.get("err")))
    if row["fn"] == "number" and isinstance(row["arg"], float) and row["arg"] == int(row["arg"]): return "whole_float"
    if kw.get("scientific"): return "scientific"
    if kw.get("digits") == "number": return "digits_number"
    if row["fn"] == "fraction":
        top, bottom = (t.lstrip("-") for t in row["arg"].split("/"))
        if bottom == "0": return "zero_denominator" if got == {"err": "ValueError"} else None
        return "fr_fraction"
    if out == "NotImplementedError": return "onp_error"
    if kw.get("ordinals") and mine == "zéroième": return "fr_zero"
    if re.sub(r"(cent|mille) unième", r"\1 et unième", re.sub(r"-et-", " et ", out)) == mine and out != mine \
            and " et unième" in mine and re.sub(r"-et-", " et ", out) != mine: return "fr_et_unieme"
    if re.sub(r"-et-", " et ", out) == mine: return "fr_et"
    if row["fn"] == "ordinal" and re.sub(r"(vingt|cent) (mil+i\w+ième)", r"\1s \2", re.sub(r"-et-", " et ", out)) == mine: return "fr_scale_count"
    if row["fn"] == "ordinal" and out == "un " + mine: return "fr_scale_one"
    if "fois dix puissance" in out and "fois dix puissance" not in mine: return "fr_big"
    if kw.get("scale") == "short" and out != mine: return "fr_short"
    return None
def category_digits(row, got):
    return "digits_number" if row.get("kw", {}).get("digits") == "number" else None
SRC["ms_decimal"] = ("CLDR RBNF ms (rbnf/ms.xml as shipped in unicode-rbnf 2.4.0): \"x.x: ←← perpuluhan →→;\"; "
                     "ovos-number-parser writes the Indonesian decimal word \"koma\".")
def category_ms(row, got):
    out, mine = str(row.get("out", row.get("err"))), str(got.get("out", got.get("err")))
    if row.get("kw", {}).get("digits") == "number": return "digits_number"
    return "ms_decimal" if " koma " in out and out.replace(" koma ", " perpuluhan ") == mine else None
SV_CLDR = "CLDR RBNF sv (common/rbnf/sv.xml as shipped in unicode-rbnf 2.5.1)"
SRC.update({
 "sv_space": "ovos-number-parser numbers_sv.py leaves a space at the end of the text (\"en miljard \"); numtag writes the same words with no trailing space.",
 "sv_decimal": "numtag docs/values.md: a value is a canonical digit string, so 2.25 has two decimals; ovos-number-parser pads the decimals with \"noll\" and reads the digit 1 \"en\", where numtag reads the counting form \"ett\" (" + SV_CLDR + ", %spellout-numbering \"1: ett;\", \"x.x: ←← komma →→;\").",
 "sv_ett": "Språkrådet, Myndigheternas skrivregler, 8th ed. (Papers/Languages/Germanic/Swedish/myndigheternas-skrivregler-8-uppl.pdf), §12.1.2: \"tvåtusenfemhundratrettiofem kronor (2 535 kr)\", \"en miljon, omkring tusen deltagare\": one word below a million and a bare \"tusen\"; en.wikipedia «Swedish grammar», rev. 1385083823: \"The ett preceding hundra (100) and tusen (1000) is optional, but in compounds it is usually required\" (SILVER, a secondary source); " + SV_CLDR + ", %%spellout-numbering-t \"1: et;\" (\"tjugoettusen\"). ovos-number-parser writes \"ett\" before a lone hundra and tusen, a space after tusen, three t, or no \"ett\" inside a compound.",
 "sv_gender": SV_CLDR + ", %spellout-cardinal-reale (the common gender): \"1: en;\", %spellout-ordinal-masculine \"1: förste;\"; ovos-number-parser writes the neuter in every gender.",
 "sv_ordinals": "ovos-number-parser numbers_sv.py, pronounce_number_sv: with ordinals=True it still writes the cardinal; numtag writes the ordinal that the call asks for (" + SV_CLDR + ", %spellout-ordinal-neuter).",
 "sv_fraction": "en.wikipedia «Swedish grammar», rev. 1385083823 (Papers/Languages/Germanic/Swedish/): \"Rational numbers are read as the cardinal number of the numerator followed by the ordinal number of the denominator compounded with del or, if the numerator is higher than one, delar\", \"1 ⁄ 3 en tredjedel 3 ⁄ 4 tre fjärdedelar\" (SILVER, a secondary source); ovos-number-parser writes the bare ordinal (\"ett hundrade\") or a mixed number.",
 "sv_scale_one": "Språkrådet, Myndigheternas skrivregler, 8th ed. (Papers/Languages/Germanic/Swedish/myndigheternas-skrivregler-8-uppl.pdf), §12.1.2: \"en miljon\": a scale word is common gender, so a count that ends in 1 takes \"en\" (" + SV_CLDR + ", %spellout-numbering \"2000000: ←%spellout-cardinal-reale← miljoner[ →→];\", reale \"1: en;\"); ovos-number-parser writes \"tjugoett miljoner\".",
 "sv_improper": "numtag/lexicon/sv.json, the sv writer: a fraction above 1 reads the numerator and the plural part (\"fyra tredjedelar\"); ovos-number-parser reads a mixed number (\"ett och en tredjedel\"), another valid reading with the same part word.",
 "sv_fraction_scale": "SILVER: a denominator from 10^6 is the scale ordinal and \"del\" (\"en miljontedel\"), by the -del rule of en.wikipedia «Swedish grammar», rev. 1385083823; the same page says \"There is no ordinal for miljard\", so no source writes these parts; ovos-number-parser writes the bare ordinal.",
 "sv_range": "numtag/lexicon/sv.json, the sv writer: a number goes up to 10^24 - 1, the last scale word of this lexicon (triljard), and outside it raises ValueError.",
 "sv_negative": "numtag/lexicon/sv.json, the sv writer: a negative ordinal reads the minus word, as a negative cardinal; ovos-number-parser returns the digits.",
 "sv_short": "numtag/lexicon/sv.json, the setting scale: Swedish counts in the long scale (" + SV_CLDR + ", %spellout-numbering \"1000000000: en miljard[ →→];\"); the writer has no short-scale reading.",
})
def sv_flat(text):
    """The text with the known differences of form undone: the count "ett" and the space around hundra, tusen and a
    scale word, and ttt."""
    text = re.sub(r"( null| noll)+$", "", text.strip()).replace("ttt", "tt")
    text = re.sub(r"(ett|et)(?=hundra|tusen)", "", text)
    text = re.sub(r"(^|(?<= ))(en|ett) (?=(miljon|miljard|biljon|biljard|triljon))", "", text)
    return text.replace(" ", "")
def sv_neuter(text):
    """The common-gender text in the neuter: "tjugoen" to "tjugoett", "förste" to "första"."""
    text = re.sub(r"(?<![a-zåäö])en(?![a-zåäö])|(?<=[oa])en(?![a-zåäö])|(?<=[oa])en(?=tusen)", "ett", text)
    text = re.sub(r"(?<![a-zåäö])en(?=tusen)", "ett", text)
    text = re.sub(r"(?<=tusen)en(?![a-zåäö])", "ett", text)
    return re.sub(r"förste\b", "första", re.sub(r"andre\b", "andra", text))
def category_sv(row, got):
    kw = row.get("kw", {})
    if kw.get("scale") == "short":
        long = category_sv({**row, "kw": {k: v for k, v in kw.items() if k != "scale"}}, got)
        return long or ("sv_short" if re.search(r"iljon|iljard|iljar", str(row.get("out"))) else None)
    out, mine = str(row.get("out", row.get("err"))), str(got.get("out", got.get("err")))
    if row["fn"] == "number" and isinstance(row["arg"], float) and row["arg"] == int(row["arg"]): return "whole_float"
    if kw.get("scientific"): return "scientific"
    if kw.get("digits") == "number": return "digits_number"
    if row["fn"] == "fraction" and row["arg"].split("/")[1].lstrip("-") == "0":
        return "zero_denominator" if got == {"err": "ValueError"} else None
    if row["fn"] in ("ordinal", "number") and str(row["arg"]).startswith("-") and re.fullmatch(r"-\d+", out): return "sv_negative"
    if "tio upphöjt till" in mine or got == {"err": "ValueError"}: return "sv_range"
    if kw.get("ordinals") and re.search(r"(de|te|a|e)$", mine) and not re.search(r"(de|te|första|andra)$", out): return "sv_ordinals"
    if row["fn"] == "fraction":  # the word of the part is the ordinal of ovos-number-parser with "del"
        bottom = row["arg"].split("/")[1].lstrip("-")
        if bottom == "2": return "sv_fraction" if re.search(r" (halv|halva)$", mine) else None
        top = int(row["arg"].split("/")[0].lstrip("-"))
        if " och " in out and top > int(bottom):  # "ett och en tredjedel" for 4/3: the same part word
            return "sv_improper" if re.sub(r"ar$", "", out.split()[-1]) == re.sub(r"ar$", "", mine.split()[-1]) else None
        if int(bottom) >= 10 ** 6 and re.search(r"dela?r?$", mine): return "sv_fraction_scale"
        ordinal = sv_flat(out.split()[-1])
        word = sv_flat(re.sub(r"ar$", "", mine.split()[-1]))
        return "sv_fraction" if word in (ordinal + "del", ordinal[:-2] + "del") else None
    if out.strip() == mine: return "sv_space"
    if " komma " in mine:  # the decimal digits: ovos-number-parser pads with "noll" and reads 1 "en"
        whole, _, rest = mine.partition(" komma ")
        theirs = re.sub(r"( noll)+$", "", out.strip())
        if theirs == f"{whole} komma " + " ".join("en" if w == "ett" else w for w in rest.split()) or theirs == mine:
            return "sv_decimal"
    if kw.get("gender") in ("masculine", "feminine") and sv_flat(out) == sv_flat(sv_neuter(mine)) and out != mine: return "sv_gender"
    if sv_flat(out) == sv_flat(mine):
        return "sv_ett"
    common = re.sub(r"(?<=[oa])en (?=miljon|miljard|biljon|biljard|triljon)", "ett ", mine)
    if common != mine and sv_flat(out) in (sv_flat(common), sv_flat(sv_neuter(common))): return "sv_scale_one"
    return None

THATCHER_AR = "Harder/Thatcher, Arabic Grammar of the Written Language, 3rd ed. (1911; Papers/Languages/Semitic/Arabic/thatcher1911_p228_s4_fractions_200dpi.png), printed p. 228, Lesson 33 §4"
WRIGHT_AR = "Wright, A Grammar of the Arabic Language, vol. 1 (1896; Papers/Languages/Semitic/Arabic/wright1896_vol1_p264_s336_fractions_200dpi.png), §336 p. 264"
AR_CLDR = "CLDR RBNF ar (common/rbnf/ar.xml, commit ee05a4a; Papers/Languages/Semitic/Arabic/cldr_ee05a4a_common_rbnf_ar.xml)"
SRC.update({
 "ar_ordinal_group_article": "Wright, A Grammar of the Arabic Language, vol. 1, §330 pp. 261-262: \"If a compound of this sort be defined, both its parts take the article\": the writer puts the article on each group word of an ordinal (\"الألف والمئة\"); ovos-number-parser writes it on the first only (\"الألف ومئة\").",
 "ar_ordinal_construct_dual": "Wright, A Grammar of the Arabic Language, vol. 1, §326 p. 259: \"200,000\" is \"مائتا ألف\": the dual of 200 loses its final nūn before a scale word; ovos-number-parser writes \"المئتان ألف\".",
 "ar_joined_hundred": "Makkah Arabic Language Academy fatwa 23, which reports the decision of the Cairo Arabic Language Academy (session 29, 1963) (Papers/Languages/Semitic/Arabic/majma_m-a-arabia_fatwa23_maia_alif_cairo1963.html): «فيكتب العدد (300) هكذا: ثلاث مئة بدلاً من ثلاث مائة، ومن ثلاثمائة»: the writer gives \"ثلاث مئة\" first and the joined \"ثلاثمئة\", which ovos-number-parser writes, as a later variant.",
 "ar_minus": AR_CLDR + ", %spellout-cardinal-masculine: \"-x: ناقص >>;\"; ovos-number-parser writes \"سالب\".",
 "ar_decimal": AR_CLDR + ", %spellout-cardinal-masculine: \"x.x: <%%spellout-numbering-m< فاصل >>;\"; ovos-number-parser writes \"فاصلة\".",
 "ar_neutral": "Arabic has no neuter numeral. A call for a gender that the form does not list reads the masculine form (docs/lexicon-format.md, Forms); ovos-number-parser raises ValueError.",
 "ar_range": "numtag/lexicon/ar.json, the ar writer: a number goes up to 999999999999999999999999, and with the long scale up to 999999999999; outside it spell raises ValueError.",
 "ar_no_ordinal": "numtag/lexicon/ar.json, the ar writer: the ordinal form covers 1 to 999999999999999999, so spell raises ValueError for an ordinal outside it.",
 "ar_trillion_spelling": AR_CLDR + ": \"1000000000000: ترليون[ و>%spellout-numbering>];\"; the writer gives \"ترليون\" first and the spelling \"تريليون\" with ي, which ovos-number-parser writes, as the later variant named yaa (ar.wikipedia \"مليار\": \"بلغت قيمتها 2 تريليون دولار أمريكي\").",
 "ar_quadrillion": AR_CLDR + ": \"1000000000000000: كوادرليون[ و>%spellout-numbering>];\"; ovos-number-parser writes 10^15 as \"ألف تريليون\", a thousand trillions, which is the same number.",
 "ar_ordinal_remainder": "Makkah Arabic Language Academy (مجمع اللغة العربية بمكة المكرمة) fatwa 2091 (Papers/Languages/Semitic/Arabic/majma_m-a-arabia_fatwa2091_ordinal_hundreds.html): \"يأتي على صيغة اسم الفاعل ما عدا ألفاظ العقود وما فوقها من مئةٍ وألفٍ ونحو ذلك فتبقى على هيئتها\", so \"الصفحة المئة والثالثة والعشرون\": the hundreds and the groups above stay cardinal and the last two digits are the ordinal; ovos-number-parser writes the whole number as a cardinal with the article (\"المئة وثلاثة وعشرون\").",
 "ar_ordinal_gender_case": "Makkah Arabic Language Academy (مجمع اللغة العربية بمكة المكرمة) fatwa 2091 (Papers/Languages/Semitic/Arabic/majma_m-a-arabia_fatwa2091_ordinal_hundreds.html): the hundred, the thousand and the groups above keep their form and the last two digits agree with the noun (\"المئة والثالثة والعشرون\"); numtag/lexicon/ar.json, the ar writer, spells the feminine and the oblique of every ordinal above 99, and ovos-number-parser raises NotImplementedError for all but 100 and 1000.",
 "ar_fraction_improper": THATCHER_AR + ": the table of the part words, then \"4⁵/₆ = أربعة وخمسة أسداس\" for a whole and a fraction; numtag/lexicon/ar.json, the ar writer: a fraction above 1 reads the numerator and the plural part (\"ثلاثة أنصاف\", Wright §336 p. 264: \"A half is نِصْف ... pl. أَنْصَاف\"), the same number as the mixed number that ovos-number-parser writes (\"واحد ونصف\").",
 "ar_fraction_whole": THATCHER_AR + ": \"³/₄ ثَلَاثَةُ أَرْبَاعٍ\" and the plurals \"أثلاث\" to \"أعشار\"; numtag/lexicon/ar.json, the ar writer: a count that the denominator divides, and a count of 0, read as the count and the plural part (\"أربعة أنصاف\", \"ثمانية أثمان\"), and a count of 2 over 2 as the dual \"نصفان\"; ovos-number-parser writes the count and the ordinal with the article (\"أربعة الثاني\", \"اثنان الثاني\"), which is no part word.",
 "ar_fraction_homograph": THATCHER_AR + " prints the singular part words \"خمس\", \"سبع\", \"ثمن\", \"تسع\" and \"عشر\"; numtag/lexicon/ar.json, the ar writer: unvocalised, \"خمس\", \"سبع\", \"تسع\" and \"عشر\" are the cardinals 5, 7, 9 and 10 and \"ثمن\" is also \"price\", so the singular of these parts reads \"جزء من خمسة\" (and the reader keeps \"خمس\" the number 5); ovos-number-parser writes the bare word.",
 "ar_fraction_dual": "numtag/lexicon/ar.json, the ar writer: a numerator of 2 over a part above 10 reads \"جزءان من\", the dual of \"جزء\" (SILVER: the dual ending -āni of Wright §308 (2) pp. 234-235; no saved source prints it) with the denominator in the genitive (\"مِنْ عِشْرِينَ\", " + WRIGHT_AR + "); ovos-number-parser writes the count \"اثنان\" before the plural \"أجزاء\" and the denominator in the nominative.",
 "ar_fraction_genitive": WRIGHT_AR + ": \"ثَلَاثَةُ أَجْزَاءٍ مِنْ عِشْرِينَ جُزْءًا\" has the denominator after \"مِنْ\" in the genitive (-īna, §323 Rem. b; \"اثني عشر\", §322 Rem. c); numtag/lexicon/ar.json, the ar writer, writes the genitive; ovos-number-parser writes the nominative (\"عشرون\", \"اثنا عشر\").",
 "ar_fraction_circumlocution": WRIGHT_AR + ": \"The fractions above a tenth are expressed by a circumlocution; e.g. ثَلَاثَةُ أَجْزَاءٍ مِنْ عِشْرِينَ جُزْءًا three parts out of twenty\"; numtag/lexicon/ar.json, the ar writer, writes \"جزء من\" and the denominator, with the plural \"أجزاء\" after a count of 3 to 10 (SILVER: no closing \"جزءا\"); ovos-number-parser writes the count and the denominator as a cardinal with the article (\"ثلاثة الخمسون\", \"واحد الحادي والعشرون\"), which names no part.",
})
def flat_ar(text):
    return re.sub(r"(\S) مئة", r"\1مئة", text).replace("ثمانيمئة", "ثمانمئة").replace("سالب", "ناقص").replace("فاصلة", "فاصل")
AR_ORDINAL_STEPS = (
    ("ar_trillion_spelling", lambda mine, onp: (mine, onp.replace("تريليون", "ترليون"))),
    ("ar_quadrillion", lambda mine, onp: (mine, re.sub(r"(ال)?ألف ترليون", r"\1كوادرليون", onp))),
    ("ar_ordinal_group_article", lambda mine, onp: (re.sub(r"\bوال", "و", mine), onp)),
    ("ar_ordinal_construct_dual", lambda mine, onp: (re.sub(r"مئتا\b", "مئتان", mine), onp)),
    ("ar_joined_hundred", lambda mine, onp: (flat_ar(mine), flat_ar(onp))),
)
def ar_split_remainder(text, kinds, value):
    """The words of ``text`` before the last words that read as the number ``value`` of one of ``kinds``, and those words."""
    words = text.split()
    for k in range(1, 5):
        tail = " ".join(words[-k:])
        if [(m.text, m.kind.name, m.value) for m in tag_numbers(tail.removeprefix("و"), "ar")] in [[(tail.removeprefix("و"), kind, str(value))] for kind in kinds]:
            return " ".join(words[:-k]), tail
    return None
def ar_ordinal_big(value, onp, mine):
    """The category of an ordinal above 99: where the last two digits are no zero, numtag ends in their ordinal
    and onp in their cardinal (both read back by numtag); the words before differ by the causes of the steps."""
    remainder = value % 100
    if remainder:
        # the ordinal of a ten has the form of the cardinal with the article (issue 263), so numtag reads it back as a cardinal
        kinds = ("ORDINAL", "CARDINAL") if remainder % 10 == 0 else ("ORDINAL",)
        mine_split, onp_split = ar_split_remainder(mine, kinds, remainder), ar_split_remainder(onp, ("CARDINAL",), remainder)
        if mine_split is None or onp_split is None: return None
        mine, onp = mine_split[0], onp_split[0]
    reasons = ["ar_ordinal_remainder"] if remainder else []
    for name, step in AR_ORDINAL_STEPS:
        new_mine, new_onp = step(mine, onp)
        if (new_mine, new_onp) != (mine, onp): reasons.append(name)
        mine, onp = new_mine, new_onp
    if mine != onp or not reasons: return None
    key = "+".join(reasons)
    SRC[key] = " ".join(SRC[r] for r in reasons)
    return key
def category_ar(row, got):
    kw = row.get("kw", {})
    out, mine = str(row.get("out", row.get("err"))), str(got.get("out", got.get("err")))
    if row["fn"] == "number" and isinstance(row["arg"], float) and row["arg"] == int(row["arg"]): return "whole_float"
    if kw.get("scientific"): return "scientific"
    if kw.get("digits") == "number": return "digits_number"
    if row["fn"] == "fraction" and row["arg"].split("/")[1].lstrip("-") == "0":
        return "zero_denominator" if got == {"err": "ValueError"} else None
    if got == {"err": "ValueError"}:
        if row["fn"] == "ordinal": return "ar_no_ordinal"
        return "ar_range"
    if kw.get("gender") == "neutral" and out == "ValueError" and "out" in got: return "ar_neutral"
    if (row["fn"] == "ordinal" or kw.get("ordinals")) and "out" in got and int(row["arg"]) > 99:
        if out == "NotImplementedError": return "ar_ordinal_gender_case"
        return ar_ordinal_big(int(row["arg"]), out, mine)
    if row["fn"] == "number" and "out" in row and "out" in got:
        if out.replace("تريليون", "ترليون").replace("سالب", "ناقص") == mine: return "ar_trillion_spelling"
        if out.replace("ألف تريليون", "كوادرليون") == mine: return "ar_quadrillion"
    if kw.get("gender") == "neutral" and out == "ValueError": return "ar_neutral"
    if row["fn"] == "fraction" and "out" in row and "out" in got: return ar_fraction(row["arg"], out, mine)
    if row["fn"] != "number" or "out" not in row: return None
    if flat_ar(out) != flat_ar(mine): return None
    if re.search(r"\S مئة", mine): return "ar_joined_hundred"
    if "سالب" in out: return "ar_minus"
    if "فاصلة" in out: return "ar_decimal"
    return None

def ar_fraction(arg, out, mine):
    """The category of a fraction that differs from ovos-number-parser: the sign, then the part word."""
    strip = lambda s: re.sub(r"^(سالب|ناقص) ", "", s)
    top, bottom = (abs(int(x)) for x in arg.split("/"))
    out, mine = strip(out), strip(mine)
    if out == mine: return "ar_minus"
    if out in ("خمس", "سبع", "ثمن", "تسع", "عشر"): return "ar_fraction_homograph"
    tokens = out.split()
    if bottom <= 10:
        if top % bottom == 0: return "ar_fraction_whole"
        if top > bottom and re.match(r"\S+ و", out): return "ar_fraction_improper"
        return None
    if "من" not in tokens and any(t.startswith("ال") for t in tokens): return "ar_fraction_circumlocution"
    if "من" not in tokens: return None
    if tokens[0] == "اثنان" and tokens[1] == "أجزاء": return "ar_fraction_dual"
    genitive = lambda s: re.sub(r"(ين|ني)\b", lambda m: "ون" if m.group() == "ين" else "نا", s)
    return "ar_fraction_genitive" if genitive(mine) == out else None

AAL_AN = "Academia Aragonesa de la Lengua, Ortografía de l'aragonés (Papers/Languages/Iberian/Aragonese/ortografia_aragones.pdf)"
SRC.update({
 "an_forms": AAL_AN + ": \"cuaranta y cuatro trallos\" (7.4) and \"Lo capítol siete\" (p. 52), so 4 is \"cuatro\" and 7 is \"siete\", 14 is \"catorce\" (AAL 7.4 \"catorcecientos\"), and the 4 of 400 is the same word as in \"cincocientos\" (SILVER: no saved source writes 400); ovos-number-parser writes \"catorze\", \"cuatre\", \"siet\" and \"cuatrecientos\".",
 "an_uno": AAL_AN + ", 7.4: \"trenta y uno\", so a bare number ends in \"uno\"; ovos-number-parser writes \"un\" for it. Aragonese has no neuter numeral, so a call for the neuter reads the bare number. The masculine form before a noun is \"un\".",
 "an_vintiun": AAL_AN + ", 3.4: \"vintiun\", written with no accent; ovos-number-parser writes \"vintiún\".",
 "an_joiner": AAL_AN + ", 7.4: \"cuaranta mil, mil cincocientos\" and \"ciento diez\" write no joiner between two groups or after a hundred; numtag/lexicon/an.json, the setting joiner_between_groups \"never\". ovos-number-parser writes \"mil y un\".",
 "an_millons": AAL_AN + ", 7.4: \"M'han tocau 35 millons en a lotería\"; ovos-number-parser writes \"millones\".",
 "an_feminine": "numtag/lexicon/an.json, the entries una, vintiuna and docientas to noucientas (SILVER: the feminine of a hundred ends in -as, as in \"una\"; no saved source writes it). ovos-number-parser changes the last \"o\" of each word to \"a\" (\"zera\", \"das\", \"cinca\") and keeps \"vintiún\" and \"un\" after \"mil\" and \"ciento\".",
 "an_short": "numtag/lexicon/an.json, the setting scale: Aragonese counts in the long scale only (AAL 7.4 \"millón, billón, trillón\"; the Wikipedia (an) «Millón» entry gives \"billón\" as 10^12), so a call for the short scale reads the long one.",
 "an_range": "numtag/lexicon/an.json, the an writer: a number goes up to 999999999999999999999999, below the scale noun that the lexicon lacks (\"cuatrillón\"); past it spell raises ValueError, and ovos-number-parser writes a power of ten (\"un por diez elevau a trenta\").",
 "an_scientific": "ovos-number-parser 0.31.5a2 numbers_an.py writes a power of ten from 10^15 (\"un por diez elevau a quince\"); numtag/lexicon/an.json, the an writer, reads the number in words with the scale nouns of the lexicon (\"mil billons\").",
 "an_decimal": "numtag/lexicon/an.json, the an writer: the decimal part is read digit by digit (SILVER: no saved source reads a decimal part); ovos-number-parser reads a decimal part of several digits as one number.",
 "an_no_ordinal": "numtag/lexicon/an.json, the an writer: the writer block has the cardinal form only, so spell raises ValueError for an ordinal.",
 "an_no_fraction": "numtag/lexicon/an.json, the an writer: the writer block has no fraction block, so spell raises ValueError for a fraction.",
})
AN_TENS = {"trenta", "cuaranta", "cincuanta", "sixanta", "setanta", "uitanta", "novanta"}
AN_TENS_ALL = AN_TENS | {t[:-1] + "o" for t in AN_TENS}
def an_swap(word):
    """The word with its last a or o (before a plural s) changed to the other, as ovos-number-parser changes the gender."""
    stem, s = (word[:-1], "s") if word.endswith(("as", "os")) else (word, "")
    return stem[:-1] + {"a": "o", "o": "a"}.get(stem[-1:], stem[-1:]) + s
def an_tokens(onp, ours, gender):
    """The reasons that turn the ovos-number-parser tokens into ours, or None when a token has no reason."""
    onp = [t for i, t in enumerate(onp) if not (t == "y" and i and onp[i - 1] not in AN_TENS_ALL)]
    reasons = []
    if len(onp) != len(ours): return None
    for t, m in zip(onp, ours):
        spelled = re.sub(r"catorze", "catorce", re.sub(r"cuatre", "cuatro", re.sub(r"siet\b", "siete", t)))
        if spelled != t: reasons.append("an_forms")
        t = spelled
        if t == m: continue
        if t == "millones" and m == "millons": r = "an_millons"
        elif t in ("un", "vintiún") and m in ("uno", "vintiuno"): r = "an_uno"
        elif t == "vintiún" and m == "vintiun": r = "an_vintiun"
        elif gender == "feminine" and (an_swap(t) == m or t.endswith("os") and t[:-2] + "as" == m or m in ("una", "vintiuna") and t in ("un", "vintiún")): r = "an_feminine"
        elif gender == "neutral" and an_swap(t) == m: r = "an_feminine"
        else: return None
        reasons.append(r)
    return reasons
def category_an(row, got):
    kw = row.get("kw", {})
    out, mine = str(row.get("out", row.get("err"))), str(got.get("out", got.get("err")))
    if row["fn"] == "number" and isinstance(row["arg"], float) and row["arg"] == int(row["arg"]): return "whole_float"
    if row["fn"] == "fraction" and row["arg"].split("/")[1].lstrip("-") == "0":
        return "zero_denominator" if got == {"err": "ValueError"} else None
    if "por diez elevau" in out: return "an_scientific" if got.get("out") else "an_range"
    if got == {"err": "ValueError"}:
        if row["fn"] == "ordinal" or kw.get("ordinals"): return "an_no_ordinal"
        if row["fn"] == "fraction": return "an_no_fraction"
        return "an_range"
    words = out.split(), mine.split()
    joined = [t for i, t in enumerate(words[0]) if not (t == "y" and i and words[0][i - 1] not in AN_TENS_ALL)]
    reasons = ["an_joiner"] if len(joined) != len(words[0]) else []
    head_onp, _, tail_onp = " ".join(joined).partition(" coma ")
    head_mine, _, tail_mine = mine.partition(" coma ")
    found = an_tokens(head_onp.split(), head_mine.split(), kw.get("gender"))
    if found is None:
        if kw.get("scale") == "short": return "an_short"
        return "scientific" if kw.get("scientific") else None
    reasons += found
    if tail_onp != tail_mine:
        digits = an_tokens(tail_onp.split(), tail_mine.split(), kw.get("gender"))
        if digits is None and not (kw.get("digits") == "number" or "coma" in out): return None
        reasons += digits or ["an_decimal"]
    if kw.get("scientific"): reasons.insert(0, "scientific")
    if kw.get("digits") == "number": reasons.insert(0, "digits_number")
    if not reasons: return None
    reasons = sorted(set(reasons))
    key = "+".join(reasons)
    SRC[key] = " ".join(SRC[r] for r in reasons)
    return key
CONV_OC = "Carrera, \"Elements bàsics de llengua occitana\" (2010), p. 12 (Papers/Languages/Romance/Occitan/gencat2010_elements_basics_p12_numerals.png), Lo Congrès Wikigram, \"3. N. Numéraux\" rev. 7364 (Papers/Languages/Romance/Occitan/wikigram_gascon_numeraux_oldid7364.txt) and fr.wiktionary (Papers/Languages/Romance/Occitan/wiktionary_fr_occitan_numerals.json)"
SRC.update({
 "oc_joiner": "The rest after a hundred or after a scale word: Carrera, Wikigram and Omniglot print no \"e\" there (Lamuela p. 42, Alpine, prints \"cent e un\" and \"mila e un\", which the writer does not use); ovos-number-parser writes \"e\" (\"mila e trenta sèt\", \"milions e un\") although its own JOINER_ON_THOUSANDS and JOINER_ON_HUNDREDS are False. SILVER: no saved source prints a rest after a hundred or a scale word without it.",
 "oc_feminine": CONV_OC + ": Carrera \"1 un, una\", \"2 dos, doas\"; Wikigram \"duas cents devant un nom féminin\", \"Dus mila reste aussi invariable devant un nom féminin\", \"setanta ua mila liuras\"; fr.wiktionary \"vint e dos, vint e doas\", \"trenta dos, trenta doas\". ovos-number-parser keeps the masculine in some places.",
 "oc_short": "numtag/lexicon/oc.json, the setting scale: Occitan counts in the long scale only (\"miliard\" 10^9, \"bilion\" 10^12), so a call for the short scale reads the long one.",
 "oc_range": "numtag/lexicon/oc.json, the oc writer: a number goes up to 999999999999999999, below the scale noun that the lexicon lacks (\"trilion\"); past it spell raises ValueError.",
 "oc_no_ordinal": "numtag/lexicon/oc.json, the oc writer: the ordinal form covers 1 to 999999999999999999; the Principis gramaticals (IEA 2019, p. 37) print no ordinal of 0, so spell raises ValueError there and past the maximum.",
 "oc_ordinal_negative": "numtag/lexicon/oc.json, the oc writer: \"mens\" and the ordinal. SILVER: no saved source prints a negative ordinal; ovos-number-parser writes \"mens\" and its own ordinal (as for the positive number, see oc_ordinal).",
 "oc_ordinal_scale": "Institut d'Estudis Aranesi, \"Gramatica occitana: principis gramaticals de l'occitan\" (2019; Papers/Languages/Romance/Occitan/ordinals-fractions/ieaa2019_gramatica_occitana_principis.pdf), [36], p. 37: \"milionen\", \"-en, -ena\". SILVER: the list stops at \"milionen\"; numtag puts \"-en\" on \"miliard\" and \"bilion\" as on \"milion\" (\"miliarden\", \"bilionen\"), and writes a negative ordinal as \"mens\" and the ordinal; ovos-number-parser counts 10^9 as \"mila milionen\".",
 "oc_ordinal": "Institut d'Estudis Aranesi, \"Gramatica occitana: principis gramaticals de l'occitan\" (2019; Papers/Languages/Romance/Occitan/ordinals-fractions/ieaa2019_gramatica_occitana_principis.pdf), [36], p. 37: \"primièr\", \"segond | dosen\", \"tèrç | tresen\", \"quart | quatren\", \"quint | cinquen\", \"oiten | ochen\", \"vinten, vint-e-unen, vint-e-dosen, etc.\", \"trenten, trenta unen, trenta dosen, etc.\", \"oitanten\", \"centen, cent-unen, etc.\", \"dos centen, etc.\", \"milen, dos milen, etc.\", \"milionen\": \"segond\" and the \"-en\" word of 3 to 5 are the first spelling (Carrera, Elements bàsics, p. 12: \"amb l'excepció de primièr i de segond, amb el sufix -en\"); only the last word of a compound is an ordinal, after the cardinal (\"cent-unen\", \"dos centen\"). ovos-number-parser writes \"centen onzen\" for 111 and drops the hundreds of 207 (\"seten\"). SILVER: the compounds that the list does not print.",
 "oc_fraction": "Institut d'Estudis Aranesi, \"Gramatica occitana: principis gramaticals de l'occitan\" (2019), [39], p. 38: \"Conven de restablir los ordinals nòstres: mitat, tèrç, quart, cinquen, seisen, seten, etc., per expremir 1,1/2, 1/3, 1/4, 1/5, 1/6, 1/7, etc.\": the ordinal names the part, and \"mitat\" is 1/2. SILVER: the plurals, which no source prints.",
})
OC_FEM = {"una": "un", "doas": "dos"}
def oc_tokens(text):
    """The tokens with the hyphen, joiner and gender choices of the two writers removed."""
    return [OC_FEM.get(t, t) for t in text.replace("-", " ").split() if t != "e"]
OC_ORDINALS = {w + a for a in ("", "a") for w in (
    "unen dosen tresen quatren cinquen seisen seten oiten ochen noven desen onzen dotzen tretzen catorzen quinzen setzen "
    "vinten trenten quaranten cinquanten seissanten setanten oitanten nonanten centen milen milionen").split()} | {
    "primièr", "primièra", "segond", "segonda", "tèrç", "quart", "quint"}
OC_CARDINALS = set("un dos tres quatre cinc sièis sèt uèch nòu dètz onze dotze tretze catòrze quinze setze e vint trenta "
                   "quaranta cinquanta seissanta setanta ochanta nonanta cent cents mila milion milions".split())
OC_SCALE_WORDS = {w + a for a in ("", "a") for w in ("miliarden", "bilionen")} | {"miliard", "miliards", "bilion", "bilions"}
def category_oc(row, got):
    kw = row.get("kw", {})
    out, mine = str(row.get("out", row.get("err"))), str(got.get("out", got.get("err")))
    if row["fn"] == "number" and isinstance(row["arg"], float) and row["arg"] == int(row["arg"]): return "whole_float"
    if row["fn"] == "fraction" and row["arg"].split("/")[1].lstrip("-") == "0":
        return "zero_denominator" if got == {"err": "ValueError"} else None
    if got == {"err": "ValueError"}:
        if row["fn"] == "ordinal" or kw.get("ordinals"): return "oc_no_ordinal"
        return "oc_range"
    if row["fn"] == "ordinal" or kw.get("ordinals"):
        negative = mine.startswith("mens ")
        words = re.split(r"[ -]", mine.removeprefix("mens "))
        if words[-1] in OC_ORDINALS and all(w in OC_CARDINALS for w in words[:-1]):
            return "oc_ordinal_negative" if negative else "oc_ordinal"
        known = OC_ORDINALS | OC_CARDINALS | OC_SCALE_WORDS
        return "oc_ordinal_scale" if abs(int(row["arg"])) >= 10 ** 9 and all(w in known for w in words) else None
    if row["fn"] == "fraction":
        return "oc_fraction" if re.fullmatch(r"mitat|mièg|mièges|tèrç|tèrces|quarts?|\w+ens?", re.split(r"[ -]", mine)[-1]) else None
    if kw.get("scientific"): return "scientific"
    if kw.get("scale") == "short" and re.search(r"(miliards|bilions)", out) and "virgula" not in out: return "oc_short"
    if oc_tokens(out) != oc_tokens(mine): return None
    reasons = []
    if out.replace("-e-", " e ").split().count("e") != mine.replace("-e-", " e ").split().count("e"): reasons.append("oc_joiner")
    if kw.get("gender") == "feminine" and any(t in ("una", "doas") for t in mine.split()): reasons.append("oc_feminine")
    if kw.get("digits") == "number": reasons.insert(0, "digits_number")
    if not reasons: return None
    key = "+".join(sorted(set(reasons)))
    SRC[key] = " ".join(SRC[r] for r in sorted(set(reasons)))
    return key
MWL_LESSON = "Amadeu Ferreira, \"Ls numarales\", lesson of the curso de lhéngua i cultura mirandesa de l SAL (2008), sendim.net/gramatica/numarales (Papers/Languages/Iberian/Mirandese/sendim_gramatica/numarales.md)"
MWL_ADENDA = "M. B. Ferreira, \"Resposta a uma recensão crítica\", Revista de Filoloxía Asturiana 3-4 (2003), printed page 341: \"foi criada uma Adenda que eliminava o acento circunflexo dos ditongos iê e uô\""
CONV_MWL = "Convenção Ortográfica da Língua Mirandesa (1999), \"Numerais\" (Papers/Languages/Iberian/Mirandese/convencao_ortografica_lingua_mirandesa_1999.pdf, PDF page 55, read from the page image)"
SRC.update({
 "mwl_forms": CONV_MWL + ": \"12 - Doze\", \"16 - Dezasseis\", \"17 - Dezassiête\", \"18 - Dezuito\", \"19 - Dezanuôbe\", \"28 - Bint' uito\"; " + MWL_ADENDA + "; ovos-number-parser writes the forms of Omniglot, \"Numbers in Mirandese\" (\"duoze\", \"zasseis\", \"zassiete\", \"zuio\", \"zanuobe\", \"bint'i uito\"), which the Convenção does not print.",
 "mwl_hundreds": CONV_MWL + ": \"200 - Duziêntos\", \"300 - Treziêntos\", \"400 - Quatro ciêntos\", \"500 - Cinco ciêntos / Quenhiêntos\", \"900 - Nuôbe ciêntos\"; " + MWL_ADENDA + ". " + MWL_LESSON + ", I.1.ii: the hundreds in two words \"solo se úsan quando se quier andicar un númaro cierto an cientos, mas yá nun se úsan se metir tamien dezenas i ounidades\": \"seis cientos [600]\", \"seicientos i trinta i siete [637]\"; I.1.iv: \"dous milhones uitecientos mil\"; I.2.ii: \"duzientos/duzientas, trezientos/trezientas\". So a hundred before tens, units, \"mil\" or a scale noun is one word; ovos-number-parser writes two words there, and \"dous cientos\" and \"trés cientos\".",
 "mwl_joiner": "ovos-number-parser tests/test_mwl_periphrastic_hundreds.py, whose docstring reads \"Source: reviewed by a native central-dialect Mirandese speaker (2025-10-12)\": \"dous milhones i quinhentos\" has \"i\" between the scale noun and its rest; ovos-number-parser writes no \"i\" there. SILVER for a rest that is no round hundred.",
 "mwl_mil_joiner": MWL_LESSON + ", I.1.iv: \"mil i duzientos, porque nun hai ounidades a seguir als cientos\"; ovos-number-parser writes no \"i\" between \"mil\" and a round hundred (tests/test_mwl_periphrastic_hundreds.py: \"mil cinco cientos\").",
 "mwl_feminine": CONV_MWL + ": \"1 -Un, Ũa\", \"2 - Dous, Dues\", \"21 - Bint'i un, Bint'i ũa\"; numtag/lexicon/mwl.json, the writer block: the feminine \"ũa\", \"dues\" and the hundreds in \"-ientas\" (\"duzientas\", \"trezientas\", \"quatrocientas\" to \"nuobecientas\") agree with the count before \"mil\" (" + MWL_LESSON + ", I.2.ii: the hundreds \"barían an género\"; SILVER: no saved source writes the feminine before \"mil\"); ovos-number-parser keeps the masculine in some places.",
 "mwl_short": "numtag/lexicon/mwl.json, the setting scale: ovos-number-parser tests/test_number_parser_mwl.py (no review note, a lead): \"mil milhones\" is 10^9 and \"un bilion\" 10^12, so Mirandese counts in the long scale only and a call for the short scale reads the long one.",
 "mwl_range": "numtag/lexicon/mwl.json, the mwl writer: a number goes up to 999999999999999999, below the scale noun that the lexicon lacks (\"trilion\"); past it spell raises ValueError.",
 "mwl_no_ordinal": "numtag/lexicon/mwl.json, the mwl writer: the ordinal form goes from 1 to 10, and outside it spell raises ValueError. " + MWL_LESSON + ", II.1: \"Ls numarales ourdinales son mui pouco ousados an mirandés [...], a nun ser ls purmeiros dieç númaros. Tratando-se dun númaro ourdinal mais grande do que dieç son ousados ls numarales cardinales cula mesma funcion\".",
 "mwl_ordinal_forms": MWL_LESSON + ", II.1: \"purmeiro / prumeiro / primeiro\"; II.1.iv: \"purmeiro, purmeira, purmeiros, purmeiras\"; Convenção Ortográfica da Língua Mirandesa (1999), example \"Acude a la purmeira fila\". ovos-number-parser writes \"purmerio\", \"purmeria\" of Omniglot, \"Numbers in Mirandese\", which no printed grammar gives.",
 "mwl_abos": MWL_LESSON + ", II.1: past ten ordinals are \"mui pouco ousados\" and the cardinal usually stands in their place (II.1.i); II.1.ii gives the popular -eno forms and IV.i prints \"onzena parte\" and \"bintena parte\"; mwl.wikipedia \"Netuno (planeta)\": \"solamente un zenuobe abos a de Júpiter\". So the writer spells a part over more than 10 as the cardinal and \"abos\". ovos-number-parser writes the Latinate ordinal (\"bigésimos\", \"centésimo\") or the bare cardinal (\"un dieç mil\").",
 "mwl_negative": "numtag docs/lexicon-format.md, Fractions: \"A negative fraction starts with the minus word\", as a negative cardinal (\"menos dieç\"), and a numerator of one takes the singular part word (" + MWL_LESSON + ", IV: \"ua quarta parte\", \"trés quartas partes\"). ovos-number-parser writes \"menos un meios\" and \"un menos dous\".",
})
MWL_FORMS = {"duoze": "doze", "zasseis": "dezasseis", "zassiete": "dezassiete", "zuio": "dezuito", "zuia": "dezuito",
             "zanuobe": "dezanuobe"}
MWL_HUNDREDS = {"cientas": "cientos", "duzientos": "dous cientos", "trezientos": "trés cientos",
                "duzientas": "dous cientos", "trezientas": "trés cientos",
                **{f"{word}{end}": f"{count} cientos" for word, count in
                   (("quatrocient", "quatro"), ("quenhient", "cinco"), ("seicient", "seis"), ("sietecient", "siete"),
                    ("uitecient", "uito"), ("nuobecient", "nuobe")) for end in ("os", "as")}}
MWL_SCALE = {"milhon", "milhones", "bilion", "biliones"}
def mwl_canon(tokens, hundreds=True):
    """The tokens with the spelling, hundred, gender and joiner choices of the two writers removed."""
    out = []
    for i, t in enumerate(tokens):
        if t == "i" and i and tokens[i - 1] in MWL_SCALE | {"mil"}: continue
        t = {"ũa": "un", "ua": "un", "dues": "dous", "bint'": "bint'i"}.get(MWL_FORMS.get(t, t), MWL_FORMS.get(t, t))
        out += (MWL_HUNDREDS.get(t, t) if hundreds else t).split()
    return out
def mwl_fraction(num, den, mine):
    """The category of a fraction row where numtag writes "menos" first, or the cardinal and "abos" over more than 10."""
    def say(n): return spell(str(n), "mwl")[0].text
    reasons, negative, num, den = [], (num < 0) != (den < 0) and num != 0, abs(num), abs(den)
    if negative:
        if not mine.startswith("menos "): return None
        reasons.append("mwl_negative")
        mine = mine[len("menos "):]
    if den > 10:
        if mine != f"{say(num)} {say(den)} abos": return None
        reasons.append("mwl_abos")
    elif mine != spell(f"{num}/{den}", "mwl")[0].text:
        return None
    if not reasons: return None
    key = "+".join(sorted(reasons))
    SRC[key] = " ".join(SRC[r] for r in sorted(reasons))
    return key
def category_mwl(row, got):
    kw = row.get("kw", {})
    out, mine = str(row.get("out", row.get("err"))), str(got.get("out", got.get("err")))
    if row["fn"] == "number" and isinstance(row["arg"], float) and row["arg"] == int(row["arg"]): return "whole_float"
    if row["fn"] == "fraction" and row["arg"].split("/")[1].lstrip("-") == "0":
        return "zero_denominator" if got == {"err": "ValueError"} else None
    if got == {"err": "ValueError"}:
        if row["fn"] == "ordinal" or kw.get("ordinals"): return "mwl_no_ordinal"
        return "mwl_range"
    if kw.get("scientific"): return "scientific"
    if (row["fn"] == "ordinal" or kw.get("ordinals")) and {out, mine} in ({"purmerio", "purmeiro"}, {"purmeria", "purmeira"}):
        return "mwl_ordinal_forms"
    if row["fn"] == "fraction":
        return mwl_fraction(*map(int, row["arg"].split("/")), mine)
    if kw.get("scale") == "short" and re.search(r"(bilion|biliones|trilion|triliones)", out) and "bírgula" not in out: return "mwl_short"
    a, b = out.split(), mine.split()
    if mwl_canon(a) != mwl_canon(b): return None
    reasons = []
    if any(t in MWL_FORMS for t in a) or "bint'" in b: reasons.append("mwl_forms")
    if mwl_canon(a, False) != mwl_canon(b, False): reasons.append("mwl_hundreds")
    if any(t == "i" and j and b[j - 1] in MWL_SCALE for j, t in enumerate(b)): reasons.append("mwl_joiner")
    if re.search(r"\bmil i (\S+ )?(cien|\S*[cz]ient[oa]s)\b", mine): reasons.append("mwl_mil_joiner")
    if kw.get("gender") == "feminine" and any(t in ("ũa", "ua", "dues") or t.endswith("ientas") for t in b): reasons.append("mwl_feminine")
    if kw.get("digits") == "number": reasons.insert(0, "digits_number")
    if not reasons: return None
    key = "+".join(sorted(set(reasons)))
    SRC[key] = " ".join(SRC[r] for r in sorted(set(reasons)))
    return key
ALLA_GRAM = "Academia de la Llingua Asturiana, Gramática de la llingua asturiana, 3.ª edición, 2001 (Papers/Languages/Iberian/Asturian/alla_gramatica_llingua_asturiana_3ed_2001.pdf)"
TR_CLDR = "CLDR RBNF tr (unicode-rbnf 2.4.0, Papers/Languages/Turkic/Turkish/cldr_rbnf_tr_unicode-rbnf-2.4.0.xml)"
TR_TDK = "TDK, Yazım Kuralları, \"Sayıların Yazılışı\" (Papers/Languages/Turkic/Turkish/tdk_sayilarin_yazilisi.html), rule 9: \"15’inci, 56’ncı, XX’nci\""
SRC.update({
 "tr_ordinal_zero": TR_CLDR + ", %spellout-ordinal: \"0: sıfırıncı;\", \"-x: eksi →→;\"; ovos-number-parser raises ValueError for an ordinal of 0 or of a negative number, and reads the ordinal of 0 in `number` with ordinals as an empty text.",
 "tr_ordinal_bare": TR_TDK + "; the saved TDK headwords (\"birinci\", \"onuncu\", \"yirminci\") end in the ordinal suffix; " + TR_CLDR + ", %spellout-ordinal: \"200: ←%spellout-numbering← yüz→%%uncu2→;\", \"1000: bin→%%inci→;\". SILVER: no saved source prints the ordinal of a hundred or a thousand as words. ovos-number-parser writes the bare cardinal (\"iki yüz\") for the ordinal of a count of hundreds.",
 "tr_ordinal_scale": TR_CLDR + ", %spellout-ordinal: \"1000000: ←%spellout-numbering← milyon→%%uncu→;\", \"1000000000: ←%spellout-numbering← milyar→%%inci2→;\": a count stands before the scale word, also the count one (\"bir milyonuncu\"). SILVER: no saved source prints the ordinal of a scale word as words. ovos-number-parser writes \"milyonuncu\" without the count, and raises KeyError for a count above one.",
 "tr_range": "numtag/lexicon/tr.json, the tr writer: a number goes up to 999999999999999999, below \"kentilyon\", for which CLDR RBNF tr has no rule (\"1000000000000000000: =#,##0=;\" falls back to digits); past it spell raises ValueError.",
 "tr_fraction_improper": "TDK Güncel Türkçe Sözlük (Papers/Languages/Turkic/Turkish/tdk_kesir.json), kesir sense 1: \"Bir birimin bölündüğü eşit parçalardan birini veya birkaçını anlatan sayı\" (a count of parts, so \"beşte dokuz\" is nine of five parts). SILVER: no saved source prints an improper fraction as words; ovos-number-parser writes the whole and the rest (\"bir ve beşte dört\", \"iki ikinci\"), which no saved source shows.",
 "tr_fraction_quarter": "TDK Güncel Türkçe Sözlük (Papers/Languages/Turkic/Turkish/tdk_çeyrek.json), çeyrek sense 1: \"Dörtte bir\". The writer gives \"dörtte bir\" first, the pattern of TDK kesir (\"üçte bir\"), and \"çeyrek\" as the variant; ovos-number-parser writes \"çeyrek\" first.",
 "tr_fraction_locative": "TDK Güncel Türkçe Sözlük (Papers/Languages/Turkic/Turkish/tdk_kesir.json), kesir sense 1, example: \"Yarım, üçte bir, yüzde üç birer kesirdir.\" (the denominator in the locative, then the count, also for 100). SILVER: no saved source prints the locative of another denominator above 20 or a numerator of zero; the writer applies the pattern, where ovos-number-parser writes the count and the ordinal (\"bir yüzüncü\", \"sıfır beşinci\") or the two cardinals (\"bir iki yüz\").",
 "tr_fraction_range": "ovos-number-parser numbers_tr.py raises KeyError for a denominator of 10^8 or 1001000000; numtag writes the locative of the denominator (SILVER, as tr_fraction_locative).",
})
def category_tr(row, got):
    kw = row.get("kw", {})
    out, mine = str(row.get("out", row.get("err"))), str(got.get("out", got.get("err")))
    if row["fn"] == "number" and isinstance(row["arg"], float) and row["arg"] == int(row["arg"]): return "whole_float"
    if row["fn"] == "fraction":
        top, bottom = (int(t) for t in str(row["arg"]).split("/"))
        if bottom == 0: return "zero_denominator" if got == {"err": "ValueError"} else None
        if "err" in got: return None
        if abs(top) >= abs(bottom): return "tr_fraction_improper"
        if out == "çeyrek": return "tr_fraction_quarter"
        return "tr_fraction_range" if out == "KeyError" else "tr_fraction_locative"
    if kw.get("scientific"): return "scientific"
    ordinal = row["fn"] == "ordinal" or kw.get("ordinals")
    if got == {"err": "ValueError"} and ordinal: return "tr_range"
    if kw.get("digits") == "number": return "digits_number"
    if not ordinal: return None
    if row["arg"] in (0, "0") or str(row["arg"]).startswith("-"): return "tr_ordinal_zero"
    cardinal = " ".join(t.text for t in spell(str(row["arg"]), "tr")).split()
    words = mine.split()
    if words[:-1] != cardinal[:-1] or not words[-1].startswith(cardinal[-1][:3]): return None
    if cardinal[-1] in ("milyon", "milyar", "trilyon", "katrilyon"):
        return "tr_ordinal_scale" if out == "KeyError" or out.split()[-1] == words[-1] else None
    return "tr_ordinal_bare" if out == " ".join(cardinal) else None
ALLA_AST = "Academia de la Llingua Asturiana, Normes ortográfiques, 8.ª edición (Papers/Languages/Iberian/Asturian/Normes-Ortografiques-8a-edicion-FINAL-3.pdf), 2.7.1 (p. 80)"
SRC.update({
 "ast_cientu": ALLA_AST + ", 2.7.1.3: \"cientu un, cientu venti\"; 2.7.1.1 lists \"cien ~ cientu\"; ovos-number-parser writes \"ciento\" before a rest.",
 "ast_joiner": ALLA_AST + ", 2.7.1.3: \"cientu un, cientu venti, mil doscientes, mil novecientos noventa y ocho\" write no \"y\" after a hundred or after mil, and 2.7.1.2 puts \"y\" only between a ten and a unit; ovos-number-parser writes \"mil y un\" and \"trescientos y cuarenta\".",
 "ast_feminine": ALLA_AST + ", 2.7.1.1: \"un ~ unu (una)\" and \"doscientos -es\" give the feminine of one and of the hundreds only (\"mil doscientes\", 2.7.1.3); ovos-number-parser changes the last vowel of other words (\"cera\", \"das\", \"doscientas\").",
 "ast_feminine_one": ALLA_GRAM + ", p. 129: \"Mentanto que la unidá un una estrema xéneru, cuando s'amiesta a una decena yá non, de manera que s'emplega siempre la mesma forma pa masculín y pa femenín. Exemplos: ventiún homes, ventiún muyeres, … trenta y un gües, trenta y un vaques\"; p. 129 \"241 pesetes doscientes cuarenta y un pesetes\"; ovos-number-parser writes \"una\" after a ten or a hundred (\"trenta y una\", \"ciento una\").",
 "ast_neuter": ALLA_AST + ", 2.7.1.1 lists no neuter numeral, so a call for the neuter reads the bare number; ovos-number-parser changes the last vowel of some words (\"tros\").",
 "ast_decimal": ALLA_GRAM + ", p. 241, 4.5.2 a): \"Úsase na espresión de númberos decimales: dos con siete, cuatro con cinco.\" ovos-number-parser writes \"punto\" (and the lexicon lead \"coma\"); each decimal digit is read on its own (SILVER).",
 "ast_short": "numtag/lexicon/ast.json, the setting scale: Asturian counts in the long scale only (en.wiktionary, Asturian \"billón\": \"trillion; 10^12\"), so a call for the short scale reads the long one.",
 "ast_range": "numtag/lexicon/ast.json, the ast writer: a number goes up to 999999999999999999, below the scale noun that the lexicon lacks (\"trillón\"); past it spell raises ValueError.",
 "ast_no_ordinal": ALLA_GRAM + ", pp. 130-131, prints no ordinal of 0, so spell raises ValueError outside it.",
 "ast_ordinal": ALLA_GRAM + ", p. 130, 3.2: \"11 decimoprimeru -a -o, oncenu -a -o\" … \"19 decimonovenu -a -o\", \"20 ventésimu -a -o, ventenu\", \"21 ventésimu primeru, ventenu primeru\", \"30 trentésimu, trentenu\"; p. 131 \"100 centésimu -a -o, centenu -a -o\": the first printed word is the first spelling and the word after the comma is the second; 11 to 19 are one word; \"-a -o\" give the feminine and the neuter of each word. ovos-number-parser writes \"décimu primeru\", \"ventenu\" first, and the masculine for the neuter. SILVER: 101 to 199 and the feminine and neuter of a compound.",
 "ast_fraction": ALLA_GRAM + ", p. 135, 5.2: \"mediu o metá ~ metada 2\", \"terciu o tercera parte 3\" … \"décimu o décima parte 10\", \"onceavu u onceava parte 11\", \"ventiavu\", \"ventidosavu\", \"trentavu\", \"cuarentavu\", \"centavu\", \"milavu\", \"millonavu\"; p. 136 \"un terciu, un cuartu, un doceavu\", \"dos quintos\", \"tres doceavos\": a denominator past ten is one word in \"-avu\", plural \"-avos\". ovos-number-parser writes the cardinal (\"un venti\") or \"avos\" as a second word (\"dos trece avos\"). SILVER: the -avu words that the Gramática does not print.",
})
AST_TENS = {"trenta", "cuarenta", "cincuenta", "sesenta", "setenta", "ochenta", "noventa"}
AST_TENS |= {w[:-1] + "u" for w in AST_TENS}
def ast_swapped(m, t):
    """True when the two words differ only in the vowel that ends the word (before a plural s)."""
    tail = (lambda w: (w[:-2], w[-2], w[-1]) if w.endswith("s") else (w[:-1], w[-1], ""))
    (hm, vm, sm), (ht, vt, st) = tail(m), tail(t)
    return hm == ht and sm == st and vm != vt and vm in "aeou" and vt in "aeou"
def ast_tokens(onp, ours, gender):
    """The reasons that turn the ovos-number-parser tokens into ours, or None when a token has no reason."""
    reasons = []
    kept = [t for i, t in enumerate(onp) if not (t == "y" and i and onp[i - 1] not in AST_TENS)]
    if len(kept) != len(onp): reasons.append("ast_joiner")
    if len(kept) != len(ours): return None
    for t, m in zip(kept, ours):
        if t == m: continue
        if t == "ciento" and m == "cientu": r = "ast_cientu"
        elif gender == "feminine" and (m == "una" or m.endswith("ientes")) or gender == "feminine" and ast_swapped(m, t): r = "ast_feminine"
        elif gender == "feminine" and m == "un" and t == "una" or gender == "feminine" and m == "ventiún" and t == "ventiuna": r = "ast_feminine_one"
        elif gender == "neutral" and ast_swapped(m, t): r = "ast_neuter"
        else: return None
        reasons.append(r)
    return reasons
AST_ORDINAL_STEMS = {w[:-1] for w in (
    "primeru segundu terceru cuartu quintu sestu séptimu octavu novenu décimu decimoprimeru decimosegundu decimoterceru "
    "decimocuartu decimoquintu decimosestu decimoséptimu decimoctavu decimonovenu ventésimu trentésimu cuarentenu "
    "cincuentenu sesentenu setentenu ochentenu noventenu centésimu").split()}
AST_SECOND_STEMS = {w[:-1] for w in "nonu decenu oncenu docenu trecenu catorcenu quincenu ventenu trentenu centenu".split()}
AST_POWER_COUNTS = {"dos", "tres", "diez", "venti", "cien"}
SRC.update({
 "ast_ordinal_accent": ALLA_GRAM + ", p. 130, 3.2: \"20 ventésimu\", \"30 trentésimu\", p. 131 \"100 centésimu\" write the accent of the stressed syllable of \"-ésimu\". SILVER: \"doscientésimu\" to \"novecientésimu\" follow it; ovos-number-parser writes \"doscientesimu\".",
 "ast_ordinal_power": ALLA_GRAM + ", pp. 130-131, 3.2: \"2.000 dosmilésimu -a -o\", \"3.000 tresmilésimu -a -o\", \"10.000 diezmilésimu -a -o\", \"20.000 ventimilésimu -a -o\", \"100.000 cienmilésimu -a -o\", \"2.000.000 dosmillonésimu -a -o\", \"3.000.000 tresmillonésimu -a -o\" are one word; ovos-number-parser writes the count and the scale ordinal apart.",
 "ast_ordinal_negative": "numtag/lexicon/ast.json, the ast writer: \"menos\" and the ordinal. SILVER: no saved source prints a negative ordinal; ovos-number-parser also writes \"menos\" and its own ordinal.",
})
def ast_ordinal_reasons(onp, ours, gender):
    """The reasons that turn the ovos-number-parser ordinal tokens into ours, or None when a token has no reason.
    The trailing ordinal words of the printed table are the tail; the tail is "ast_ordinal" when the words differ."""
    reasons = []
    if onp[:1] == ["menos"] and ours[:1] == ["menos"]:
        onp, ours = onp[1:], ours[1:]
        reasons.append("ast_ordinal_negative")
    def split(tokens):
        n = len(tokens)
        while n and tokens[n - 1][:-1] in AST_ORDINAL_STEMS | AST_SECOND_STEMS: n -= 1
        return tokens[:n], tokens[n:]
    (head_onp, tail_onp), (head_ours, tail_ours) = split(onp), split(ours)
    if tail_onp != tail_ours: reasons.append("ast_ordinal")
    merged = []
    for i, t in enumerate(head_onp):
        if i and merged[-1] in AST_POWER_COUNTS and unicodedata.normalize("NFD", t).startswith("mil") and any(ast_swapped(o, merged[-1] + t) or o == merged[-1] + t for o in head_ours):
            merged[-1] += t
            if "ast_ordinal_power" not in reasons: reasons.append("ast_ordinal_power")
        else:
            merged.append(t)
    head_onp = merged
    kept = [t for i, t in enumerate(head_onp) if not (t == "y" and i and head_onp[i - 1] not in AST_TENS)]
    if len(kept) != len(head_ours): return None
    for t, m in zip(kept, head_ours):
        if t == m: continue
        if t == "ciento" and m == "cientu": r = "ast_cientu"
        else:
            bare = lambda w: "".join(c for c in unicodedata.normalize("NFD", w) if unicodedata.category(c) != "Mn")
            if bare(t) == t and bare(m) != m: reasons.append("ast_ordinal_accent")
            if bare(m) == bare(t): continue
            if gender == "neutral" and ast_swapped(bare(m), bare(t)): r = "ast_neuter"
            elif gender == "feminine" and ast_swapped(bare(m), bare(t)): r = "ast_feminine"
            else: return None
        reasons.append(r)
    return reasons
AST_FRACTION = r"(medi|terci|cuart|quint|sest|séptim|octav|noven|décim|\w+av)(u|os)"
def category_ast(row, got):
    kw = row.get("kw", {})
    out, mine = str(row.get("out", row.get("err"))), str(got.get("out", got.get("err")))
    if row["fn"] == "number" and isinstance(row["arg"], float) and row["arg"] == int(row["arg"]): return "whole_float"
    if row["fn"] == "fraction" and row["arg"].split("/")[1].lstrip("-") == "0":
        return "zero_denominator" if got == {"err": "ValueError"} else None
    if got == {"err": "ValueError"}:
        if row["fn"] == "ordinal" or kw.get("ordinals"): return "ast_no_ordinal"
        return "ast_range"
    if row["fn"] == "ordinal" or kw.get("ordinals"):
        if all(w[:-1] in AST_ORDINAL_STEMS for w in mine.split()): return "ast_ordinal"
        found = ast_ordinal_reasons(out.split(), mine.split(), kw.get("gender"))
        if found is None:
            return "ast_short" if kw.get("scale") == "short" else None
        key = "+".join(sorted(set(found)))
        SRC[key] = " ".join(SRC[r] for r in sorted(set(found)))
        return key
    if row["fn"] == "fraction":
        return "ast_fraction" if re.fullmatch(AST_FRACTION, mine.split()[-1]) else None
    head_onp, _, tail_onp = out.partition(" punto ")
    head_mine, _, tail_mine = mine.partition(" con ")
    reasons = ["ast_decimal"] if " punto " in out else []
    found = ast_tokens(head_onp.split(), head_mine.split(), kw.get("gender"))
    if found is None:
        return "ast_short" if kw.get("scale") == "short" else None
    reasons += found
    if kw.get("scientific"): reasons.insert(0, "scientific")
    if not reasons: return None
    key = "+".join(sorted(set(reasons)))
    SRC[key] = " ".join(SRC[r] for r in sorted(set(reasons)))
    return key
AZ_SAY = "az.wikipedia, \"Say (qrammatika)\" (Papers/Languages/Turkic/az_wikipedia_say_dilcilik_miqdar_saylari.html)"
AZ_SILVER = "SILVER: no saved source prints this number; CLDR 48 RBNF az %spellout-cardinal, ICU 78 rendering"
SRC.update({
 "az_words": AZ_SAY + ": \"Mürəkkəb saylar ... on iki, otuz üç, yüz iyirmi beşinci\"; \"Bitişik yazılan mürəkkəb say yoxdur.\": the words of a number stand apart, with no comma between the groups; ovos-number-parser writes a comma after each group (\"min, bir\").",
 "az_decimal": AZ_SAY + ": \"iki tam onda beş (2,5)\" prints the word \"tam\" between the whole part and the rest; ovos-number-parser writes \"nöqtə\".",
 "az_fraction": AZ_SAY + ": \"Kəsr sayları müəyyən miqdar sayları və -da² şəkilçisinin köməyi ilə yaranır. Məsələn: beşdə üç (3/5)\": the denominator takes the locative, then the count; ovos-number-parser writes the count and the ordinal (\"sıfır iyirminci\").",
 "az_milyard": "numtag/lexicon/az.json, the az writer: " + AZ_SILVER + " of 1000000000: \"bir milyard\", of 2000000000: \"iki milyard\"; ovos-number-parser writes \"min milyon\" and has no \"milyard\".",
 "az_scale_count": "numtag/lexicon/az.json, the az writer: " + AZ_SILVER + " of 1000000: \"bir milyon\", of 1000000000: \"bir milyard\"; a scale word takes its count, also the count one (\"bir milyonuncu\", \"bir trilyonuncu\"); ovos-number-parser writes \"milyonuncu\", \"milyardıncı\" and \"trilyonuncu\" without the count.",
 "az_trilyon": "Wikibooks (Papers/Languages/Turkic/Azerbaijani/enwikibooks_azerbaijani_cardinal_numbers_1000plus.wikitext): \"|align=center|\'\'\'1,000,000,000,000\'\'\'\" with \"|align=center|\'\'\'trilyon\'\'\'\"; az.wikipedia, \"Trilyon\" (Papers/Languages/Turkic/Azerbaijani/azwiki_Trilyon.wikitext): \"Min milyarda bərabər ədəd (say).\": 10^12 is a thousand milyard, so it is \"trilyon\"; ovos-number-parser writes \"milyard\" for 10^12 when the call asks for the long scale, and the az lexicon has the short scale only.",
 "az_katrilyon": "Wikibooks (Papers/Languages/Turkic/Azerbaijani/enwikibooks_azerbaijani_cardinal_numbers_1000plus.wikitext): \"|align=center|\'\'\'1,000,000,000,000,000\'\'\'\" with \"|align=center|\'\'\'katrilyon\'\'\'\"; the writer uses that word for 10^15; no saved source prints \"kvadrilyon\", the word of ovos-number-parser.",
 "az_range": "numtag/lexicon/az.json, the az writer: a number goes up to 10^18 - 1, because no saved source names a word for 10^18, and outside it raises ValueError; ovos-number-parser raises NotImplementedError for these ordinals.",
})
def az_milyard(text):
    """ovos-number-parser counts 10^9 as "min milyon"; the writer reads it "milyard" (the count of millions up to its first scale word)."""
    words = text.split()
    for i, word in enumerate(words):
        if word in ("milyon", "milyonuncu") and "min" in words[:i]:
            j = words.index("min")
            if j == i - 1: words[j:i + 1] = ["milyard" if word == "milyon" else "milyardıncı"]
            else: words[j] = "milyard"
            return " ".join(words)
    return text
def category_az(row, got):
    kw = row.get("kw", {})
    out, mine = str(row.get("out", row.get("err"))), str(got.get("out", got.get("err")))
    if row["fn"] == "fraction":
        if row["arg"].split("/")[1].lstrip("-") == "0": return "zero_denominator" if got == {"err": "ValueError"} else None
        return "az_fraction"
    if out == "NotImplementedError" and got == {"err": "ValueError"}: return "az_range"
    reasons, flat = [], out
    if "," in flat: reasons.append("az_words"); flat = flat.replace(",", "")
    if " nöqtə " in flat: reasons.append("az_decimal"); flat = flat.replace(" nöqtə ", " tam ")
    if kw.get("digits") == "number" and " tam " in flat:
        reasons.append("digits_number"); flat, mine = flat.split(" tam ")[0], mine.split(" tam ")[0]
    moved = az_milyard(flat)
    if moved != flat: reasons.append("az_milyard"); flat = moved
    if kw.get("scale") == "long" and isinstance(row["arg"], int) and abs(row["arg"]) >= 10 ** 12 and "milyard" in flat:
        reasons.append("az_trilyon"); flat = flat.replace("milyardıncı", "trilyonuncu").replace("milyard", "trilyon")
    if "kvadrilyon" in flat: reasons.append("az_katrilyon"); flat = flat.replace("kvadrilyon", "katrilyon")
    if re.match(r"(mənfi )?milyard\b", flat): flat = re.sub(r"^(mənfi )?milyard", r"\1bir milyard", flat)
    elif re.match(r"(mənfi )?(milyon|milyard|trilyon|katrilyon)\w*", flat) and row["fn"] == "ordinal":
        reasons.append("az_scale_count"); flat = re.sub(r"^(mənfi )?(milyon|milyard|trilyon|katrilyon)", r"\1bir \2", flat)
    if flat != mine or not reasons: return None
    key = "+".join(sorted(set(reasons)))
    SRC[key] = " ".join(SRC[r] for r in sorted(set(reasons)))
    return key
SL_WP = "sl.wikipedia, «N (število)» (Papers/Languages/Slavic/Slovene/numerals/sl-wikipedia-number-articles.txt)"
SL_WIKT = "Wiktionary (en), Slovene sections (Papers/Languages/Slavic/Slovene/numerals/wikt-sl-<word>.wikitext)"
SL_FRAN = "Fran (SSKJ², Slovenski pravopis) (Papers/Languages/Slavic/Slovene/numerals/fran-<word>.txt)"
SRC.update({
 "sl_dva": SL_WP + ": \"2 (dvá)\", \"3 (trí)\", \"4 (štíri)\"; " + SL_WIKT.replace("<word>", "dva") + ": \"When counting or reciting numbers, the feminine form dvé is formally used.\"; the default of numtag is the masculine counting form \"dva\", and ovos-number-parser counts with the feminine \"dve\".",
 "sl_tri": SL_WIKT.replace("<word>", "trije") + ": \"When counting or reciting numbers, the feminine form trí is normally used.\"; " + SL_WP + ": \"101 (stó êna)\", \"121 (stó ênaindvájset)\": the last word of a number is the counting form, so \"sto tri\"; ovos-number-parser writes the agreeing form \"trije\".",
 "sl_eno": SL_WIKT.replace("<word>", "en") + ": the form of the neuter singular is \"éno\"; numtag writes \"eno\" for gender \"neuter\", and ovos-number-parser writes \"ena\" for every gender.",
 "sl_en": SL_FRAN.replace("<word>", "milijon") + ": \"milijon\" is masculine, \"dva milijona in pol\"; its count is masculine too, so a count that ends in 1 is \"en\" (\"sto en milijon\"); ovos-number-parser writes the counting form \"ena\". SILVER: no saved text prints a count above 1 that ends in 1 before \"milijon\".",
 "sl_stiri": SL_FRAN.replace("<word>", "milijon") + ": \"milijoni umirajo od lakote\" (the nominative plural \"milijoni\"); the count of a masculine plural noun is \"trije\", \"štirje\"; ovos-number-parser writes \"štiri milijoni\". SILVER: no saved text prints \"štirje milijoni\"; CLDR RBNF sl writes \"štiri milijoni\" for 4000000.",
 "sl_scale_names": "numtag/lexicon/sl.json, the scale setting: Slovene counts in the long scale (CLDR RBNF sl \"1000000000: [milijarda >>|ena milijarda];\", \"1000000000000: [bilijon >>|en bilijon];\"; " + SL_FRAN.replace("<word>", "bilijon") + ": \"bilijón -a m ( ọ̑ ) milijon milijonov\"), so 10^9 is \"milijarda\" and 10^12 is \"bilijon\". ovos-number-parser names an ordinal, and a number of the short scale, with the short scale: \"bilijon\" is 10^9 and \"trilijon\" is 10^12. The words of numtag read back to the value of the row.",
 "sl_ordinal_one": SL_FRAN.replace("<word>", "milijonti") + ": \"milijónti -a -o štev. ( ọ̑ ) ki v zapovrstju ustreza številu milijon\" has no count \"ena\"; ovos-number-parser writes \"enamilijonti\".",
 "sl_ordinal_ti": SL_FRAN.replace("<word>", "petstoti") + ": \"pétstoti -a -o vrstil. štev.\"; ovos-number-parser leaves the cardinal \"petsto\" at the end of the ordinal \"tisočpetsto\".",
 "sl_ordinals_flag": SL_FRAN.replace("<word>", "prvi") + ": \"pŕvi -a -o štev. ( ȓ ) 1. ki v zapovrstju ustreza številu ena\"; the call asks for ordinals, and ovos-number-parser ignores the flag for sl and writes the cardinal.",
 "sl_decimal_fraction": "Fran (SSKJ²), «stotinka» (knowledge/wiki/audits/numtag/follow-up-prs/sources/sl/fran-stotinka.txt): \"mat. ena cela, pet stotink 1,05\": the decimals read as a fraction of a power of ten; ovos-number-parser reads each decimal digit (\"ena cela nič pet\").",
 "sl_decimal_digits": "numtag/lexicon/sl.json, the decimal block: the digit reading of numtag writes the whole part in the form of the call (\"dva\" for the masculine counting default) and the fixed word \"cela\"; ovos-number-parser agrees the whole word (\"celi\", \"cele\", \"celih\") and writes the feminine whole part. SILVER: no saved text prints a digit reading.",
 "sl_fraction_part": "Fran (SSKJ²), «stotinka» (knowledge/wiki/audits/numtag/follow-up-prs/sources/sl/fran-stotinka.txt): \"ena cela, pet stotink\"; the lexicon entries of «četrtina», «petina» and «polovica» (SSKJ²): the part is a feminine noun, \"-ina\" after 1, the dual \"-ini\" after 2, \"-ine\" after 3 and 4 and \"-in\" after 5, so \"dve tretjini\", \"tri četrtine\", \"pet šestin\"; ovos-number-parser writes the ordinal of the denominator (\"osem četrti\").",
 "sl_fraction_improper": "numtag/lexicon/sl.json, the fraction block: numtag reads a fraction over 1 as a count of its parts (\"devet četrtin\"), as for a fraction below 1; ovos-number-parser reads it as a whole number and a fraction (\"dve in ena četrtina\"). SILVER: no saved text prints either form.",
 "sl_fraction_denominator": "numtag/lexicon/sl.json, the fraction block: the denominators 2 to 10, 100 and 1000 have cited words, with the lexicon entries of «polovica» to «desetina», «stotina» and «tisočina» (SSKJ²); 11 to 99 have SILVER words (\"enajstina\", \"enaindvajsetina\"); every denominator from 101 up, except 1000, raises, since no saved text prints a part of a larger denominator.",
})
SRC.update({
 "sl_trije": SL_WIKT.replace("<word>", "trije") + ": \"trȋje\" is the masculine nominative; the count of a masculine plural noun is \"trije\" (\"trije milijoni\"); ovos-number-parser writes \"tri milijoni\". SILVER: no saved text prints \"trije milijoni\".",
 "sl_ordinal_gender": SL_FRAN.replace("<word>", "prvi") + ": \"pŕvi -a -o štev.\", \"trétji -a -e štev.\", \"tísoči -a -e štev.\": the ordinal ends in -i (masculine), -a (feminine) and -o or -e (neuter); ovos-number-parser writes the masculine word for every gender.",
 "sl_ordinal_zero": SL_FRAN.replace("<word>", "ničti") + ": \"níčti -a -o prid. ( ȋ ) publ. nanašajoč se na število nič\"; ovos-number-parser returns the empty string for the ordinal of 0.",
 "sl_ordinal_minus": "CLDR RBNF sl (knowledge/wiki/audits/numtag/issue-fixes/review-batch-195-213-evidence/sources/sl/cldr-sl.xml), %spellout-ordinal-masculine: \"-x: minus >>;\": the minus word stands apart from the number; ovos-number-parser joins them (\"minusprvi\").",
})
SL_PAIRS = {("dve", "dva"): "sl_dva", ("trije", "tri"): "sl_tri", ("tri", "trije"): "sl_trije", ("ena", "eno"): "sl_eno",
            ("ena", "en"): "sl_en", ("štiri", "štirje"): "sl_stiri"}
SL_SHORT = re.compile(r"(?:bilijon|trilijon|kvadrilijon|kvintilijon|seksilijon)")
def sl_reads(row, mine, kind="CARDINAL"):
    """Whether tag_numbers reads the words of numtag as the value of the row."""
    if row["fn"] == "ordinal" or row.get("kw", {}).get("ordinals"): kind = "ORDINAL"
    mentions = tag_numbers(mine, "sl")
    if [(m.text, m.kind.name) for m in mentions] != [(mine, kind)]: return False
    if kind == "FRACTION": return Fraction(mentions[0].value) == Fraction(row["arg"].replace("/-", "/").replace("-", "")) * (-1 if row["arg"].count("-") == 1 else 1)
    return kind == "DECIMAL" or mentions[0].value == gw.digit_string(row["arg"])
def sl_ordinal(row, out, mine):
    """The reasons that explain the ordinal of ovos-number-parser, or None."""
    reasons = []
    if row.get("kw", {}).get("gender") in ("feminine", "neutral"):
        mine = spell(gw.digit_string(row["arg"]), "sl", form=SpokenForm.ORDINAL)[0].text
        reasons.append("sl_ordinal_gender")
    if out == "": out = "ničti"; reasons.append("sl_ordinal_zero")
    if out.startswith("minus") and not out.startswith("minus "): out = "minus " + out[5:]; reasons.append("sl_ordinal_minus")
    if "trije" in out: out = out.replace("trije", "tri"); reasons.append("sl_tri")
    if out.endswith("sto") and mine.endswith("stoti"): out += "ti"; reasons.append("sl_ordinal_ti")
    if re.match(r"(minus )?enamilijonti$", out): out = out.replace("enamilijonti", "milijonti"); reasons.append("sl_ordinal_one")
    return (reasons, out == mine)
def category_sl(row, got):
    kw = row.get("kw", {})
    out, mine = row.get("out"), got.get("out")
    if row["fn"] == "fraction":
        top, bottom = (part.lstrip("-") for part in row["arg"].split("/"))
        if bottom == "0": return None
        if got == {"err": "ValueError"} and out is not None: return "sl_fraction_denominator"
        if mine is None: return None
        if " in " in out and int(top) > int(bottom): return "sl_fraction_improper"
        return "sl_fraction_part" if out.split()[:-1] == mine.split()[:-1] else None
    if out is None or mine is None: return None
    if kw.get("ordinals"): return "sl_ordinals_flag" if sl_reads(row, mine) else None
    value = row["arg"]
    if isinstance(value, float) and value != int(value) and " cel" in mine:
        if kw.get("digits") in ("digit", "number"): return "sl_decimal_digits" if sl_reads(row, mine, "DECIMAL") else None
        return "sl_decimal_fraction" if out.split(" cel")[0] == mine.split(" cel")[0] and sl_reads(row, mine, "DECIMAL") else None
    reasons = []
    if isinstance(value, float) and value == int(value): reasons.append("whole_float"); row = dict(row, arg=int(value))
    if SL_SHORT.search(out) and abs(int(row["arg"])) >= 10 ** 9: return "sl_scale_names" if sl_reads(row, mine) else None
    if row["fn"] == "ordinal":
        more, same = sl_ordinal(row, out, mine)
        reasons += more
        if not same: return None
    else:
        A, B = out.split(), mine.split()
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
            if tag == "equal": continue
            op = (" ".join(A[i1:i2]), " ".join(B[j1:j2]))
            if op not in SL_PAIRS: return None
            reasons.append(SL_PAIRS[op])
    if not reasons: return None
    key = "+".join(sorted(set(reasons)))
    SRC[key] = " ".join(SRC[r] for r in sorted(set(reasons)))
    return key
UK_CLDR = "CLDR RBNF uk (common/rbnf/uk.xml, unicode-org/cldr c0b65ae; scripts/cldr/uk.xml)"
UK_PAPERS = "Papers/Languages/Slavic/Ukrainian/numerals/"
SRC.update({
 "uk_apostrophe": "numtag/lexicon/uk.json, the word_apostrophe setting: Український правопис (2019), § 7 \"Апостроф\" writes the apostrophe in \"п’ять\"; the page writes U+2019, CLDR writes U+02BC, and texts also use U+0027: all three are the same letter. numtag writes U+02BC, the letter of " + UK_CLDR + ", and ovos-number-parser writes U+0027.",
 "uk_long_scale": "numtag/lexicon/uk.json, the writer block: numtag writes the short scale only and ignores scale=\"long\". Кравчук, Янченко, «Математика 5» (2022), p. 31 (Papers/Languages/Slavic/Ukrainian/numerals/scale/kravchuk_yanchenko2022_matematyka5.pdf): «1 000 000 000 000 — один трильйон;», «1 000 000 000 000 000 — один квадрильйон;»; СУМ-20, «більйон» (slovnykme_sum20_bilion.html): «Те саме, що мільярд.»; ovos-number-parser with scale=\"long\" writes «більйон» for 10^12 and «більярд» for 10^15.",
 "uk_scale_agree": UK_CLDR + ", %spellout-cardinal-masculine \"1000000: <%spellout-cardinal-masculine< $(cardinal,one{мільйон}few{мільйони}other{мільйонів})$[ >>];\" (the same for мільярд and трильйон): the scale word takes the plural category of its count, so \"два мільйони\", \"пʼять мільйонів\", \"двадцять один мільйон\"; Wiktionary (en), Ukrainian, «мільйон» (" + UK_PAPERS + "wikt-en-uk-milyon.txt): \"мільйо́н\", \"мільйо́ни\", \"мільйо́нів\"; ovos-number-parser writes another form of the scale word after the count (\"два мільйона\", \"три мільйонів\").",
 "uk_one_count": UK_CLDR + ", %spellout-cardinal-masculine \"1000: <%spellout-cardinal-feminine< $(cardinal,one{тисяча}few{тисячі}other{тисяч})$[ >>];\" and \"1000000: <%spellout-cardinal-masculine< …\": a scale word has a count even when the count is 1, so 1000 is \"одна тисяча\" and 10^6 is \"один мільйон\"; ovos-number-parser writes the bare scale word for the count 1.",
 "uk_ordinal_prefix": UK_CLDR + ", %%prefixconjoined \"2: дво;\", \"800: вісьмисот[>>];\" and the genitive stem \"вісьми\" for 8: a count joined to a scale word of an ordinal is \"двотисячний\", \"вісьмитисячний\", \"вісьмимільйонний\"; ovos-number-parser joins \"двох\", \"восьми\" or \"восьмисот\" in their place.",
 "uk_decimal_word": "numtag/lexicon/uk.json, the decimal block: the word of a digit-by-digit reading is «кома» (CLDR RBNF uk of unicode-rbnf 2.5.1, %spellout-cardinal-masculine \"x.x: ←← кома →→;\"); ovos-number-parser writes «крапка». SILVER: the reader does not read «кома» after a number.",
 "uk_decimal_fraction": UK_CLDR + ", %spellout-cardinal-masculine \"x.x: <%spellout-cardinal-feminine< $(cardinal,one{ціла}other{цілих})$ >%%fractions-feminine>;\": the whole part is a feminine cardinal and the decimals are a fraction of a power of ten (\"одна ціла пʼять десятих\"); ovos-number-parser reads each decimal digit after «крапка».",
 "uk_fraction_part": UK_CLDR + ", %%fractions-feminine \"10: <%spellout-cardinal-feminine< $(cardinal,one{десята}other{десятих})$;\": the count is a feminine cardinal and the part is a feminine ordinal, in the nominative singular after a count of the plural category one and in the genitive plural after any other (\"одна третя\", \"дві третіх\"); numtag applies the pattern to every denominator that has a word. SILVER: no saved text prints \"дві третіх\". ovos-number-parser writes the count in the masculine or the part in another form.",
 "uk_fraction_improper": "numtag/lexicon/uk.json, the fraction block: numtag reads a fraction over 1 as a count of its parts (\"три других\"), as for a fraction below 1; ovos-number-parser reads it as a whole number and a fraction (\"одна з половиною\"). SILVER: no saved text prints either form.",
 "uk_ordinal_zero": UK_CLDR + ", %spellout-ordinal-masculine \"0: нульовий;\", -feminine \"0: нульова;\", -neuter \"0: нульове;\"; ovos-number-parser raises ValueError for the ordinal of 0.",
 "uk_ordinal_negative": UK_CLDR + ", %spellout-ordinal-masculine \"-x: мінус >>;\": the minus word stands apart from the ordinal (\"мінус перший\"); ovos-number-parser raises ValueError for a negative ordinal.",
 "uk_ordinals_zero_empty": UK_CLDR + ", %spellout-ordinal-masculine \"0: нульовий;\": the call asks for ordinals, and numtag writes \"нульовий\"; ovos-number-parser returns the empty string for the ordinal of 0.",
 "uk_scientific": "numtag/lexicon/uk.json has no scientific block, so spell raises UnsupportedFormError, a ValueError, for scientific=True; ovos-number-parser reads the number as a mantissa and a power of ten (\"один на десять у ступені шість\").",
 "uk_above_maximum": UK_CLDR + ", %spellout-cardinal-masculine \"1000000000000000000: =#,##0=;\": the rules end below 10^18, and numtag raises ValueError for a whole number above 999999999999999999, in both forms (the writer names no scale word above «квадрильйон»); ovos-number-parser writes such a number with a larger scale word (\"квінтильйон\") or as a power of ten.",
 "uk_fraction_denominator": "numtag/lexicon/uk.json, the fraction block: a denominator has a word from 2 to 20, for 30, 40, 50, 60, 70 and 80, for 100 and, after a count of 1, for 1000 (SILVER from 11 to 99: no saved text prints «одинадцята» or «двадцятих»). The writer has no rule for any other denominator and raises UnsupportedFormError: the compound ones (21, 25, 99), 90, whose feminine ordinal «девʼяноста» is also a case form of the cardinal, and the larger ones (200, 1000 after a count other than 1, 10^6); ovos-number-parser writes a word for them (\"один мільйонний\").",
 "uk_zero_denominator": "numtag docs/values.md: \"A fraction with a zero denominator has no value\"; spell raises ValueError.",
})
UK_SCALE_WORD = re.compile(r"(тисяч|мільйон|мільярд|більйон|трильйон|більярд|квадрильйон)(а|і|и|ів)?")
UK_ONE = ("один", "одна")
def uk_reads(row, mine, kind):
    """Whether tag_numbers reads the words of numtag as the value of the row."""
    mentions = tag_numbers(mine, "uk")
    return [(m.text, m.kind.name) for m in mentions] == [(mine, kind)] and (kind in ("FRACTION", "DECIMAL") or mentions[0].value == gw.digit_string(row["arg"]))
def uk_key(reasons):
    key = "+".join(sorted(set(reasons)))
    SRC[key] = " ".join(SRC[r] for r in sorted(set(reasons)))
    return key
def category_uk(row, got):
    kw = row.get("kw", {})
    out, mine = row.get("out"), got.get("out")
    if row["fn"] in ("number", "ordinal") and got == {"err": "ValueError"} and out is not None:
        return "uk_scientific" if kw.get("scientific") else "uk_above_maximum" if abs(int(row["arg"])) >= 10 ** 18 else None
    if row["fn"] == "fraction":
        top, bottom = (part.lstrip("-") for part in row["arg"].split("/"))
        if bottom == "0": return "uk_zero_denominator" if got == {"err": "ValueError"} else None
        if got == {"err": "ValueError"} and out is not None:
            one = top[-1] == "1" and top[-2:] != "11"
            allowed = int(bottom) <= 20 or int(bottom) in (30, 40, 50, 60, 70, 80, 100) or int(bottom) == 1000 and one
            return None if allowed else "uk_fraction_denominator"
        if out is None or mine is None: return None
        reasons = []
        if "ʼ" in mine and "'" in out: reasons.append("uk_apostrophe"); out = out.replace("'", "ʼ")
        if int(top) > int(bottom) and " з " in out: reasons.append("uk_fraction_improper")
        elif out != mine: reasons.append("uk_fraction_part")
        return uk_key(reasons) if reasons else None
    if row["fn"] == "ordinal" and row.get("err") == "ValueError" and mine is not None:
        value = int(row["arg"])
        if value == 0: return "uk_ordinal_zero"
        return "uk_ordinal_negative" if value < 0 and uk_reads(row, mine, "ORDINAL") else None
    if out is None or mine is None: return None
    if kw.get("ordinals") and row["arg"] == 0 and out == "": return "uk_ordinals_zero_empty"
    reasons = []
    if "ʼ" in mine and "'" in out: reasons.append("uk_apostrophe"); out = out.replace("'", "ʼ")
    decimal = isinstance(row["arg"], float) and row["arg"] != int(row["arg"])
    if decimal and kw.get("digits") in ("digit", "number"):
        if " крапка" not in out or " кома" not in mine: return None
        (out, tail_out), (mine, tail_mine) = out.split(" крапка", 1), mine.split(" кома", 1)
        reasons.append("uk_decimal_word")
        if tail_out != tail_mine:
            if kw["digits"] != "number": return None
            reasons.append("digits_number")
    elif decimal and (" цілих" in mine or " ціла " in mine):
        if not uk_reads(row, got["out"], "DECIMAL"): return None
        return uk_key(reasons + ["uk_decimal_fraction"])
    A, B = out.split(), mine.split()
    sa = [i for i, w in enumerate(A) if UK_SCALE_WORD.fullmatch(w)]
    sb = [i for i, w in enumerate(B) if UK_SCALE_WORD.fullmatch(w)]
    if len(sa) != len(sb): return None
    for i, j in zip(sa, sb):
        if A[i] != B[j]:
            reasons.append("uk_long_scale" if A[i].startswith(("більйон", "більярд")) else "uk_scale_agree"); A[i] = B[j]
    if A != B:
        k = 0
        while k < len(B) - 1:
            if B[k] in UK_ONE and UK_SCALE_WORD.fullmatch(B[k + 1]) and (k == 0 or B[k - 1] == "мінус" or UK_SCALE_WORD.fullmatch(B[k - 1])):
                del B[k]; reasons.append("uk_one_count")
            else: k += 1
    if row["fn"] == "ordinal" and A != B:
        A = [re.sub(r"^(.*?)двох(?=тисяч|мільйон|мільярд|трильйон|квадрильйон)", r"\1дво", w) for w in A]
        A = [re.sub(r"^(.*?)восьми(?=тисяч|мільйон|мільярд|трильйон|квадрильйон)", r"\1вісьми", w) for w in A]
        A = [w.replace("восьмисот", "вісьмисот") for w in A]
        reasons.append("uk_ordinal_prefix")
    if A != B or not reasons: return None
    if reasons == ["uk_apostrophe"]: return "uk_apostrophe"
    return uk_key(reasons) if decimal or uk_reads(row, got["out"], "ORDINAL" if row["fn"] == "ordinal" else "CARDINAL") else None
BG_CLDR = "CLDR RBNF bg (common/rbnf/bg.xml, unicode-org/cldr c0b65ae; scripts/cldr/bg.xml)"
BG_PAPERS = "Papers/Languages/Slavic/Bulgarian/"
SRC.update({
 "bg_doublet": "ИБЕ БАН, Езикови справки, «Числителни имена», page 2 (" + BG_PAPERS + "ibl_ezikovi_spravki_chislitelni_p2.txt): \"Формите шестнайсет и шестнадесет са дублетни, т.е. и двата варианта са правилни. Официалният правописен речник препоръчва употребата на по-кратката форма: шестнайсет.\"; the same institute, page 1: \"посочва като препоръчителен по-краткия вариант шейсет\", and page 2: \"Правилно е четиресетте разбойници.\". numtag writes the short form first and the long form as a variant spelling; ovos-number-parser writes the long form (двадесет, четиридесет, шестдесет, -надесет).",
 "bg_masculine": "Wiktionary (en), Bulgarian, «един» (" + BG_PAPERS + "enwikt_bg_edin.txt): \"еди́н • (edín) m (feminine една́, neuter едно́)\"; numtag writes the masculine form of 1 or 2 for a call with gender=\"masculine\"; ovos-number-parser writes the neuter form after a scale word in some of these calls (\"хиляда и едно\").",
 "bg_feminine": "Wiktionary (en), Bulgarian, «един» (" + BG_PAPERS + "enwikt_bg_edin.txt): \"еди́н • (edín) m (feminine една́, neuter едно́)\"; ovos-number-parser writes another gender form of 1 or 2 for a call with gender=\"feminine\" or \"neutral\".",
 "bg_ordinal_gender": BG_CLDR + ", %spellout-ordinal-feminine \"1: първа;\" and %spellout-ordinal-neuter \"1: първо;\": the ordinal ends in -а, -о (-на, -но) for the feminine and the neuter; ovos-number-parser writes the masculine ordinal for gender=\"feminine\" and \"neutral\".",
 "bg_ordinal_written": "numtag/lexicon/bg.json, the writer block: numtag writes this ordinal (\"двустотен\": Wiktionary (en), Bulgarian, «двеста» (" + BG_PAPERS + "enwikt_bg_dvesta.txt): \"Ordinal: двусто́тен\"; \"хиляден\", \"милионен\": «хиляда», «милион»: \"Ordinal: хи́ляден\", \"Ordinal: милио́нен\"), and the reader reads the words back as the same ordinal; ovos-number-parser raises ValueError.",
 "bg_decimal": BG_CLDR + ", %spellout-cardinal-neuter \"x.x: << цяло и >>;\": the whole part in the neuter, then \"цяло и\"; P. Kancheva, «Числително име», Medical University Sofia, 2016 (https://deos.mu-sofia.bg/sector_bulgarian_programs/materiali/grammar/7%20numerale.pdf): \"1.25 - едно цяло и двадесет и пет\"; numtag reads the decimals as one number, or one word for each digit with digits=\"digit\" (SILVER: a word for each digit, and the zero words); ovos-number-parser writes \"запетая\" and one word for each decimal digit it keeps.",
 "bg_half": "Wiktionary (en), Bulgarian, «два» (" + BG_PAPERS + "enwikt_bg_dva.txt): \"Fractional: полови́на (polovína), една́ вто́ра (edná vtóra)\": both are words for 1/2; numtag writes \"една втора\" and ovos-number-parser writes \"половина\".",
 "bg_fraction_part": "bg.wikipedia, «Числително име» (" + BG_PAPERS + "bgwiki_chislitelno_ime.txt): \"(например 5/8, чете се пет осми)\"; Wiktionary (en), Bulgarian, «хиляда» (" + BG_PAPERS + "enwikt_bg_hilyada.txt): \"Fractional: една́ хи́лядна\": the count is a feminine cardinal and the part is the feminine ordinal after 1 and the plural ordinal after any other count; ovos-number-parser writes a neuter count or a masculine part (\"едно стотен\").",
 "bg_quarter": "numtag/lexicon/bg.json, the fraction block: the part of 4 is the feminine ordinal \"четвърта\" (bg.wikipedia, «Числително име» (" + BG_PAPERS + "bgwiki_chislitelno_ime.txt): the second word of a fraction \"е редно и означава знаменателя\"); ovos-number-parser writes the noun \"четвърт\", which the reader also reads.",
 "bg_fraction_improper": "numtag/lexicon/bg.json, the fraction block: numtag reads a fraction over 1 as a count of its parts (\"седем трети\"), as a fraction below 1; ovos-number-parser writes a whole part, \"и\" and the rest (\"две и една трета\"). SILVER: no saved text prints either form.",
 "bg_fraction_denominator": "numtag/lexicon/bg.json, the fraction block: a denominator has a word from 2 to 20, for 30, 40, 50, 60, 70, 80, 90, for 100 and for 1000, the parts that the reader reads. The writer has no rule for any other denominator and raises UnsupportedFormError, a ValueError: a compound part from 21 to 99 (\"една двайсет и първа\") reads as a count and an ordinal, a part of 10^6 reads as an ordinal, and a part from 101 to 999 has no reader entry; ovos-number-parser writes a word for it.",
 "bg_fraction_no_readback": "numtag/lexicon/bg.json, the fraction block: numtag writes the count 0 or a count that ends in \"и една\" before the part in the short doublet (\"нула двайсети\", \"хиляда и една трийсети\"), and ovos-number-parser writes the long doublet, with the neuter \"едно\" after \"хиляда и\" (\"нула двадесети\", \"хиляда и едно тридесети\"). The spelling with the count 0 reads back, and the one with \"и една\" does not (issue #756).",
 "bg_fraction_halves": "numtag/lexicon/bg.json, the fraction block: the plural part of 2 (\"три втори\") has no saved source and no reader entry, so the writer raises UnsupportedFormError, a ValueError, for a count other than 1 over 2; ovos-number-parser writes a whole part and \"половина\" (\"една и половина\") or the plural part (\"две втори\").",
 "bg_round_hundred": "CLDR RBNF bg (common/rbnf/bg.xml, unicode-org/cldr c0b65ae; scripts/cldr/bg.xml), %%spellout-cardinal-masculine-and \"100: =%spellout-cardinal-masculine=;\": no \"и\" stands before a round hundred after a scale word (\"хиляда сто\", \"две хиляди петстотин\"); ovos-number-parser writes \"и\" before it (\"хиляда и сто\"). SILVER: no other saved text prints a round hundred after a scale word.",
 "bg_scientific": "numtag/lexicon/bg.json has no scientific block, so spell raises UnsupportedFormError, a ValueError, for scientific=True; ovos-number-parser reads the number as a mantissa and a power of ten (\"едно по десет на степен шест\").",
 "bg_above_maximum": "numtag/lexicon/bg.json, the writer block: the last scale word is «квадрилион» (10^15), so spell raises ValueError for a whole number above 999999999999999999; ovos-number-parser writes such a number as a power of ten (\"едно по десет на степен осемнадесет\").",
 "bg_ordinal_zero": "numtag/lexicon/bg.json, the ordinal form starts at 1: " + BG_CLDR + " writes the cardinal \"нула\" for the ordinal 0 and no saved source gives an ordinal of 0; spell raises ValueError.",
})
BG_LONG = (("надесет", "найсет"), ("двадесет", "двайсет"), ("тридесет", "трийсет"), ("четиридесет", "четиресет"), ("шестдесет", "шейсет"))
BG_SCALE = re.compile(r"(хиляд|милион|милиард|трилион|квадрилион)\w*")
def bg_reads(row, mine, kind):
    mentions = tag_numbers(mine, "bg")
    if [(m.text, m.kind.name) for m in mentions] != [(mine, kind)]: return False
    if kind == "FRACTION": return Fraction(mentions[0].value) == Fraction(row["arg"].replace("/-", "/").replace("-", "")) * (-1 if row["arg"].count("-") == 1 else 1)
    return kind == "DECIMAL" or mentions[0].value == gw.digit_string(row["arg"])
def bg_key(reasons):
    key = "+".join(sorted(set(reasons)))
    SRC[key] = " ".join(SRC[r] for r in sorted(set(reasons)))
    return key
def bg_ord_gender(onp, mine):
    """Whether ``mine`` is the feminine or neuter form of the masculine ordinal ``onp``."""
    stem = onp[:-2] + "н" if onp.endswith("ен") else onp[:-1]
    return mine in (stem + "а", stem + "о")
def category_bg(row, got):
    kw = row.get("kw", {})
    out, mine = row.get("out"), got.get("out")
    if kw.get("scientific") and got == {"err": "ValueError"}: return "bg_scientific" if " по десет на степен " in out else None
    if row["fn"] in ("number", "ordinal") and got == {"err": "ValueError"} and out is not None:
        value = int(row["arg"])
        if abs(value) >= 10 ** 18: return "bg_above_maximum" if " по десет на степен " in out else None
        if row["fn"] == "ordinal" and value == 0: return "bg_ordinal_zero"
        return None
    if row["fn"] == "fraction":
        top, bottom = (part.lstrip("-") for part in row["arg"].split("/"))
        if bottom == "0": return "zero_denominator" if got == {"err": "ValueError"} else None
        if got == {"err": "ValueError"} and out is not None:
            if int(bottom) in (*range(3, 21), *range(30, 100, 10), 100, 1000): return None
            return "bg_fraction_halves" if bottom == "2" and top != "1" else "bg_fraction_denominator"
        if out is None or mine is None: return None
        short = out
        for long, word in BG_LONG: short = short.replace(long, word)
        if short != out:
            if (top == "0" or top.endswith("001")) and not bg_reads(row, mine, "FRACTION"):
                return "bg_fraction_no_readback" if short == mine or short.split()[-2] == "едно" else None
            if not bg_reads(row, mine, "FRACTION"): return None
            if short == mine: return "bg_doublet"
            return bg_key(["bg_doublet", "bg_fraction_part"]) if short.split()[-2] in ("едно", "две") else None
        if bottom == "2" and top == "1" and "половина" in out and mine.endswith("една втора"): return "bg_half"
        if out == mine or not bg_reads(row, mine, "FRACTION"): return None
        if int(top) > int(bottom) and " и " in out: return "bg_fraction_improper"
        if out.endswith(" четвърт") and mine.endswith(" четвърта"): return "bg_quarter"
        return "bg_fraction_part" if out.split()[-2] in ("едно", "две") or out.endswith("ен") else None
    if row["fn"] == "ordinal" and row.get("err") == "ValueError" and mine is not None:
        return "bg_ordinal_written" if bg_reads(row, mine, "ORDINAL") else None
    if out is None or mine is None: return None
    reasons = []
    decimal = isinstance(row["arg"], float) and row["arg"] != int(row["arg"]) and kw.get("places") != 0
    if decimal:
        return "bg_decimal" if " запетая " in out and " цяло и " in mine and bg_reads(row, mine, "DECIMAL") else None
    for long, short in BG_LONG:
        if long in out: out = out.replace(long, short); reasons.append("bg_doublet")
    A, B = out.split(), mine.split()
    for i in range(len(A) - 2, 0, -1):
        if A[i] == "и" and BG_SCALE.fullmatch(A[i - 1]) and re.fullmatch(r"(сто|двеста|триста|\w+стотин|\w*стот(ен|на|но))", A[i + 1]):
            del A[i]; reasons.append("bg_round_hundred")
    if len(A) != len(B): return None
    ordinal = row["fn"] == "ordinal" or kw.get("ordinals")
    for i, (a, b) in enumerate(zip(A, B)):
        if a == b: continue
        if not ordinal or i < len(A) - 1:
            if {a, b} <= {"един", "една", "едно", "два", "две"}:
                reasons.append("bg_feminine" if kw.get("gender") in ("feminine", "neutral") else "bg_masculine")
            else: return None
        elif kw.get("gender") in ("feminine", "neutral") and bg_ord_gender(a, b): reasons.append("bg_ordinal_gender")
        else: return None
    if not reasons: return None
    whole = isinstance(row["arg"], float)
    return bg_key(reasons) if whole or bg_reads(row, mine, "ORDINAL" if ordinal else "CARDINAL") else None
HR_CLDR = "CLDR RBNF hr (common/rbnf/hr.xml, unicode-org/cldr c0b65ae; scripts/cldr/hr.xml)"
HR_PAPERS = "Papers/Languages/Slavic/Serbo-Croatian/"
HR_SR = "Školski rječnik hrvatskoga jezika (IHJJ, rjecnik.hr), «{}» (" + HR_PAPERS + "ihjj_skolski_rjecnik_croatian_numeral_entries.txt)"
HR_HJP = "Hrvatski jezični portal, «{}» (" + HR_PAPERS + "hjp_croatian_numeral_entries.txt)"
SRC.update({
 "hr_sesto": HR_HJP.format("šeststo") + ": \"šȇststo br. (glavni)\"; " + HR_CLDR + ", %%cardinal-prefix-hundreds \"3: =%spellout-cardinal-masculine=;\": numtag writes \"šeststo\" for 600; ovos-number-parser writes \"šesto\", the headword of " + HR_SR.format("šesto") + " (\"šȇsto glav. br.\"), which is also the neuter ordinal of 6, so numtag does not write it.",
 "hr_gender": HR_HJP.format("dvije") + ": \"dvȉje ž br.\"; " + HR_CLDR + ", %spellout-cardinal-feminine \"1: jedna;\", \"2: dvije;\", %spellout-cardinal-neuter \"1: jedno;\": numtag writes the feminine or neuter form of 1 or 2 for a call with gender=\"feminine\" or \"neutral\"; ovos-number-parser writes the masculine form.",
 "hr_ordinal_gender": HR_SR.format("nulti") + ": \"ž. n ȕ ltā , s. n ȕ ltō\"; " + HR_HJP.format("drugi") + ": \"( drȕgā ž , drȕgo sr )\": the ordinal ends in -a and -o (-e for «treći») for the feminine and the neuter; ovos-number-parser writes the masculine ordinal for gender=\"feminine\" and \"neutral\". SILVER: the neuter «treće»; no saved table gives it.",
 "hr_ordinal_written": "numtag/lexicon/hr.json, the writer block: numtag writes this ordinal (" + HR_SR.format("tisućiti") + ": \"tȉsućitī prid.\"; " + HR_HJP.format("milijunti") + ": \"milìjūntī br. (redni)\"; SILVER: «milijarditi», «bilijunti» and «bilijarditi» follow «milijunti», and a count before a round scale ordinal is a separate word, \"pet milijunti\"), and the reader reads the words back as the same ordinal; ovos-number-parser raises NotImplementedError.",
 "hr_tisuci": HR_SR.format("tisućiti") + ": \"tȉsućitī prid.\", \"sin. ( tisući )\": numtag writes the headword «tisućiti»; ovos-number-parser writes the synonym «tisući».",
 "hr_ordinal_zero": HR_SR.format("nulti") + ": \"nȕltī red. br.\", \"1. koji je prije prvoga\": numtag writes \"nulti\", \"nulta\" or \"nulto\" for the ordinal 0; ovos-number-parser writes an empty string or raises ValueError.",
 "hr_tisucu": HR_SR.format("tisuću") + ": \"tȉsuću glav. br. broj koji se obilježuje s 1000\", \"za jedan manji od broja tisuću jedan\": numtag writes \"tisuću\" for 1000 with no count before it; ovos-number-parser writes \"tisuća\".",
 "hr_ordinal_negative": HR_CLDR + ", %spellout-ordinal-masculine \"-x: minus >>;\": numtag writes \"minus\" before the ordinal, and the reader reads the words back as the same negative ordinal; ovos-number-parser raises ValueError.",
 "hr_decimal": HR_CLDR + ", %spellout-cardinal-masculine \"x.x: << zarez >>;\": the whole part, \"zarez\", then the decimals; numtag reads the decimals as one number by default and with decimals=\"number\" (\"dva zarez dvadeset pet\"); ovos-number-parser reads one word for each decimal digit whatever `digits` says.",
 "hr_fraction_one": HR_SR.format("polovina") + ", HJP «trećina»: the part is a feminine noun; numtag writes the count before it, \"jedna trećina\", as before any other count; ovos-number-parser writes the bare noun \"trećina\". The reader reads both.",
 "hr_fraction_part": HR_HJP.format("trećina") + ": \"jednina N trećina G trećine\", \"množina N trećine G trećina\"; " + HR_HJP.format("stotinka") + ": \"množina N stotinke G stotinaka / stotinka / stotinki\"; " + HR_HJP.format("tisućinka") + ": \"tisućiti dio čega; tisùćina\": the part is a feminine noun («trećina», «stotinka», «tisućina»); numtag writes it after the count (\"devet trećina\"); ovos-number-parser writes the masculine ordinal (\"devet treći\"). SILVER: no saved text prints a fraction with a count other than 1.",
 "hr_fraction_improper": "numtag/lexicon/hr.json, the fraction block: numtag reads a fraction over 1 as a count of its parts (\"sedam četvrtina\"), as a fraction below 1; ovos-number-parser writes a whole part, \"i\" and the rest (\"jedan i tri četvrtine\"). SILVER: no saved text prints either form.",
 "hr_fraction_big_numerator": "numtag/lexicon/hr.json, the fraction block: numtag writes the count as a feminine cardinal before the part (\"tisuću jedna tridesetina\"); the reader reads a numerator of 1000 or more as a cardinal and a fraction (issue #885, a strict xfail in tests/test_writer.py). ovos-number-parser writes the numerator with the ordinal as the denominator (\"tisuću jedan trideseti\").",
 "hr_fraction_denominator": "numtag/lexicon/hr.json, the fraction block: a denominator has a word from 2 to 20, for 30 to 90, for 100, for 1000 and for 1000000 (the stem of the ordinal and \"-ina\", Matas Ivanković 2020 pp. 863-864), the parts that the reader reads. The writer has no rule for any other denominator and raises UnsupportedFormError, a ValueError; ovos-number-parser writes a word for it (\"dvadesetina\", \"pedeseti\") or raises NotImplementedError.",
 "hr_fraction_zero": "numtag/lexicon/hr.json, the fraction block: numtag writes the count \"nula\" and the part noun in the genitive plural (\"nula petina\"), and the reader reads it as two mentions (numtag issue 748); ovos-number-parser writes \"nula\" and the masculine ordinal (\"nula peti\").",
 "hr_scientific": "numtag/lexicon/hr.json, the scientific block: the first spelling reads the exponent as the accusative of the feminine ordinal and ends with «potenciju» (HJP «milijun»: \"broj 10 na šestu potenciju\"); the second spelling, the variant kratko, is the cardinal exponent with no «potenciju» (SILVER: no saved text prints it), which is the form that ovos-number-parser writes (\"jedan puta deset na šest\").",
 "hr_above_maximum": "numtag/lexicon/hr.json, the writer block: the last scale word is «bilijarda» (10^15), so spell raises ValueError for a whole number above 999999999999999999; ovos-number-parser writes such a number with a scale word that the lexicon does not list (\"trilijun\") or as a power of ten, or raises NotImplementedError.",
})
HR_ORD_END = re.compile(r"(\w*?)(i)$")
def hr_reads(row, mine, kind):
    mentions = tag_numbers(mine, "hr")
    if kind == "FRACTION":
        value = Fraction(row["arg"].replace("/-", "/").replace("-", "")) * (-1 if row["arg"].count("-") == 1 else 1)
        kinds = ("FRACTION", "CARDINAL") if value.denominator == 1 else ("FRACTION",)
        return [m.text for m in mentions] == [mine] and mentions[0].kind.name in kinds and Fraction(mentions[0].value) == value
    if [(m.text, m.kind.name) for m in mentions] != [(mine, kind)]: return False
    if kind == "DECIMAL": return abs(Fraction(mentions[0].value) - Fraction(str(row["arg"]))) < Fraction(1, 10 ** row.get("kw", {}).get("places", 3))
    return mentions[0].value == gw.digit_string(row["arg"])
def hr_key(reasons):
    key = "+".join(sorted(set(reasons)))
    SRC[key] = " ".join(SRC[r] for r in sorted(set(reasons)))
    return key
def hr_ord_gender(a, b):
    """Whether ``b`` is the feminine or neuter form of the masculine ordinal ``a``."""
    return a.endswith("i") and b in (a[:-1] + "a", a[:-1] + ("e" if a.endswith("ći") else "o"))
def category_hr(row, got):
    kw = row.get("kw", {})
    out, mine = row.get("out"), got.get("out")
    if kw.get("scientific"): return "hr_scientific" if out in gw.spellings(row)[1:] else None
    if row["fn"] == "ordinal" and row.get("err") == "ValueError" and mine is not None:
        if row["arg"] == 0: return "hr_ordinal_zero" if mine in ("nulti", "nulta", "nulto") else None
        return "hr_ordinal_negative" if int(row["arg"]) < 0 and hr_reads(row, mine, "ORDINAL") else None
    if row["fn"] in ("number", "ordinal") and got == {"err": "ValueError"}:
        return "hr_above_maximum" if abs(int(row["arg"])) >= 10 ** 18 else None
    if row["fn"] == "fraction":
        top, bottom = (part.lstrip("-") for part in row["arg"].split("/"))
        if bottom == "0": return "zero_denominator" if got == {"err": "ValueError"} else None
        if got == {"err": "ValueError"}:
            return None if int(bottom) in (*range(2, 21), *range(30, 100, 10), 100, 1000, 10 ** 6) else "hr_fraction_denominator"
        if top == "0" and out is not None and mine is not None:
            return "hr_fraction_zero" if out.startswith("nula ") and mine.startswith("nula ") else None
        if out is None or mine is None: return None
        if not hr_reads(row, mine, "FRACTION"):
            return "hr_fraction_big_numerator" if int(top) >= 1000 else None
        if top == "1" and mine.replace("jedna ", "") == out: return "hr_fraction_one"
        if int(top) > int(bottom) and " i " in out: return "hr_fraction_improper"
        A, B = out.split(), mine.split()
        if len(A) != len(B) or not (A[-1].endswith("i") and B[-1].endswith(("a", "e"))): return None
        return "hr_fraction_part" if all(a == b or (a, b) in (("jedan", "jedna"), ("dva", "dvije")) for a, b in zip(A[:-1], B[:-1])) else None
    if row["fn"] == "ordinal" and row.get("err") == "NotImplementedError" and mine is not None:
        return "hr_ordinal_written" if hr_reads(row, mine, "ORDINAL") else None
    if out is None or mine is None: return None
    if kw.get("ordinals") and row["arg"] == 0: return "hr_ordinal_zero" if out == "" and mine == "nulti" else None
    decimal = "." in str(row["arg"]) and float(row["arg"]) != int(float(row["arg"])) and kw.get("places") != 0
    reasons = []
    A, B = out.split(), mine.split()
    if decimal and " zarez " in out:
        wa, _, da = out.partition(" zarez ")
        wb, _, db = mine.partition(" zarez ")
        if da == db or not hr_reads(row, mine, "DECIMAL"): return None
        reasons.append("hr_decimal")
        A, B = wa.split(), wb.split()
    if len(A) != len(B): return None
    ordinal = row["fn"] == "ordinal" or kw.get("ordinals")
    for i, (a, b) in enumerate(zip(A, B)):
        if a == b: continue
        if (a, b) == ("šesto", "šeststo"): reasons.append("hr_sesto")
        elif (a, b) == ("tisuća", "tisuću") and (i == 0 or B[i - 1] == "minus"): reasons.append("hr_tisucu")
        elif ordinal and i == len(A) - 1 and (a, b) == ("tisući", "tisućiti"): reasons.append("hr_tisuci")
        elif ordinal and i == len(A) - 1 and kw.get("gender") in ("feminine", "neutral") and a == "tisući" and hr_ord_gender("tisućiti", b):
            reasons += ["hr_tisuci", "hr_ordinal_gender"]
        elif ordinal and i == len(A) - 1 and kw.get("gender") in ("feminine", "neutral") and hr_ord_gender(a, b): reasons.append("hr_ordinal_gender")
        elif kw.get("gender") in ("feminine", "neutral") and (a, b) in (("jedan", "jedna"), ("jedan", "jedno"), ("dva", "dvije")): reasons.append("hr_gender")
        else: return None
    if not reasons: return None
    if decimal: return hr_key(reasons)
    whole = isinstance(row["arg"], float)
    return hr_key(reasons) if whole or hr_reads(row, mine, "ORDINAL" if ordinal else "CARDINAL") else None
SK_CLDR = "CLDR RBNF sk (common/rbnf/sk.xml, unicode-org/cldr c0b65ae; scripts/cldr/sk.xml)"
SK_PSP = "Pravidlá slovenského pravopisu (JÚĽŠ SAV, 3rd ed., 2000; Papers/Languages/Slavic/psp2000_pravidla_slovenskeho_pravopisu.pdf)"
SK_MSJ = "Dvonč et al., Morfológia slovenského jazyka (1966), p. {} (Papers/Languages/Slavic/dvonc_et_al1966_morfologia_slovenskeho_jazyka_lq.pdf)"
SK_SRAM = "Šrámeková, Kultúra slova 57(5), 2023, p. {} (Papers/Languages/Slavic/sramekova2023_dvojsty_dvesty_kultura_slova_57_5.pdf)"
SK_SCALES = ("milión", "miliarda", "bilión", "biliarda")
SRC.update({
 "sk_gender": SK_CLDR + ", %spellout-cardinal-feminine \"1: jedna;\", \"2: dve;\", %spellout-cardinal-neuter \"1: jedno;\", \"2: dve;\": for a call with gender=\"feminine\" or \"neutral\" numtag writes the feminine or neuter form of the last 1 or 2 («jedna», «jedno», «dve», also at the end of a compound: \"osemstoštyridsaťjedna\"); ovos-number-parser writes the masculine form.",
 "sk_miliarda": SK_CLDR + ", %spellout-cardinal-masculine \"1000000000: <%spellout-cardinal-feminine< $(cardinal,one{miliarda}few{miliardy}other{miliárd})$[ >>];\"; " + SK_PSP + ": \"tri miliardy\": the count of «miliarda» and «biliarda» is feminine, so numtag writes «jedna» and «dve» before them; ovos-number-parser writes «jeden» and «dva».",
 "sk_one_scale": SK_MSJ.format(329) + ": \"V spojeniach jeden milión, dva/tri/štyri milióny číslovka milión sa skloňuje\"; " + SK_CLDR + ", %spellout-cardinal-masculine \"1000000: <%spellout-cardinal-masculine< $(cardinal,one{milión}few{milióny}other{miliónov})$[ >>];\": numtag writes the count «jeden» or «jedna» before a scale word of one million or more with the count 1; ovos-number-parser writes the bare scale word.",
 "sk_ordinal_gender": SK_MSJ.format(342) + ": the ordinals take \"príponou -ý, -á, -é\"; " + SK_CLDR + ", %spellout-ordinal-feminine \"3: tretia;\", %spellout-ordinal-neuter \"3: tretie;\"; " + SK_MSJ.format(226) + ": \"5. radové číslovky: tretí, tisíci;\", \"Pádové prípony sa v rámci vzoru cudzí skracujú podľa rytmického zákona\", \"rýdza — rýdzu — rýdze\": «tisíca», «tisíce». For a call with gender=\"feminine\" or \"neutral\" numtag writes the feminine or neuter form of every ordinal word; ovos-number-parser writes the masculine form.",
 "sk_decimal": SK_CLDR + ", %spellout-cardinal-masculine \"x.x: << čiarka >>;\": numtag writes «čiarka» between the whole part and the decimals and reads the decimals as one number; ovos-number-parser writes «celá» in that place. The reader reads the words of numtag back as the same decimal.",
 "sk_ordinal_written": "numtag/lexicon/sk.json, the writer block: numtag writes this ordinal (" + SK_PSP + ": \"stoprvý, dvetisícdruhý\"; " + SK_SRAM.format(269) + ": \"dvojstý (kodifikované) – dvestý (nekodifikované)\", \"dvojtisíci (kodifikované) – dvetisíci (nekodifikované)\"; " + SK_SRAM.format(270) + ", on Ondrus 1969: \"trojstý, štvorstý, dvojtisíci, trojtisíci, štvortisíci\"; " + SK_MSJ.format(342) + ": \"1000. — tisíci\", \"Číslovky nultý, miliónty, miliardtý majú rozšírenú príponu -tý/-ty.\"; SILVER: «biliónty» follows «miliónty», and a count before a round scale ordinal is a separate word, \"dva miliónty\"), and the reader reads the words back as the same ordinal; ovos-number-parser raises NotImplementedError.",
 "sk_tisica": SK_MSJ.format(226) + ": \"5. radové číslovky: tretí, tisíci;\", \"Pádové prípony sa v rámci vzoru cudzí skracujú podľa rytmického zákona\", \"rýdzi — rýdzeho — rýdzemu — rýdzim — rýdza — rýdzu — rýdze\"; " + SK_MSJ.format(333) + ", on older and folk usage: \"tisíca čiastka\": numtag writes «tisíca» and «tisíce» for the feminine and neuter ordinal of a round thousand (other than «dvojtisíca», «trojtisíca», «štvortisíca» and their neuters, which the reader reads), and the reader does not read these words back as the ordinal: it reads them as a cardinal («tisíca», «päťtisíce») or as no number («tisíce») (numtag issue 757).",
 "sk_ordinal_raises": "ovos-number-parser raises NotImplementedError for this ordinal.",
 "sk_ordinal_minus": SK_CLDR + ", %spellout-ordinal-masculine \"-x: mínus >>;\": numtag writes «mínus» before the ordinal; ovos-number-parser raises ValueError.",
 "sk_ordinal_zero": SK_MSJ.format(342) + ": \"Číslovky nultý, miliónty, miliardtý majú rozšírenú príponu -tý/-ty.\": numtag writes «nultý», «nultá» or «nulté» for the ordinal 0; ovos-number-parser raises ValueError or writes an empty string.",
 "sk_ordinal_spelling": SK_PSP + ", Písanie čísloviek: \"V číslovkách od 21 vyššie píšeme oddelene od ostatnej časti jednotky\", \"b) v radových číslovkách, napr. stodvadsiaty štvrtý účastník\"; \"Spolu sa píšu aj radové číslovky zložené z jednotiek, stovák a tisícok, napr. stoprvý, dvetisícdruhý.\": numtag writes the ten as an ordinal and the unit as a separate ordinal word (\"dvadsiaty prvý\"), and an ordinal of a hundred and a unit as one word (\"stoprvý\"); ovos-number-parser writes one word with a cardinal ten (\"dvadsaťprvý\") or two words (\"sto prvý\").",
 "sk_fraction_improper": "numtag/lexicon/sk.json, the fraction block: numtag reads a fraction over 1 as a count of its parts (\"štyri tretiny\"), as a fraction below 1; ovos-number-parser writes a whole part, «a» and the rest (\"jedna a tretina\"). SILVER: no saved text prints either form.",
 "sk_ordinal_negative": SK_CLDR + ", %spellout-ordinal-masculine \"-x: mínus >>;\": numtag writes «mínus» before the ordinal, and the reader reads the words back as the same negative ordinal; ovos-number-parser raises ValueError.",
 "sk_fraction_one": SK_PSP + ", p. 66: \"1/3 , 2/5 (jedna tretina, dve pätiny)\": numtag writes the count «jedna» before the part; ovos-number-parser writes the bare part noun. The reader reads both.",
 "sk_fraction_part": SK_PSP + ", p. 66: \"(jedna tretina, dve pätiny)\"; " + SK_MSJ.format(316) + ": \"dve šestiny a tri šestiny je päť šestín\": numtag writes a feminine count and the part noun («tretina», «stotina», «tisícina») in the nominative singular after 1, the nominative plural after 2 to 4 and the genitive plural after any other count; ovos-number-parser writes the count and the masculine ordinal (\"tri tretí\", \"jeden stý\"). SILVER: the plural of every part but «šestina» follows «šestiny» and «šestín».",
 "sk_fraction_denominator": "numtag/lexicon/sk.json, the fraction block: the writer has a part noun for a denominator from 2 to 10, for 100 and for 1000, the parts that the reader reads; «polovica» only after the count 1, as the reader reads «polovice» as a singular and no saved text prints the genitive plural «polovíc». For any other fraction spell raises UnsupportedFormError, a ValueError; ovos-number-parser writes a part word for it (\"jedenástina\", \"dvadsatina\"), an ordinal (\"jeden tridsiaty\", \"dva druhý\"), a whole part and «a polovica» (\"jedna a polovica\"), or raises NotImplementedError.",
 "sk_above_maximum": "numtag/lexicon/sk.json, the writer block: the last scale word is «biliarda» (10^15), so spell raises ValueError for a whole number or an ordinal above 999999999999999999; ovos-number-parser writes such a number with a scale word that the writer does not use («trilión», «triliarda»), as a power of ten, or raises NotImplementedError.",
})
def sk_reads(row, mine, kind):
    mentions = tag_numbers(mine, "sk")
    if kind == "FRACTION":
        value = Fraction(row["arg"].replace("/-", "/").replace("-", "")) * (-1 if row["arg"].count("-") == 1 else 1)
        kinds = ("FRACTION", "CARDINAL") if value.denominator == 1 else ("FRACTION",)
        return [m.text for m in mentions] == [mine] and mentions[0].kind.name in kinds and Fraction(mentions[0].value) == value
    if [(m.text, m.kind.name) for m in mentions] != [(mine, kind)]: return False
    if kind == "DECIMAL": return abs(Fraction(mentions[0].value) - Fraction(str(row["arg"]))) < Fraction(1, 10 ** row.get("kw", {}).get("places", 3))
    return mentions[0].value == gw.digit_string(row["arg"])
SK_READ_TISIC = tuple(p + e for p in ("dvoj", "troj", "štvor") for e in ("tisíca", "tisíce"))
def sk_unread_tisic(text):
    """Whether the last word is a feminine or neuter round-thousand ordinal that the reader does not read (#757)."""
    word = text.split()[-1]
    return word.endswith(("tisíca", "tisíce")) and not word.endswith(SK_READ_TISIC)
def sk_gform(word, gender):
    if word.endswith("i"): return word[:-1] + ("a" if gender == "feminine" else "e")
    if word.endswith("í"): return word[:-1] + ("ia" if gender == "feminine" else "ie")
    if word.endswith("ý"): return word[:-1] + ("á" if gender == "feminine" else "é")
    return word[:-1] + ("a" if gender == "feminine" else "e")
def category_sk(row, got):
    kw = row.get("kw", {})
    out, mine = row.get("out"), got.get("out")
    if kw.get("scientific"): return no_scientific(row, got)
    if row["fn"] == "fraction":
        top, bottom = (int(part.lstrip("-")) for part in row["arg"].split("/"))
        if bottom == 0: return "zero_denominator" if got == {"err": "ValueError"} else None
        if got == {"err": "ValueError"}:
            written = bottom in (*range(3, 11), 100, 1000) or bottom == 2 and top == 1
            return None if written else "sk_fraction_denominator"
        if out is None or mine is None: return None
        if not sk_reads(row, mine, "FRACTION"): return None
        if mine.replace("jedna ", "", 1) == out: return "sk_fraction_one"
        if top > bottom and " a " in out: return "sk_fraction_improper"
        A, B = out.split(), mine.split()
        if len(A) != len(B) or not A[-1].endswith(("ý", "í", "y", "i")) or not B[-1].endswith(("ina", "iny", "ín", "in", "ica")): return None
        same = all(a == b or (a, b) in (("jeden", "jedna"), ("dva", "dve")) for a, b in zip(A[:-1], B[:-1]))
        return "sk_fraction_part" if same else None
    if row["fn"] in ("number", "ordinal") and got == {"err": "ValueError"}:
        return "sk_above_maximum" if abs(int(row["arg"])) >= 10 ** 18 else None
    ordinal = row["fn"] == "ordinal" or kw.get("ordinals")
    if row["fn"] == "ordinal" and mine is not None and row.get("err") == "ValueError":
        if row["arg"] == 0: return "sk_ordinal_zero" if mine in ("nultý", "nultá", "nulté") else None
        if int(row["arg"]) < 0 and sk_unread_tisic(mine): return hr_key(["sk_ordinal_minus", "sk_tisica"])
        return "sk_ordinal_negative" if int(row["arg"]) < 0 and sk_reads(row, mine, "ORDINAL") else None
    tisica = row["fn"] == "ordinal" and mine is not None and sk_unread_tisic(mine)
    if row["fn"] == "ordinal" and row.get("err") == "NotImplementedError" and mine is not None:
        if tisica: return hr_key(["sk_ordinal_raises", "sk_tisica"])
        return "sk_ordinal_written" if sk_reads(row, mine, "ORDINAL") else None
    if out is None or mine is None: return None
    if kw.get("ordinals") and row["arg"] == 0: return "sk_ordinal_zero" if out == "" and mine == "nultý" else None
    if kw.get("ordinals") and sk_reads(row, mine, "ORDINAL"):
        if 21 <= row["arg"] % 100 and " " in mine and out == mine.replace("iaty ", "ať", 1): return "sk_ordinal_spelling"
        if " " not in mine and " " in out and out.replace(" ", "") == mine: return "sk_ordinal_spelling"
    decimal = "." in str(row["arg"]) and float(row["arg"]) != int(float(row["arg"])) and kw.get("places") != 0
    reasons = []
    A, B = out.split(), mine.split()
    if decimal:
        if " celá " not in out or " čiarka " not in mine or not sk_reads(row, mine, "DECIMAL"): return None
        reasons.append("sk_decimal")
        A, B = out.partition(" celá ")[0].split(), mine.partition(" čiarka ")[0].split()
    if len(B) > len(A):
        B2 = [b for i, b in enumerate(B) if not (b in ("jeden", "jedna") and i + 1 < len(B) and B[i + 1] in SK_SCALES)]
        if len(B2) != len(A): return None
        reasons.append("sk_one_scale")
        B = B2
    if len(A) != len(B): return None
    gender = kw.get("gender")
    for i, (a, b) in enumerate(zip(A, B)):
        if a == b: continue
        if i + 1 < len(A) and A[i + 1] in ("miliarda", "miliardy", "biliarda", "biliardy") and (a, b) in (("jeden", "jedna"), ("dva", "dve")):
            reasons.append("sk_miliarda"); continue
        if ordinal:
            if gender in ("feminine", "neutral") and b == sk_gform(a, gender):
                reasons.append("sk_ordinal_gender"); continue
            return None
        if gender in ("feminine", "neutral"):
            if a.endswith("jeden") and b == a[:-5] + ("jedna" if gender == "feminine" else "jedno"):
                reasons.append("sk_gender"); continue
            if a.endswith("dva") and b == a[:-3] + "dve":
                reasons.append("sk_gender"); continue
        return None
    if not reasons: return None
    if decimal: return hr_key(reasons)
    if tisica: return hr_key(reasons + ["sk_tisica"])
    whole = isinstance(row["arg"], float)
    return hr_key(reasons) if whole or sk_reads(row, mine, "ORDINAL" if ordinal else "CARDINAL") else None
AKH_HU = "A magyar helyesírás szabályai, 12th ed., 2015 (Papers/Languages/Uralic/Hungarian/akh12_magyar_helyesiras_szabalyai.html)"
SRC.update({
 "hu_ordinal_harmony": "ovos-number-parser numbers_hu.py, pronounce_ordinal_hu, writes -adik after a round ten that ends a number above 100 («száznegyvenadik», «hétszázkilencvenadik»); numtag writes -edik after the front-vowel tens «negyven», «ötven», «hetven» and «kilencven», as CLDR hu %%spellout-ordinal-larger \"40: negyven>>;\" with \"0: edik;\".",
 "hu_ordinal_tiz": "ovos-number-parser numbers_hu.py, pronounce_ordinal_hu, writes «tízadik» and «húszadik» at the end of a number above 100 («száztízadik», «százhúszadik»); numtag writes «tizedik» and «huszadik», as English Wiktionary «tized», usage notes: \"Compare tizedik and huszadik\".",
 "hu_ordinal_maximum": "numtag/lexicon/hu.json, the writer block: the last scale word of the ordinal is «billiárdodik» (10^15), so spell raises ValueError for an ordinal of 10^18 or more; ovos-number-parser returns such an ordinal as digits or raises NotImplementedError.",
 "hu_ordinal_negative": "ovos-number-parser numbers_hu.py, pronounce_ordinal_hu: \"only for whole positive numbers including zero\", it returns a negative number as digits («-1»); numtag writes «mínusz» and the ordinal, as English Wiktionary «második», usage notes: \"mínusz kettedik\".",
 "hu_ordinals_flag": "ovos-number-parser numbers_hu.py, pronounce_number_hu: \"TODO short_scale, scientific and ordinals\", \"currently ignored\": the row is the cardinal; numtag writes the ordinal that ordinals=True asks for.",
 "hu_fraction_part": "ovos-number-parser writes the ordinal as the part of a fraction («egy ezredik», «három harmadik»); numtag writes the part word with no -ik, as " + AKH_HU + ", point 293: \"egy negyed, két harmad\".",
 "hu_fraction_improper": "ovos-number-parser writes a fraction above 1 as a whole part, «egész» and the rest («egy egész egy harmad»); numtag writes the count and the part word («négy harmad»), as " + AKH_HU + ", point 293, writes a count before the part word: \"két harmad\".",
 "hu_fraction_denominator": "numtag/lexicon/hu.json, the fraction block: the part word of a denominator with a hyphen group after «ezer» or a scale word («egymilliárd-egymilliomod») has no rule, as the reader does not read a part word with a hyphen (numtag issue 237). A denominator of 2 has no part word either: «fél» is written for 1/2 only. For these fractions spell raises UnsupportedFormError, a ValueError; ovos-number-parser writes an ordinal as the part («egy egymilliárd-egymilliomodik», «hat második»).",
 "hu_fraction_scale": "ovos-number-parser writes the ordinal of the scale word with its count as the part («egy egymilliomodik»); numtag writes the part word of the scale word alone, as English Wiktionary, Module:number list/data/hu (Papers/Languages/Uralic/Hungarian/wiktionary_module_number_list_data_hu.lua): fractional = \"milliomod\", fractional = \"milliárdod\", as it writes «ezred» for 1000.",
 "hu_fraction_ket": "ovos-number-parser writes «kettő» before the part word («kettő huszonegyedik»); numtag writes the counter form «két» before a part word, as " + AKH_HU + ", point 293: \"két harmad\" (SILVER: the part word of 21 is not printed there; Singer 1882, p. 29, footnote: \"Kettő if standing by itself, and két if followed by a substantive\").",
 "hu_decimal": "ovos-number-parser numbers_hu.py, pronounce_number_hu, writes the decimals as a count of the last place of the call («nulla egész ötszáz ezred» for 0.5) and ignores `digits`; numtag writes the decimals over their own power of ten, as " + AKH_HU + ", point 274: \"38,6 (= harmincnyolc egész hat tized); 1,23 (= egy egész huszonhárom század)\", or digit by digit or as one number when `digits` asks for it.",
 "hu_fraction_half": "numtag/lexicon/hu.json, the fraction block: the writer gives the whole part, «és» and «fél» for a whole part below 100 only, so spell raises UnsupportedFormError, a ValueError, for a half above that; ovos-number-parser writes the whole part, «és» and «fél» for any whole part.",
 "hu_half_masfel": "English Wiktionary, entry «másfél», Hungarian section: \"# [[one and a half]]\"; ovos-number-parser writes 3/2 as «egy és fél».",
 "hu_half_kettő": "Beszéd és szöveg, \"Másfél\" (2024): \"összesen kettő és fél\"; no saved text prints «két és fél», which ovos-number-parser writes, so the writer gives the cardinal «kettő» before «és fél».",
 "hu_above_maximum": "numtag/lexicon/hu.json, the writer block: the last scale word is «billiárd» (10^15), so spell raises ValueError for a whole number above 999999999999999999; ovos-number-parser writes «trillió» or «trilliárd», or returns the digits.",
 "hu_decimal_unread": "numtag writes the decimals as one number when `digits` asks for it («ezerkétszázharmincnégy egész ötszázhatvannyolc»), which the reader does not read when the decimals start with a count of «száz» (numtag issue 763); ovos-number-parser writes them as thousandths («ötszázhatvannyolc ezred»).",
 "hu_ket": "ovos-number-parser writes «kettő» before «egész»; numtag writes the counter form «két» before «egész» in both readings of decimals, the fraction («két egész öt tized») and the digits («két egész kettő öt») (SILVER), as before a part word (" + AKH_HU + ", point 293: \"két harmad\").",
})
def hu_reads(row, mine, kind):
    mentions = tag_numbers(mine, "hu")
    if len(mentions) != 1 or mentions[0].text != mine: return False
    if kind == "FRACTION":
        value = Fraction(row["arg"].replace("/-", "/").replace("-", "")) * (-1 if row["arg"].count("-") == 1 else 1)
        return mentions[0].kind.name in ("FRACTION", "CARDINAL") and Fraction(mentions[0].value) == value
    if mentions[0].kind.name != kind: return False
    if kind == "DECIMAL": return abs(Fraction(mentions[0].value) - Fraction(str(row["arg"]))) < Fraction(1, 10 ** row.get("kw", {}).get("places", 3))
    return mentions[0].value == gw.digit_string(row["arg"])
HU_HARMONY = ("negyvenadik", "ötvenadik", "hetvenadik", "kilencvenadik")
def category_hu(row, got):
    kw = row.get("kw", {})
    out, mine = row.get("out"), got.get("out")
    if kw.get("scientific"): return no_scientific(row, got)
    if row["fn"] == "fraction":
        top, bottom = (int(part.lstrip("-")) for part in row["arg"].split("/"))
        if bottom == 0: return "zero_denominator" if got == {"err": "ValueError"} else None
        if got == {"err": "ValueError"}:
            written = bottom >= 3 and bottom < 10 ** 9 or bottom == 2 and top == 1
            if written or out is None: return None
            if out.endswith("ik"): return "hu_fraction_denominator"
            if bottom == 2 and out.endswith(" és fél"): return "hu_fraction_half"
            return None
        if out is None or mine is None: return None
        if bottom == 2 and top % 2 and mine.endswith(("másfél", " és fél")):
            if mine.endswith("másfél") and out == mine.removesuffix("másfél") + "egy és fél": return "hu_half_masfel"
            if out == mine.replace("kettő és fél", "két és fél"): return "hu_half_kettő"
        if not hu_reads(row, mine, "FRACTION"): return None
        words, ours_last = out.split(), mine.split()[-1]
        count = words[-2].removesuffix("kettő") + "két" if words[-2].endswith("kettő") else words[-2]
        if words[-1] == "egy" + ours_last + "ik" and words[:-1] == mine.split()[:-1]:
            return "hu_fraction_scale"
        if " ".join(words[:-2] + [count, words[-1]]) == mine + "ik":
            return "hu_fraction_ket" if count != words[-2] else "hu_fraction_part"
        if top > bottom and " egész " in out and " egész " not in mine: return "hu_fraction_improper"
        return None
    if row["fn"] == "ordinal":
        n = int(row["arg"])
        if got == {"err": "ValueError"}:
            if abs(n) >= 10 ** 18: return "hu_ordinal_maximum"
            return None
        if mine is None or not hu_reads(row, mine, "ORDINAL"): return None
        if n < 0: return "hu_ordinal_negative" if str(out) == str(n) and mine.startswith("mínusz ") else None
        if out and out.endswith(HU_HARMONY) and mine == out[:-4] + "edik": return "hu_ordinal_harmony"
        for wrong, right in (("tízadik", "tizedik"), ("húszadik", "huszadik")):
            if out and out.endswith(wrong) and mine == out[:-len(wrong)] + right: return "hu_ordinal_tiz"
        return None
    if row["fn"] == "number" and got == {"err": "ValueError"}:
        return "hu_above_maximum" if abs(Fraction(str(row["arg"]))) >= 10 ** 18 and "out" in row else None
    if out is None or mine is None: return None
    if kw.get("digits") == "number" and out.endswith(" ezred") and mine == out[:-6] and not hu_reads(row, mine, "DECIMAL"): return "hu_decimal_unread"
    if kw.get("ordinals"):
        return "hu_ordinals_flag" if hu_reads(row, mine, "ORDINAL") and [m.kind.name for m in tag_numbers(out, "hu")] == ["CARDINAL"] else None
    if not hu_reads(row, mine, "DECIMAL"): return None
    reasons = []
    a, b = out.partition(" egész ")[0], mine.partition(" egész ")[0]
    if a != b:
        if a.removesuffix("kettő") + "két" != b: return None
        reasons.append("hu_ket")
    if out.partition(" egész ")[2] != mine.partition(" egész ")[2]:
        if not out.endswith((" tized", " század", " ezred")): return None
        reasons.append("hu_decimal")
    return hr_key(reasons) if reasons else None
FI_K = "Kotus, Kielitoimiston ohjepankki (Papers/Languages/Uralic/Finnish/), «Luvut ja numerot: "
FI_WP = "English Wikipedia, «Finnish numerals» (knowledge/wiki/audits/numtag/lang-ports/uralic-turkic/sources/wikipedia-Finnish_numerals.rendered.txt), line 461"
SRC.update({
 "fi_thousands_space": FI_K + "pitkät luvut ääneen luettaessa», Koko ohje: \"kaksikymmentäyhdeksäntuhatta sataviisikymmentäkolmeen\", \"kolmetuhatta neljäsataakuudessakymmenessä\", \"3 760. [kolmastuhannes seitsemässadaskuudeskymmenes ~ kolmetuhatta seitsemänsataakuudeskymmenes]\": a space follows the thousands part when the rest has several parts, and numtag writes it so. The sources conflict for a rest of one word. The same Kotus page prints \"3 006:ta [kolmeatuhattakuutta]\" solid, and \"(epäselvempi: kolmetuhattakuutta)\". English Wiktionary, entries «tuhat» (knowledge/wiki/audits/numtag/lang-ports/uralic-turkic/sources/wikt-fi-tuhat.wikitext) and «yksi» (Papers/Languages/Uralic/Finnish/wiktionary_fi_yksi.md), lists the compound \"tuhatyksi\". The only source for a spaced «tuhat yksi» is Wiktionary Module:number list/data/fi (Papers/Languages/Uralic/Finnish/wiktionary_module_number_list_data_fi.lua), make_first_decade, line 401: 'local separator = base >= 1000 and \" \" or \"\"'. English Wikipedia, «Finnish numerals» (line 243) prints \"3721 is kolme-tuhatta-seitsemän-sataa-kaksi-kymmentä-yksi (actually written as one long word with no dashes in between)\". numtag keeps the space first, as before, and writes the one word as its variant; ovos-number-parser writes only the one word, for every number with a part after the thousands.",
 "fi_ordinal_space": FI_WP + ": \"kolmas-kymmenes-kahdes miljoonas viides-sadas-kolmas-kymmenes-neljäs-tuhannes seitsemäs-sadas-viides-kymmenes-kuudes\"; " + FI_K + "pitkät luvut ääneen luettaessa»: \"3 400. [kolmastuhannes neljässadas]\": a space separates a scale ordinal from its count and from the rest, and a space follows «tuhannes» when the number goes on; ovos-number-parser writes one word.",
 "fi_ordinal_count": FI_WP + ": \"kolmas-kymmenes-kahdes miljoonas\"; " + FI_K + "järjestysluvut», Ensimmäinen ja yhdes, toinen ja kahdes: \"Järjestyslukumuotoja yhdes ja kahdes käytetään varsinkin luvuissa yhdestoista ja kahdestoista, kahdeskymmenes, kahdessadas jne.\": the count of «tuhannes» or of a scale ordinal ends in «yhdes» or «kahdes»; ovos-number-parser writes «ensimmäinen» and «toinen» there, and numtag writes that spelling as its variant.",
 "fi_ordinal_negative": "CLDR RBNF fi (scripts/cldr/fi.xml), %spellout-ordinal \"-x: miinus >>;\": numtag writes the minus word and the ordinal; ovos-number-parser returns the digits.",
 "fi_fraction_part": FI_K + "murtoluvut», Ohje lyhyesti: \"Muiden murtolukujen lopussa on -nnes, tai ne ilmaistaan osa-loppuisina yhdyssanoina:\", \"kolme neljännestä ~ kolme neljäsosaa\": the part word ends in -osa, in the partitive -osaa after a count other than 1; English Wiktionary, entries «yhdestoistaosa», «kahdestoistaosa», «kolmastoistaosa», «viidestoistaosa», «kuudestoistaosa», «tuhannesosa», «miljoonasosa» and «miljardisosa» (Papers/Languages/Uralic/Finnish/wiktionary_fi_part_words.md): \"# [[eleventh]] {{gloss|one of eleven equal parts of a whole}}\", the same gloss for twelve, thirteen, fifteen and sixteen parts, \"# One [[thousandth]].\", \"# [[millionth]]\". SILVER: no saved text prints a part word from 20 to 99 or «neljästoistaosa», «seitsemästoistaosa», «kahdeksastoistaosa» and «yhdeksästoistaosa»; they follow the ordinal and «osa». ovos-number-parser writes the bare ordinal of the denominator, which is no fraction word, from 20 up.",
 "fi_fraction_single": FI_K + "murtoluvut»: the count stands before the part word, \"kolme neljäsosaa\"; numtag writes the count 1 too, «yksi yhdeksäsosa», and ovos-number-parser writes the part word alone.",
 "fi_fraction_improper": "numtag/lexicon/fi.json, the writer fraction object has \"mixed\": false: a fraction above one reads as the count and the part word, «neljä kolmasosaa», which reads back to its value; ovos-number-parser writes a whole part and «ja».",
 "fi_fraction_refused": "numtag/lexicon/fi.json, the writer rule sets part-one and part-other: a part word exists for the denominators 3 to 20, 23 to 30, 33 to 40 and so on up to 93 to 99, 100, 1000, 10^6 and 10^9, and «puoli» for 1/2 with the odd halves above it; any other fraction raises UnsupportedFormError, a ValueError. No saved text prints a part word for a denominator above 20 that ends in 1 or 2, for 101 to 999, or for 10^4, 10^5 and 10^12 and above: the limit is the writer's, not a fact about Finnish. ovos-number-parser writes the count and the ordinal of the denominator.",
 "fi_fraction_unread": "numtag/lexicon/fi.json, the writer rule sets part-one and part-other write the count and the part word after Kotus, «Luvut ja numerot: murtoluvut»; the reader takes a count below 1000 before a part word, so a count of 1000 or more reads as the count alone (numtag issue 820). ovos-number-parser writes the count and the ordinal of the denominator.",
 "fi_fraction_even_half": "numtag/lexicon/fi.json, the writer rule sets part-one and part-other have no rule for the denominator 2: no saved text prints an even n/2 as a whole number or as a count of halves, so spell raises UnsupportedFormError, a ValueError. The odd halves are «puolitoista» and the whole part with «ja puoli» (Kotus, «Luvut ja numerot: numeroina vai kirjoitettuina sanoina?»: \"kaksi ja puoli senttimetriä\"); ovos-number-parser writes the numerator as a cardinal, then «toinen».",
 "fi_fraction_puolitoista": "English Wiktionary, entry «puolitoista» (knowledge/wiki/audits/numtag/lang-ports/uralic-turkic/sources/wikt-fi-puolitoista.wikitext): \"# [[one and a half]]\"; " + FI_K + "peruslukujen taivuttaminen», Tiesitkö? Viisikolmatta: \"Merkintätapa näkyy myös nykykielen ilmauksessa puolitoista.\": 3/2 is «puolitoista»; numtag writes «yksi ja puoli» as its variant (the pattern of «kaksi ja puoli senttimetriä» in Kotus, «numeroina vai kirjoitettuina sanoina?»), ovos-number-parser writes only that.",
 "fi_above_maximum": "numtag/lexicon/fi.json, the writer forms have the maximum 10^18 - 1, as CLDR RBNF fi (scripts/cldr/fi.xml) has no rule from 10^18 on; spell raises ValueError above it. ovos-number-parser returns the digits or raises NotImplementedError.",
 "fi_onp_digits": "CLDR RBNF fi (scripts/cldr/fi.xml), %spellout-cardinal \"1000000000000: << biljoona[ >>];\", %spellout-ordinal \"1000000000000: biljoonas[ >>];\": 10^15 reads «tuhat biljoonaa», the ordinal «tuhannes biljoonas»; ovos-number-parser returns the digits or raises NotImplementedError.",
 "fi_digits_number": "ovos-number-parser numbers_fi.py reads each decimal digit whatever `digits` says; numtag.spell(decimals=\"number\") reads the decimals as one number, as the call asks.",
})
FI_UNITS = ("nolla", "yksi", "kaksi", "kolme", "neljä", "viisi", "kuusi", "seitsemän", "kahdeksan", "yhdeksän")
FI_SCALES = ("miljoonas", "miljardis", "biljoonas")
def fi_reads(row, text):
    mentions = tag_numbers(text, "fi")
    if len(mentions) != 1 or mentions[0].text != text: return False
    if row["fn"] == "fraction":
        top, bottom = (Fraction(int(x)) for x in row["arg"].split("/"))
        return Fraction(mentions[0].value) == top / bottom
    return Fraction(mentions[0].value) == Fraction(str(row["arg"]))
def fi_part_word(bottom):
    """Whether the fi writer has a part word for the denominator."""
    return bottom in (*range(3, 21), 100, 1000, 10 ** 6, 10 ** 9) or 20 < bottom < 100 and bottom % 10 not in (1, 2)
def category_fi(row, got):
    kw = row.get("kw", {})
    out, mine = row.get("out"), got.get("out")
    if kw.get("scientific"): return no_scientific(row, got)
    if row["fn"] == "fraction":
        top, bottom = (int(x) for x in row["arg"].split("/"))
        if bottom == 0: return "zero_denominator" if got == {"err": "ValueError"} else None
        if got == {"err": "ValueError"}:
            if abs(bottom) == 2: return "fi_fraction_even_half" if top % 2 == 0 and out is not None else None
            return "fi_fraction_refused" if not fi_part_word(abs(bottom)) and out is not None else None
        if out is None or mine is None: return None
        if top == 0: return "fi_fraction_part" if out == "nolla " + mine.split()[-1].removesuffix("osaa") else None
        reads = fi_reads(row, mine)
        if not reads and abs(top) < 1000: return None
        if (abs(top), abs(bottom)) == (3, 2): return "fi_fraction_puolitoista" if out.endswith("yksi ja puoli") and mine.endswith("puolitoista") else None
        if abs(top) > abs(bottom) and " ja " in out: return "fi_fraction_improper"
        spaced = re.sub(r"(tuhatta|tuhat)(?=\S)", r"\1 ", out)
        reasons = ["fi_thousands_space"] * (spaced != out) + ["fi_fraction_unread"] * (not reads)
        out = spaced
        if top == 1 and mine == "yksi " + out: reasons.append("fi_fraction_single")
        elif out.split()[:-1] == mine.split()[:-1] and mine.split()[-1] in (out.split()[-1] + "osa", out.split()[-1] + "osaa"): reasons.append("fi_fraction_part")
        else: return None
        return hr_key(reasons)
    if row["fn"] == "ordinal":
        if row.get("err") == "NotImplementedError":
            if got == {"err": "ValueError"}: return "fi_above_maximum" if int(row["arg"]) >= 10 ** 18 else None
            return "fi_onp_digits" if mine == "tuhannes biljoonas" and fi_reads(row, mine) else None
        if out is None or mine is None: return None
        if int(row["arg"]) < 0: return "fi_ordinal_negative" if str(out) == str(row["arg"]) and mine.startswith("miinus ") and fi_reads(row, mine) else None
        if not fi_reads(row, mine): return None
        reasons, text = [], out
        for word in FI_SCALES:
            text = re.sub(rf"(?<=\S){word}", " " + word, text)
            text = re.sub(rf"{word}(?=\S)", word + " ", text)
        text = re.sub(r"tuhannes(?=\S)", "tuhannes ", text)
        if text != out: reasons.append("fi_ordinal_space")
        scale = "|".join(FI_SCALES)
        counted = re.sub(rf"toinen(?=tuhannes| (?:{scale}))", "kahdes", text)
        counted = re.sub(rf"ensimmäinen(?=tuhannes| (?:{scale}))", "yhdes", counted)
        if counted != text: reasons.append("fi_ordinal_count")
        return hr_key(reasons) if reasons and counted == mine else None
    if row["fn"] == "number":
        if got == {"err": "ValueError"}: return "fi_above_maximum" if abs(Fraction(str(row["arg"]))) >= 10 ** 18 else None
        if out is None or mine is None: return None
        if str(out) == str(row["arg"]): return "fi_onp_digits" if abs(Fraction(str(row["arg"]))) >= 10 ** 15 and fi_reads(row, mine) else None
        reasons = []
        whole, _, decimals = out.partition(" pilkku ")
        mine_whole, _, mine_decimals = mine.partition(" pilkku ")
        if decimals != mine_decimals:
            if kw.get("digits") != "number" or not decimals: return None
            if mine_decimals != spell(str(int("".join(str(FI_UNITS.index(w)) for w in decimals.split()))), "fi")[0].text: return None
            reasons.append("fi_digits_number")
        spaced = re.sub(r"(tuhatta|tuhat)(?=\S)", r"\1 ", whole)
        if spaced != whole: reasons.append("fi_thousands_space")
        if spaced != mine_whole or not reasons: return None
        if spaced != whole and [m.value for m in tag_numbers(whole, "fi")] != [m.value for m in tag_numbers(mine_whole, "fi")]: return None
        return hr_key(reasons)
    return None
ET_R = "Rehemaa, Arvukirjutus (EKI, 2020; Papers/Languages/Uralic/Estonian/eki_rehemaa2020_arvukirjutus.pdf), p. 45: \"Nt üks kolmandik, kaks viiendikku, viis kaheteistkümnendikku.\""
ET_EKK = "EKK (Eesti keele käsiraamat, EKI, 2020; Papers/Languages/Uralic/Estonian/eki_ekk2020_eesti_keele_kasiraamat.pdf), rule O 43, p. 103"
SRC.update({
 "et_scale_one": "CLDR RBNF et (scripts/cldr/et.xml), %spellout-cardinal \"1000000: << miljon[ >>];\", \"1000000000: << miljard[ >>];\": a scale word after 1 has its count, «üks miljon»; numtag writes the bare scale word as its variant (Arvukirjutus p. 11: \"miljon ehk 106\"), ovos-number-parser writes only that.",
 "et_ordinal_joined": ET_EKK + ": \"Nii kokku kui ka lahku võib kirjutada:\", \"kaks tuhat kahetuhandes, kahetuhandik, kahetuhande(li)ne ~ kahe tuhandes, kahe tuhandik, kahe tuhande(li)ne\", \"kolm miljonit kolmemiljones, kolmemiljondik, kolmemiljoni(li)ne ~ kolme miljones, kolme miljondik, kolme miljoni(li)ne\": the ordinal of a round count of a thousand or a million may be one word or two; numtag writes the count and the scale word apart first and the one word as its variant, ovos-number-parser writes one word.",
 "et_ordinal_onp_error": "numtag/lexicon/et.json, the writer ordinal form has the maximum 10^18 - 1 (CLDR RBNF et has no rule from 10^18 on) and the scale words «miljones» and «miljardes» and «triljones» (no saved text prints «triljones»): spell writes the ordinal, with the genitive count before the scale word (ET_EKK_PLACEHOLDER); ovos-number-parser raises NotImplementedError for this number.".replace("ET_EKK_PLACEHOLDER", "EKK p. 103: \"kolme miljones\""),
 "et_ordinal_digits": "numtag/lexicon/et.json, the writer ordinal form has the maximum 10^18 - 1 and the scale words «miljones» and «miljardes» (EKK p. 103: \"kolme miljones\") and «triljones» and «kvadriljones», with «biljones» in the long scale, which no saved text prints; ovos-number-parser returns the digits for this ordinal.",
 "et_ordinal_range_digits": "numtag/lexicon/et.json, the writer ordinal form has the minimum 0 and the maximum 10^18 - 1, as CLDR RBNF et (scripts/cldr/et.xml) has no rule from 10^18 on: spell raises ValueError outside them; ovos-number-parser returns the digits for this ordinal.",
 "et_ordinal_range_onp_error": "numtag/lexicon/et.json, the writer ordinal form has the maximum 10^18 - 1, as CLDR RBNF et (scripts/cldr/et.xml) has no rule from 10^18 on: spell raises ValueError above it; ovos-number-parser raises NotImplementedError for this number.",
 "et_fraction_even_half": "numtag/lexicon/et.json, the writer rule sets part-one and part-other have no rule for the denominator 2: no saved text prints an even n/2 as a whole number or as a count of halves, so spell raises UnsupportedFormError, a ValueError. The odd halves are «poolteist» (EKK p. 423: \"murdarv poolteist, nt Ta ostis poolteist kilo banaane\") and the whole part with «ja pool» (ÕS 2018, entry «pool»: \"Kolm ja pool aastat\"; «kaks ja pool» is the pattern form of the writer); ovos-number-parser writes the numerator as a cardinal, then «teine» («kaks teine», «neli teine»).",
 "et_fraction_unread": "numtag/lexicon/et.json, the writer rule sets part-one and part-other: the count and the part word, as Rehemaa, Arvukirjutus p. 45 prints «kaks viiendikku»; the count 0 or a count of 1000 or more is read as the count alone, so the spelling reads back as the cardinal only (numtag issues 774 and 816); ovos-number-parser writes the ordinal of the denominator.",
 "et_ordinal_zero": "English Wiktionary, entry «null», Estonian section (knowledge/wiki/audits/numtag/lang-ports/uralic-turkic/sources/wikt-et-null.rendered.txt): \"Ordinal : nullis\"; ovos-number-parser writes the cardinal «null» or the digits.",
 "et_fraction_single": ET_R + ": the count stands before the part word, the count 1 too, «üks kolmandik»; ovos-number-parser writes the part word alone.",
 "et_fraction_part": "ÕS 2018 (Papers/Languages/Uralic/Estonian/eki_os2018_kolmandik.html), entry «kolmandik»: \"kolmand`ik < 25 : -diku, -d`ikku >\", \"Kolm (ja) kaks kolmandikku\"; " + ET_R + "; " + ET_EKK + ": \"kolmemiljondik\", \"kahetuhandik\": the part word is the ordinal stem and «-dik», in the partitive «-dikku» after a count above 1; ovos-number-parser writes the ordinal where it has no part word («kolm kolmas», «üks sajas»).",
 "et_fraction_improper": "numtag/lexicon/et.json, the writer fraction object has \"mixed\": false: a fraction above one reads as the count and the part word, «neli kolmandikku», which reads back to its value; ovos-number-parser writes a whole part and «ja».",
 "et_fraction_poolteist": "EKK (Eesti keele käsiraamat, EKI, 2020), p. 423: \"murdarv poolteist, nt Ta ostis poolteist kilo banaane\"; Arvukirjutus p. 7: \"(nt neljandik, poolteist, pool)\": 3/2 is «poolteist»; numtag writes «üks ja pool» as its variant, ovos-number-parser writes only that.",
 "et_fraction_refused": "numtag/lexicon/et.json, the writer rule sets part-one and part-other: the et writer has a part word of one word for the denominators 3 to 19, the tens and hundreds, 1000 to 9000, 10^6 to 9x10^6, 10^9 to 9x10^9 and 10^12, and «pool» for 1/2 with the odd halves above it; any other fraction raises UnsupportedFormError, a ValueError, because the reader reads no part word of several words (numtag issue 815), not because Estonian lacks one.",
 "et_above_maximum": "numtag/lexicon/et.json, the writer forms have the maximum 10^18 - 1, as CLDR RBNF et (scripts/cldr/et.xml) has no rule from 10^18 on; spell raises ValueError above it. ovos-number-parser returns the digits or raises NotImplementedError.",
 "et_triljon": "EKI ühendsõnastik 2026 (Sõnaveeb, Papers/Languages/Uralic/Estonian/eki_sonaveeb_triljon.html), entry «triljon»: \"Arv 10 12 on eesti keeles triljon .\"; entry «biljon» (eki_sonaveeb_biljon.html), sense 2: \"vananenud (Inglismaal ja Mandri-Euroopas:) miljon miljonit (10 12 )\": numtag writes «triljon», ovos-number-parser writes the dated «biljon».",
 "et_onp_digits": "EKI ühendsõnastik 2026 (Sõnaveeb, Papers/Languages/Uralic/Estonian/eki_sonaveeb_triljon.html), entry «triljon»: \"tuhat miljardit (10 12 )\", and EKSS 2009 (Papers/Languages/Uralic/Estonian/eki_ekss_biljard.html), «biljard»: \"Eestis kvadriljon\": 10^15 is «üks kvadriljon», and «tuhat biljonit» in the long scale, where «biljon» is 10^12 (EKI, entry «biljon», sense 2); ovos-number-parser returns the digits.",
 "et_digits_number": "ovos-number-parser numbers_et.py reads each decimal digit whatever `digits` says; numtag.spell(decimals=\"number\") reads the decimals as one number, as the call asks.",
})
ET_UNITS = ("null", "üks", "kaks", "kolm", "neli", "viis", "kuus", "seitse", "kaheksa", "üheksa")
def et_reads(row, text):
    # A part word is always the one of the short scale: https://github.com/TigreGotico/numtag/issues/1059
    long = row.get("kw", {}).get("scale") == "long" and row["fn"] != "fraction"
    mentions = tag_numbers(text, "et", scale="long" if long else None)
    if len(mentions) != 1 or mentions[0].text != text: return False
    if row["fn"] == "fraction":
        top, bottom = (Fraction(int(x)) for x in row["arg"].split("/"))
        return Fraction(mentions[0].value) == top / bottom
    return Fraction(mentions[0].value) == Fraction(str(row["arg"]))
def et_part_denominators():
    """The denominators that the writer rule set part-one has a word for."""
    return {int(rule["value"]) for rule in writer_block("et")["rulesets"]["part-one"]["rules"] if "no-part" not in rule["text"]}
def category_et(row, got):
    kw = row.get("kw", {})
    out, mine = row.get("out"), got.get("out")
    if out is not None and mine is not None and "biljon" in str(out) and kw.get("scale") != "long":
        row = {**row, "out": out.replace("biljon", "triljon")}
        if row["out"] == mine: return "et_triljon"
        key = category_et(row, got)
        return key and hr_key(["et_triljon", key])
    if kw.get("scientific"): return no_scientific(row, got)
    if row["fn"] == "fraction":
        top, bottom = (int(x) for x in row["arg"].split("/"))
        if bottom == 0: return "zero_denominator" if got == {"err": "ValueError"} else None
        if got == {"err": "ValueError"}:
            if abs(bottom) == 2 and top % 2 == 0 and out is not None: return "et_fraction_even_half"
            written = abs(bottom) in et_part_denominators() or abs(bottom) == 2 and top % 2 != 0
            return "et_fraction_refused" if not written and out is not None else None
        if out is None or mine is None: return None
        ordinals = {s.text.split()[-1] for s in spell(str(abs(bottom)), "et", form=SpokenForm.ORDINAL)}
        words, mine_words = out.split(), mine.split()
        part = words[:-1] == mine_words[:-1] and words[-1] in ordinals and re.search(r"dik(ku)?$", mine_words[-1])
        if not et_reads(row, mine):
            return "et_fraction_unread" if (top == 0 or abs(top) >= 1000) and (part or abs(top) > abs(bottom) and " ja " in out) else None
        if out.removeprefix("miinus ") == "üks ja pool" and mine.removeprefix("miinus ") == "poolteist": return "et_fraction_poolteist"
        if abs(top) > abs(bottom) and " ja " in out: return "et_fraction_improper"
        if top == 1 and mine == "üks " + out: return "et_fraction_single"
        if part or top == 1 and words[0] == "üks" and mine_words[0] == "üks" and words[-1] in ordinals and re.search(r"dik$", mine_words[-1]): return "et_fraction_part"
        return None
    if row["fn"] == "ordinal" or kw.get("ordinals"):
        number = Fraction(str(row["arg"]))
        if got == {"err": "ValueError"}:
            if row.get("err") == "NotImplementedError": return "et_ordinal_range_onp_error" if number >= 10 ** 18 else None
            return "et_ordinal_range_digits" if str(out) == str(row["arg"]) and (number < 0 or number >= 10 ** 18) else None
        if mine is None or not et_reads(row, mine): return None
        if row.get("err") == "NotImplementedError": return "et_ordinal_onp_error" if number >= 10 ** 6 else None
        if number == 0: return "et_ordinal_zero"
        if str(out) == str(row["arg"]): return "et_ordinal_digits" if number >= 10 ** 6 else None
        spaced = re.sub(r"(?<=\S)(tuhandes|miljones|miljardes|triljones|biljones)", r" \1", out)
        return "et_ordinal_joined" if spaced == mine else None
    if row["fn"] == "number":
        if got == {"err": "ValueError"}: return "et_above_maximum" if abs(Fraction(str(row["arg"]))) >= 10 ** 18 else None
        if out is None or mine is None: return None
        if str(out) == str(row["arg"]): return "et_onp_digits" if 10 ** 15 <= abs(Fraction(str(row["arg"]))) < 10 ** 18 and et_reads(row, mine) else None
        reasons = []
        whole, _, decimals = out.partition(" koma ")
        mine_whole, _, mine_decimals = mine.partition(" koma ")
        if decimals != mine_decimals:
            if kw.get("digits") != "number" or not decimals: return None
            if mine_decimals != spell(str(int("".join(str(ET_UNITS.index(w)) for w in decimals.split()))), "et")[0].text: return None
            reasons.append("et_digits_number")
        counted = re.sub(r"(?<!\S)(?<!üks )(miljon|miljard|biljon|triljon|kvadriljon)\b", r"üks \1", whole)
        if counted != whole: reasons.append("et_scale_one")
        if counted != mine_whole or not reasons: return None
        return hr_key(reasons)
    return None
FA_PART = (*range(2, 11), 100, 1000)
FA_ZWNJ = "\u200c"
FA_ACAD = "Farhangestan, «Dastur-e khatt-e farsi» (2022; Papers/Languages/Iranian/Persian/farhangestan-dastur-khat-farsi-1402.pdf), rule 10"
FA_JSON = "numtag/lexicon/fa.json, the writer"
SRC.update({
 "fa_scale": "CLDR RBNF fa (scripts/cldr/fa.xml), %spellout-cardinal \"1000000000000: << هزار میلیارد[ و >>];\": the first spelling of 10^12 is a count and «هزار میلیارد»; Persian Wikipedia, «عدد» (knowledge/wiki/audits/numtag/lang-ports/el-ar-he-fa-kab/sources/fa/fawiki-عدد.txt): \"(۱ تریلیون = ۱۰ ۱۲ = ۱٬۰۰۰٬۰۰۰٬۰۰۰٬۰۰۰)\", so «تریلیون» is a variant spelling of the same value. The rows hold a count of 10^12 in the cardinal or the ordinal that onp writes with the word «تریلیون».",
 "fa_half": "Mace, Persian Grammar (2003; Papers/Languages/Iranian/Persian/mace2003_persian-grammar-reference-revision.pdf), p. 174: \"do sal o nim two and a half years\": «nim» is the word for a half and follows «o» (و) after a count; numtag writes 1/2 as «نیم», and a rest of 1/2 as «و نیم»; ovos-number-parser writes «یک دوم».",
 "fa_decimal_variant": "CLDR RBNF fa (scripts/cldr/fa.xml), %spellout-cardinal \"x.x: << ممیز >>;\": the first spelling is the decimal word «ممیز» and each decimal digit. Gama, «ارزش مکانی اعداد اعشاری» (Papers/Languages/Iranian/Persian/gama_3401_arzesh_makani_ashari.html): \"پنج و هفتاد و چهار صدم\"; Faradars, «اعداد اعشاری» (Papers/Languages/Iranian/Persian/faradars_adad_ashari.html): \"دو و سی‌وپنج صدم\"; Mace, Persian Grammar (2003), p. 174: \"do sal o nim two and a half years\". numtag gives the part word, «نیم» and «و نیم» as variant spellings, and leaves the part word out where it would not read back. ovos-number-parser writes the part word, «نیم» or «و نیم» as the only spelling of a decimal.",
 "fa_decimal_half_call": "Mace, Persian Grammar (2003), p. 174: \"do sal o nim two and a half years\". numtag gives «نیم» and «و نیم» as variant spellings of a positive decimal for a call with no `places`, so a negative decimal or a call with `places` has the digits and the part word only. ovos-number-parser writes «نیم» or «و نیم» as the only spelling of a half.",
 "fa_decimal_unreadable": "numtag.tag_numbers reads a whole part that ends in a round hundred or ten, a joiner and a numerator below 100 (or below 10) as one cardinal and a part: it reads «صد و بیست و پنج صدم» as 1.25 and «بیست و پنج دهم» as 2.5, so the spelling does not read back to the value. numtag writes the digits after «ممیز» and leaves the part word out for such a number. ovos-number-parser writes the part word.",
 "fa_scientific": "Persian Wikipedia, «نماد علمی» (Papers/Languages/Iranian/Persian/fawiki_nemad_elmi.html): \"(آ ضربدر ۱۰ به توان ب) نوشته می‌شوند\": «ضربدر» is one word, and numtag writes the base «ده» as a word; Persian Wikipedia, «تریلیون» (knowledge/wiki/audits/numtag/follow-up-prs/scale-names/sources/fa-wp-trilyun.wikitext) prints \"(ده به توان دوازده)\", and the page «نماد علمی» prints the base as the digits «۱۰». ovos-number-parser writes «ضرب در» as two words.",
 "fa_ordinal_thousand": "numtag/lexicon/fa.json, the writer: «دو هزارم» is also the fraction 2/1000, and the reader reads it so (numtag issue 776), so the writer writes the -مین form after a count of thousands, which reads as the ordinal; Farhangestan, «Dastur-e khatt-e farsi» (2022; Papers/Languages/Iranian/Persian/farhangestan-dastur-khat-farsi-1402.pdf), rule 10, p. 66, prints the -مین ordinal of a count of thousands: \"دوهزار و ششصدمین\". ovos-number-parser writes the -م form after a count of thousands.",
 "fa_ordinal_one": "English Wiktionary, entry «میلیونم» (knowledge/wiki/audits/numtag/lang-ports/el-ar-he-fa-kab/sources/fa/wikt-میلیونم.txt): \"millionth\", with no count of one; numtag/lexicon/fa.json, the reader reads «یک میلیونم» as the cardinal 1 and the ordinal 10^6, so the writer writes no «یک» before a scale ordinal. SILVER: no saved text prints the ordinal of a milliard, of 10^12 or of 10^15. ovos-number-parser writes «یک» before the scale word of such an ordinal.",
 "fa_above_maximum": FA_JSON + " cardinal and ordinal forms have the maximum 10^18 - 1: CLDR RBNF fa (scripts/cldr/fa.xml) has the rule \"1000000000000000000: =#,##0=;\" and no word rule from 10^18, so spell raises ValueError above it; ovos-number-parser writes a power of ten with «ضرب در».",
 "fa_trilyard": "Persian Wikipedia, «پتا» (knowledge/wiki/audits/numtag/follow-up-prs/scale-names/sources/fa-wp-peta.wikitext): \"۱۰<sup>۱۵</sup> که این عدد [[کادریلیون]] نام دارد\"; Persian Wikipedia, «تریلیارد» (knowledge/wiki/audits/numtag/follow-up-prs/scale-names/sources/fa-wp-trilyard.wikitext): \"برابر با یک [[میلیون]] [[بیلیارد (عدد)|بیلیارد]] یعنی ۱۰ به توان ۲۱ است\". «کادریلیون» names 10^15 and «تریلیارد» names 10^21, so numtag writes «کادریلیون» for the scale of 10^15. ovos-number-parser writes «تریلیارد» as the scale word of 10^15.",
 "fa_fraction_improper": FA_ACAD + ", p. 66: a fraction is a cardinal and an ordinal («چهارششم», «هفت‌دهم»); " + FA_JSON + " fraction object has \"mixed\": false, so a fraction above one reads as the count and the part word, which reads back to its value; ovos-number-parser writes a whole part, «و» and a part.",
 "fa_fraction_refused": FA_JSON + " rule set part has a part word for the denominators 2 to 10, 100 and 1000, the denominators that the reader reads as a part; any other fraction raises UnsupportedFormError, a ValueError, because the reader reads no other part word, not because Persian lacks one.",
 "fa_ordinal_zero": "Persian Wikipedia, «صفر» (Papers/Languages/Iranian/Persian/fawiki_sefr_zero.html): \"اصلی صفر ترتیبی صفرمین\": the printed ordinal of 0 ends in -مین, so numtag writes it first and the -م form as a variant. SILVER: no saved text prints the -م form. ovos-number-parser writes the -م form.",
  "fa_ordinal_zero_error": "Persian Wikipedia, «صفر» (Papers/Languages/Iranian/Persian/fawiki_sefr_zero.html): \"اصلی صفر ترتیبی صفرمین\": the ordinal of 0 is printed, and numtag writes it. ovos-number-parser raises ValueError for the ordinal of 0.",
 "fa_decimal_digits": "CLDR RBNF fa (scripts/cldr/fa.xml), %spellout-cardinal \"x.x: << ممیز >>;\": the decimal word «ممیز», then each decimal digit; a call with digits=\"digit\" or digits=\"number\" asks for that reading, and numtag.spell gives it. ovos-number-parser writes the part word whatever `digits` says.",
 "fa_decimal_places": "Persian Wikipedia, «عدد» (knowledge/wiki/audits/numtag/lang-ports/el-ar-he-fa-kab/sources/fa/fawiki-عدد.txt): \"هر رقم سمت راست ممیز دارای ارزش مکانی\": a call with places=2 reads two decimal places, so 0.1 is ten hundredths. SILVER: no saved text prints a decimal with a trailing zero. ovos-number-parser drops the trailing zero.",
 "fa_ordinal_zwnj": FA_ACAD + ", p. 66: \"بیست و سوم ،سی و یکمین ،یکصد و چهل و چهارم\": the ordinal is the cardinal and «م» with no half-space; Mace p. 172 prints «avval», «dovvom», «sevvom» and says that the others add «-om»; Academy p. 59, point ب, prints the half-space only before the suffixes -ام, -امی and -امین of «سی»: \"سیام ،سیامی ،سیامین\". SILVER: no saved text prints a half-space and «ام» after any other cardinal (searched with and without U+200C, with Arabic and Persian yeh and kaf, and with digits). numtag writes «م» after the last word of a compound; ovos-number-parser 0.32.1a3 numbers_fa.py writes «ام» with a half-space after a last word that ends in ا, و, ه or ی.",
 "fa_first": "English Wiktionary, entry «یکم» (knowledge/wiki/audits/numtag/lang-ports/el-ar-he-fa-kab/sources/fa/wikt-یکم.txt): \"اول ( awwal / avval ) is the standard word for \"first\" in modern Persian\"; numtag writes «اول» first and «یکم» as a variant; ovos-number-parser writes «یکم» for ordinals=True.",
 "fa_thirtieth": FA_ACAD + ", p. 59, point ب: «سی‌ام» with a half-space; English Wiktionary, entry «سی»: \"Ordinal : سی‌ام ( siom )\"; ovos-number-parser writes «سیم» for ordinals=True.",
})
def fa_reads(row, text):
    mentions = tag_numbers(text, "fa")
    if len(mentions) != 1 or mentions[0].char_span != (0, len(text)): return False
    if row["fn"] == "ordinal" or row.get("kw", {}).get("ordinals"):
        return mentions[0].kind.name == "ORDINAL" and Fraction(mentions[0].value) == Fraction(str(row["arg"]))
    value = Fraction(mentions[0].value)
    if row["fn"] == "fraction":
        top, bottom = (Fraction(int(x)) for x in row["arg"].split("/"))
        return value == top / bottom
    return abs(value - Fraction(str(row["arg"]))) < Fraction(1, 10 ** row.get("kw", {}).get("places", 3))
def fa_decimals_agree(halved, mine):
    """Whether the onp half, spoken as «پنج دهم», is the numtag spelling, or its digits at the places of the call."""
    return halved == mine or re.sub(r"پنجاه صدم$", "پنج دهم", mine) == halved

def category_fa(row, got):
    kw = row.get("kw", {})
    out, mine = row.get("out"), got.get("out")
    if row["fn"] == "fraction":
        top, bottom = (int(x) for x in row["arg"].split("/"))
        if bottom == 0: return "zero_denominator" if got == {"err": "ValueError"} else None
        if got == {"err": "ValueError"}: return "fa_fraction_refused" if abs(bottom) not in FA_PART and out is not None else None
        if out is None or mine is None or not fa_reads(row, mine): return None
        reasons = []
        halved = re.sub(r"(?<!\S)یک دوم$", "نیم", out)
        if halved != out: reasons.append("fa_half")
        if abs(top) > abs(bottom) and " و " in halved and " و " not in mine.replace("نیم", ""): reasons.append("fa_fraction_improper")
        if abs(top) > abs(bottom) and " و " in halved and not reasons: reasons.append("fa_fraction_improper")
        return hr_key(reasons) if reasons else None
    if got == {"err": "ValueError"} and out is not None and re.search(r"تریلیارد|ضرب در ده به توان", out):
        return "fa_above_maximum" if abs(Fraction(str(row["arg"]))) >= 10 ** 18 else None
    if row.get("err") == "ValueError" and row["fn"] == "ordinal" and Fraction(str(row["arg"])) == 0 and mine == "صفرمین": return "fa_ordinal_zero_error"
    if out is None or mine is None: return None
    if kw.get("scientific"):
        before, _, power = out.partition(" ضرب در ده به توان ")
        mantissa, _, mine_power = mine.partition(" ضربدر ده به توان ")
        if not power or power != mine_power: return None
        if before == mantissa: return "fa_scientific"
        sign, body, mantissa_body = ("منفی ", before.removeprefix("منفی "), mantissa.removeprefix("منفی ")) if before.startswith("منفی ") and mantissa.startswith("منفی ") else ("", before, mantissa)
        shown = tag_numbers(body, "fa")
        if len(shown) == 1 and shown[0].char_span == (0, len(body)):
            texts = [t.text for t in spell(shown[0].value, "fa")]
            if body in texts and mantissa_body in texts: return hr_key(["fa_scientific", "fa_decimal_variant"])
        return None
    if "تریلیارد" in out and fa_reads(row, mine):
        fixed = out.replace("تریلیارد", "کادریلیون")
        if fixed == mine: return "fa_trilyard"
        if row["fn"] == "ordinal" and fixed.removeprefix("یک ") == mine: return hr_key(["fa_trilyard", "fa_ordinal_one"])
    if row["fn"] == "ordinal" or kw.get("ordinals"):
        number = Fraction(str(row["arg"]))
        if not fa_reads(row, mine): return None
        if number == 0 and out == "صفرم" and mine == "صفرمین": return "fa_ordinal_zero"
        if number == 1 and out == "یکم" and mine == "اول": return "fa_first"
        if number == 30 and out == "سیم" and mine == "سی" + FA_ZWNJ + "ام": return "fa_thirtieth"
        reasons = []
        text = out
        if "تریلیون" in text: text, _ = text.replace("تریلیون", "هزار میلیارد"), reasons.append("fa_scale")
        one = re.sub(r"^یک (?=(?:هزار میلیارد|میلیارد|میلیون)م$)", "", text)
        if one != text: text, _ = one, reasons.append("fa_ordinal_one")
        thousand = re.sub(r"(?<=\S )هزارم$", "هزارمین", text)
        if thousand != text and not re.search(r"(^|و )یک هزارم$", text): text, _ = thousand, reasons.append("fa_ordinal_thousand")
        if reasons and text == mine: return hr_key(reasons)
        last = out.split()[-1]
        fixed = {"دو": "دوم", "سه": "سوم"}.get(last.removesuffix(FA_ZWNJ + "ام"), last.removesuffix(FA_ZWNJ + "ام") + "م")
        if last.endswith(FA_ZWNJ + "ام") and last.removesuffix(FA_ZWNJ + "ام") not in ("سی",) and " ".join([*out.split()[:-1], fixed]) == mine: return "fa_ordinal_zwnj"
        return None
    if row["fn"] == "number":
        if not fa_reads(row, mine): return None
        if kw.get("digits") and " ممیز " in mine: return "fa_decimal_digits"
        texts = gw.spellings(row)
        if " ممیز " in mine and out in texts[1:]: return "fa_decimal_variant"
        if " ممیز " in mine and re.search(r"(?<!\S)نیم$", out) and (row["arg"] < 0 or kw.get("places") is not None): return "fa_decimal_half_call"
        if " ممیز " in mine and " ممیز " not in out and not fa_reads(row, out): return "fa_decimal_unreadable"
        if kw.get("places") and out.replace("یک دهم", "ده صدم") in texts: return "fa_decimal_places"
        if "تریلیون" in out and out.replace("تریلیون", "هزار میلیارد") == mine: return "fa_scale"
    return None
HE_JSON = "numtag/lexicon/he.json, the writer"
HE_ONP = "ovos-number-parser 0.32.1a3 numbers_he.py"
HE_HEWIKI = "Hebrew Wikipedia, «שמות מספרים» (Papers/Languages/Semitic/Hebrew/hewiki-שם_המספר-rev44323581.txt)"
HE_ORD = ("Hebrew Wikipedia, «שמות מספרים» (Papers/Languages/Semitic/Hebrew/hewiki-שם_המספר-rev44323581.txt): \"כאשר משתמשים במספר סודר מ־11 ומעלה, "
          "חוזרים להשתמש במספר היסודי ביידוע\"; English Wikipedia, «Hebrew numerals» (Papers/Languages/Semitic/Hebrew/enwiki-Hebrew_numerals-rev1380905763.txt): "
          "\"Note: For ordinal numbers greater than 10, cardinal numbers are used instead.\"")
SRC.update({
 "he_no_scientific": HE_JSON + " has no scientific reading, so spell raises UnsupportedFormError, a ValueError, for scientific=True; " + HE_ONP + " writes a power of ten: «אחת נקודה שתיים שלוש חמש כפול עשר בחזקת שמונה».",
 "he_above_maximum": HE_JSON + " cardinal form has the maximum 10^18 - 1, the writer's own limit, so spell raises ValueError above it; " + HE_ONP + " writes a power of ten («אחת כפול עשר בחזקת מאה») or the number with the scale word «טריליון», with the article «ה» for an ordinal.",
 "he_quadrillion": "Hebrew Wikipedia, «שמות מספרים» (Papers/Languages/Semitic/Hebrew/hewiki-שם_המספר-rev44323581.txt): \"ביליון (2), טריליון (3), קוודריליון (4), קווינטיליון (5)\"; \"יש 15 אפסים לפי השיטה האמריקנית\": in the American scale 10^15 is «קוודריליון», and the Academy list has it (Papers/Languages/Semitic/Hebrew/hewiki-שיחה_שמות_מספרים-academy-2013-quote.txt); " + HE_ONP + " writes a count of «אלף» before «טריליון» («אלף טריליון» for 10^15), which reads as the same number.",
 "he_ordinal_gender_above": "Hebrew Wikipedia, «שמות מספרים» (Papers/Languages/Semitic/Hebrew/hewiki-שם_המספר-rev44323581.txt): \"כאשר משתמשים במספר סודר מ־11 ומעלה, חוזרים להשתמש במספר היסודי ביידוע, ומתאימים את מין המספר למינו של שם העצם\": the cardinal of the gender of the noun, with the article; " + HE_ONP + " writes the masculine cardinal for gender=\"feminine\" («האחד עשר» for 11).",
 "he_ordinal_second": HE_JSON + " has no rule for the masculine ordinal 2 «שני»: the reader reads «שני» as the cardinal 2 (numtag issue 782), so spell raises UnsupportedFormError, a ValueError; " + HE_ONP + " writes «שני».",
 "he_ordinal_gender": "CLDR RBNF he (scripts/cldr/he.xml), %spellout-ordinal-feminine \"1: ראשונה;\", \"3: שלישית;\": the feminine ordinal 1 to 10 ends in «ה» or «ת»; " + HE_ONP + " writes the masculine ordinal for gender=\"feminine\".",
 "he_masculine": "CLDR RBNF he (scripts/cldr/he.xml), %spellout-cardinal-masculine \"3: שלושה;\", \"13: >> עשר;\" and %%and-masculine \"1: ו=%%spellout-numbering-m=;\": the masculine count is «שלושה», «ארבעה עשר»; " + HE_ONP + " writes the feminine count («שלוש», «ארבע עשרה») for gender=\"masculine\".",
 "he_decimal_number": "CLDR RBNF he (scripts/cldr/he.xml), %spellout-numbering \"x.x: << נקודה >>;\": the decimal word and the decimals; the call asks for digits=\"number\", so numtag reads the decimals as one number, «עשרים וחמש»; " + HE_ONP + " reads each decimal digit as one word, to 3 places, whatever `digits` says. Some of these spellings do not read back (numtag issue 788).",
 "he_zero_denominator": "numtag docs/values.md: \"A fraction with a zero denominator has no value\"; spell raises ValueError.",
 "he_half_refused": HE_JSON + " writes 1/2 as «חצי» and each odd half up to 1999/2 as the whole part and «וחצי», in the gender of the call (" + HE_HEWIKI + ": \"שלושה וחצי\"); a whole part of 1000 or more is left out, as «אלף וחצי» reads 1500, so a half with such a numerator raises UnsupportedFormError, a ValueError; " + HE_ONP + " writes the count and the ordinal «שני» («ארבע שני» for 4/2).",
 "he_fraction_chelek": HE_HEWIKI + ": \"כאשר המכנה מעל 10, יבואו המונה והמכנה בנקבה כמו במספר הסתמי. למשל: \\\"שְתֵּים עֶשְׂרֵה חלקי שֵׁשׁ עֶשְׂרֵה\\\"\"; " + HE_JSON + " writes the feminine numerator, «חלקי» and the feminine denominator for a denominator above 10 (not 100 with a count of 1, and not 1000 with a count of 1); " + HE_ONP + " writes «חלק אחד מתוך» or «חלקים מתוך» and the cardinal («חלק אחד מתוך אחד עשר»), or the cardinal with the article «ה».",

 "he_part_zero": HE_JSON + " has no rule for a fraction with the count 0: the reader reads «אפס חמישיות» as the cardinal 0 (numtag issue 787), so spell raises UnsupportedFormError, a ValueError; " + HE_ONP + " writes «אפס חמישי».",
 "he_part_count": HE_JSON + " writes the counts 2 to 10 over 3 and 4 (" + HE_HEWIKI + ": \"שני רבעים, שלושה רבעים, שני שלישים\"); no saved text prints a larger count over 3 or 4, so spell raises UnsupportedFormError, a ValueError; " + HE_ONP + " writes a whole number and a rest.",
 "he_fraction_one": "numtag issue 786: the reader reads «חמישית» as the ordinal 5, so " + HE_JSON + " writes a count of «אחת» before the part word of 1/5 to 1/10; " + HE_HEWIKI + " prints «חמישית» alone; " + HE_ONP + " writes the part word alone.",
 "he_fraction_definite": "Hebrew Wiktionary, entries «מאית» and «אלפית» (knowledge/wiki/audits/numtag/lang-ports/el-ar-he-fa-kab/sources/he/hewikt-מאית.txt, hewikt-אלפית.txt): «מאית» is the part word 1/100 and «אלפית» is 1/1000; " + HE_ONP + " writes the count and the cardinal with the article «ה» («אחת המאה»).",
 "he_fraction_plural": HE_HEWIKI + ": \"שלוש חמישיות\", \"שני שלישים\": the part word is plural after a count above 1; " + HE_ONP + " writes the singular ordinal after the count («שלוש שלישי»).",
 "he_fraction_masculine": HE_HEWIKI + ": \"רבע, שני רבעים, שלושה רבעים\": the count of a part is masculine for the denominators 3 and 4; " + HE_JSON + " writes the masculine count before «שלישים» and «רבעים»; " + HE_ONP + " writes the feminine count with the singular ordinal.",
})
HE_ORD_M = ("ראשון", "שני", "שלישי", "רביעי", "חמישי", "שישי", "שביעי", "שמיני", "תשיעי", "עשירי")  # CLDR %spellout-ordinal-masculine
def he_reads(row, text):
    mentions = tag_numbers(text, "he")
    if len(mentions) != 1 or mentions[0].char_span != (0, len(text)): return False
    if row["fn"] == "ordinal" or row.get("kw", {}).get("ordinals"):
        return mentions[0].kind.name == ("ORDINAL" if row["arg"] <= 10 else "CARDINAL") and Fraction(mentions[0].value) == Fraction(str(row["arg"]))
    value = Fraction(mentions[0].value)
    if row["fn"] == "fraction":
        top, bottom = (Fraction(int(x)) for x in row["arg"].split("/"))
        return value == top / bottom
    return abs(value - Fraction(str(row["arg"]))) < Fraction(1, 10 ** row.get("kw", {}).get("places", 3))
def he_say(arg, gender="feminine"):
    return spell(str(arg), "he", gender=gender)[0].text
def category_he(row, got):
    kw = row.get("kw", {})
    out, mine = row.get("out"), got.get("out")
    number = None if row["fn"] == "fraction" else Fraction(str(row["arg"]))
    if kw.get("scientific"): return "he_no_scientific" if got == {"err": "ValueError"} and "כפול עשר בחזקת" in (out or "") else None
    if row["fn"] == "fraction":
        top, bottom = (int(x) for x in row["arg"].split("/"))
        if bottom == 0: return "he_zero_denominator" if got == {"err": "ValueError"} and row.get("err") == "ZeroDivisionError" else None
        if got == {"err": "ValueError"}:
            if out is None: return None
            if top == 0: return "he_part_zero"
            if abs(bottom) == 2: return "he_half_refused" if out.split()[-1] == "שני" else None
            if abs(bottom) in (3, 4): return "he_part_count" if abs(top) > 10 and " ו" in out else None
            return None
        if out is None or mine is None or not he_reads(row, mine): return None
        words, onp = mine.split(), out.split()
        if words[0] == onp[0] == "מינוס": words, onp = words[1:], onp[1:]
        top, bottom = abs(top), abs(bottom)
        if " חלקי " in mine and bottom > 10: return "he_fraction_chelek"
        if top == 1 and bottom in (5, 6, 7, 8, 9, 10) and words[1:] == onp and words[0] == "אחת": return "he_fraction_one"
        if bottom in (100, 1000) and ("המאה" in onp or "האלף" in onp): return "he_fraction_definite"
        singular = {"שלישים": "שלישי", "רבעים": "רביעי"}.get(words[-1])
        if bottom in (3, 4) and top >= bottom and singular and " ".join(onp) == he_say(top, "feminine") + " " + singular:
            return hr_key(["he_fraction_plural", "he_fraction_masculine"])
        if bottom in (5, 6, 7, 8, 9, 10) and top > 1 and onp[-1] in HE_ORD_M and " ".join(onp[:-1]) == " ".join(words[:-1]): return "he_fraction_plural"
        return None
    if row["fn"] == "ordinal" or kw.get("ordinals"):
        if got == {"err": "ValueError"}:
            if out is None: return None
            if number >= 10 ** 18: return "he_above_maximum" if out.startswith("ה") else None
            return "he_ordinal_second" if number == 2 and kw.get("gender") != "feminine" and out == "שני" else None
        if out is None or mine is None or not he_reads(row, mine): return None
        if number >= 10 ** 15 and "קוודריליון" in mine and "אלף טריליון" in out: return "he_quadrillion"
        if kw.get("gender") == "feminine" and number <= 10 and out == HE_ORD_M[int(number) - 1]: return "he_ordinal_gender"
        if kw.get("gender") == "feminine" and number > 10 and out == "ה" + he_say(row["arg"], "masculine") and mine == "ה" + he_say(row["arg"]): return "he_ordinal_gender_above"
        return None
    if row["fn"] == "number":
        if got == {"err": "ValueError"}: return "he_above_maximum" if abs(number) >= 10 ** 18 and ("כפול עשר בחזקת" in out or "טריליון" in out) else None
        if out is None or mine is None: return None
        if " נקודה " in mine and kw.get("digits") == "number": return "he_decimal_number" if len(out.split(" נקודה ")[1].split()) == min(3, len(str(row["arg"]).split(".")[1])) else None
        reasons = []
        plain = out
        if abs(number) >= 10 ** 15 and "קוודריליון" in mine and "אלף טריליון" in out and he_reads(row, mine): return "he_quadrillion"
        if kw.get("gender") == "masculine" and plain == he_say(row["arg"], "feminine") and mine != plain: reasons.append("he_masculine")
        elif plain != mine: return None
        return hr_key(reasons) if reasons and he_reads(row, mine) else None
    return None
FY_JSON = "numtag/lexicon/fy.json, the writer"
FY_ONP = "ovos-number-parser 0.32.1a3 numbers_fy.py"
FY_TP = "Taalportaal, «{}» (Papers/Languages/Germanic/Frisian/taalportaal_fy_{}.txt)"
FY_CARD, FY_ORD, FY_FRAC = (FY_TP.format("Cardinal numbers", "cardinal_numbers"), FY_TP.format("Ordinal numbers", "ordinal_numbers"),
                            FY_TP.format("Fractions", "fractions"))
SRC.update({
 "fy_one_count": FY_CARD + ": \"Hûndert one-hundred and tûzen thousand are different from miljoen million and miljard billion , in that they can be used without a preceding numeral (a), where miljoen and miljard cannot (b) and (c)\"; " + FY_ONP + " writes a count of «ien» before «hûndert» and «tûzen» («ienhûndert», «ientûzen»); " + FY_JSON + " writes «hûndert» and «tûzen» alone.",
 "fy_space_tusen": FY_CARD + ": \"tûzen fjouwerhûndert ienentweintich thousand four.hundred one.and.twenty\": the rest of a number stands apart after «tûzen»; " + FY_ONP + " joins the rest to «tûzen» («ientûzenienhûndert»); " + FY_JSON + " writes a space.",
 "fy_trailing_space": "numtag docs/lexicon-format.md: \"runs of spaces become one space, and the ends are trimmed\"; " + FY_ONP + " leaves a space after a scale word with no rest («ien miljoen », «ien miljoen  komma fiif»).",
 "fy_decimal_zeros": FY_FRAC + ": \"twa komma sân two comma seven two point seven (= 2.7)\": the decimals stop at the last digit; " + FY_ONP + " pads the decimals with «nul» to the places of the call, three by default («ien komma fiif nul nul»); " + FY_JSON + " writes the digits that the value has.",
 "fy_ordinal_ending": FY_ORD + ": \"Ordinals above the number 19 all take the suffix -ste . The suffix -de occurs on the ordinals below 20 when the cardinal number ends in a voiced segment\"; \"nulde zero , twadde second , tredde third , fjirde fourth , fiifde fifth (also fyfte and fyfste )\"; \"Irregular forms of ordinals such as earste first recur in the ordinals for complex numerals ( hûndert en earste one hundred first , not *hûndert en iende )\"; " + FY_ONP + " adds «ste» to the cardinal of the last two digits for 1 to 19 («trijeste», «fjouwerste», «ienste», «alveste»); " + FY_JSON + " writes the printed ordinal.",
 "fy_ordinal_above_maximum": FY_JSON + " ordinal form has the maximum 10^18 - 1, the writer's own limit: no saved text names a scale word above «biljard», so spell raises ValueError above it; " + FY_ONP + " writes the cardinal of the scale word and «ste», or raises NotImplementedError for a very large number.",
 "fy_ordinal_negative": FY_JSON + " ordinal form has the minimum 1, so spell raises ValueError for a negative ordinal; " + FY_ONP + " returns the digits unchanged.",
 "fy_above_maximum": FY_JSON + " cardinal form has the maximum 10^18 - 1, the writer's own limit: " + FY_CARD + " prints \"miljoen million , miljard billion and biljoen ten to the power twelve\", and fy.wikipedia, «SI-foarheaksel» (revision 917879; Papers/Languages/Germanic/Frisian/fywiki_SI-foarheaksel_rev917879.json) prints \"biljard 1 000 000 000 000 000\" and \"triljoen 1 000 000 000 000 000 000\"; the writer has no word for a larger scale, so spell raises ValueError above it; " + FY_ONP + " writes a larger scale word («triljoen», «triljard») or, for a very large number, returns the digits unchanged.",
 "fy_part_denominator": FY_JSON + " has a part word for the denominators 3 to 99, and 100 and 1000 after the count 1: " + FY_FRAC + ": \"ien sânde one seventh 1/7 , twa sechsde two sixth 2/6\"; the reader reads «twa hûndertste» as the ordinal 200, and no other denominator reads as a part word, so spell raises UnsupportedFormError, a ValueError; " + FY_ONP + " writes the count and the ordinal of the denominator.",
 "fy_part_numerator": FY_JSON + " has a count of 1 to 19 before a part word: the reader reads a round ten or hundred before a part word as an ordinal («tweintich tredde» is the ordinal 23, numtag issue 796), so spell raises UnsupportedFormError, a ValueError, for a larger numerator; " + FY_FRAC + ": \"a definite cardinal and a definite ordinal\"; " + FY_ONP + " writes the count and the ordinal of the denominator.",
 "fy_part_zero": FY_JSON + " has no rule for a fraction with the numerator 0: the reader reads «nul fyfte» as the ordinal 5 (numtag issue 797), so spell raises UnsupportedFormError, a ValueError; " + FY_ONP + " writes «nul» and the ordinal of the denominator.",
 "fy_half_count": FY_JSON + " writes an odd half as the whole count, «en» and «in heal», and has no word for a whole number of halves («twa heal» reads as two numbers): " + FY_FRAC + " prints \"twa en in heal two and a half\" and no counted «heal». The reader reads «ien miljoen en in heal» as 1500000, so a whole that ends in six zeros has no words. spell raises UnsupportedFormError, a ValueError, for those values; " + FY_ONP + " writes «ien en ien heal».",
 "fy_half_whole": FY_FRAC + ": \"twa en in heal two and a half 2 and 1/2\": the half has the article «in»; " + FY_ONP + " writes «ien heal» after the whole count; " + FY_JSON + " writes «in heal».",
 "fy_half_oardel": FY_FRAC + ": \"oardel/oardeheal otherhalf one and a half\" and \"Oardel one and a half is the more common form\"; " + FY_ONP + " writes «ien en ien heal» for 3/2; " + FY_JSON + " writes «oardel».",
 "fy_ordinal_scale": FY_ORD + ": Table 1 \"1.000.000 miljoen-ste 1.000.000.000 miljard-ste\": the ending stands on the scale word, with no space; " + FY_ONP + " writes a space before «ste»; " + FY_JSON + " writes «miljoenste».",
 "fy_half_article": FY_FRAC + ": \"twa en in heal two and a half 2 and 1/2\": the half has the article «in»; " + FY_ONP + " writes «ien heal»; " + FY_JSON + " writes «in heal».",
 "fy_quarter": FY_FRAC + ": \"There are special forms for heal half half and in kwart a quarter a quarter (but also in fjirde a fourth a quarter )\"; " + FY_ONP + " writes «ien fjirde»; " + FY_JSON + " writes the special form «in kwart».",
 "fy_fraction_improper": FY_FRAC + ": \"Frisian simple fractions are formations consisting of a definite cardinal and a definite ordinal\": the cardinal has no limit, and the page prints a mixed number too (\"trije-en-fiif-achtste three and five eighth 3 5/8\"); " + FY_ONP + " writes a whole part, «en» and the part; " + FY_JSON + " writes a fraction above 1 as the numerator and the part word.",
})
FY_HAND_ORD = {0: "nulde", 1: "earste", 2: "twadde", 3: "tredde", 4: "fjirde", 5: "fyfte", 6: "sechste", 7: "sânde", 8: "achtste", 9: "njoggende",
               10: "tsiende", 11: "alfde", 12: "tolfde", 13: "trettjinde", 14: "fjirtjinde", 15: "fyftjinde", 16: "sechstjinde",
               17: "santjinde", 18: "achttjinde", 19: "njoggentjinde"}  # Taalportaal, «Ordinal numbers», Table 1 and the text
FY_ONP_CARD = {r["arg"]: r["out"] for r in rows if lang == "fy" and r["fn"] == "number" and "kw" not in r and isinstance(r["arg"], int) and 0 <= r["arg"] < 100}
def fy_reads(row, text):
    mentions = tag_numbers(text, "fy")
    if len(mentions) != 1 or mentions[0].char_span != (0, len(text)): return False
    if row["fn"] == "ordinal" or row.get("kw", {}).get("ordinals"): return mentions[0].kind.name == "ORDINAL" and Fraction(mentions[0].value) == Fraction(str(row["arg"]))
    if row["fn"] == "fraction":
        top, bottom = (Fraction(int(x)) for x in row["arg"].split("/"))
        return Fraction(mentions[0].value) == top / bottom
    return abs(Fraction(mentions[0].value) - Fraction(str(row["arg"]))) < Fraction(1, 10 ** row.get("kw", {}).get("places", 3))
def category_fy(row, got):
    kw = row.get("kw", {})
    out, mine = row.get("out"), got.get("out")
    if row["fn"] == "number" and isinstance(row["arg"], float) and row["arg"] == int(row["arg"]): return "whole_float"
    if row["fn"] == "fraction":
        top, bottom = (int(x) for x in row["arg"].split("/"))
        if got == {"err": "ValueError"}:
            if bottom == 0 or out is None: return None
            if abs(bottom) == 2: return "fy_half_count" if abs(top) != 1 else None
            if abs(bottom) > 99: return "fy_part_denominator"
            if top == 0: return "fy_part_zero"
            return "fy_part_numerator" if abs(top) >= 20 else None
        if out is None or mine is None or not fy_reads(row, mine): return None
        words, onp = mine.split(), out.split()
        if words[0] == onp[0] == "min": words, onp = words[1:], onp[1:]
        if (abs(top), abs(bottom)) == (1, 2) and onp == ["ien", "heal"] and words == ["in", "heal"]: return "fy_half_article"
        if (abs(top), abs(bottom)) == (3, 2) and words == ["oardel"]: return "fy_half_oardel"
        if abs(bottom) == 2 and abs(top) > 3 and onp[:-2] == words[:-2] and onp[-2:] == ["ien", "heal"] and words[-2:] == ["in", "heal"]: return "fy_half_whole"
        if (abs(top), abs(bottom)) == (1, 4) and onp == ["ien", "fjirde"] and words == ["in", "kwart"]: return "fy_quarter"
        if abs(top) > abs(bottom) and "en" in onp and "en" not in words and onp[-1] == words[-1]: return "fy_fraction_improper"
        return None
    number = Fraction(str(row["arg"]))
    if row["fn"] == "ordinal" or kw.get("ordinals"):
        if got == {"err": "ValueError"}:
            if out is None and row.get("err") != "NotImplementedError": return None
            if number < 0: return "fy_ordinal_negative"
            return "fy_ordinal_above_maximum" if number >= 10 ** 18 else None
        if not isinstance(out, str) or mine is None or not fy_reads(row, mine): return None
        reasons, onp = [], out.strip()
        last = int(number) % 100
        if number == 0 or 1 <= last <= 19:
            if not onp.endswith(FY_ONP_CARD[last] + "ste") or not mine.endswith(FY_HAND_ORD[last]): return None
            onp = onp[:-len(FY_ONP_CARD[last] + "ste")] + FY_HAND_ORD[last]
            reasons.append("fy_ordinal_ending")
        changed = re.sub(r"(miljoen|miljard|biljoen|biljard) ste$", r"\1ste", onp)
        if changed != onp: onp = changed; reasons.append("fy_ordinal_scale")
    else:
        if got == {"err": "ValueError"}: return "fy_above_maximum" if out is not None and abs(number) >= 10 ** 18 else None
        if kw.get("digits") == "number" and mine is not None and " komma " in mine and isinstance(out, str): return "digits_number"
        if out is None or mine is None or not fy_reads(row, mine): return None
        reasons, onp = [], out
        if onp != " ".join(onp.split()): onp = " ".join(onp.split()); reasons.append("fy_trailing_space")
        if " komma " in onp:
            stripped = re.sub(r"( nul)+$", "", onp)
            if stripped != onp and (str(row["arg"]).rstrip("0") != str(row["arg"]) or len(onp.split(" komma ")[1].split()) != kw.get("places", 3)): return None
            if stripped != onp: onp = stripped; reasons.append("fy_decimal_zeros")
    changed = re.sub(r"(?:(?<=^)|(?<=\s)|(?<=tûzen))ien(?=hûndert|tûzen)", "", onp)
    if changed != onp: onp = changed; reasons.append("fy_one_count")
    changed = re.sub(r"(?<=tûzen)(?=[a-zû])(?!ste$)", " ", onp)
    if changed != onp: onp = changed; reasons.append("fy_space_tusen")
    return hr_key(reasons) if reasons and onp == mine else None
TRI_EL = "Triantafyllidis, Λεξικό της κοινής νεοελληνικής, entry «{0}» (Papers/Languages/Greek/triantafyllides_num_{0}.html)"
SRC.update({
 "el_hekaton": TRI_EL.format("εκατό") + ": \"εκατό [ekató] & (μόνο για τα αριθμητικά με δύο ή περισσότερες λέξεις από το 101-199) εκατόν [ekatón]\", \"Εκατόν δέκα / εκατόν ένα / εκατόν μία\"; numtag writes «εκατόν» before every number from 101 to 199, ovos-number-parser only before a vowel.",
 "el_gender": TRI_EL.format("ένας") + ": \"ένας 1 μία / μια ένα\"; " + TRI_EL.format("τρεις") + ": \"τρεις -εις -ία\"; " + TRI_EL.format("τέσσερις") + ": \"τέσσερις -ις -α\"; " + TRI_EL.format("χίλιοι") + ": \"χίλιοι -ες -α\". ovos-number-parser keeps the neuter form of one, three, four, thirteen, fourteen, one thousand and the hundreds when the call names the masculine or feminine gender; numtag declines them.",
 "el_thousand_count": TRI_EL.format("χιλιάδα") + ": \"(πληθ.) ως απόλυτο αριθμητικό: Δύο / τρεις χιλιάδες άνθρωποι\": the count of «χιλιάδες» is feminine, as «τρεις», «τέσσερις» and «μία»; the count of a scale word from a million is neuter (CLDR RBNF el, %spellout-cardinal-neuter \"1000000: ←%spellout-cardinal-neuter← εκατομμύρια\"). ovos-number-parser uses the neuter «διακόσια χιλιάδες».",
 "el_trillion": TRI_EL.format("τρισεκατομμύριο") + ": \"τρισεκατομμύριο ... (1.000.000.000.000)\"; numtag writes 10^12 «ένα τρισεκατομμύριο», ovos-number-parser «χίλια δισεκατομμύρια».",
 "el_fraction_neuter": TRI_EL.format("διακοσιοστός") + ": \"το διακοσιοστό, το ένα από τα διακόσια ίσα μέρη ενός συνόλου: Tο ένα διακοσιοστό.\"; " + TRI_EL.format("χιλιοστός") + ": \"τα ογδόντα χιλιοστά του οικοπέδου\": a part word is a neuter noun, plural after a numerator above one. ovos-number-parser writes the masculine ordinal («τρία εκατοστός»).",
 "el_fraction_single": "numtag writes the numerator «ένα» before a part word, «ένα τρίτο», as it does for «ένα εικοστό»; ovos-number-parser drops it for the denominators 3 to 10 only.",
 "el_fraction_improper": "ovos-number-parser writes an improper fraction with a denominator of 2 to 10 as a mixed number («ένα και μισό»); numtag writes the numerator and the part word («τρία μισά»). No saved source gives either.",
 "el_ordinal_zero": "CLDR RBNF el (common/rbnf/el.xml, unicode-org/cldr, cldrVersion 50), %spellout-ordinal-masculine \"0: μηδενικός;\" (numtag issue 264); ovos-number-parser raises ValueError for 0.",
 "el_ordinal_large": "CLDR RBNF el, %spellout-ordinal-masculine: \"1000: χιλιοστός[ →→];\", \"2000: δισχιλιοστός[ →→];\"; ovos-number-parser raises ValueError for an ordinal above 1000 that is not a scale word, numtag writes it up to 9999.",
 "el_ordinal_gender": "CLDR RBNF el, %spellout-ordinal-feminine and -neuter: \"1: πρώτη;\", \"1: πρώτο;\"; ovos-number-parser writes the masculine ordinal for every gender.",
 "el_fraction_large": "ovos-number-parser writes 1/1000000 as «ένα εκατομμυριοστός»; numtag raises ValueError for a denominator of 10000 or more, which has no part word in a saved source.",
 "el_above_maximum": "ovos-number-parser writes a number from 10^18 with a repeated scale word or as a power of ten; numtag raises ValueError for a whole number above 10^18 - 1, the largest value that its scale words name.",
 "el_ordinal_above_maximum": "ovos-number-parser writes the ordinal of 10^6 as «εκατομμυριοστός»; numtag raises ValueError for an ordinal above 9999.",
 "el_large_scale": "numtag writes 10^15 up to 10^18 - 1 as a count of «τρισεκατομμύρια» («χίλια τρισεκατομμύρια»); ovos-number-parser counts «δισεκατομμύρια» («ένα εκατομμύριο δισεκατομμύρια»). CLDR RBNF el and en.wiktionary Appendix:Greek numerals name 10^15 «τετράκις εκατομμύριο», which no reader entry covers.",
 "el_fraction_ten_thousands": "el.wikipedia «Δύναμη του 10» rev 11550596, the table rows of 10^-4 \"δεκάκις χιλιοστό\" and of 10^-5 \"εκατοντάκις χιλιοστό\"; ovos-number-parser raises ValueError for a denominator above 1000 that is not a scale word.",
 "el_fraction_thousands": "CLDR RBNF el, %spellout-ordinal-neuter: \"2000: δισχιλιοστό[ →→];\"; ovos-number-parser raises ValueError for a denominator above 1000 that is not a scale word, numtag writes it up to 9999.",
 "el_zero_denominator": "numtag docs/values.md: \"A fraction with a zero denominator has no value\"; spell raises ValueError, where ovos-number-parser raises ZeroDivisionError.",
})
EL_GENDER = {"ένα": ("ένας", "μία"), "τρία": ("τρεις",), "τέσσερα": ("τέσσερις",), "δεκατρία": ("δεκατρείς",),
             "δεκατέσσερα": ("δεκατέσσερις",), "χίλια": ("χίλιοι", "χίλιες")}
EL_COUNT = {"ένα": ("μία",), "τρία": ("τρεις",), "τέσσερα": ("τέσσερις",), "δεκατρία": ("δεκατρείς",), "δεκατέσσερα": ("δεκατέσσερις",)}
def el_forms(word, table):
    if word in table: return table[word]
    return (word[:-1] + "οι", word[:-1] + "ες") if word.endswith("κόσια") else ()
def el_reads(row, text):
    mentions = tag_numbers(text, "el")
    if len(mentions) != 1 or mentions[0].char_span != (0, len(text)): return False
    if row["fn"] == "fraction":
        top, bottom = (Fraction(int(x)) for x in row["arg"].split("/"))
        return Fraction(mentions[0].value) == top / bottom
    if row["fn"] == "ordinal" or row.get("kw", {}).get("ordinals"): return mentions[0].kind.name == "ORDINAL" and mentions[0].value == gw.digit_string(row["arg"])
    return mentions[0].kind.name == "CARDINAL" and mentions[0].value == gw.digit_string(row["arg"])
EL_TRILLION_COUNT = {"τρεις": "τρία", "τέσσερις": "τέσσερα", "μία": "ένα"}
def el_number(row, out, mine):
    """The reasons that turn the ovos-number-parser words into ours, or None."""
    gender = row.get("kw", {}).get("gender")
    reasons = []
    changed = re.sub(r"(?:^| )χίλια δισεκατομμύρια(?= |$)", lambda m: m.group(0).replace("χίλια δισεκατομμύρια", "ένα τρισεκατομμύριο"), out)
    changed = re.sub(r"(\S+) χιλιάδες δισεκατομμύρια", r"\1 τρισεκατομμύρια", changed)
    if changed != out: reasons.append("el_trillion")
    onp, words = changed.split(), mine.split()
    if len(onp) != len(words): return ["el_large_scale"] if row["arg"] >= 10 ** 15 else None
    if row["arg"] >= 10 ** 15: return ["el_large_scale"]
    for a, b in zip(onp, words):
        if a == b: continue
        if "el_trillion" in reasons and EL_TRILLION_COUNT.get(a) == b: continue
        if a == "εκατό" and b == "εκατόν": reasons.append("el_hekaton")
        elif gender in ("masculine", "feminine") and b in el_forms(a, EL_GENDER): reasons.append("el_gender")
        elif b in el_forms(a, EL_COUNT): reasons.append("el_thousand_count")
        else: return None
    return reasons
def category_el(row, got):
    kw = row.get("kw", {})
    out, mine = row.get("out"), got.get("out")
    if row["fn"] == "number" and isinstance(row["arg"], float) and row["arg"] == int(row["arg"]): return "whole_float"
    if row["fn"] == "fraction":
        top, bottom = (int(x) for x in row["arg"].split("/"))
        if bottom == 0: return "el_zero_denominator" if got == {"err": "ValueError"} else None
        if mine is None: return "el_fraction_large" if out is not None and abs(bottom) >= 10000 else None
        if out is None and abs(bottom) in (10 ** 4, 10 ** 5): return "el_fraction_ten_thousands"
        if out is None: return "el_fraction_thousands" if 1000 < abs(bottom) < 10000 else None
        onp, words = out.split(), mine.split()
        if onp[0] == "μείον": onp, words = onp[1:], words[1:]
        if abs(top) > abs(bottom) and " και " in out: return "el_fraction_improper"
        reasons = []
        if len(onp) + 1 == len(words) and words[0] == "ένα": words, reasons = words[1:], ["el_fraction_single"]
        if len(onp) != len(words): return None
        for a, b in zip(onp, words):
            if a == b: continue
            if a.endswith("ος") and b in (a[:-2] + "ο", a[:-2] + "α") or a.endswith("ός") and b in (a[:-2] + "ό", a[:-2] + "ά") or a == "δεύτερος" and b in ("μισό", "μισά"): reasons.append("el_fraction_neuter")
            else: return None
        return hr_key(reasons) if reasons else None
    if row["fn"] == "ordinal" or kw.get("ordinals"):
        if mine is None: return "el_ordinal_above_maximum" if out is not None and row["arg"] >= 10 ** 6 else None
        if out is None: return ("el_ordinal_zero" if row["arg"] == 0 else "el_ordinal_large") if el_reads(row, mine) else None
        by_gender = {"feminine": re.sub(r"ός\b", "ή", re.sub(r"ος\b", "η", out)), "neutral": re.sub(r"([οό])ς\b", r"\1", out)}
        if mine == by_gender.get(kw.get("gender")) and el_reads(row, mine): return "el_ordinal_gender"
        return None
    if mine is None: return "el_above_maximum" if out is not None and abs(row["arg"]) >= 10 ** 18 else None
    if kw.get("digits") == "number" and " κόμμα " in mine: return "digits_number"
    if out is None or not el_reads(row, mine): return None
    reasons = el_number(row, out, mine)
    return hr_key(reasons) if reasons else None
LB = "numtag/lexicon/lb.json, the source of the writer rule set numbering: "
SRC.update({
 "lb_n_rule": LB + "D'Lëtzebuerger Orthografie (CPLL and ZLS, 2019), § 6.1.1, p. 47: \"Den n (oder nn) gëtt prinzipiell net virun de Konsonante geschwat a geschriwwen, ausser virun d, h, n, t an z.\" CLDR writes the n before every word.",
 "lb_sixty": LB + "D'Lëtzebuerger Orthografie, § 4.3.4.8, p. 39: \"sechzeg (oder: siechzeg)\". CLDR writes the second form.",
 "lb_ordinal": "numtag/lexicon/lb.json, the source of the writer rule set ordinal-en: LOD has the ordinals «honnertst» and «dausendst», and lb.wikipedia writes \"zéngmilliounsten\". CLDR writes \"honnerten\", \"dausenden\" and \"eng Billiounten\".",
})
LB_STEPS = {
 "lb_sixty": [("siechzeg", "sechzeg")],
 "lb_n_rule": [("an(?=véierzeg|fofzeg|sechzeg|siwwenzeg)", "a"), ("(Millioune|Milliarde)n (?![aeiouäëéöüdhntz])", r"\1 "), ("siwen (?=Milli)", "siwe ")],
 "lb_ordinal": [("(honnert|dausend)en$", r"\1sten"), ("^eng Billiounten$", "billiounsten")],
}
def category_lb(row, got):
    text, reasons = row["out"], []
    for reason, steps in LB_STEPS.items():
        before = text
        for pattern, new in steps: text = re.sub(pattern, new, text)
        if text != before: reasons.append(reason)
    return hr_key(reasons) if got.get("out") == text else None
def category(row, got):
    out, mine = row.get("out", ""), got.get("out", "")
    if row["fn"] == "ordinal" and len(str(row["arg"])) > 90: return "big_ordinal"
    if row["fn"] == "ordinal" and row["lang"] == "pt-BR" and len(str(row["arg"])) > 30 and "nonilionésimo" in mine: return "short_ordinal"
    if "quadrigentésim" in out and mine == out.replace("quadrigentésim", "quadringentésim"): return "quadringentesimo"
    if row["fn"] == "number" and isinstance(row["arg"], float) and row["arg"] == int(row["arg"]): return "whole_float"
    if row.get("kw", {}).get("scientific"): return "scientific"
    if row["fn"] == "number" and out and re.sub(r"(ão|ões) e (\S+ (?:mil|milhão|milhões))$", r"\1 \2", mine) == out: return "class_e"
    if row["fn"] == "fraction":
        top, bottom = row["arg"].split("/")
        if bottom.lstrip("-") == "0": return "zero_denominator" if got == {"err": "ValueError"} else None
        if top.startswith("-") or bottom.startswith("-"): return "negative"
        if mine.endswith(" avos"): return "avos"
        if bottom == "200": return "ducentesimo"
        if "ésim" in mine.split()[-1]: return "ordinal_denominator"
    return None
# fr-* finds category_fr by name; pt-* has no category_pt and takes category.
SRC["above_maximum"] = (SRC["scientific"].split(":")[0] + " writes a number this large as a power of ten and drops its low digits; "
                        "numtag raises ValueError for a whole number above the largest value that its scale words name (numtag issue 579).")
SRC["ordinal_above_maximum"] = (f"ovos-number-parser numbers_{lang}.py repeats a scale word for the part of an ordinal above the largest scale word; "
                                "numtag raises ValueError for an ordinal above the largest value that its scale words name (numtag issue 584).")
def above_maximum(row, got):
    if got != {"err": "ValueError"}: return None
    if row["fn"] == "number" and "out" in row: return "above_maximum"
    if row["fn"] == "ordinal" and "out" in row: return "ordinal_above_maximum"
    if row["fn"] == "fraction" and row["arg"].split("/")[1].lstrip("-") == "0": return "zero_denominator"
_base = {"id": category_digits}.get(lang) or globals().get("category_" + lang.split("-")[0], category)
SRC["no_scientific"] = (f"numtag/lexicon/{lang}.json has no writer block for the scientific reading, so spell raises UnsupportedFormError, a ValueError, "
                        f"for scientific=True; ovos-number-parser numbers_{lang}.py has no scientific parameter and reads the plain number.")
def no_scientific(row, got):
    return "no_scientific" if row.get("kw", {}).get("scientific") and got == {"err": "ValueError"} and "scientific" not in (writer_block(lang) or {}) else None
sys.path.insert(0, "scripts"); import writer_rbnf
from numtag import writer as writer_module
def rbnf_form(row):
    return "ordinal" if row["fn"] == "ordinal" else "cardinal"
def rbnf_before(row, table):
    """The words of the row's number with the rules of the XML alone: with ``table``, without the replacements and the round
    texts of writer_rbnf.TABLE, else without any round text."""
    block = json.loads(json.dumps(writer_block(lang)))
    for name, spec in block["rulesets"].items():
        for rule in spec["rules"]:
            if not table or (name, rule["value"]) in writer_rbnf.TABLE[lang].get("round", {}): rule.pop("round", None)
            if table:
                for old, (new, _) in writer_rbnf.TABLE[lang].get("replace", {}).items(): rule["text"] = rule["text"].replace(new, old)
    ruleset = block["forms"][rbnf_form(row)]["variants"][0]["ruleset"]
    return writer_module.Writer(lang, block, "short", False, {}).render(ruleset, str(row["arg"]))
if lang in writer_rbnf.TABLE:
    _block = writer_block(lang)
    _rounds = writer_rbnf.TABLE[lang].get("round", {})
    _rolled = "; ".join(f"%{name} \"{rule['value']}: {rule['text']}\", the rule before it \"{rule['round']}\"" for name, spec in _block["rulesets"].items()
                         for rule in spec["rules"] if "round" in rule and (name, rule["value"]) not in _rounds)
    SRC["rbnf_rollback"] = (f"{writer_rbnf.ROLLBACK} {writer_rbnf.cldr_name(lang)}, {_rolled}: a number that is an even multiple of the "
                            "divisor of such a rule reads with the rule before it. ovos-number-parser reads the rule itself, because "
                            "unicode-rbnf 2.5.2 does not roll back.")
    SRC["rbnf_fallback"] = (f"{writer_rbnf.cldr_name(lang)}: the first digit fallback rule (\"=#,##0=\") of the rule sets of the form starts "
                            f"above the maximum {_block['forms']['cardinal']['maximum']}, so from there the rules write digits, not words. "
                            "numtag raises OutOfRangeError, a ValueError; ovos-number-parser writes the digits, or raises "
                            "NotImplementedError for an ordinal that holds digits.")
    for (_name, _value), (_text, _reason) in _rounds.items():
        SRC[f"rbnf_round_{_value}"] = (f"{writer_rbnf.cldr_name(lang)}, %{_name}: {_reason}. ovos-number-parser writes the words "
                                       "of the rule itself.")
    SRC["rbnf_table"] = (f"{writer_rbnf.cldr_name(lang)}: " + ". ".join(dict.fromkeys(
        _reason[0].upper() + _reason[1:] for _, _reason in [*writer_rbnf.TABLE[lang].get("replace", {}).values(), *_rounds.values(),
                                                            *filter(None, [writer_rbnf.TABLE[lang].get("onp_words")])]))
        + ". ovos-number-parser writes the words of the unicode-rbnf 2.5.2 rules.")
    for _kind, (_top, _reason) in writer_rbnf.TABLE[lang].get("maximum", {}).items():
        SRC[f"rbnf_maximum_{_kind}"] = (f"{writer_rbnf.cldr_name(lang)}, %{writer_rbnf.TABLE[lang][_kind]}: {_reason}. numtag raises "
                                        "OutOfRangeError, a ValueError, above it; ovos-number-parser writes the words of that rule.")
    if "rulesets" in (_entry := writer_rbnf.TABLE[lang]):
        _kept = {key: value for key, value in _entry.items()
                 if key not in ("rulesets", "replace", "round", "gender", "ordinal_gender", "year", "maximum")}
        writer_rbnf.TABLE[lang] = _kept | ({} if _entry["ordinal"] in writer_rbnf.read_xml(lang) else {"ordinal": None})
        _xml_block = writer_rbnf.block(lang)
        writer_rbnf.TABLE[lang] = _entry
        SRC["rbnf_rulesets"] = (f"numtag/lexicon/{lang}.json, the source of each writer rule set "
                                f"{', '.join('%' + _name for _name in _entry['rulesets'] if _name in _block['rulesets'])}: "
                                "a source other than CLDR gives its rules. ovos-number-parser writes the words of the "
                                "unicode-rbnf 2.5.2 rules.")
if lang == "ko":
    SRC["ko_zero"] = ("numtag/lexicon/ko.json, the ko writer: an ordinal starts at 1, and no saved source gives an ordinal of 0; "
                      "spell raises ValueError.")
def category_rbnf(row, got):
    round_key = next(((name, str(row["arg"])) for name in (writer_block(lang)["forms"][rbnf_form(row)]["variants"][0]["ruleset"],)
                      if (name, str(row["arg"])) in writer_rbnf.TABLE[lang].get("round", {})), None)
    if round_key and "out" in got and got["out"] == writer_rbnf.TABLE[lang]["round"][round_key][0].rstrip(";"):
        return f"rbnf_round_{round_key[1]}"
    if "out" in got and row.get("out") == rbnf_before(row, table=True): return "rbnf_table"
    if "out" in got and "out" in row and (words := writer_rbnf.TABLE[lang].get("onp_words")):
        if re.sub(words[0], r"\1", row["out"]) == re.sub(words[0], r"\1", got["out"]): return "rbnf_table"
    if "out" in got and "rulesets" in writer_rbnf.TABLE[lang]:
        form = _xml_block["forms"][rbnf_form(row)]
        if row.get("err") == "NotImplementedError" and row["arg"] > int(form["maximum"]): return "rbnf_rulesets"
        words = writer_module.Writer(lang, _xml_block, "short", False, {}).render(form["variants"][0]["ruleset"], str(row["arg"]))
        if row.get("out") == words.replace("\u00ad", ""): return "rbnf_rulesets"
    if "out" in got and row.get("out") == rbnf_before(row, table=False): return "rbnf_rollback"
    maximum = writer_block(lang)["forms"][rbnf_form(row)]["maximum"]
    if (got == {"err": "ValueError"} and row["arg"] > int(maximum) and "out" in row
            and rbnf_form(row) in writer_rbnf.TABLE[lang].get("maximum", {})): return f"rbnf_maximum_{rbnf_form(row)}"
    if got == {"err": "ValueError"} and row["arg"] > int(maximum) and (
            row.get("err") == "NotImplementedError" or any(char.isdigit() for char in str(row.get("out")))): return "rbnf_fallback"
    return None
def categorize(row, got):
    if lang in writer_rbnf.TABLE: return category_rbnf(row, got)
    if lang == "uk": return category_uk(row, got)
    if lang == "bg": return category_bg(row, got)
    if lang == "hr": return category_hr(row, got)
    if lang == "sk": return category_sk(row, got)
    if lang == "hu": return category_hu(row, got)
    if lang == "fi": return category_fi(row, got)
    if lang == "et": return category_et(row, got)
    if lang == "fa": return category_fa(row, got)
    if lang == "he": return category_he(row, got)
    if lang == "el": return category_el(row, got)
    if lang == "ko" and row["fn"] == "ordinal" and row["arg"] == 0: return "ko_zero"
    return no_scientific(row, got) or _base(row, got) or above_maximum(row, got)
bad = gw.mismatches(rows, {})
entries, left, count = [], [], collections.Counter()
for row, got in bad:
    c = categorize(row, got)
    if c is None: left.append((row, got)); continue
    count[c] += 1
    e = {k: row[k] for k in ("lang", "fn", "arg") }
    if "kw" in row: e["kw"] = row["kw"]
    e.update(got); e["source"] = SRC[c]; entries.append(e)
print(len(bad), "in;", len(entries), "allowed;", len(left), "left;", dict(count))
for r, g in left: print("LEFT", r["fn"], r["arg"], r.get("kw"), r.get("out", r.get("err")), "|", g)
if left:
    sys.exit(f"{len(left)} rows have no category")
path = Path(f"tests/golden/onp-writers-allow/{lang}.json")
lines = [json.dumps(e, ensure_ascii=False) for e in entries]
if "--check" in sys.argv:
    text = path.read_text(encoding="utf-8") if path.exists() else "[]"
    old = [line.rstrip(",") for line in text.strip()[1:-1].strip().split("\n") if line]
    if sorted(old) != sorted(lines):
        sys.exit(f"{path}: the {lang} entries differ from the golden rows")
elif lines:
    path.write_text("[\n" + ",\n".join(lines) + "\n]\n", encoding="utf-8")
else:
    path.unlink(missing_ok=True)

"""Write the writer block of each Arabic lect lexicon that extends ar, from the lect tables of ovos-number-parser.

usage: python scripts/writer_ar_lects.py <lect> [--check]

A lect lexicon holds only the rule sets of ar whose words its table changes. Each such rule set is the rule set of ar
with the word of the lect for each value that the table gives, and a number that the table does not give keeps the
literary word. The merged writer keeps the forms, the ordinals and the fractions of ar. A table names masculine
words: the feminine units and teens stay literary, except where a source gives the gender of the lect. A lect with a
second spelling under a variant name holds the forms of ar with that spelling added: spellings of the words inside each
number (`variants`), or a spelling that only the number itself takes (`alone`).
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import splice

LEXICONS = Path(__file__).parents[1] / "numtag/lexicon"
AR = "Papers/Languages/Semitic/Arabic/"
ONP = ("ovos-number-parser, ovos_number_parser/numbers_ar.py, the table AR_LECT_FORMS (origin/dev f3f56a0), "
       "which says of each table: ")
W = f"English Wikipedia, Levantine Arabic grammar (revision 1368977674; {AR}levantine_arabic_grammar_enwiki_rev1368977674.txt)"
B = f"English Wikibooks, Levantine Arabic/Numbers (revision 4672979; {AR}wikibooks_levantine_arabic_numbers_rev4672979.wikitext)"
NOT_SAVED = "SILVER: no saved file holds {}, so the forms are quoted from the ovos-number-parser table and not checked against the page"

# Each table maps a value to the word of the lect and the citation that ovos-number-parser writes beside it, word
# for word. acw writes the Arabic column of Omar 1975 and quotes the page before the table. A value of 3000 to 10000 gives the unit before آلاف, and a value of 11000 to 19000 the teen before ألف.
LECTS = {
    "arz": {
        "onp": "Egyptian Arabic (Cairene). Source: Adolf Dirr, Colloquial Egyptian Arabic Grammar, for the Use of Tourists, tr. W. H. Lyall, 1904, pp. 24 and 26.",
        "words": {
            2: ("اتنين", "Dirr 1904 p. 24 etnén; masc 567, sada 79"),
            3: ("تلاتة", "Dirr 1904 p. 24 telátä; sada 69, omni 88, masc 385 as تلاته"),
            8: ("تمانية", "Dirr 1904 p. 24 temányä; omni 69, sada 21, masc 10 as تمانيه"),
            11: ("حداشر", "Dirr 1904 p. 26 ḥaddášar; masc 11, sada 7, omni 17"),
            12: ("اتناشر", "Dirr 1904 p. 26 etnášar; masc 76, omni 34, sada 5"),
            13: ("تلتاشر", "Dirr 1904 p. 26 telatášar; masc 11, sada 2. masc writes the syncopated تلتاشر 11 and تلاتاشر 0, so the syncopated form ships"),
            14: ("اربعتاشر", "Dirr 1904 p. 26 arbaḥtášar; masc 10, omni 13, sada 5"),
            15: ("خمستاشر", "Dirr 1904 p. 26 ḫamastášar; omni 68, sada 12, masc 6"),
            16: ("ستاشر", "Dirr 1904 p. 26 sittášar; masc 8, sada 4, omni 2"),
            17: ("سبعتاشر", "Dirr 1904 p. 26 sab'atášar; sada 14, omni 6, masc 5"),
            18: ("تمنتاشر", "Dirr 1904 p. 26 temantášar; masc 4, omni 4, sada 2"),
            19: ("تسعتاشر", "Dirr 1904 p. 26 tis'atášar; masc 5, omni 3, sada 0"),
            30: ("تلاتين", "Dirr 1904 p. 26 telátín; omni 91, sada 26, masc 25"),
            80: ("تمانين", "Dirr 1904 p. 26 tamánín; omni 37, masc 22, sada 14"),
            100: ("مية", "Dirr 1904 p. 26 míya; sada 2154, omni 200, masc 950 as ميه"),
            200: ("ميتين", "Dirr 1904 p. 26 mítén; sada 800, masc 47, omni 41"),
            300: ("تلتمية", "Dirr 1904 p. 26 tultêmíya; sada 13, omni 3, masc 22 as تلتميه"),
            400: ("ربعمية", "Dirr 1904 p. 26 rub'êmíyä; sada 9, omni 3, masc 3 as ربعميه"),
            500: ("خمسمية", "Dirr 1904 p. 26 ḫumsêmíyä; sada 514, omni 8, masc 10 as خمسميه"),
            600: ("ستمية", "Dirr 1904 p. 26 suttêmíyä; sada 37, omni 3 as ستميه, masc 5 as ستميه"),
            700: ("سبعمية", "Dirr 1904 p. 26 sub'êmíyä; sada 79, omni 3, masc 8 as سبعميه"),
            800: ("تمنمية", "Dirr 1904 p. 26 tumnêmíyä; thin: sada 1, omni 6 as تمنميه, masc 2 as تمنميه"),
            900: ("تسعمية", "Dirr 1904 p. 26 tus'êmíyä; sada 110, omni 5 as تسعميه, masc 10 as تسعميه"),
        },
    },
    "acw": {
        "onp": "Hijazi Arabic (urban Jidda). Source: Margaret K. Omar, Saudi Arabic Basic Course: Urban Hijazi Dialect, Foreign Service Institute, 1975.",
        "words": {
            2: ("اثنين", "Omar 1975 printed p. 59 (PDF p. 76): Arabic column «اثنين», transliteration \"itneen\". The table writes «اتنين», \"Omar 1975 p. 59 itneen; SADA n=79\""),
            3: ("ثلاثة", "Omar 1975 printed p. 59 (PDF p. 76): Arabic column «ثلاثة», transliteration \"talaata\". The table writes «تلاتة», \"Omar 1975 p. 59 talaata; SADA n=69\""),
            8: ("ثمانية", "Omar 1975 printed p. 59 (PDF p. 76): Arabic column «ثمانية», transliteration \"tamanya\". The table writes «تمنية», \"Omar 1975 p. 59 tamanya; SADA n=12\""),
            11: ("إحدعش", "Omar 1975 printed p. 59 (PDF p. 76): Arabic column «إحدعش», transliteration \"iHda9š\", the Arabic printed with vowel marks. The table writes «إحدعش», \"Omar 1975 p. 59 iHda9š; SADA n=22\""),
            12: ("إثنعش", "Omar 1975 printed p. 59 (PDF p. 76): Arabic column «إثنعش», transliteration \"itna9š\". The table writes «اتنعش», \"Omar 1975 p. 59 itna9š; SADA n=1\""),
            13: ("ثلثعش", "Omar 1975 printed p. 68 (PDF p. 85): Arabic column «ثلثعش», transliteration \"talaṭa9š\". The table writes «تلاطعش», \"Omar 1975 p. 68 talaṭṭa9š; SADA n=1\": it misquotes the page, which prints \"talaṭa9š\""),
            14: ("اربعتعش", "Omar 1975 printed p. 68 (PDF p. 85): Arabic column «اربعتعش», transliteration \"arba9ṭa9š\". The table writes «اربعطعش», \"Omar 1975 p. 68 arba9ṭa9š; SADA n=12\""),
            15: ("خمستعش", "Omar 1975 printed p. 68 (PDF p. 85): Arabic column «خمستعش», transliteration \"xamasṭa9š\". The table writes «خمسطعش», \"Omar 1975 p. 68 xamasṭa9š; SADA n=36\""),
            16: ("ستّعش", "Omar 1975 printed p. 68 (PDF p. 85): Arabic column «ستّعش», transliteration \"siṭṭa9š\", the Arabic printed with the shadda. The table writes «سطعش», \"Omar 1975 p. 68 siṭṭa9š; SADA n=5\""),
            17: ("سبعتعش", "Omar 1975 printed p. 68 (PDF p. 85): Arabic column «سبعتعش», transliteration \"saba9ṭa9š\". The table writes «سبعطعش», \"Omar 1975 p. 68 saba9ṭa9š; SADA n=28\""),
            18: ("ثمنتعش", "Omar 1975 printed p. 68 (PDF p. 85): Arabic column «ثمنتعش», transliteration \"tamanṭa9š\". The table writes «تمنطعش», \"Omar 1975 p. 68 tamanṭa9š; SADA n=2\""),
            19: ("تسعتعش", "Omar 1975 printed p. 68 (PDF p. 85): Arabic column «تسعتعش», transliteration \"tisa9ṭa9š\". The table writes «تسعطعش», \"Omar 1975 p. 68 tisa9ṭa9š; SADA n=11\""),
            30: ("ثلاثين", "Omar 1975 printed p. 68 (PDF p. 85): Arabic column «ثلاثين», transliteration \"talaatiin\". The table writes «تلاتين», \"Omar 1975 p. 68 talaatiin; SADA n=26\""),
            80: ("ثمانين", "Omar 1975 printed p. 68 (PDF p. 85): Arabic column «ثمانين», transliteration \"tamaniin\". The table writes «تمانين», \"Omar 1975 p. 68 tamaniin; SADA n=14\""),
            100: ("مية", "Omar 1975 printed p. 68 (PDF p. 85): Arabic column «مية», transliteration \"miyya\". The table writes «مية», \"Omar 1975 p. 68 miyya; SADA n=2154\""),
            200: ("ميتين", "Omar 1975 printed p. 68 (PDF p. 85): Arabic column «ميتين», transliteration \"miyyateen*\"; p. 69: \"*A common alternate form is /miiteen/\". The table writes «ميتين», \"Omar 1975 p. 69 miyyateen, \"a common alternate form is /miiteen/\"; SADA n=800\""),
            300: ("ثلثمية", "Omar 1975 printed p. 69 (PDF p. 86): Arabic column «ثلثمية», transliteration \"talatmiyya\". The table writes «تلتمية», \"Omar 1975 p. 69 talatmiyya; SADA n=13\""),
            400: ("اربعمية", "Omar 1975 printed p. 69 (PDF p. 86): Arabic column «اربعمية», transliteration \"arba9miyya\". The table writes «اربعمية», \"Omar 1975 p. 69 arba9miyya; SADA n=70\""),
            500: ("خمسمية", "Omar 1975 printed p. 69 (PDF p. 86): Arabic column «خمسمية», transliteration \"xamsmiyya*\". The table writes «خمسمية», \"Omar 1975 p. 69 xamsmiyya; SADA n=514\""),
            600: ("ستمية", "Omar 1975 printed p. 69 (PDF p. 86): Arabic column «ستمية», transliteration \"sittmiyya*\"; the printed cell shows no dots under its ي. The table writes «ستمية», \"Omar 1975 p. 69 sittmiyya; SADA n=37\""),
            700: ("سبعمية", "Omar 1975 printed p. 69 (PDF p. 86): Arabic column «سبعمية», transliteration \"sab9miyya*\". The table writes «سبعمية», \"Omar 1975 p. 69 sab9miyya; SADA n=79\""),
            800: ("ثمنمية", "Omar 1975 printed p. 69 (PDF p. 86): Arabic column «ثمنمية», transliteration \"tamanmiyya*\". The table writes «تمنمية», \"Omar 1975 p. 69 tamanmiyya; SADA n=1\""),
            900: ("تسعمية", "Omar 1975 printed p. 69 (PDF p. 86): Arabic column «تسعمية», transliteration \"tis9miyya*\". The table writes «تسعمية», \"Omar 1975 p. 69 tis9miyya; SADA n=110\""),
        },
    },
    "afb": {
        "onp": "Gulf Arabic (Abu Dhabi data). Source: Hamdi A. Qafisheh, Basic Gulf Arabic, Based on Colloquial Abu Dhabi Arabic, University of Arizona, 1970, glossary.",
        "words": {
            11: ("حدعش", "Qafisheh 1970 p. 298 ḥdaʕʃ; SADA n=17"),
            12: ("ثنعش", "Qafisheh 1970 p. 305 θnaʕʃ; SADA n=2"),
            13: ("ثلاطعش", "Qafisheh 1970 p. 305 θalaṭṭaʕʃ; SADA n=8"),
            14: ("اربعطعش", "Qafisheh 1970 p. 293 'arbaʕṭaʕʃ; SADA n=12"),
            15: ("خمسطعش", "Qafisheh 1970 p. 306 xamsṭaʕʃ; SADA n=36"),
            16: ("سطعش", "Qafisheh 1970 p. 303 siṭṭaʕʃ; SADA n=5"),
            17: ("سبعطعش", "Qafisheh 1970 p. 302 sabaʕṭaʕʃ; SADA n=28"),
            18: ("ثمنطعش", "Qafisheh 1970 p. 305 θamanṭaʕʃ; SADA n=18"),
            19: ("تسعطعش", "Qafisheh 1970 p. 304 tisaʕṭaʕʃ; SADA n=11"),
            100: ("مية", "Qafisheh 1970 p. 301 miya; SADA n=2154"),
            200: ("ميتين", "Qafisheh 1970 p. 301 miyateen; SADA n=800"),
            300: ("ثلاثمية", "Qafisheh 1970 p. 305 θalaθmiya; SADA n=177"),
            400: ("اربعمية", "Qafisheh 1970 p. 293 'arbaʕmiya; SADA n=70"),
            500: ("خمسمية", "Qafisheh 1970 p. 306 xamsmiya; SADA n=514"),
            600: ("ستمية", "Qafisheh 1970 p. 303 sitmiya; SADA n=37"),
            700: ("سبعمية", "Qafisheh 1970 p. 302 sabaʕmiya; SADA n=79"),
            800: ("ثمنمية", "Qafisheh 1970 p. 305 θamanmiya; SADA n=16"),
            900: ("تسعمية", "Qafisheh 1970 p. 304 tisiʕmiya; SADA n=110"),
        },
    },
    "ars": {
        "onp": "Eastern Province Saudi Arabic, shipped under the Najdi code. Only 12, 100 and the spoken half نص (_SPOKEN_HALF_LOOKUP) come from a Najdi source: Bruce Ingham, Najdi Arabic: Central Arabian, John Benjamins, 1994, quoted from Google Books search-inside snippets of its preview (book id t1W7sEB_Kg8C), whose text layer drops the underline and underdot of the transcription (\"talat\" is ṯalāṯ; p. 14 lists the voiceless dental fricative among the consonants); Ingham's p. 171 also agrees on 300. Every other form is from the Eastern Province: Merrill Y. Van Wagoner et al., Spoken Arabic (Saudi), Spoken Language Services, 1977, a course whose dialogues are set in Dhahran, read on the page images of the archive.org scan. The teens are written with ط after Habaka J. Feghali, Gulf Arabic: The Dialects of Kuwait, Bahrain, Qatar, UAE, and Oman, Dunwoody Press, 2008, p. 57: \"it is very common in all Gulf dialects to realize the //-t-// in numbers 13 to 19 as an emphatic //-ṭ-//, e.g., //θamanṭaʕʃar// eighteen\". No source prints these numerals in Arabic script; each spelling below transcribes the cited form letter for letter.",
        "words": {
            11: ("احدعش", "Van Wagoner 1977 p. 135 iHdaʿsh"),
            12: ("ثنعش", "Ingham 1994 p. 56 \"tnaʻaš rajjāl\" twelve men; Van Wagoner p. 135 ithnaʿsh"),
            13: ("ثلاثطعش", "Van Wagoner 1977 p. 135 thalaat taʿsh"),
            14: ("اربعطعش", "Van Wagoner 1977 p. 135 arbaʿ taʿsh"),
            15: ("خمسطعش", "Van Wagoner 1977 p. 135 khams taʿsh"),
            16: ("ستطعش", "Van Wagoner 1977 p. 135 sitt taʿsh"),
            17: ("سبعطعش", "Van Wagoner 1977 p. 135 sabiʿ taʿsh"),
            18: ("ثمانطعش", "Van Wagoner 1977 p. 135 thimaan taʿsh"),
            19: ("تسعطعش", "Van Wagoner 1977 p. 135 tisʿ taʿsh"),
            100: ("مية", "Ingham 1994 p. 56 \"myat rajjāl\" a hundred men; Van Wagoner p. 136 miya"),
            200: ("ميتين", "Van Wagoner 1977 p. 136 miyatayn"),
            300: ("ثلاث مية", "Van Wagoner 1977 p. 136 thalaath miya; Ingham 1994 p. 171 \"talat imyat iryāl\""),
            400: ("اربع مية", "Van Wagoner 1977 p. 136 arbaʿ miya"),
            500: ("خمس مية", "Van Wagoner 1977 p. 136 khams miya"),
            600: ("ست مية", "Van Wagoner 1977 p. 136 sitt miya"),
            700: ("سبع مية", "Van Wagoner 1977 p. 136 sabiʿ miya"),
            800: ("ثمان مية", "Van Wagoner 1977 p. 136 thimaan miya"),
            900: ("تسع مية", "Van Wagoner 1977 p. 136 tisiʿ miya"),
        },
    },
    "ary": {
        "onp": "Moroccan Arabic (Darija). Source: the English Wiktionary Moroccan Arabic number entries, each a {{number box|ary|N}} page with its {{ary-numeral}} line and its IPA, listed in the page Appendix:Moroccan Arabic numerals (revision 75382086); the forms are written without vowel marks. The entries give two words for 2, تنين and جوج; تنين is written, the one the entry for 22 uses. The entries for 4 and 40 are ربعة and ربعين, with أربعة and أربعين as the alternative forms. A number with no entry keeps its literary word, as do 5-7, 9, 10, 20, 50, 60, 70, 90, 1000, 2000 and the singular million, which are spelled alike. The entry for مليون gives the plural ملاين, which the table does not write: the millions above one keep the literary plural.",
        "words": {
            2: ("تنين", "ary تنين {{ary-numeral|head=تنِين|tr=tnīn}}; تنين وعشرين \"tnīn u ʕašrīn\" 22"),
            3: ("تلاتة", "ary تلاتة {{ary-numeral|tr=tlāta}}"),
            4: ("ربعة", "ary ربعة {{ary-numeral|tr=rabʕa|f=ربع}}; أربعة \"alternative form of ربعة\""),
            8: ("تمنية", "ary تمنية {{ary-numeral|tr=tmanya|f=تمان}}"),
            11: ("حداش", "ary حداش {{ary-numeral|tr=ḥdāš}}"),
            12: ("تناش", "ary تناش {{ary-numeral|tr=tnāš}}"),
            13: ("تلتاش", "ary تلتاش {{ary-numeral|tr=tlattāš}}"),
            14: ("ربعتاش", "ary ربعتاش {{ary-numeral|tr=rbaʕtāš}}"),
            15: ("خمستاش", "ary خمستاش {{ary-numeral|head=خْمَستاش|tr=ḵmastāš}}"),
            16: ("ستاش", "ary ستاش {{ary-numeral|tr=sittāš}}"),
            17: ("سبعتاش", "ary سبعتاش {{ary-numeral|tr=sbaʕtāš}}"),
            18: ("تمنتاش", "ary تمنتاش {{ary-numeral|tr=tmantāš}}"),
            19: ("تسعتاش", "ary تسعتاش {{ary-numeral|tr=tsaʕtāš}}"),
            30: ("تلاتين", "ary تلاتين {{ary-numeral|tr=tlātīn}}"),
            40: ("ربعين", "ary ربعين {{ary-numeral|tr=rabʕīn}}; أربعين alternative"),
            80: ("تمانين", "ary تمانين {{ary-numeral|tr=tmānīn}}"),
            100: ("مية", "ary مية {{ary-numeral|head=مية|tr=myā|cons=مْيَة|constr=myat|cons2=مِية}}"),
            200: ("ميتين", "ary ميتين {{ary-numeral|head=مْيَتَيْن|head2=مْيَتِين|head3=مِيتِين}}"),
            300: ("تلتمية", "ary تلتمية {{ary-numeral|tr=taltimya}}"),
            400: ("ربعمية", "ary ربعمية {{ary-numeral|tr=rabʕamya}}"),
            500: ("خمسمية", "ary خمسمية {{ary-numeral|tr=xamsamya}}"),
            600: ("ستمية", "ary ستمية {{ary-numeral|tr=sittimya}}"),
            700: ("سبعمية", "ary سبعمية {{ary-numeral|tr=sabʕamya}}"),
            800: ("تمنمية", "ary تمنمية {{ary-numeral|tr=tamnamya}}"),
            900: ("تسعمية", "ary تسعمية {{ary-numeral|tr=tisʕamya}}"),
            10000: ("عشر آلاف", "ary عشر آلاف {{ary-numeral|tr=ʕašr ʔālāf}}"),
            100000: ("مية ألف", "ary مية ألف {{ary-numeral|tr=myat ʔalf}}"),
        },
    },
    "aeb": {
        "onp": "Tunisian Arabic. Sources, read as raw wikitext: (N) English Wikipedia \"Tunisian Arabic morphology\", Numerals, Cardinals, revision 1383344607, a table with the Arabic script of each number, citing Ben Abdelkader 1977, \"Peace Corps English-Tunisian Arabic Dictionary\", and Biţuna 2011, \"The Morpho-Syntax of the Numeral in the Spoken Arabic of Tunis\", Romano-Arabica 8-11, pp. 25-42; (M) English Wikipedia \"Tunisian Arabic\", revision 1384869026, a paragraph on the numbers 11 to 19 \"pronounced as one word\" with the suffix طاش, citing Gibson 2011, \"Tunis Arabic\". The forms are written without vowel marks. Only the numbers N or M spell differently from the literary word have a row: 2, 3, 8, the tens and 1000 and up are spelled like it, and N gives 500, 600 and 800 only by the pattern of 300, 400, 700 and 900, so they keep the literary word.",
        "words": {
            11: ("احداش", "N \"ḥdāc احداش\"; M \"احداش aḥdāš\""),
            12: ("اثناش", "N \"ŧnāc اثناش\"; M \"اثناش θṇāš\""),
            13: ("ثلطاش", "M \"ثلطّاش θlaṭṭāš\"; N \"ŧluṭṭāc ثلظّاش\" (its Arabic has ظ, its romanisation ṭ)"),
            14: ("أربعطاش", "M \"أربعطاش aṛbaʿṭāš\"; N \"arbaɛṭāc اربعطاش\""),
            15: ("خمسطاش", "N \"xumsṭāc خمسطاش\"; M \"خمسطاش xmasṭāš\""),
            16: ("سطاش", "M \"سطّاش sitṭāš\"; N \"sutṭāc سطّاش\""),
            17: ("سبعطاش", "N \"sbaɛṭāc سبعطاش\"; M \"سبعطاش sbaʿṭāš\""),
            18: ("ثمنطاش", "N \"ŧmanṭāc ثمنطاش\"; M \"ثمنطاش θmanṭāš\""),
            19: ("تسعطاش", "N \"tsaɛṭāc تسعطاش\"; M \"تسعطاش tsaʿṭāš\""),
            100: ("مية", "N \"mya مية\""),
            200: ("ميتين", "N \"mītīn ميتين\""),
            300: ("ثلاثة مية", "N \"ŧlāŧamya ثلاثة مية\""),
            400: ("أربعة مية", "N, the example 123456789, \"وأربعة مية\" \"arbɛa mya\""),
            700: ("سبعة مية", "N, the example 123456789, \"وسبعة ميه\" \"sabɛa mya\""),
            900: ("تسعة مية", "N, the example 1956, \"الف وتسعة مية وستّة وخمسين\" \"alf w tisɛamya w sitta w xamsīn\""),
        },
    },
    "arq": {
        "onp": "Algerian Arabic. Source: Belkassem Ben Sedira, Dictionnaire français-arabe (dialecte d'Algérie), Algiers, 1882, \"Notions élémentaires de grammaire arabe\", Nombres, pp. XLIII-XLV, read on the page images of the archive.org scan (item dictionnaire-francais-arabe-dialecte-d-al, PDF pages 55-57). The book prints each number in Arabic script beside its French transliteration; each form below is the printed Arabic, without vowel marks, and the comment gives the transliteration. 300 and 400 are printed as two words and written as one, as in the other tables. Only the numbers whose printed word differs from the literary one have a row. 500-900 and 3000 have none: the page gives no 500-900, and its Arabic for 3000 (\"ثلثة الاف\", transliterated \"thelth alaf\") writes a ة where the transliteration has none.",
        "words": {
            11: ("احداش", "Ben Sedira 1882 p. XLIV h'adâch"),
            12: ("اثناش", "Ben Sedira 1882 p. XLIV thnâch"),
            13: ("ثلثاش", "Ben Sedira 1882 p. XLIV thelethâch"),
            14: ("اربعتاش", "Ben Sedira 1882 p. XLIV arbâtâch"),
            15: ("خمستاش", "Ben Sedira 1882 p. XLIV khamstâch"),
            16: ("ستاش", "Ben Sedira 1882 p. XLIV settâch"),
            17: ("سبعتاش", "Ben Sedira 1882 p. XLIV sebâtâch"),
            18: ("ثمنتاش", "Ben Sedira 1882 p. XLIV thementâch"),
            19: ("تسعتاش", "Ben Sedira 1882 p. XLIV tsâtâch"),
            100: ("مية", "Ben Sedira 1882 p. XLV mia"),
            200: ("ميتين", "Ben Sedira 1882 p. XLV mitein"),
            300: ("ثلثمية", "Ben Sedira 1882 p. XLV thelth mia, printed as two words"),
            400: ("اربعمية", "Ben Sedira 1882 p. XLV arbâ mia, printed as two words"),
        },
    },
    "apc": {
        "onp": "Levantine Arabic (ISO 639-3 apc, which absorbed ajp). Sources, all read as raw wikitext: (W) English Wikipedia \"Levantine Arabic grammar\", Numerals, revision 1368977674, a table that cites Elihai 2011 pp. 57-59 and 107-108 and Brustad & Zuniga 2019 pp. 414-415; (B) English Wikibooks \"Levantine Arabic/Numbers\", revision 4672979; (T) the English Wiktionary entries for the number words (North Levantine apc, South Levantine ajp). The forms are written without vowel marks, as in arz. The independent form of a unit is written, and the form before a noun only where a source writes it: the hundreds and 11000-19000. The hundreds 400-900 are one word, like W's 300, with the attributive unit and مية joined; B spaces them. A number no source gives keeps its literary word, and so do 4-7, 9, 10, 20, 40, 50, 60, 70 and 90, which are spelled alike. No apc source gives a million word, so the millions keep the literary word.",
        "words": {
            2: ("تنين", "W \"تنين tnēn\"; B \"تنين tnēn\"; T تنين apc and ajp {{apc-numeral|g=m|tr=tnēn|f=تنتين}}"),
            3: ("تلاتة", "W \"تلاتة talāte (South), تلاتة tlēte (North)\"; B \"تلاتة tlāte (N) talāte (S)\""),
            8: ("تمانية", "W \"تمانية tamānye (South), تمانة tmēne (North)\"; B \"تمانية / تمانة\"; T تمانية ajp tamanye. The South spelling ships"),
            11: ("حدعش", "W \"احدعش (i)ḥdaʕš\"; B \"حدعش ḥdaʕš\"; T حدعش ajp, احدعش \"alternative spelling of حدعش\""),
            12: ("تنعش", "W \"تنعش tnaʕš\"; B \"تنعش tnaʕš\"; T تنعش ajp {{ajp-IPA|tnaš}}"),
            13: ("تلتعش", "B \"تلتّعش t(a)lattaʕš\"; T تلتعش ajp {{ajp-numeral}} number box 13, \"ثَلَاثَةَ عَشَرَ\""),
            14: ("أربعتعش", "B \"أربعتش 'arbaʕtaʕš\" (its Arabic cell drops the ع that its romanisation has); T أربعتعش ajp 14"),
            15: ("خمستعش", "B \"خمستعش ḫamᵉstaʕš\"; T خمستعش ajp 15"),
            16: ("ستعش", "B \"ستّعش sittaʕš\"; T ستعش ajp 16"),
            17: ("سبعتعش", "B \"سبعتعش sabᵉʕtaʕš\"; T سبعتعش ajp 17"),
            18: ("تمنتعش", "B \"تمنتعش t(a)mantaʕš\"; T تمنتعش ajp 18"),
            19: ("تسعتعش", "B \"تسعتعش tisᵉʕtaʕš\"; T تسعتعش ajp 19"),
            30: ("تلاتين", "W \"تلاتين talatīn (South) / tlētīn (North)\"; B \"تلاتين t(a)lātīn\"; T تلاتين apc and ajp"),
            80: ("تمانين", "B \"تمانين t(a)mānīn\"; T تمانين apc tmēnīn, ajp tamānīn"),
            100: ("مية", "W \"مية miyye\"; B \"ميّة miyye\"; T مية ajp head مِيّة"),
            200: ("ميتين", "W \"ميتين mītēn\"; B \"ميتين mītēn\"; T ميتين ajp"),
            300: ("تلتمية", "W \"تلتمية t(a)lat-miyye\"; B \"تلت ميّة t(a)lat-miyye\"; T تلتمية ajp"),
            400: ("أربعمية", "B \"أربع ميّة 'arbaʕ-miyye\": \"attributive form + ميّة\"; W attributive column \"أربع ʾarbaʕ\""),
            500: ("خمسمية", "B pattern \"attributive form + ميّة\", \"... 900\"; W attributive column \"خمس ḵams\""),
            600: ("ستمية", "B pattern; W attributive column \"ست sitt\"; B \"ستّ sitt\""),
            700: ("سبعمية", "B pattern; W attributive column \"سبع sabʕ\""),
            800: ("تمنمية", "B pattern; W attributive column \"تمن taman/tman\"; B \"تمن\""),
            900: ("تسعمية", "B pattern; W attributive column \"تسع tisʕ\""),
            3000: ("تلتة آلاف", "W \"تلتة آلاف t(a)latt‿ālāf\"; B \"تلت آلاف t(a)lat t-ālāf\""),
            11000: ("حدعشر ألف", "W \"إحدشر ألف ʾiḥdaʕšar ʾalf\" (its Arabic cell drops the ع); B \"11,000-999,000 are created with attributive form of the number followed by ألف\", attributive 11 \"حدعشر\""),
            12000: ("تنعشر ألف", "B attributive 12 \"تنعشر tnaʕšar\" + ألف"),
            13000: ("تلتعشر ألف", "B attributive 13 \"تلتّعشر t(a)lattaʕšar\" + ألف"),
            14000: ("أربعتعشر ألف", "B attributive 14 \"أربعتشر 'arbaʕtaʕšar\" (the ع is in its romanisation) + ألف"),
            15000: ("خمستعشر ألف", "B attributive 15 \"خمستعشر ḫamᵉstaʕšar\" + ألف"),
            16000: ("ستعشر ألف", "B attributive 16 \"ستّعشر sittaʕšar\" + ألف"),
            17000: ("سبعتعشر ألف", "B attributive 17 \"سبعتعشر sabᵉʕtaʕšar\" + ألف"),
            18000: ("تمنتعشر ألف", "B attributive 18 \"تمنتعشر t(a)mantaʕšar\" + ألف"),
            19000: ("تسعتعشر ألف", "B attributive 19 \"تسعتعشر tisᵉʕtaʕšar\" + ألف"),
        },
    },
}
LECTS["arz"].update(name="Egyptian Arabic", silver=NOT_SAVED.format("Dirr 1904"))
LECTS["acw"].update(name="Hijazi Arabic", silver=(
    f"The words are read from the page images of {AR}omar1975_fsi_saudi_hijazi_studenttext.pdf: printed p. 59 (PDF "
    "p. 76), p. 68 (PDF p. 85) and p. 69 (PDF p. 86). Each page prints an Arabic column beside the transliteration. The "
    "writer writes that column without its vowel marks and keeps the shadda of «ستّعش». The table spells its words from "
    "the transliteration («اتنين», «تلاطعش»), and the lexicon reads those spellings too"))
# A second spelling of a lect under a variant name: each value with its word and its citation.
P68 = "Omar 1975 printed p. 68 (PDF p. 85): transliteration \"{}\", Arabic column «{}»"
SADA = f"SADA ({AR}sada22_hijazi_rows_with_ta_teens_datasets_server.jsonl), a speaker with the label Hijazi, "
NO_ROW = ". SILVER: no source that was read prints «{}» for Hijazi"
EMPHATIC = {"name": "emphatic", "words": {
    13: ("تلطعش", P68.format("talaṭa9š", "ثلثعش") + ". The table writes «تلاطعش», with an ا where the page has a short a. "
         + SADA + "train row 23801 and validation row 2796, has «ثلاثطعشر» for 13 («عمره ثلاثطعشر سنه», «عمري ثلاثطعشر سنة»), "
         "with «ث», a long vowel and a last «ر» before the noun; the word here keeps the consonants and the short a of "
         "the page" + NO_ROW.format("تلطعش")),
    14: ("اربعطعش", P68.format("arba9ṭa9š", "اربعتعش") + "; " + SADA + "validation row 1523: «مول الاربعطعش»"),
    15: ("خمسطعش", P68.format("xamasṭa9š", "خمستعش") + ". " + SADA + "train row 12699, has the word only with a last «ر» "
         "before a noun («بخمسطعشر ريال»), and en.wiktionary «خمستعش», revision 91168415, lists «خمسطعش» for South Levantine "
         "(\"{{alter|ajp|خمسطعش|tr=ḵamsṭaʕš}}\")" + NO_ROW.format("خمسطعش")),
    16: ("سطعش", P68.format("siṭṭa9š", "ستّعش") + "; " + SADA + "train row 7524: «خمسة وعشرين سطعش». The word does not write "
         "the doubled ṭ of the transliteration"),
    17: ("سبعطعش", P68.format("saba9ṭa9š", "سبعتعش") + "; " + SADA + "validation row 1522: «عام الفين وسبعطعش»"),
    18: ("تمنطعش", P68.format("tamanṭa9š", "ثمنتعش") + NO_ROW.format("تمنطعش")),
    19: ("تسعطعش", P68.format("tisa9ṭa9š", "تسعتعش") + NO_ROW.format("تسعطعش")),
}, "source": (
    "The transliteration has the velarized ṭ in 13 to 19. The Arabic column does not print the spelling with «ط»: it "
    "has «ت». Omar 1975 printed p. x (PDF p. 10): \"It was decided to write this textbook using a transcription system "
    "rather than the Arabic alphabet because the alphabet cannot accurately represent the pronunciation of all words "
    "in the dialect\", and \"The Arabic alphabet has been added, however, as a supplement to the dialogues, drills, "
    "and some vocabulary lists, and is intended for use by the native-speaking instructor. The spelling of some words "
    "has been changed to reflect colloquial speech.\" The letter table on printed p. xi (PDF p. 11) has the row «ط», "
    "ṭ, \"not in English; t pronounced with the back of the tongue raised\", so ṭ is «ط». Printed p. xiv (PDF p. 14), "
    "\"Contrasts between /t/ and /ṭ/\": tiin «تين», ṭiin «طين»; gatal «قتل», giṭaar «قطار» "
    f"({AR}omar1975_px_transcription_system_pdf10_110dpi.png, {AR}omar1975_pxi_letter_table_pdf11_110dpi.png, "
    f"{AR}omar1975_pxiv_velarized_consonants_pdf14_110dpi.png). The spelling writes the consonants of the "
    "transliteration, ṭ as «ط», and no short vowel. The transcripts of SADA, the public copy MohamedRashad/SADA22 on "
    "Hugging Face, print «اربعطعش», «سطعش» and «سبعطعش» for speakers with the label Hijazi; the file holds each row "
    "with that label whose text has «طعش». The spelling of the Arabic column is the first one, because the writer of "
    "the lect follows that column")}
P59 = "Omar 1975 printed p. 59 (PDF p. 76): transliteration \"{}\", Arabic column «{}»"
P69 = P59.replace("p. 59 (PDF p. 76)", "p. 69 (PDF p. 86)")
COLLOQUIAL = {"name": "colloquial", "roots": ("cardinal-m", "cardinal-m-o"), "words": {
    2: ("اتنين", P59.format("itneen", "اثنين")),
    3: ("تلاتة", P59.format("talaata", "ثلاثة")),
    8: ("تمانية", P59.format("tamanya", "ثمانية") + ". The long ا is that of the column: the transliteration has a short a, and "
        "the table writes «تمنية», which the lexicon reads too"),
    12: ("إتنعش", P59.format("itna9š", "إثنعش")),
    **EMPHATIC["words"],
    30: ("تلاتين", P68.format("talaatiin", "ثلاثين")),
    80: ("تمانين", P68.format("tamaniin", "ثمانين") + ". The long ا is that of the column: the transliteration has a short a"),
    300: ("تلتمية", P69.format("talatmiyya", "ثلثمية")),
    800: ("تمنمية", P69.format("tamanmiyya*", "ثمنمية")),
}, "source": (
    "The rule: each word is the word of the Arabic column with the consonants of its transliteration, by the letter table "
    "of printed pp. x-xi (PDF pp. 10-11). The table gives «ت» for t and «ط» for ṭ. It has no «ث», and the column writes «ث» "
    "where the transliteration has t (\"talaata\", «ثلاثة»). 13 to 19 are the words of the spelling emphatic. The book gives no "
    "feminine count of its own, so a feminine number and an ordinal have no colloquial spelling. SILVER: no "
    "source that was read prints these words for Hijazi. In SADA, the public copy MohamedRashad/SADA22 on Hugging Face, "
    "no row with the label Hijazi has «تلاتة», «اتنين», «تمانية», «تمنية», «تلاتين», «تمانين», «تلتمية» or «تمنمية», and the rows write "
    "«ثلاثة» (train row 7745), «اثنين» (train row 22957) and «ثمانية» (train row 16287)")}
LECTS["acw"]["variants"] = [EMPHATIC, COLLOQUIAL]
LECTS["afb"].update(name="Gulf Arabic", silver=(
    f"The OCR text {AR}qafisheh1970_basic_gulf_arabic_abu_dhabi_eric_djvu.txt holds the glossary lines \"saba°ta°s "
    "seventeen\", \"xamsta® fs fifteen\", \"saba°miya seven hundred\" and \"xamsmiya five hundred\", and the vocabulary of "
    "p. 68 \"miya\", \"miyateen\", \"xamsmiya 500\", \"sitmiya 600\", \"tisi°miya 900\". SILVER: the OCR drops the "
    "underdot, so the ط of 13 to 19 is not checked, and the other glossary lines are not legible in the OCR"))
LECTS["ars"].update(name="Najdi Arabic", silver=(
    f"Feghali 2008 ({AR}feghali2008_gulf_arabic_dunwoody.pdf), printed p. 57 (PDF p. 44): \"it is very common in all "
    "Gulf dialects to realize the //-t-// in numbers 13 to 19 as an emphatic //-ṭ-//, e.g., //θamanṭaʕʃ// eighteen\", "
    "so the ط of 13 to 19 has a source; the table quotes the example as \"//θamanṭaʕʃar//\", and the page prints "
    "\"//θamanṭaʕʃ//\". " + NOT_SAVED.format("Ingham 1994 or Van Wagoner 1977")))
LECTS["ary"].update(name="Moroccan Arabic", silver=NOT_SAVED.format("the Wiktionary entries"))
LECTS["aeb"].update(name="Tunisian Arabic", silver=NOT_SAVED.format("the two Wikipedia revisions"))
LECTS["arq"].update(name="Algerian Arabic", silver=NOT_SAVED.format("Ben Sedira 1882"))
LECTS["apc"].update(name="Levantine Arabic", silver=(
    f"The table of {W} holds the cited cells of W; {B} holds those of B. SILVER: no saved file holds the Wiktionary "
    "entries (T)"))
M = f"Maknuune v1.0.1, modern Palestinian ({AR}maknuune-v1.0.1_palestinian_lexicon.tsv)"
LECTS["apc"]["decimal"] = {"word": "فاصلة", "places": 3, "read": "digits", "source": (
    M + ", row 24104 \"فَاصْلِة\" (NOUN:FS), gloss \"comma\". SILVER: each digit after the word reads as one cardinal; "
    "no saved source spells the decimals of a Levantine number")}
# A source that gives the feminine of a lect: the feminine value and its word, and the first value from which the
# feminine is the masculine.
LECTS["apc"]["feminine"] = {"words": {2: "تنتين"}, "same_from": 3, "source": (
    W + ", Numerals: \"Number one and two have a masculine and feminine form.\", \"Numbers larger than 3 do not have "
    "gender\", and the table cells \"{{wikt-lang|apc|تنتين‎}} {{translit|apc|tintēn}}\" (2, f) and \"! colspan=\"2\" "
    "| 3 / ٣\", one cell for both genders. 1 has the feminine واحدة of ar")}
# A source that gives the unit before a noun: each value from 3 to 10 whose word before the scale nouns from 10^6 up is
# not the word of ar. The teens before these nouns are those of the table before ألف.
H = f"Haddad & Albright, Spoken Arabic of Palestine (1927; {AR}haddad_albright1927_spoken_arabic_of_palestine.pdf)"
LECTS["apc"]["before_noun"] = {
    "words": {3: "تلت", 4: "أربع", 5: "خمس", 6: "ست", 7: "سبع", 8: "تمن", 9: "تسع", 10: "عشر"}, "source": (
        H + ", p. 20 §6: \"If a noun should follow a number from three to ten the ة at the end of the number is dropped\" "
        "(ثلاث دفاتر, أربع غروش, خمس محارم), and pp. 20-21 §7: \"The numbers 11 to 19 take the ending ـَر when followed by "
        "a noun\" (ثلاتَّعشر ولد 13 boys). " + W + ", Numerals: \"numbers between 3 and 10 lose their final vowel before a "
        "noun\", and the column \"Followed by noun\" gives تلت, أربع, خمس, ست, سبع, تمن, تسع and عشر, the spellings of this "
        "rule set. ألف is an exception: \"Before a small set of nouns (e.g. {{lang|ar|ألف}}, {{translit|apc|ʾalf}}, "
        "\"thousand\") the independent form is used\", and H p. 20 note 1 prefers the form with ة before \"thousand\". "
        "SILVER: no source writes a number before مليون or a higher scale noun, so the general rule gives the form")}

# A spelling under a variant name that only the number itself takes: the rule set of its words from each first value, its
# last value, and the citation. Each other number, a negative number included, reads as with no variant.
COWELL = f"Cowell, A Reference Grammar of Syrian Arabic (1964; {AR}cowell1964_p170_numeral_construct_forms.jpg)"
LECTS["apc"]["alone"] = {"name": "attributive", "rulesets": {3: "unit-m-nouns", 11: "teen-m-attributive"}, "last": 19, "source": (
    COWELL + ", p. 170, \"Numeral construct forms\": \"The cardinal numerals between three and nineteen have special kinds of "
    "construct forms.\" The table gives the absolute form and the construct form, here with ʕ and ʔ for the two letters "
    "that the page prints for them: tlāte, tlətt (\"Pal. and Leb.: tlatt\"); ʔarbʕa, ʔarbaʕ; xamse, xams; sətte, sətt; sabʕa, "
    "sab(ə)ʕ; tmānye, tmənn (\"Leb. tmann, Pal. tam(ə)n\"); təsʕa, təs(ə)ʕ; ʕašara, ʕaš(ə)r; ʔidaʕ(ə)š or ḥdaʕ(ə)š, ʔidaʕšar, ḥdaʕšar; "
    "ṭnaʕ(ə)š, ṭnaʕšar; tləṭṭaʕ(ə)š, tləṭṭaʕšar; ʔarba(ʕ)ṭaʕ(ə)š, ʔarba(ʕ)ṭaʕšar; xamsṭaʕ(ə)š, xamsṭaʕšar; ṣəṭṭaʕ(ə)š, "
    "ṣəṭṭaʕšar; saba(ʕ)ṭaʕ(ə)š, saba(ʕ)ṭaʕšar; tmənṭaʕ(ə)š, tmənṭaʕšar; təsa(ʕ)ṭaʕ(ə)š, təsa(ʕ)ṭaʕšar. The page has no Arabic "
    "letters: the spellings are those of the rule sets of the words. A part word is a noun too: p. 318 has \"tlatt ərbāʕ "
    "'three fourths'\"")}

# The rule sets of ar that hold the words of a value, by the start of their name.
UNITS = re.compile(r"(unit|teen)-m(-o)?$")
FEMININE_UNITS = re.compile(r"(unit|teen)-f(-o)?$")
TENS = re.compile(r"below-100-")
HUNDREDS = re.compile(r"(below-1000-|count)")
CARDINAL = re.compile(r"cardinal-|trillions")
CALL = re.compile(r"%([a-z0-9-]+)")


def calls(rules: list[dict]) -> set[str]:
    return {name for rule in rules for name in CALL.findall(rule["text"] + rule.get("round", ""))}


def rename(text: str, names: dict[str, str]) -> str:
    return CALL.sub(lambda m: "%" + names.get(m.group(1), m.group(1)), text)


def substitute(name: str, rules: list[dict], words: dict[int, str], feminine: dict | None) -> tuple[list[dict], list[int]]:
    """The rules of the ar rule set ``name`` with the lect words, and the values that changed."""
    out, used = [], []
    for rule in rules:
        value, text = int(rule["value"]) if rule["value"] != "-x" else None, rule["text"]
        new = text
        if value is None:
            pass
        elif UNITS.match(name) and value in words and value < 20:
            new = words[value] + ";"
        elif feminine and FEMININE_UNITS.match(name) and value < 20:
            if value in feminine["words"]:
                new = feminine["words"][value] + ";"
            elif value >= feminine["same_from"]:
                new = feminine["masculine"][name.replace("-f", "-m", 1)][value]
        elif TENS.match(name) and 20 <= value < 100 and value in words:
            new = text[:text.index("]") + 1] + words[value] + ";"
        elif HUNDREDS.match(name) and 100 <= value < 1000 and value in words:
            new = words[value] + "[ و→%" + CALL.search(text).group(1) + "→];"
        if new != text:
            used.append(value)
        out.append({**rule, "text": new})
    return out, used


def overridden(rules: list[dict], words: dict[int, str]) -> list[dict]:
    return [{**r, "text": words[int(r["value"])] + ";"} if int(r["value"]) in words else r for r in rules]


def renamed(rules: list[dict], names: dict[str, str]) -> list[dict]:
    return [{**r, "text": rename(r["text"], names)} for r in rules]


def build(lect: str) -> dict:
    spec = LECTS[lect]
    words = {v: w for v, (w, _) in spec["words"].items()}
    cite = {v: f"{v} «{w}» ({c})" for v, (w, c) in spec["words"].items()}
    ar = json.loads((LEXICONS / "ar.json").read_text(encoding="utf-8"))["writer"]
    base = {name: rs["rules"] for name, rs in ar["rulesets"].items() if not name.startswith(("ordinal-", "fraction-"))}
    rules, used = {}, {}
    for name, rs in sorted(base.items(), key=lambda item: bool(FEMININE_UNITS.match(item[0]))):
        rules[name], used[name] = substitute(name, rs, words, spec.get("feminine"))
        if spec.get("feminine") and UNITS.match(name):
            spec["feminine"].setdefault("masculine", {})[name] = {int(r["value"]): r["text"] for r in rules[name]}
    rules = {name: rules[name] for name in base}
    # The count before a scale noun: a value of 3000 to 10000 gives the unit before آلاف, and a value of 11000 to 19000
    # the teen before ألف and every higher scale noun, in the attributive form that the table writes.
    unit = {v // 1000: w.split()[0] for v, w in words.items() if 3000 <= v <= 10000 and v % 1000 == 0}
    teen = {v // 1000: w.split()[0] for v, w in words.items() if 11000 <= v <= 19000 and v % 1000 == 0}
    made = {}
    if unit:
        made["unit-m-thousands"] = (overridden(rules["unit-m"], unit), [v * 1000 for v in sorted(unit)])
    noun = spec.get("before_noun")
    if noun:
        made["unit-m-nouns"] = (overridden(rules["unit-m"], noun["words"]), [])
    if teen:
        for o in ("", "-o"):
            made[f"teen-m{o}-attributive"] = (overridden(rules[f"teen-m{o}"], teen), [v * 1000 for v in sorted(teen)])
            made[f"below-100-mm{o}-attributive"] = (renamed(rules[f"below-100-mm{o}"], {f"teen-m{o}": f"teen-m{o}-attributive"}), [])
        for name in [n for n in base if n.startswith("count")]:
            o = "-o" if name.endswith("-o") else ""
            made[name + "-attributive"] = (renamed(rules[name], {f"below-100-mm{o}": f"below-100-mm{o}-attributive"}), [])
    for name, (rs, values) in made.items():
        rules[name], used[name] = rs, values
    for name in base:
        if CARDINAL.match(name):
            for i, rule in enumerate(rules[name]):
                calling = {}
                if unit and rule["value"] == "3000":
                    calling = {"unit-m": "unit-m-thousands"}
                elif noun and "%unit-m←" in rule["text"]:
                    calling = {"unit-m": "unit-m-nouns"}
                elif teen and ("radix" in rule or name.startswith("trillions")):
                    calling = {c: c + "-attributive" for c in calls([rule]) if c.startswith("count")}
                rules[name][i] = {**rule, "text": rename(rule["text"], calling)}
    changed = {name for name in rules if name in made or rules[name] != base[name]}
    while more := {name for name in rules if name not in changed and calls(rules[name]) & changed}:
        changed |= more  # a rule set that calls a changed rule set changes with it
    roots = {v["ruleset"] for form in ar["forms"].values() for variants in _lists(form) for v in variants}
    names = {name: name if name in roots else name + "-lect" for name in changed}
    rulesets = {}
    for name in [n for n in rules if n in changed]:
        base_name = re.sub("-(thousands|nouns|attributive)$", "", name)
        text = f"{spec['name']} ({lect}): the rule set {base_name} of ar"
        if used[name]:
            text += ", with the words of the table: " + "; ".join(cite[v] for v in used[name] if v in cite)
            if spec.get("feminine") and FEMININE_UNITS.match(name):
                text += (". From " + str(spec["feminine"]["same_from"]) + " the feminine is the masculine of "
                         + name.replace("-f", "-m", 1) + ". " + spec["feminine"]["source"])
        if noun and name.endswith(("-m-nouns", "teen-m-attributive", "teen-m-o-attributive")):
            text += ". Before a noun: " + noun["source"]
        if called := sorted(names[c] for c in calls(rules[name]) if c in names):
            text += ". It calls " + ", ".join(called)
        rulesets[names[name]] = {"source": text, "rules": renamed(rules[name], names)}
    block = {"source": (f"{spec['name']} ({lect}). " + ONP + spec["onp"] + " " + spec["silver"] + ". The block holds the "
                        "rule sets of ar that the table changes; the forms, the ordinals and the fractions are those of ar"
                        + ("" if "decimal" in spec else ", and so is the decimal word")),
             "rulesets": rulesets, **({"decimal": spec["decimal"]} if "decimal" in spec else {})}
    for spelling in spec.get("variants", ()):
        sets, block["forms"] = variant(f"{spec['name']} ({lect})", spelling, {**ar["rulesets"], **rulesets},
                                       block.get("forms", ar["forms"]))
        rulesets.update(sets)
        block["source"] += (f". The spelling named {spelling['name']} has its own rule sets, and the block holds "
                            "the forms of ar with that spelling added at the end of each list that it changes")
    if "alone" in spec:
        sets, block["forms"] = alone(lect, spec, {**ar["rulesets"], **rulesets}, names, block.get("forms", ar["forms"]))
        rulesets.update(sets)
        low, high = min(spec["alone"]["rulesets"]), spec["alone"]["last"]
        block["source"] += (f". The spelling named {spec['alone']['name']} is for the numbers {low} to {high} alone, and the block holds the "
                            "forms of ar with that spelling as the last one of each list of the cardinal form")
    return block


def variant(lect: str, spelling: dict, rulesets: dict, forms: dict) -> tuple[dict, dict]:
    """The rule sets and the forms of a second spelling of a lect. Only the first rule set of each list of a form
    gets the spelling, or only a first rule set of `roots`. A rule set of the lect that such a rule set reaches gets the words of the
    spelling, and each rule set between the two gets a copy, all under a name with the name of the spelling. The list
    gets the copy of its first rule set as its last spelling."""
    label = spelling["name"]
    words = {v: w for v, (w, _) in spelling["words"].items()}
    cite = {v: f"{v} «{w}» ({c})" for v, (w, c) in spelling["words"].items()}
    roots = spelling.get("roots") or {variants[0]["ruleset"] for form in forms.values() for variants in _lists(form)}
    reach, todo = set(), list(roots)
    while todo:
        if (name := todo.pop()) not in reach:
            reach.add(name)
            todo += calls(rulesets[name]["rules"])
    made, used = {}, {}
    for name in [name for name in rulesets if name in reach]:
        rules, values = substitute(name.removesuffix("-lect"), rulesets[name]["rules"], words, None)
        if values:
            made[name], used[name] = rules, values
    while more := [n for n in rulesets if n in reach and n not in made and calls(rulesets[n]["rules"]) & made.keys()]:
        made.update({name: rulesets[name]["rules"] for name in more})
    names = {}
    for name in made:  # teen-m-o-lect is teen-m-emphatic-o
        stem = name.removesuffix("-lect")
        names[name] = stem.removesuffix("-o") + f"-{label}" + "-o" * stem.endswith("-o")
    sets = {}
    for name, rules in made.items():
        text = f"{lect}: the rule set {name} in the spelling {label}"
        if name in used:
            text += f", with the words: {'; '.join(cite[v] for v in used[name])}. {spelling['source']}"
        if called := sorted(names[c] for c in calls(rules) if c in names):
            text += ". It calls " + ", ".join(called)
        sets[names[name]] = {"source": text, "rules": renamed(rules, names)}
    forms = json.loads(json.dumps(forms))
    for form in forms.values():
        for variants in _lists(form):
            if variants[0]["ruleset"] in roots and variants[0]["ruleset"] in names:
                variants.append({"ruleset": names[variants[0]["ruleset"]], "reason": "variant_spelling", "names": [label]})
    return sets, forms


def alone(lect: str, spec: dict, rulesets: dict, names: dict, forms: dict) -> tuple[dict, dict]:
    """The rule sets and the forms of a spelling that only the number itself takes. The first rule set of each list of
    the cardinal form gets a rule set that reads the values of the spelling in the rule set of its words and each other
    number in that first rule set. The list gets it as its last spelling."""
    only = spec["alone"]
    words = {low: names[ruleset] for low, ruleset in only["rulesets"].items()}
    sets, forms = {}, json.loads(json.dumps(forms))
    for variants in _lists(forms["cardinal"]):
        root = variants[0]["ruleset"]
        name = root.removesuffix("-o") + f"-{only['name']}" + "-o" * root.endswith("-o")
        minus = next(rule["text"] for rule in rulesets[root]["rules"] if rule["value"] == "-x")
        sets[name] = {"source": (f"{spec['name']} ({lect}): the rule set {root}, and "
                                 + "".join(f"from {low} the rule set {n}, " for low, n in words.items())
                                 + f"up to {only['last']}. " + only["source"]),
                      "rules": [{"value": "-x", "text": minus.replace("→→", f"→%{root}→")}, {"value": "0", "text": f"=%{root}=;"},
                                *({"value": str(low), "text": f"=%{n}=;"} for low, n in words.items()),
                                {"value": str(only["last"] + 1), "text": f"=%{root}=;"}]}
        variants.append({"ruleset": name, "reason": "variant_spelling", "names": [only["name"]], "whole_only": True})
    return sets, forms


def _lists(form: dict):
    yield form["variants"]
    yield from form.get("gender", {}).values()
    for by_case in form.get("case", {}).values():
        yield from [by_case] if isinstance(by_case, list) else by_case.values()
    for sub in form.get("scale", {}).values():
        yield from _lists(sub)


if __name__ == "__main__":
    lect = next(arg for arg in sys.argv[1:] if not arg.startswith("-"))
    splice(LEXICONS / f"{lect}.json", build(lect), check="--check" in sys.argv)

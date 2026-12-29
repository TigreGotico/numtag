"""The entries of be, is, mk and ta in the TABLE of scripts/writer_rbnf.py: the CLDR rules hold wrong or missing forms, so
most rule sets come from a grammar, an orthography or a dictionary, named beside them."""

PLURALS = "CLDR plural rules {lang} (Papers/Reference/Standards/cldr44_plurals.xml, <pluralRules locales=\"{locales}\">), whole numbers: {rules}"
STOP = "=#,##0=;"
GENDERS = ("masculine", "feminine", "neuter")
LAST_MEMBER = "with nothing after it, the counted word is the last member, and the joiner stands before it as the source of the rule set says"


def joined(call: str, joiner: str) -> list[tuple]:
    """What follows a hundred or a larger word: ``joiner`` stands before a rest of 1 to 999 that is one member (1 to 20, a
    round ten, a round hundred), and before no other."""
    members = [*range(20, 100, 10), *range(100, 1000, 100)]
    return [("1", f"' {joiner} ={call}=;"),
            *(rule for n in members for rule in ((str(n), f"' {joiner} ={call}=;"), (str(n + 1), f"' ={call}=;")))]


def scaled(words: tuple, gender: str, space: str = "") -> list[tuple]:
    """The rules of the scale words (base value, gender, singular, plural), with the rest in ``gender`` after them."""
    return [(base, f"{space}←%spellout-cardinal-{count}← $(cardinal,one{{{one}}}other{{{other}}})$[→%rest-{gender}→];")
            for base, count, one, other in words]


def last_scaled(words: tuple) -> dict:
    """The "round" texts of the rests: a round thousand is one member when its count is."""
    return {(f"rest-{gender}", base): (f"←%rest-{count}← $(cardinal,one{{{one}}}other{{{other}}})$;", LAST_MEMBER)
            for gender in GENDERS for base, count, one, other in words}

IS_BOOK = ("Jón Friðjónsson 1978, A Course in Modern Icelandic (Papers/Languages/Germanic/Icelandic/"
           "fridjonsson1978_course_in_modern_icelandic_pp121-123_numerals.pdf)")
IS_RULES = ("Ritreglur, § 2.4.1, Stofnun Árna Magnússonar (Papers/Languages/Germanic/Icelandic/ritreglur_arnastofnun_full.html): "
            "\"eitt hundrað þrjátíu og sjö\", \"tvö þúsund þrjú hundruð fimmtíu og níu\"")
IS_PAGES = "knowledge/wiki/audits/numtag/lexicons/is/pages"
IS_JOINER = (f"{IS_BOOK}, § 9.4, p. 122: \"within compound numbers the last member (and only the last member) is connected with "
             f"og (123: hundrað tuttugu og þrír)\". {IS_RULES}. The CLDR rules write «og» at each place and «hundrað» for "
             "each count")
IS_SCALE = (f"{IS_BOOK}, p. 122, has «milljón» feminine, «milljarður» masculine and «billjón» feminine. BÍN ({IS_PAGES}/bin-milljón.txt, "
            "bin-milljarður.txt, bin-billjón.txt, bin-billjarður.txt): plural \"milljónir\", \"milljarðar\", \"billjónir\", "
            "\"billjarðar\". The CLDR rules write «millión», «milliónur», «ein milliarð» and «milliarður»")
IS_PLURAL = (PLURALS.format(lang="is", locales="is", rules="\"one\": \"t = 0 and i % 10 = 1 and i % 100 != 11\", other for the rest")
             + f". Málfarsbankinn, article 72373 ({IS_PAGES}/malfar-tölur.txt): \"Áttatíu og eitt (81) málverk er á sýningunni\"")
IS_YEAR = ("Jón Friðjónsson 1978, A Course in Modern Icelandic (Papers/Languages/Germanic/Icelandic/"
           "fridjonsson1978_course_in_modern_icelandic_pp120-127_numerals.pdf), § 9.9, p. 125: \"The neuter gender is always used, however: … b) When denoting years\", "
           "\"1971 nítján hundruð sjötíu og eitt\", \"1944 nítján hundruð fjörutíu og fjögur\". A year from 1100 to 1999 counts "
           "hundreds, and a later one thousands: Tatoeba 868597 \"árið nítján hundruð og eitt\", 385013 \"árið átján hundruð og sex\", "
           "473109 \"árið tvö þúsund og sex\". SILVER: no saved source has a year from 1000 to 1199, so 1100 is the first year in hundreds "
           "by the pattern of the later ones")
IS_ORDINAL = (f"{IS_BOOK}, § 9.6, p. 123: \"110. hundraðasti og tíundi\", \"120. hundrað og tuttugasti\", \"125. hundrað "
              "tuttugasti og fimmti\", \"200. tvö hundruðasti\", \"1131. eitt þúsund eitt hundrað þrítugasti og fyrsti\". "
              f"Málfarsbankinn, article 65658 ({IS_PAGES}/malfar-raðtölur.txt): \"1530. eittþúsund fimmhundruð og þrítugasti\", "
              "\"2070. tvöþúsund og sjötugasti\", \"5315. fimmþúsund þrjúhundruðasti og fimmtándi\", \"7.007. sjöþúsundasti og "
              "sjöundi\". The words stand apart as in Ritreglur § 2.4.1: \"tvö þúsund fjögur hundruð sextugasti og fyrsti\"")
# (from, count, singular, plural) of the Icelandic scale words
IS_WORDS = (("1000", "neuter", "þúsund", "þúsund"), ("1000000", "feminine", "milljón", "milljónir"),
            ("1000000000", "masculine", "milljarður", "milljarðar"), ("1000000000000", "feminine", "billjón", "billjónir"),
            ("1000000000000000", "masculine", "billjarður", "billjarðar"))


def is_ordinals(gender: str) -> dict:
    end = "i" if gender == "masculine" else "a"
    second = {"masculine": "annar", "feminine": "önnur", "neuter": "annað"}[gender]
    words = ["fyrst", second, "þriðj", "fjórð", "fimmt", "sjött", "sjöund", "áttund", "níund", "tíund", "elleft", "tólft",
             "þrettánd", "fjórtánd", "fimmtánd", "sextánd", "sautjánd", "átjánd", "nítjánd"]
    tens = ["tuttugast", "þrítugast", "fertugast", "fimmtugast", "sextugast", "sjötugast", "áttugast", "nítugast"]
    own = f"%ordinal-{gender}"
    small = [(str(n), f"{word if word == second else word + end};") for n, word in enumerate(words, 1)]
    small += [(str(n * 10), f"{word}{end}[ og →→];") for n, word in enumerate(tens, 2)]
    second_source = (f". {IS_PAGES}/bin-annar.txt: \"KK-NFET annar\", \"KVK-NFET önnur\", \"HK-NFET annað\". The other ordinals "
                     f"are weak adjectives, § 9.7, p. 123: \"MSgN fyrsti; FSgN fyrsta; NSgN fyrsta\"")
    ending = f"ast{end}"
    # up to 19 the word before is an ordinal too, and a hundred after a thousand is «eitt hundrað»
    rest = [("1", f"{ending} og ={own}=;"),
            *((base, text.replace(own, f"%ordinal-after-{gender}") if base in {"100", "101"} else text)
              for base, text in joined(own, "og")[1:])]
    return {
        f"ordinal-{gender}": (IS_ORDINAL + second_source, [
            *small, ("100", f"hundrað[→%ordinal-rest-{gender}→|{ending}];"),
            ("200", f"←%spellout-cardinal-neuter← hundruð[→%ordinal-rest-{gender}→|{ending}];"),
            ("1000", f"þúsund{ending}[ og →→];"), ("1020", f"eitt þúsund→%ordinal-rest-{gender}→;"),
            ("2000", f"←%spellout-cardinal-neuter← þúsund[→%ordinal-rest-{gender}→|{ending}];"), ("1000000", STOP)]),
        f"ordinal-after-{gender}": (IS_ORDINAL, [("100", f"eitt hundrað[→%ordinal-rest-{gender}→|{ending}];")]),
        f"ordinal-rest-{gender}": (IS_ORDINAL, rest)}


MK_BOOK = "Papers/Languages/Slavic/Macedonian/"
MK_SPELLING = ("Правопис на македонскиот јазик, 2nd ed., Институт за македонски јазик 2017 "
               "(Papers/Languages/Slavic/imj2017_pravopis_na_makedonskiot_jazik_2nd_ed.pdf)")
MK_GRAMMAR = f"Friedman 1993, «Macedonian», § 3.1.5, p. 268 ({MK_BOOK}friedman1993_macedonian_slavonic_languages_ch6_pp249-305.pdf)"
MK_HUNDREDS = (f"{MK_GRAMMAR}: \"200 двесте\", \"300 триста\", \"400 четиристотини\", \"600 шестотини\", \"900 деветстотини\". "
               f"{MK_SPELLING}, § 161: \"двесте (не: двеста), триста, четиристотини до деветстотини\". The CLDR rules write "
               "«еднасто», «двесто» and «четиристо»")
MK_JOINER = (f"{MK_SPELLING}, § 170: \"сто и еден, сто и дванаесет, триста дваесет и пет\", \"илјада и дваесет, илјада дваесет и "
             "пет, седум илјади двесте дваесет и три\", \"триста осумдесет и еден милион четиристотини и една илјада сто педесет "
             "и два\". The CLDR rules write no «и» after a hundred. SILVER for a last hundred and a last thousand: no norm "
             f"prints one, and mk.wikipedia has \"илјада и петстотини\" ({MK_BOOK}mkwiki_joiner_before_hundreds.json) and "
             f"\"милион и двесте илјади\" ({MK_BOOK}mkwiki_stip_house.wikitext)")
MK_SCALE = (f"{MK_GRAMMAR}: \"1,000 илјада\", \"2,000 две илјади\". Дигитален речник на македонскиот јазик ({MK_BOOK}drmj/): "
            "\"милион мн. милиони Вид збор: Именка, машки род\", \"милијарда мн. милијарди Вид збор: Именка, женски род\", "
            "\"билион мн. билиони\", \"Број што изразува вредност од милион милиони\". The CLDR rules write the singular after "
            "every count and a masculine count before «милијарда»")
MK_DECIMAL = (f"Дигитален речник на македонскиот јазик ({MK_BOOK}drmj/), «запирка»: \"знак за одделување на децимален број\"; "
              "«кома», the word of the CLDR rule, is \"Запирка, обично во децимални броеви\" with the label \"Разговорно\"")
MK_TWO = (f"{MK_GRAMMAR.replace('p. 268', 'p. 267')}: \"2 два/две dva(M)/dve(N&F)\". The CLDR neuter is «два»")
MK_TENS = "дваесет триесет четириесет педесет шеесет седумдесет осумдесет деведесет".split()
MK_MAXIMUM = ("999999999999999", "The dictionary that gives the plurals has no «билијарда» (10^15), so the cardinal stops at 10^15 - 1")
MK_PLURAL = (PLURALS.format(lang="mk", locales="mk", rules="\"one\": \"v = 0 and i % 10 = 1 and i % 100 != 11\", other for the rest")
             + f". {MK_SPELLING}, § 170: \"триста осумдесет и еден милион четиристотини и една илјада\"")
MK_ORDINAL = (f"{MK_GRAMMAR}: \"прв(и), втор, трет, четврти, петти, шести, седми, осми. The remaining non-compound numerals up to 100 add "
              f"/-ti/ to the cardinal. Other genders add /-a, -o, -i/\". {MK_SPELLING}, § 164: \"двестоти\", \"тристоти\", "
              "\"четиристоти\", \"деветстоти\", \"двеилјадити, триилјадити итн.\"; § 171: \"дваесет и први, дваесет и втори, четириесет и "
              "четврти, сто и први, сто дваесет и трети\", \"илјада двесте четириесет и трети\". Дигитален речник на македонскиот "
              f"јазик ({MK_BOOK}drmj/): \"стоти\", \"илјадит\"")
MK_WORDS = (("1000", "feminine", "илјада", "илјади"), ("1000000", "masculine", "милион", "милиони"), ("1000000000", "feminine", "милијарда", "милијарди"),
            ("1000000000000", "masculine", "билион", "билиони"))


MK_HUNDRED_WORDS = "сто двесте триста четиристотини петстотини шестотини седумстотини осумстотини деветстотини".split()


def mk_ordinals(gender: str) -> dict:
    end = {"masculine": "и", "feminine": "а", "neuter": "о"}[gender]
    words = ("прв втор трет четврт петт шест седм осм деветт десетт единаесетт дванаесетт тринаесетт четиринаесетт петнаесетт "
             "шеснаесетт седумнаесетт осумнаесетт деветнаесетт").split()
    hundreds = list(zip(MK_HUNDRED_WORDS, "сто двесто тристо четиристо петсто шесто седумсто осумсто деветсто".split()))
    counts = "две три четири пет шест седум осум девет".split()
    rest = f"→%ordinal-rest-{gender}→"
    return {
        f"ordinal-{gender}": (MK_ORDINAL, [
            *((str(n), f"{word}{end};") for n, word in enumerate(words, 1)),
            *((str(n * 10), f"{word}[ и →→|т{end}];") for n, word in enumerate(MK_TENS, 2)),
            *((f"{n}00", f"[{cardinal}{rest}|{stem}т{end}];") for n, (cardinal, stem) in enumerate(hundreds, 1)),
            ("1000", f"[илјада{rest}|илјадит{end}];"),
            *((f"{n}000", f"[{count} илјади{rest}|{count}илјадит{end}];") for n, count in enumerate(counts, 2)), ("10000", STOP)]),
        f"ordinal-rest-{gender}": (MK_JOINER, joined(f"%ordinal-{gender}", "и"))}


BE_BOOK = "Papers/Languages/Slavic/Belarusian/"
BE_BASE = f"Граматычная база беларускай мовы, data/M.xml ({BE_BOOK}grammardb_data_M_numerals_pronouns_79e874a.xml)"
BE_SPELLING = ("Валочка, Зелянко 2012, Вывучаем беларускі правапіс, p. 81 "
               f"({BE_BOOK}valochka_zelianka2012_vyvuchaem_bielaruski_pravapis_5-9.pdf): \"у складаных лічэбніках пяцьдзясят, "
               "шэсцьдзясят, шэсцьсот, дзевяцьсот\"")
BE_LIST = f"en.wiktionary, Module:number list/data/be ({BE_BOOK}wiktionary_en_module_number_list_data_be.txt)"
BE_ORDINAL = (f"{BE_BASE}, the paradigms with the tag MAO: «чацвёрты», «дзявяты», «пяцідзясяты», «шасцідзясяты», «сямідзясяты», "
              "«васьмідзясяты», «двухсоты», «шасцісоты», «тысячны», «двухтысячны», «дзевяцітысячны», each with its feminine and neuter "
              f"nominative. {BE_LIST}: 85 is «во́семдзесят пя́ты», with the last word alone an ordinal. The CLDR rules write "
              "«трэйці», «чацьверты», «шэсцьдзесяты», «дзвухсоты», «дзвух тысячны»")
BE_PLURAL = PLURALS.format(lang="be", locales="be", rules=(
    "\"one\": \"n % 10 = 1 and n % 100 != 11\", \"few\": \"n % 10 = 2..4 and n % 100 != 12..14\", \"many\" for the rest, which the "
    "rules of be.xml name other"))


def be_ordinals(gender: str) -> dict:
    hard, stressed, soft = {"masculine": ("ы", "і", "і"), "feminine": ("ая", "ая", "яя"), "neuter": ("ае", "ое", "яе")}[gender]
    fortieth = {"masculine": "ы", "feminine": "ая", "neuter": "ое"}[gender]
    words = ("перш друг трэц чацвёрт пят шост сём восьм дзявят дзясят адзінаццат дванаццат трынаццат чатырнаццат пятнаццат "
             "шаснаццат сямнаццат васямнаццат дзевятнаццат").split()
    ends = {"друг": stressed, "трэц": soft}
    tens = {"20": ("дваццаць", "дваццат"), "30": ("трыццаць", "трыццат"), "40": ("сорак", "саракав"),
            "50": ("пяцьдзясят", "пяцідзясят"), "60": ("шэсцьдзясят", "шасцідзясят"), "70": ("семдзесят", "сямідзясят"),
            "80": ("восемдзесят", "васьмідзясят"), "90": ("дзевяноста", "дзевяност")}
    hundreds = {"100": ("сто", "сот"), "200": ("дзвесце", "двухсот"), "300": ("трыста", "трохсот"), "400": ("чатырыста", "чатырохсот"),
                "500": ("пяцьсот", "пяцісот"), "600": ("шэсцьсот", "шасцісот"), "700": ("семсот", "сямісот"),
                "800": ("восемсот", "васьмісот"), "900": ("дзевяцьсот", "дзевяцісот")}
    thousands = ["двух", "трох", "чатырох", "пяці", "шасці", "сямі", "васьмі", "дзевяці"]
    return {f"spellout-ordinal-{gender}": (BE_ORDINAL, [
        *((str(n), f"{word}{ends.get(word, hard)};") for n, word in enumerate(words, 1)),
        *((base, f"[{cardinal} →→|{ordinal}{fortieth if base == '40' else hard}];") for base, (cardinal, ordinal) in {**tens, **hundreds}.items()),
        ("1000", f"[адна тысяча →→|тысячн{hard}];"),
        *((f"{n}000", f"[←%spellout-cardinal-feminine← $(cardinal,one{{тысяча}}few{{тысячы}}other{{тысяч}})$ →→|{word}тысячн{hard}];")
          for n, word in enumerate(thousands, 2)),
        ("10000", STOP)])}


TA_BOOK = ("Andronov 1989, A Grammar of Modern and Classical Tamil (Papers/Languages/Dravidian/Tamil/"
           "andronov1989_grammar_modern_classical_tamil_2nd_ed_pp84-99_numerals.pdf)")
TA_LIST = ("en.wiktionary, Module:number list/data/ta (Papers/Languages/Dravidian/Tamil/"
           "wiktionary_en_module_number_list_data_ta.txt)")
TA_JOINED = (f"{TA_BOOK}, § 48, p. 85: the numerals 21 to 99 join a ten and a unit \"by means of the increments -tt-, -u-\", "
             "\"irupattonRu\" (21), \"irupattumuunRu\" (23), \"eNpattaaRu\" (86), \"toNNuuRRonRu\" (91). The CLDR rules write "
             "«இருபது ஒன்று»")
TA_APART = (f"{TA_BOOK}, § 49, pp. 88-89: \"composite numerals with multiples of 10, 100, 1000 or 100 000 as their initial component "
            "are frequently spelt separately in the modern literary language\", \"eNNaayirattu ezhunuuRRu aRupattaintu\" (8765); "
            "p. 94: \"irunuuRRu naalu\" (204). The first word has its oblique form")
TA_THOUSANDS = (f"{TA_BOOK}, § 48, pp. 86-87: \"iraNTaayiram\", \"muuvaayiram\", \"naalaayiram\", \"aiyaayiram\", \"eNNaayiram\" (8000), "
                "\"pattaayiram\", \"patinooraayiram\", \"pattonpatinaayiram\" (19 000), \"irupattooraayiram\" (21 000), "
                "\"naaRpattumuunRaayiram\" (43 000), \"aimpattunaalaayiram\" (54 000), \"toNNuuRaayiram\". The stem has no "
                "last letter: «ம்» ends the number and «த்து» goes before a rest. The CLDR rules write «ஒன்று ஆயிரம்»")
TA_LARGE = (f"{TA_BOOK}, § 48, p. 88: \"kooTi\"; § 49, p. 89: \"IraNTu laTcatti irupattinaayirattu naanuuRRi panniraNTu\" (224 412); "
            "§ 56, p. 93: \"muunRu kooTiyee muppatu laTcam\" (33 million). § 57, p. 96: before a word that it counts, 1 is "
            "\"oru\", 11 \"patinoru\" and 21 \"irupattoru\". The CLDR rule for 10^7 counts the crores with any number, "
            "and Tamil Wikipedia, «அமெரிக்க நடுவண் அரசின் முடக்க நிலை, 2013» (Papers/Languages/Dravidian/Tamil/"
            "tawiki_lakh_crore.json), has \"ஒரு டிரில்லியன் = ஒரு லட்சம் கோடி\"")
TA_ORDINAL = (f"{TA_LIST}: 'numbers[21]', \"இருபத்தொன்றாவது\"; 'numbers[100]', \"நூறாவது\"; 'numbers[101]', \"நூற்றொன்றாவது\"; "
              f"'numbers[1000]', \"ஆயிரமாவது\". From 100 up the parts are apart, «நூற்று ஒன்றாவது»: {TA_APART}. "
              "The CLDR rules stop at 20 and write «பதிமூன்றாவது» and «பதிநான்காவது» beside their "
              "own cardinals «பதின்மூன்று» and «பதினான்கு»")
# {round ten: (the word before a joined unit, the round word without its last vowel sign)}
TA_TENS = {"20": ("இருபத்த", "இருபத"), "30": ("முப்பத்த", "முப்பத"), "40": ("நாற்பத்த", "நாற்பத"), "50": ("ஐம்பத்த", "ஐம்பத"),
           "60": ("அறுபத்த", "அறுபத"), "70": ("எழுபத்த", "எழுபத"), "80": ("எண்பத்த", "எண்பத"), "90": ("தொண்ணூற்ற", "தொண்ணூற")}
TA_HUNDREDS = {"100": "நூற", "200": "இருநூற", "300": "முந்நூற", "400": "நானூற", "500": "ஐந்நூற", "600": "அறுநூற", "700": "எழுநூற",
               "800": "எண்ணூற"}
# the units after a ten and the words of 2 to 19, without their last vowel sign
TA_UNITS = "ொன்ற ிரண்ட ுமூன்ற ுநான்க ைந்த ாற ேழ ெட்ட ொன்பத".split()
TA_WORDS = ("இரண்ட மூன்ற நான்க ஐந்த ஆற ஏழ எட்ட ஒன்பத பத்த பதினொன்ற பன்னிரண்ட பதின்மூன்ற பதினான்க பதினைந்த பதினாற பதினேழ பதினெட்ட "
            "பத்தொன்பத").split()
TA_THOUSAND_WORDS = ("ஆயிர இரண்டாயிர மூவாயிர நாலாயிர ஐயாயிர ஆறாயிர ஏழாயிர எண்ணாயிர ஒன்பதாயிர பத்தாயிர பதினோராயிர பன்னிரண்டாயிர "
                     "பதின்மூன்றாயிர பதினான்காயிர பதினைந்தாயிர பதினாறாயிர பதினேழாயிர பதினெட்டாயிர பத்தொன்பதினாயிர").split()


def ta_tens(units: str, end: str) -> list[tuple]:
    return [(base, f"[{stem}→%{units}→|{round_word}{end}];") for base, (stem, round_word) in TA_TENS.items()]


def ta_hundreds(rest: str, end: str, thousand_end: str) -> list[tuple]:
    """The hundreds and the thousands, with a space before the rest."""
    return [*((base, f"[{stem}்று {rest}|{stem}{end}];") for base, stem in TA_HUNDREDS.items()),
            ("900", f"தொள்ளாயிர[த்து {rest}|{thousand_end}];"), ("1000", f"←%thousands←[த்து {rest}|{thousand_end}];")]


def cardinals(why: str, rules, words: tuple) -> dict:
    """The cardinal rule sets of each gender from 100 on, and the rule set of each rest."""
    sets = {f"spellout-cardinal-{gender}": (why, rules(gender)) for gender in GENDERS}
    return sets | {f"rest-{gender}": (why, [*joined(f"%spellout-cardinal-{gender}", words[0]), *scaled(words[1], gender, "' ")])
                   for gender in GENDERS}


def all_genders(rules) -> dict:
    return {name: spec for gender in GENDERS for name, spec in rules(gender).items()}


CARDINALS = {gender: [f"spellout-cardinal-{gender}"] for gender in GENDERS}
MASCULINE = ("The cardinal with no gender is the masculine, as %spellout-numbering reads it: "
             "\"0: =%spellout-cardinal-masculine=;\"")
IS_CARDINAL = f"{IS_JOINER}. {IS_SCALE}"
MK_CARDINAL = f"{MK_TWO}. {MK_HUNDREDS}. {MK_JOINER}. {MK_SCALE}"
ENTRIES = {
    "be": {"cldr": 44, "cardinal": "spellout-cardinal-masculine", "ordinal": "spellout-ordinal-masculine", "gender": CARDINALS,
           "ordinal_gender": {gender: [f"spellout-ordinal-{gender}"] for gender in GENDERS},
           "scale": ("short", "«мільярд» is 10^9 and «трыльён» 10^12, the short scale"),
           "replace": {"адзiн": ("адзін", f"the CLDR word has the Latin letter i. {BE_BASE}: «адзі+н»"),
                       "пяцьдзесят": ("пяцьдзясят", BE_SPELLING), "шэсцьдзесят": ("шэсцьдзясят", BE_SPELLING),
                       # before «сямсот», which it holds
                       "васямсот": ("восемсот", f"{BE_BASE}: «восемсо+т», and no «васямсот»"),
                       "сямсот": ("семсот", f"{BE_BASE}: «семсо+т», and no «сямсот»"),
                       "трылёнаў": ("трыльёнаў", f"{BE_BASE}: «трыльё+наў»")},
           "onp_words": (r"(?:(?<=\bв)[ао]с[яе](?=мсот)|(?<=пяц)[іь](?=дзясят\b)|(?<=сц[іь]дз)[ея](?=сят))()",
                         f"the ordinals of be.xml write «васямсот», «пяцідзясят пяты», «шэсцьдзесят трэці» and «шасцідзесяты». {BE_ORDINAL}"),
           "rulesets": all_genders(be_ordinals),
           "plural": [{"category": "one", "mod10": [1], "not_mod100": [11], "source": BE_PLURAL},
                      {"category": "few", "mod10": [2, 3, 4], "not_mod100": [12, 13, 14], "source": BE_PLURAL}],
           "maximum": {"ordinal": ("9999", f"{BE_BASE} has the ordinals of the round thousands up to «дзевяцітысячны», so the ordinal "
                                   "stops at 9999")},
           "note": MASCULINE},
    "is": {"cldr": 44, "cardinal": "spellout-cardinal-masculine", "ordinal": "ordinal-masculine", "gender": CARDINALS,
           "ordinal_gender": {gender: [f"ordinal-{gender}"] for gender in GENDERS}, "year": "year",
           "scale": ("long", "«milljarður» is 10^9 and «billjón» 10^12, the long scale"),
           "replace": {"sjó": ("sjö", f"{IS_BOOK}, p. 121: \"7 sjö\". BÍN ({IS_PAGES}/bin-sjö.txt) has «sjö» too")},
           "rulesets": cardinals(IS_CARDINAL, lambda gender: [
               ("100", f"eitt hundrað[→%rest-{gender}→];"), ("200", f"←%spellout-cardinal-neuter← hundruð[→%rest-{gender}→];"),
               *scaled(IS_WORDS, gender), ("1000000000000000000", STOP)], ("og", IS_WORDS)) | all_genders(is_ordinals)
           | {"year": (IS_YEAR, [("-x", "mínus →→;"), ("0", "=%spellout-cardinal-neuter=;"),
                                 ("1100", "←%spellout-cardinal-neuter← hundruð[→%rest-neuter→];", "100"),
                                 ("2000", "=%spellout-cardinal-neuter=;")])},
           "round": last_scaled(IS_WORDS),
           "plural": [{"category": "one", "mod10": [1], "not_mod100": [11], "source": IS_PLURAL}],
           "maximum": {"ordinal": ("999999", "The sources print no ordinal of a compound from 10^6 on, so the ordinal stops at 999999")},
           "note": f"{MASCULINE}. The XML has no ordinal rule set"},
    "mk": {"cldr": 44, "cardinal": "spellout-cardinal-masculine", "ordinal": "ordinal-masculine", "gender": CARDINALS,
           "ordinal_gender": {gender: [f"ordinal-{gender}"] for gender in GENDERS},
           "scale": ("long", "«милијарда» is 10^9 and «билион» 10^12, the long scale"),
           "rulesets": cardinals(MK_CARDINAL, lambda gender: [
               *([("2", "две;"), ("3", "=%spellout-cardinal-masculine=;"),
                  *((str(n * 10), f"{word}[ и →→];") for n, word in enumerate(MK_TENS, 2))] if gender == "neuter" else []),
               *((f"{n}00", f"{word}[→%rest-{gender}→];") for n, word in enumerate(MK_HUNDRED_WORDS, 1)),
               ("1000", f"илјада[→%rest-{gender}→];"), ("2000", scaled(MK_WORDS, gender)[0][1]),
               *scaled(MK_WORDS[1:], gender), ("1000000000000000", STOP)], ("и", MK_WORDS)) | all_genders(mk_ordinals),
           "round": last_scaled(MK_WORDS),
           "decimal_text": ("←← запирка →→;", MK_DECIMAL),
           "plural": [{"category": "one", "mod10": [1], "not_mod100": [11], "source": MK_PLURAL}],
           "maximum": {"cardinal": MK_MAXIMUM, "ordinal": ("9999", "The sources print no ordinal from 10^4 on, so the ordinal stops at 9999")},
           "note": f"{MASCULINE}. The XML has no ordinal rule set"},
    "ta": {"cldr": 44, "cardinal": "spellout-cardinal", "ordinal": "spellout-ordinal",
           "scale": ("short", "the rule sets count with «லட்சம்» (10^5) and «கோடி» (10^7) and name no word for 10^9 or 10^12, so the "
                     "scale changes no value"),
           "rulesets": {
               "spellout-cardinal": (f"{TA_JOINED}. {TA_APART}. {TA_LARGE}", [
                   *ta_tens("units", "ு"), *ta_hundreds("→→", "ு", "ம்"), ("100000", "←%counting← லட்ச[த்து →→|ம்];"),
                   ("10000000", "←%counting← கோடி[யே →→];"), ("100000000000000", STOP)]),
               "units": (TA_JOINED, [(str(n), f"{unit}ு;") for n, unit in enumerate(TA_UNITS, 1)]),
               "thousands": (TA_THOUSANDS, [*((str(n), f"{word};") for n, word in enumerate(TA_THOUSAND_WORDS, 1)),
                                            *ta_tens("units-thousands", "ாயிர")]),
               "units-thousands": (TA_THOUSANDS, [("1", "ோராயிர;"), *((str(n), "ுநாலாயிர;" if n == 4 else f"{unit}ாயிர;")
                                                                    for n, unit in enumerate(TA_UNITS[1:], 2))]),
               "counting": (TA_LARGE, [("1", "ஒரு;"), ("2", "=%spellout-cardinal=;"), ("11", "பதினொரு;"), ("12", "=%spellout-cardinal=;"),
                                       *ta_tens("units-counting", "ு"), *ta_hundreds("→→", "ு", "ம்"),
                                       ("100000", "←%counting← லட்ச[த்து →→|ம்];"), ("10000000", STOP)]),
               "units-counting": (TA_LARGE, [("1", "ொரு;"), ("2", "=%units=;")]),
               "spellout-ordinal": (TA_ORDINAL, [
                   ("0", "பூஜ்யமாவது;"), ("1", "முதலாவது;"), *((str(n), f"{word}ாவது;") for n, word in enumerate(TA_WORDS, 2)),
                   *ta_tens("units-ordinal", "ாவது"), *ta_hundreds("→%last-ordinal→", "ாவது", "மாவது"), ("100000", STOP)]),
               "units-ordinal": (TA_ORDINAL, [(str(n), f"{unit}ாவது;") for n, unit in enumerate(TA_UNITS, 1)]),
               "last-ordinal": (TA_ORDINAL, [("1", "ஒன்றாவது;"), ("2", "=%spellout-ordinal=;")])},
           "maximum": {"cardinal": ("99999999999999", "A count of crores stops at 9999999, below the crore, so the cardinal stops at 10^14 - 1"),
                       "ordinal": ("99999", "The source has no ordinal of a lakh or a crore, so the ordinal stops at 99999")}},
}

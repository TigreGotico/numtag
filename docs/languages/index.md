# Supported languages

<!-- agent-hint
covers: Per lexicon, what numtag reads and writes, and its score on the gold corpus.
source: numtag/lexicon/*.json, benchmarks/results.json
generated: yes, by scripts/language_table.py; do not edit by hand
verify: python scripts/language_table.py --check
see: ../adding-a-language.md, ../benchmarks.md
-->

Each row is one lexicon in `numtag/lexicon/`. The columns answer these questions:

- **Reads**: which numbers in words does `tag_numbers` find? Every reader also reads digits. "no reader" marks a [writer-only lexicon](../lexicon-format.md#writer-only-lexicons).
- **Writes**: which numbers does `spell` write in words?
- **Scale**: does a word such as "billion" have its long value or its short value by default ([number-scale.md](../number-scale.md))? A dash means that the reader has no word whose value depends on the scale.
- **Own digits**: does `tag_numbers` read the digits of the script of the language, without `native_digits=True`?
- **Vague words**: does `tag_vague_quantities` find amounts such as "several" ([vague-quantities.md](../vague-quantities.md))? "one" means one phrase only.
- **Gold rows right**: how many rows of `tests/gold/<tag>.jsonl` does numtag read right? A dash means that the language has no gold file. The rows are the tests of the project, so [benchmarks.md](../benchmarks.md) has the evidence from outside.

![Of 89 lexicons, 76 read cardinals, 75 read ordinals and 75 read fractions. 89 write cardinals, 80 write ordinals and 62 write fractions. 38 use the long scale.](../img/coverage.png)

`img/plot_coverage.py` makes this figure from the lexicons.

![42 of 62 gold sets score 100 %. The lowest are mt at 98.4 %, th at 98.8 %, pt-BR at 98.9 %.](../img/share.png)

`img/plot_share.py` makes this figure from `benchmarks/results.json`.

The leader languages are the languages that a native speaker of the project reviews. They come first, each named by its full tag and the lexicon that the tag reads. The other languages follow in the order of their tags.

| Language | Tag | Reads | Writes | Scale | Own digits | Vague words | Gold rows right | Page |
|---|---|---|---|---|---|---|---|---|
| Portuguese (Portugal) | `pt-PT` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | long | no | yes | 475 of 480 (99.0%) | [pt.md](pt.md) |
| Portuguese (Brazil) | `pt-BR` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | short | no | yes | 465 of 470 (98.9%) | [pt.md](pt.md) |
| Spanish | `es-CO` (reads `es`) | cardinals, ordinals, fractions | cardinals, ordinals, fractions | long | no | no | 241 of 243 (99.2%) | [ibero.md](ibero.md) |
| French | `fr-FR` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | long | no | no | 204 of 206 (99.0%) | [fr.md](fr.md) |
| Italian | `it-IT` (reads `it`) | cardinals, ordinals, fractions | cardinals, ordinals, fractions | long | no | no | 192 of 194 (99.0%) | [it-ro-eu-id.md](it-ro-eu-id.md) |
| German | `de-DE` (reads `de`) | cardinals, ordinals, fractions | cardinals, ordinals, fractions | long | no | one | 208 of 208 (100.0%) | [germanic.md](germanic.md) |
| Dutch | `nl-NL` (reads `nl`) | cardinals, ordinals, fractions | cardinals, ordinals, fractions | long | no | one | 187 of 187 (100.0%) | [germanic.md](germanic.md) |
| Danish | `da-DK` (reads `da`) | cardinals, ordinals, fractions | cardinals, ordinals, fractions | long | no | no | 181 of 181 (100.0%) | [germanic.md](germanic.md) |
| Kabyle | `kab` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | - | no | no | 204 of 204 (100.0%) | [el-ar-he-fa-kab.md](el-ar-he-fa-kab.md) |
| Hindi | `hi-IN` (reads `hi`) | cardinals, ordinals, fractions | cardinals, ordinals, fractions | - | yes | no | 284 of 284 (100.0%) | [hi.md](hi.md) |
| Bengali | `bn-IN` (reads `bn`) | cardinals, ordinals, fractions | cardinals, ordinals, fractions | - | yes | no | 75 of 75 (100.0%)[^bn] | [bn.md](bn.md) |
| Marwari | `mwr` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | - | yes | no | 26 of 26 (100.0%)[^mwr] | [mwr.md](mwr.md) |
| Arabic (Hijazi) | `acw` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | short | yes | no | - | [el-ar-he-fa-kab.md](el-ar-he-fa-kab.md) |
| Arabic (Tunisian) | `aeb` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | short | yes | no | - | [el-ar-he-fa-kab.md](el-ar-he-fa-kab.md) |
| Afrikaans | `af` | no reader | cardinals, ordinals | - | no | no | - | - |
| Arabic (Gulf) | `afb` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | short | yes | no | - | [el-ar-he-fa-kab.md](el-ar-he-fa-kab.md) |
| Amharic | `am` | no reader | cardinals, ordinals | - | no | no | - | - |
| Aragonese | `an` | cardinals, ordinals, fractions | cardinals | long | no | no | 153 of 153 (100.0%) | [ibero.md](ibero.md) |
| Arabic (Levantine) | `apc` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | short | yes | no | - | [el-ar-he-fa-kab.md](el-ar-he-fa-kab.md) |
| Arabic | `ar` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | short | yes | no | 156 of 157 (99.4%) | [el-ar-he-fa-kab.md](el-ar-he-fa-kab.md) |
| Arabic (Algerian) | `arq` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | short | yes | no | - | [el-ar-he-fa-kab.md](el-ar-he-fa-kab.md) |
| Arabic (Najdi) | `ars` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | short | yes | no | - | [el-ar-he-fa-kab.md](el-ar-he-fa-kab.md) |
| Arabic (Moroccan) | `ary` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | short | yes | no | - | [el-ar-he-fa-kab.md](el-ar-he-fa-kab.md) |
| Arabic (Egyptian) | `arz` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | short | yes | no | - | [el-ar-he-fa-kab.md](el-ar-he-fa-kab.md) |
| Asturian | `ast` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | long | no | no | 178 of 179 (99.4%) | [ibero.md](ibero.md) |
| Azerbaijani | `az` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | short | no | no | 176 of 176 (100.0%) | [uralic-turkic.md](uralic-turkic.md) |
| Belarusian | `be` | cardinals, ordinals, fractions | cardinals, ordinals | short | no | no | 184 of 184 (100.0%) | [slavic.md](slavic.md) |
| Bulgarian | `bg` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | short | no | no | 163 of 163 (100.0%) | [slavic.md](slavic.md) |
| Bosnian | `bs` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | long | no | yes | - | [slavic.md](slavic.md) |
| Catalan | `ca` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | long | no | no | 230 of 232 (99.1%) | [ibero.md](ibero.md) |
| Catalan (Valencian) | `ca-ES-valencia` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | long | no | no | - | [ibero.md](ibero.md) |
| Czech | `cs` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | long | no | no | 184 of 185 (99.5%) | [slavic.md](slavic.md) |
| Welsh | `cy` | no reader | cardinals | - | no | no | - | - |
| German (Switzerland) | `de-CH` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | long | no | one | - | [germanic.md](germanic.md) |
| German (Liechtenstein) | `de-LI` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | long | no | one | - | [germanic.md](germanic.md) |
| Greek | `el` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | - | no | no | 161 of 161 (100.0%) | [el-ar-he-fa-kab.md](el-ar-he-fa-kab.md) |
| English | `en` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | short | no | yes | 443 of 445 (99.6%) | [en.md](en.md) |
| English (United States) | `en-US` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | short | no | yes | - | [en.md](en.md) |
| Esperanto | `eo` | cardinals, ordinals, fractions | cardinals, ordinals | long | no | yes | 215 of 215 (100.0%) | [eo.md](eo.md) |
| Estonian | `et` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | short | no | no | 175 of 175 (100.0%) | [uralic-turkic.md](uralic-turkic.md) |
| Basque | `eu` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | long | no | no | 168 of 168 (100.0%) | [it-ro-eu-id.md](it-ro-eu-id.md) |
| Persian | `fa` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | short | yes | no | 155 of 155 (100.0%) | [el-ar-he-fa-kab.md](el-ar-he-fa-kab.md) |
| Finnish | `fi` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | long | no | no | 181 of 181 (100.0%) | [uralic-turkic.md](uralic-turkic.md) |
| Filipino | `fil` | no reader | cardinals, ordinals | - | no | no | - | - |
| French (Belgium) | `fr-BE` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | long | no | no | 22 of 22 (100.0%)[^fr-BE] | [fr.md](fr.md) |
| French (Switzerland) | `fr-CH` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | long | no | no | 20 of 20 (100.0%)[^fr-CH] | [fr.md](fr.md) |
| West Frisian | `fy` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | long | no | no | 156 of 156 (100.0%) | [germanic.md](germanic.md) |
| Irish | `ga` | no reader | cardinals | - | no | no | - | - |
| Galician | `gl` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | long | no | no | 186 of 186 (100.0%) | [ibero.md](ibero.md) |
| Hebrew | `he` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | - | no | no | 159 of 160 (99.4%) | [el-ar-he-fa-kab.md](el-ar-he-fa-kab.md) |
| Croatian | `hr` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | long | no | yes | 182 of 183 (99.5%) | [slavic.md](slavic.md) |
| Hungarian | `hu` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | long | no | no | 195 of 197 (99.0%) | [uralic-turkic.md](uralic-turkic.md) |
| Armenian | `hy` | no reader | cardinals | - | no | no | - | - |
| Indonesian | `id` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | - | no | no | 174 of 175 (99.4%) | [it-ro-eu-id.md](it-ro-eu-id.md) |
| Icelandic | `is` | no reader | cardinals, ordinals | - | no | no | - | - |
| Japanese | `ja` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | - | yes | no | 155 of 155 (100.0%) | [ja.md](ja.md) |
| Georgian | `ka` | no reader | cardinals | - | no | no | - | - |
| Kazakh | `kk` | no reader | cardinals, ordinals | - | no | no | - | - |
| Khmer | `km` | no reader | cardinals, ordinals | - | no | no | - | - |
| Korean | `ko` | cardinals, ordinals | cardinals, ordinals | - | no | no | 162 of 162 (100.0%) | [ko.md](ko.md) |
| Luxembourgish | `lb` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | long | no | yes | 209 of 209 (100.0%) | [lb.md](lb.md) |
| Lao | `lo` | no reader | cardinals, ordinals | - | no | no | - | - |
| Lithuanian | `lt` | cardinals, ordinals, fractions | cardinals | short | no | yes | 167 of 167 (100.0%) | [baltic.md](baltic.md) |
| Latvian | `lv` | cardinals, ordinals, fractions | cardinals | short | no | yes | 189 of 191 (99.0%) | [baltic.md](baltic.md) |
| Macedonian | `mk` | cardinals, ordinals, fractions | cardinals, ordinals | long | no | no | 163 of 163 (100.0%) | [slavic.md](slavic.md) |
| Malay | `ms` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | short | no | one | 161 of 162 (99.4%) | [it-ro-eu-id.md](it-ro-eu-id.md) |
| Maltese | `mt` | cardinals, ordinals, fractions | cardinals | short | no | no | 182 of 185 (98.4%) | [el-ar-he-fa-kab.md](el-ar-he-fa-kab.md) |
| Mirandese | `mwl` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | long | no | no | 173 of 173 (100.0%) | [ibero.md](ibero.md) |
| Burmese | `my` | no reader | cardinals, ordinals | - | no | no | - | - |
| Norwegian Bokmål | `nb` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | long | no | no | 178 of 178 (100.0%) | [germanic.md](germanic.md) |
| Nepali | `ne` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | - | yes | no | 158 of 159 (99.4%) | [ne.md](ne.md) |
| Norwegian Nynorsk | `nn` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | long | no | no | 157 of 157 (100.0%) | [germanic.md](germanic.md) |
| Occitan | `oc` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | long | no | no | 174 of 174 (100.0%) | [ibero.md](ibero.md) |
| Polish | `pl` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | long | no | no | 167 of 167 (100.0%) | [slavic.md](slavic.md) |
| Romanian | `ro` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | long | no | no | 164 of 164 (100.0%) | [it-ro-eu-id.md](it-ro-eu-id.md) |
| Russian | `ru` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | short | no | no | 228 of 229 (99.6%) | [slavic.md](slavic.md) |
| Slovak | `sk` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | long | no | no | 154 of 154 (100.0%) | [slavic.md](slavic.md) |
| Slovene | `sl` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | long | no | no | 166 of 166 (100.0%) | [slavic.md](slavic.md) |
| Albanian | `sq` | cardinals, fractions | cardinals | long | no | no | 183 of 183 (100.0%) | [sq.md](sq.md) |
| Serbian | `sr` | cardinals, ordinals, fractions | cardinals, ordinals | long | no | yes | 149 of 149 (100.0%) | [slavic.md](slavic.md) |
| Serbian (Latin script) | `sr-Latn` | cardinals, ordinals, fractions | cardinals, ordinals | long | no | yes | - | [slavic.md](slavic.md) |
| Swedish | `sv` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | long | no | no | 176 of 176 (100.0%) | [germanic.md](germanic.md) |
| Swahili | `sw` | cardinals, ordinals, fractions | cardinals, ordinals | short | no | no | 194 of 194 (100.0%) | [sw.md](sw.md) |
| Tamil | `ta` | no reader | cardinals, ordinals | - | no | no | - | - |
| Thai | `th` | cardinals, ordinals, fractions | cardinals, ordinals | - | yes | one | 167 of 169 (98.8%) | [th.md](th.md) |
| Turkish | `tr` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | short | no | yes | 192 of 192 (100.0%) | [uralic-turkic.md](uralic-turkic.md) |
| Ukrainian | `uk` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | short | no | no | 184 of 184 (100.0%) | [slavic.md](slavic.md) |
| Vietnamese | `vi` | cardinals, ordinals, fractions | cardinals, ordinals | - | no | no | 163 of 163 (100.0%) | [vi.md](vi.md) |
| Chinese | `zh` | cardinals, ordinals, fractions | cardinals, ordinals, fractions | - | yes | no | 152 of 152 (100.0%) | [zh.md](zh.md) |

[^bn]: The score of `bn` rests on 75 rows.

[^mwr]: The score of `mwr` rests on 26 rows.

[^fr-BE]: The score of `fr-BE` rests on 22 rows.

[^fr-CH]: The score of `fr-CH` rests on 20 rows.

---
[← Known defects](../known-defects.md) · [Home](../index.md) · [Portuguese →](pt.md)

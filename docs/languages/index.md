# Supported languages

<!-- agent-hint
covers: Per lexicon, what numtag reads and writes, and its score on the gold corpus.
source: numtag/lexicon/*.json, benchmarks/results.json
generated: yes, by scripts/language_table.py; do not edit by hand
verify: python scripts/language_table.py --check
see: ../adding-a-language.md, ../benchmarks.md
-->

Each row is one lexicon in `numtag/lexicon/`. A lexicon reads cardinals when it has unit entries, ordinals when it has ordinal entries or entries with an ordinal form, and fractions when it has half, denominator, fraction or rational entries. It has a writer when the file has a `writer` block. A writer-only lexicon has no reader: its row says "no reader", and no spelling of its writer reads back ([round-trip.md](../round-trip.md)). "Gold rows" is the number of rows in `tests/gold/<lang>.jsonl`, "Rows right" is the number of rows that numtag reads right, from `benchmarks/results.json`, and "Share" is rows right divided by gold rows. A dash means the language has no gold file.

![Of 84 lexicons, 72 read cardinals, 71 read ordinals, 68 read fractions and 84 have a writer.](../img/coverage.png)

`img/plot_coverage.py` makes this figure from `numtag/lexicon/*.json`.

![40 of 59 gold sets score 100 %. The lowest are mt at 98.4 %, pt-BR at 98.9 %, lv at 99.0 %.](../img/share.png)

`img/plot_share.py` makes this figure from `benchmarks/results.json`.

The leader languages are the languages that a native speaker of the project reviews. They come first, each named by its full tag and the lexicon that the tag resolves to. The other languages follow in alphabetical order.

| Language | Cardinals | Ordinals | Fractions | Writer | Gold rows | Rows right | Share | Page |
|---|---|---|---|---|---|---|---|---|
| `pt-PT` | yes | yes | yes | yes | 480 | 475 | 99.0% | [pt.md](pt.md) |
| `pt-BR` | yes | yes | yes | yes | 470 | 465 | 98.9% | [pt.md](pt.md) |
| `es-CO` (resolves to `es`) | yes | yes | yes | yes | 243 | 241 | 99.2% | [ibero.md](ibero.md) |
| `fr-FR` | yes | yes | yes | yes | 206 | 204 | 99.0% | [fr.md](fr.md) |
| `it-IT` (resolves to `it`) | yes | yes | yes | yes | 194 | 192 | 99.0% | [it-ro-eu-id.md](it-ro-eu-id.md) |
| `de-DE` (resolves to `de`) | yes | yes | yes | yes | 208 | 208 | 100.0% | [germanic.md](germanic.md) |
| `nl-NL` (resolves to `nl`) | yes | yes | yes | yes | 187 | 187 | 100.0% | [germanic.md](germanic.md) |
| `da-DK` (resolves to `da`) | yes | yes | yes | yes | 181 | 181 | 100.0% | [germanic.md](germanic.md) |
| `kab` | yes | yes | yes | yes | 204 | 204 | 100.0% | [el-ar-he-fa-kab.md](el-ar-he-fa-kab.md) |
| `hi-IN` (resolves to `hi`) | yes | yes | yes | yes | 284 | 284 | 100.0% | [hi.md](hi.md) |
| `bn-IN` (resolves to `bn`) | yes | yes | yes | yes | 75 | 75 | 100.0%[^bn] | [bn.md](bn.md) |
| `mwr` | yes | yes | yes | yes | 26 | 26 | 100.0%[^mwr] |  |
| `acw` | yes | yes | yes | yes | - | - | - | [el-ar-he-fa-kab.md](el-ar-he-fa-kab.md) |
| `aeb` | yes | yes | yes | yes | - | - | - | [el-ar-he-fa-kab.md](el-ar-he-fa-kab.md) |
| `af` | no reader | no | no | yes | - | - | - |  |
| `afb` | yes | yes | yes | yes | - | - | - | [el-ar-he-fa-kab.md](el-ar-he-fa-kab.md) |
| `am` | no reader | no | no | yes | - | - | - |  |
| `an` | yes | yes | yes | yes | 153 | 153 | 100.0% | [ibero.md](ibero.md) |
| `apc` | yes | yes | yes | yes | - | - | - | [el-ar-he-fa-kab.md](el-ar-he-fa-kab.md) |
| `ar` | yes | yes | yes | yes | 157 | 156 | 99.4% | [el-ar-he-fa-kab.md](el-ar-he-fa-kab.md) |
| `arq` | yes | yes | yes | yes | - | - | - | [el-ar-he-fa-kab.md](el-ar-he-fa-kab.md) |
| `ars` | yes | yes | yes | yes | - | - | - | [el-ar-he-fa-kab.md](el-ar-he-fa-kab.md) |
| `ary` | yes | yes | yes | yes | - | - | - | [el-ar-he-fa-kab.md](el-ar-he-fa-kab.md) |
| `arz` | yes | yes | yes | yes | - | - | - | [el-ar-he-fa-kab.md](el-ar-he-fa-kab.md) |
| `ast` | yes | yes | yes | yes | 176 | 175 | 99.4% | [ibero.md](ibero.md) |
| `az` | yes | yes | yes | yes | 176 | 176 | 100.0% | [uralic-turkic.md](uralic-turkic.md) |
| `bg` | yes | yes | yes | yes | 163 | 163 | 100.0% | [slavic.md](slavic.md) |
| `ca` | yes | yes | yes | yes | 228 | 226 | 99.1% | [ibero.md](ibero.md) |
| `ca-ES-valencia` | yes | yes | yes | yes | - | - | - | [ibero.md](ibero.md) |
| `cs` | yes | yes | yes | yes | 185 | 184 | 99.5% | [slavic.md](slavic.md) |
| `cy` | no reader | no | no | yes | - | - | - |  |
| `de-CH` | yes | yes | yes | yes | - | - | - | [germanic.md](germanic.md) |
| `de-LI` | yes | yes | yes | yes | - | - | - | [germanic.md](germanic.md) |
| `el` | yes | yes | yes | yes | 161 | 161 | 100.0% | [el-ar-he-fa-kab.md](el-ar-he-fa-kab.md) |
| `en` | yes | yes | yes | yes | 445 | 443 | 99.6% | [en.md](en.md) |
| `en-US` | yes | yes | yes | yes | - | - | - | [en.md](en.md) |
| `eo` | yes | yes | yes | yes | 213 | 213 | 100.0% |  |
| `et` | yes | yes | yes | yes | 170 | 170 | 100.0% | [uralic-turkic.md](uralic-turkic.md) |
| `eu` | yes | yes | yes | yes | 168 | 168 | 100.0% | [it-ro-eu-id.md](it-ro-eu-id.md) |
| `fa` | yes | yes | yes | yes | 153 | 153 | 100.0% | [el-ar-he-fa-kab.md](el-ar-he-fa-kab.md) |
| `fi` | yes | yes | yes | yes | 181 | 181 | 100.0% | [uralic-turkic.md](uralic-turkic.md) |
| `fil` | no reader | no | no | yes | - | - | - |  |
| `fr-BE` | yes | yes | yes | yes | 22 | 22 | 100.0%[^fr-BE] | [fr.md](fr.md) |
| `fr-CH` | yes | yes | yes | yes | 20 | 20 | 100.0%[^fr-CH] | [fr.md](fr.md) |
| `fy` | yes | yes | yes | yes | 156 | 156 | 100.0% | [germanic.md](germanic.md) |
| `ga` | no reader | no | no | yes | - | - | - |  |
| `gl` | yes | yes | yes | yes | 186 | 186 | 100.0% | [ibero.md](ibero.md) |
| `he` | yes | yes | yes | yes | 160 | 159 | 99.4% | [el-ar-he-fa-kab.md](el-ar-he-fa-kab.md) |
| `hr` | yes | yes | yes | yes | 183 | 182 | 99.5% | [slavic.md](slavic.md) |
| `hu` | yes | yes | yes | yes | 197 | 195 | 99.0% | [uralic-turkic.md](uralic-turkic.md) |
| `hy` | no reader | no | no | yes | - | - | - |  |
| `id` | yes | yes | yes | yes | 175 | 174 | 99.4% | [it-ro-eu-id.md](it-ro-eu-id.md) |
| `ja` | yes | yes | no | yes | 155 | 155 | 100.0% | [ja.md](ja.md) |
| `ka` | no reader | no | no | yes | - | - | - |  |
| `kk` | no reader | no | no | yes | - | - | - |  |
| `km` | no reader | no | no | yes | - | - | - |  |
| `ko` | yes | yes | no | yes | 162 | 162 | 100.0% | [ko.md](ko.md) |
| `lb` | yes | yes | yes | yes | 209 | 209 | 100.0% | [lb.md](lb.md) |
| `lo` | no reader | no | no | yes | - | - | - |  |
| `lt` | yes | yes | yes | yes | 167 | 167 | 100.0% | [baltic.md](baltic.md) |
| `lv` | yes | yes | yes | yes | 191 | 189 | 99.0% | [baltic.md](baltic.md) |
| `ms` | yes | yes | yes | yes | 162 | 161 | 99.4% | [it-ro-eu-id.md](it-ro-eu-id.md) |
| `mt` | yes | yes | yes | yes | 185 | 182 | 98.4% | [el-ar-he-fa-kab.md](el-ar-he-fa-kab.md) |
| `mwl` | yes | yes | yes | yes | 173 | 173 | 100.0% | [ibero.md](ibero.md) |
| `my` | no reader | no | no | yes | - | - | - |  |
| `nb` | yes | yes | yes | yes | 178 | 178 | 100.0% | [germanic.md](germanic.md) |
| `ne` | yes | yes | yes | yes | 159 | 158 | 99.4% | [ne.md](ne.md) |
| `nn` | yes | yes | yes | yes | 157 | 157 | 100.0% | [germanic.md](germanic.md) |
| `oc` | yes | yes | yes | yes | 174 | 174 | 100.0% | [ibero.md](ibero.md) |
| `pl` | yes | yes | yes | yes | 167 | 167 | 100.0% | [slavic.md](slavic.md) |
| `ro` | yes | yes | yes | yes | 164 | 164 | 100.0% | [it-ro-eu-id.md](it-ro-eu-id.md) |
| `ru` | yes | yes | yes | yes | 229 | 228 | 99.6% | [slavic.md](slavic.md) |
| `sk` | yes | yes | yes | yes | 154 | 154 | 100.0% | [slavic.md](slavic.md) |
| `sl` | yes | yes | yes | yes | 166 | 166 | 100.0% | [slavic.md](slavic.md) |
| `sq` | yes | no | no | yes | 170 | 170 | 100.0% |  |
| `sr` | yes | yes | yes | yes | 149 | 149 | 100.0% | [slavic.md](slavic.md) |
| `sr-Latn` | yes | yes | yes | yes | - | - | - | [slavic.md](slavic.md) |
| `sv` | yes | yes | yes | yes | 176 | 176 | 100.0% | [germanic.md](germanic.md) |
| `sw` | yes | yes | yes | yes | 194 | 194 | 100.0% | [sw.md](sw.md) |
| `th` | no reader | no | no | yes | - | - | - |  |
| `tr` | yes | yes | yes | yes | 192 | 192 | 100.0% | [uralic-turkic.md](uralic-turkic.md) |
| `uk` | yes | yes | yes | yes | 184 | 184 | 100.0% | [slavic.md](slavic.md) |
| `vi` | yes | yes | yes | yes | 163 | 163 | 100.0% | [vi.md](vi.md) |
| `zh` | yes | yes | no | yes | 152 | 152 | 100.0% | [zh.md](zh.md) |

[^bn]: The score of `bn` rests on 75 rows.

[^mwr]: The score of `mwr` rests on 26 rows.

[^fr-BE]: The score of `fr-BE` rests on 22 rows.

[^fr-CH]: The score of `fr-CH` rests on 20 rows.

---
[← Known defects](../known-defects.md) · [Home](../index.md) · [Portuguese →](pt.md)

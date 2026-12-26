> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 38: is the bench gallows `ckh` acting like an apothecary weight sign?

Preregistration: `scripts38/PREREG38_WEIGHT_SIGN.md` (PR #215, merged before any measurement). Issue #183. Corpus 10b.

## Verdict

**Section effect only. `ckh` does not behave like a weight sign.**

- **T1 passes.** `ckh` is about 1.9 times as frequent on the pharmaceutical pages as on the other pages, even with Currier language and scribe held fixed: 45.7 vs 23.9 to 24.1 per 1,000 words, page-permutation p 0.004 to 0.005 in all three cells.
- **T2 fails.** On the pharmaceutical pages, `ckh`-words sit next to number-like tokens no more often than a within-line shuffle predicts (p 0.13), and no more often than `cth`/`cph`/`cfh` words do (p 0.47). They are not next to label (ingredient-like) words either (p 0.75 and 0.70).
- **T3 fails.** Label words in the paragraph text do not have a `ckh`-word nearby more often than chance: 15.5% vs 13.8%, p 0.17. The own-page version gives p 0.68, and page-level label counts are not correlated with `ckh` rate (rho 0.09, p 0.37).
- **The positive control detects all three behaviours.** This is Celsus, *De medicina*, with every run of weight words replaced by a single marker. The negative control fails all three.
- **Exploratory (not preregistered).** The pharmaceutical excess is a trade inside the bench gallows. `cth` falls on the same pages (25 vs 55 to 59 per 1,000), so the total of all bench gallows is not higher there (80.8 vs 93 to 98, p 0.78 to 0.89). The share of `ckh` among bench gallows rises from about 25% to 57% (p 0.0001). A weight sign added to recipes would raise the total. The pattern found looks more like the scribe choosing `ckh` over `cth` on these pages.
- **Secondary, d / dram / ounce / '8'.** `d` is not enriched on pharmaceutical pages within Currier A or within hand 1 (266 vs 251 to 258, p 0.29 to 0.37). It is not next to number-like or label words either. Issue #183 noted that `d` is lowest in the pharmaceutical section. That is true over the whole manuscript (266 vs 314 to 402 per 1,000), but it goes away once Currier A pages are compared only with Currier A pages, so it is a Currier A vs B difference.

No weight, number or meaning is assigned to `ckh`, `d` or any word.

## The project owner's words (verbatim, issue #183)

> [project hypothesis, see Research Questions in the ledger]

He gave this context with it: the libra sign ℔ flipped vertically looks like EVA `ckh`, and `ckh` per 1,000 paragraph words is pharmaceutical 45.7, herbal 26.2, biological 28.4 and the other sections 17 to 19. These figures are reproduced exactly here. By section: text_only 18.7, stars 18.6, astronomical 17.9, cosmological 17.1.

## Controls first

### Positive and negative control: Celsus, *De medicina* (`results38/controls_celsus.json`)

**Text and set-up**
- Books 1-8, Marx 1915 text from LacusCurtius, public domain: 98,601 tokens in 207 chapters.
- Recipe section = books 5 and 6 (47 chapters, 28,469 tokens), fixed by book number.
- Pseudo-lines are 10 tokens long.
- The weight words were `p.` (pondo), the denarius sign 𐆖, libra, uncia, drachma, denarius (only before a numeral), scripulum, obolus, sextans, and the "ana" words `singulorum`/`singularum`. Each run of them became one marker `℔`: 619 runs, 6.3 per 1,000 words.

**Comparison words**
- Negative: the frequency-matched function word `ad` (618 occurrences).
- Number-like: Roman numerals, fraction tokens and number words.
- Ingredient-like: a fixed list of 56 drug genitives, written before tokenizing.

| Test | Marker ℔ (positive) | `ad` (negative) |
|---|---|---|
| T1 rate per 1,000, recipe vs other | 21.3 vs 0.2, z 4.6, **p 0.0001** | 7.4 vs 5.8, z 1.6, p 0.056 (fails, as required) |
| T2 next to a number-like token (either side) | 0.797 vs shuffle 0.334, **p 0.001**; vs `ad` 0.024, **p 0.001** | 0.024 vs 0.036, p 0.89 |
| T2 next to an ingredient word (either side) | 0.422 vs 0.386, p 0.020; vs `ad` 0.019, p 0.001 | 0.019 vs 0.059, p 1.0 |
| T2 gate (Holm across the 2 features) | **pass** (num) | fail |
| T3 ingredient word with marker within ±2 | 0.455 vs 0.352, **p 0.001** | 0.007 vs 0.020, p 1.0 |

The pipeline finds the marker's recipe behaviour where it exists. In the real recipes the direction is clear: the next token is a number 79.5% of the time, and the previous token is an ingredient 41.4% of the time ("resinae ℔ III"). The negative word fails everything, so no T2 or T3 comparison is labeled "not specific". All prereg requirements are met.

### Standard controls (`results38/standard_controls.json`)

**T1 calibration.** Each control text is laid on the Voynich skeleton, so its pseudo pages carry the section, Currier and hand of the Voynich page they copy. Each control's marker is the one matched to the `ckh` rate.

| Control | Marker (per 1,000) | Currier A p | Hand 1 p | Pharma vs herbal A p |
|---|---|---|---|---|
| Bede | `ad` (24.6) | 0.32 | 0.30 | 0.28 |
| Substitution-encrypted Bede | `vs` (24.6) | 0.32 | 0.30 | 0.28 |
| Italian prose | `mo` (24.5) | 0.50 | 0.38 | 0.36 |
| Timm-style fake | `tch` (2.2; see D1) | 1.0 | 1.0 | 1.0 |

No control text produces a false T1 pass, so the page-permutation null is not too liberal.

**Within-page shuffled Voynich (seed 20261117).** T2 fails (number-like p 0.95 / 0.73, ingredient-like p 0.92 / 0.98). T3 fails (p 0.83). T1 is unchanged by construction, because page counts stay the same.

**Timm fake.** T2 and T3 are uninformative (see D1).

**Not run.** Bede, Italian and encrypted Bede were not put through T2/T3, because the number-like and label classes are defined on Voynich glyphs. This was stated in the prereg.

## T1: enrichment with confounds held fixed (`results38/voynich_t1.json`)

The 16 pharmaceutical pages are all Currier A and all hand 1. The null is 10,000 page permutations.

| Cell | Pages (pharma) | ckh rate, pharma vs other | Ratio | D | z | p |
|---|---|---|---|---|---|---|
| Currier A only | 114 (16) | 45.7 vs 23.9 | 1.91 | 21.8 | 2.99 | **0.0037** |
| Hand 1 only | 112 (16) | 45.7 vs 24.1 | 1.90 | 21.6 | 2.87 | **0.0048** |
| Pharma vs herbal A, hand 1 | 111 (16) | 45.7 vs 24.0 | 1.90 | 21.7 | 2.82 | **0.0046** |

**Pass:** p < 0.01 in all three cells. The excess is spread over the pages: 14 of 16 pharmaceutical pages are above 24 per 1,000, and the range is 22.4 (f88r) to 88.6 (f100v, f99r).

### Secondary checks (reported, not gated)

| Check | Pharma | Other | p |
|---|---|---|---|
| ckh share of gallows-family units, hand 1 (per 1,000 units) | 107.8 | 60.5 | 0.005 |
| Paragraph-first lines removed, Currier A | 46.2 | 26.0 | 0.015 |
| Paragraph-first lines removed, hand 1 | 46.2 | 26.7 | 0.017 |
| Paragraph-first lines removed, vs herbal A | 46.2 | 26.5 | 0.018 |
| Comparator `cth`, Currier A / hand 1 / herbal A | 25.2 | 55.0 / 59.4 / 58.8 | 0.999 to 1.0 |
| Frequency-matched non-gallows unit `tch` (26.3 overall) | 6.4 | 52.5 to 57.3 | 1.0 |
| ckh in pharmaceutical labels vs paragraph text | 12.0 (3 of 250 labels) | 45.7 | (descriptive) |

What the secondary checks show:
- With the paragraph-first lines removed, the effect is the same size, but p rises just above 0.01. Fewer pages and tokens make the test weaker.
- `ckh` is rare in the labels themselves. If the labels are ingredient names, the weight-sign reading gives no reason for them to lack it, but that inference is weak.

## T2: recipe slot (`results38/voynich_t2_t3.json`)

The sample is 107 `ckh`-words and 80 other-bench words in pharmaceutical paragraph text.
- Number-like = at most 2 units, an `ii` run, or the closed `daiin`-family pattern.
- Ingredient-like = the 228 pharmaceutical label types longer than 2 units.

| Feature | ckh-words | Shuffle null | p (shuffle) | Other bench | p (vs bench) |
|---|---|---|---|---|---|
| Next to a number-like token (either side) | 0.402 (left 0.206, right 0.243) | 0.350 | 0.13 | 0.388 | 0.47 |
| Next to an ingredient-like word (either side) | 0.178 (left 0.103, right 0.103) | 0.196 | 0.75 | 0.200 | 0.70 |

**Fail.** Neither feature passes either comparison. The directional splits do not pass either (right-side number p 0.12).

Contrast, herbal A hand 1 (191 `ckh`-words): number-like 0.503 vs 0.474 (p 0.19); ingredient-like 0.225 vs 0.174 (p 0.011). So `ckh`-words do not sit next to number-like tokens more on recipe pages than in the herbal text.

## T3: label link

| Statistic | ckh | Null | p |
|---|---|---|---|
| Label-word occurrences (291) with a ckh-word within ±2 (primary) | 0.155 | 0.138 | 0.17 |
| Own-page labels only (21 occurrences) | 0.143 | 0.149 | 0.68 |
| ±1 window | 0.076 | 0.076 | 0.56 |
| `cth`-words, ±2 (comparator) | 0.072 | 0.073 | 0.59 |
| Page level: labels per page vs ckh rate, Spearman (16 pages) | rho 0.09 | | 0.37 |

**Fail.**

## Exploratory: a ckh-for-cth trade (`scripts38/385_exploratory_bench.py`, `results38/exploratory_bench_swap.json`)

This was not preregistered. It was added after seeing that the `cth` comparator moves in the opposite direction. It uses the same machinery: page permutation, 10,000 permutations.

| Cell | All bench gallows per 1,000 words, pharma vs other | p | ckh share of bench units, pharma vs other | p |
|---|---|---|---|---|
| Currier A | 80.8 vs 92.9 | 0.78 | 56.6% vs 25.7% | 0.0001 |
| Hand 1 | 80.8 vs 98.4 | 0.89 | 56.6% vs 24.5% | 0.0001 |
| Pharma vs herbal A | 80.8 vs 96.5 | 0.87 | 56.6% vs 24.9% | 0.0001 |

On the pharmaceutical pages, `ckh` largely takes the place of `cth`. The total number of bench gallows does not go up.

This resembles the positional and scribal one-glyph alternations found in round 36: k/t pairs among the swaps, and the cth/ckh shape audit in round 35. A recipe marker would have to be added to the text, not traded for a sibling glyph. This is a description of the pattern. It does not establish what the trade means: it could be a scribe's choice, a later transcription habit, or a difference in content.

## Secondary: d / dram / ounce / '8' (`results38/d_secondary.json`)

| Cell | d per 1,000 words, pharma vs other | p |
|---|---|---|
| Currier A | 266.4 vs 251.2 | 0.29 |
| Hand 1 | 266.4 vs 258.1 | 0.37 |
| Pharma vs herbal A | 266.4 vs 257.8 | 0.36 |

- On the pharmaceutical pages, d-words (597) sit next to number-like tokens less often than the shuffle predicts (0.330 vs 0.381, p 0.998). Next to label words: 0.198 vs 0.207 (p 0.80).
- **As expected in the prereg, this is negative.** The "d is lowest in pharma" observation is true over the whole manuscript: pharmaceutical 266, astronomical 272, herbal 314, stars 319, cosmological 322, text_only 360, biological 402. It disappears within Currier A, where pharmaceutical is slightly above herbal A. It is a Currier A vs B difference, not a recipe-section one.

## Shape note: the libra abbreviation before 1450 (no test)

**What the sources say**
- The symbol ℔ (Unicode "L B BAR SYMBOL") comes from the scribal abbreviation of Latin *libra*. It is the letters l and b, joined, with a bar across the ascenders, which is the usual medieval mark of an abbreviation. Source: Wikipedia, "Pound (mass)".
- *libra* for a pound is first found in English in the late 14th century, "almost at the same time as *lb* started to be used". Source: World Wide Words.
- The project's own symbol library (`data32/apothecary/index.json`) marks the pre-1450 status of every apothecary sign as **unverified**. Its glyphs are Junicode renderings of later printed forms.

**What could not be found.** This round did not find a dated pre-1450 manuscript image of the barred lb. The exact 15th-century hand form therefore could not be compared.

**What is honestly observable**
- ℔ is two tall strokes, l and b, with a bowl at the foot of the second and a horizontal bar crossing both ascenders.
- `ckh` is a baseline bench (c...h) with a two-stemmed, looped gallows k standing on it. The bench bar crosses the gallows legs low (round 33: median 0.8 of leg height).
- Flipped vertically, ℔ puts the bowl on top and the crossing bar near the bottom. That gives a general "two stems + loop + crossing bar" resemblance.
- But ℔ has one bowl and no counterpart to the bench's two curved ends, while `ckh` has a loop on top joining the two stems and the bench strokes on both sides.
- The match is partial and generic. Many gallows-plus-bar shapes share it, including `cth`, which behaves differently here.

**Sources**
- [Pound (mass), Wikipedia](https://en.wikipedia.org/wiki/Pound_(mass))
- [World Wide Words, "Pound"](https://www.worldwidewords.org/qa-pou1.html)
- [Scribal abbreviation, Wikipedia](https://www.Wikipedia.org/wiki/Sigla)
- [Cappelli, *The Elements of Abbreviation in Medieval Latin Paleography* (KU ScholarWorks)](https://kuscholarworks.ku.edu/bitstream/handle/1808/1821/47cappelli.pdf;sequence=3)

## Deviations (2026-11-21)

- **D1, Timm control.** The Timm generator edits words using only the 15 most frequent units, so its rare units die out.
  - By the prereg rule, its T1 marker is `tch`, at 2.2 per 1,000 (Voynich `ckh` is 24.6). The T1 result (p 1.0) is reported but is a weak calibration.
  - The prereg unit is absent from the Timm pharmaceutical pages. T2/T3 therefore used the closest unit present there, `k`, at 322 per 1,000, with `a` as the comparator. That leaves only 1 ingredient-like occurrence, so Timm T2/T3 are uninformative.
  - The Bede, Italian and encrypted-Bede calibrations carry the T1 null check.
- **D2.** The bench-swap analysis is exploratory, added after seeing T1 and the `cth` comparator. It does not enter the verdict.
- **D3, implementation details not spelled out in the prereg.**
  - LacusCurtius page headers and the book-1 editor's notes are stripped from the Celsus tokens.
  - Spearman ranks break ties by order rather than averaging.
  - In the Celsus control the ingredient feature alone misses the shuffle comparison (p 0.020). The control's T2 passes on the number-like feature, as the gate allows.

## Limits

- **Small sample.** There are 16 pharmaceutical pages and 107 `ckh`-words. T2 and T3 can rule out large adjacency effects, but not small ones: the observed 0.402 vs 0.350 would need roughly 3 to 4 times the data to reach p < 0.01, if it is real.
- **The class definitions are guesses fixed in advance.** Number-like and ingredient-like are defined on glyph shape and label membership. If Voynich numbers or ingredient names are written some other way, T2 and T3 cannot see the slot. The positive control shows that the tests work when the classes are right. It cannot show that the Voynich classes are right.
- **T1 holds Currier language and hand fixed, not content.** Pharmaceutical pages differ from herbal pages in layout: short paragraphs among many labels. Any page-type habit, such as the `cth` → `ckh` trade, can produce a section effect.
- **The bench units depend on the transcription.** ZL @-codes for split or stretched bench gallows are folded into the 10b units as in round 35. A transcriber difference between cth and ckh on these pages is not excluded.
- **The control's weight signs are Roman-period.** Celsus uses the denarius sign and pondo, not the medieval ℔ ℥ ʒ. Recipe syntax (ingredient, sign, number) is the same in the Antidotarium tradition. No medieval Latin antidotary transcription was available locally or on the Latin Library.

## Files

- **Scripts:** `scripts38/common38.py`, `380_fetch_celsus.py` (network, data only), `381_build_celsus.py`, `382_controls.py`, `383_voynich.py`, `384_verdict.py`, `385_exploratory_bench.py`.
- **Data:** `data38/celsus_tokens.json`. The raw HTML in `data38/raw/` is not committed; rebuild it with 380.
- **Results:** `results38/controls_celsus.json`, `voynich_t1.json`, `voynich_t2_t3.json`, `standard_controls.json`, `d_secondary.json`, `exploratory_bench_swap.json`, `verdict.json`.

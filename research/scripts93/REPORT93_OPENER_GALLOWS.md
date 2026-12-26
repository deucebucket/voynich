> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 93: paragraph-opener gallows: flourish, roof, attached pieces, numbers

Preregistered in five parts, all merged before any round-93 Voynich statistic was computed:
- `PREREG93_OPENER_GALLOWS.md` (PR #361)
- `PREREG93b_CISTERCIAN.md` (#362)
- `PREREG93c_NUMBER_MATCH.md` (#363)
- `PREREG93d_NUMBER_SIGNATURES.md` (#364)
- `PREREG93e_SHAPE_VS_WORD.md` (#365)
- deviations after independent review 3 in `PREREG93f_REVIEW_FIXES.md` (#381)

Issues #96, #169, #92. Code is in `scripts93/` (`run_all.sh`), numbers in `results93/` (`tables.md` has every table), and the contact sheets are `results93/openers.png` and `results93/openers_composite.png`.

No glyph, stroke or word is given a meaning. Numbers are readings under fixed, preregistered mappings, not dates or quantities.

## Verdict

**Scribal style, not a sign system, and no number structure.** The details:

1. **What the flourish p is.** Opener gallows come in a small set of forms (eye labels, 708 usable openers):
   - p 312, t 161, k 85, f 44;
   - 13 split benches, 5 benches, 3 other gallows;
   - 83 openers that are not gallows.

   **Only one-legged gallows (p, f) and the split or bench gallows carry a roof:**
   - p: 163 of 312 roofed, median 5.3 x-heights;
   - f: 19 of 44, median 6.0;
   - split: 11 of 13, median 9.0;
   - t and k: 0 of 246.

   The roof nearly always ends in an upturned curl (142 of 163 p roofs). This replicates round 17 on a population 16 times larger.
2. **Roof against the text: nothing.** Roof presence does not track any text-side property, within form, against within-page nulls. Every one of these tests was powered at 91 to 100% against a planted link:
   - paragraph length (lines, words);
   - first versus later paragraph on the page;
   - stripped heading word;
   - whether the next line starts with a gallows;
   - first-word length;
   - first-line length.

   The only Holm-significant step-3 result is **roof presence by section** (z +3.9, Holm p 0.013; stars and biological roofed most). That is a style predictor, its planted control was caught only 30% of the time, and the text negative controls are all quiet. Roof length and roof-end form are **undetermined**: their planted links were detected in at most 56% of simulations.
3. **The composite sign the project owner described is the split bench.** The construction the project owner describes is a left stem with a small head loop (a "half t"), a long bar, and a second full stem with its loop (a t-like top). It is the round-35 split bench gallows. We found it on **13 paragraph openers on 13 pages**:
   - f8r, f8v, f30v, f35r, f42r, f56r, f86v6, f90v2, f95v1, f99v, f100v, f101r, f102r2.

   In 8 of the 13 the bar ends above a gallows piece in a later word. For all ordinary roofed openers that happens only 2 times in 163.

   **Transcriptions:**
   - ZL writes it as **two odd-glyph codes in two different words**: a left piece @132/@216 (also @155, @167, @181, @183) and a right piece @133/@196.
   - RF1b writes the same two codes, with @133 for @196.
   - GC v101 writes its bench letter `K` plus a plain bench `1`.

   None of the transcriptions writes it as one sign. **No opener matched the project owner's crop as a separate "composite" class (0 of 708).** His crop could not be placed by template matching either (best score 0.67, no clear winner). The nearest shapes are:
   - the 13 split benches;
   - the flourished p with a bowl (top bar → end loop → drop → low bar back across the stem; 14 openers);
   - one f-like piece standing beside a k on f49v.p1.
4. **Composite sign or decoration: free decoration.** Attached extra elements are rare (12 of 708). No configuration recurs 5 or more times: the commonest, a split bench with a half-t at the roof end, occurs 3 times on 3 pages. The attachment label also failed its reliability gate.
5. **Counting / Cistercian / amount readings (the project owner's numbers): nothing to report.** No number structure was found under the three fixed mappings and this codebook. Most of these tests rest on labels that failed the reliability gate, so they are descriptive.
   - The opener parts are **strongly dependent on one another** (slot mutual information 4.31 against 2.04 for independent parts, z +51). That is the profile of a fixed inventory of whole signs, not of digit-like slots.
   - Nothing changes in order along the book or within pages.
   - The commonest M1 "reading", 59, is simply the ordinary p/t head, on 172 openers.
   - **1399 cannot be written under any mapping**: the codebook's hundreds quadrant only yields 0, 2, 9 (or 8).
   - The opener numbers match none of 12 counted properties: 0 of 120 comparisons are Holm-significant.
   - Every referent-free amount signature is non-specific: a plain sign alphabet produces it too.
   - **As words**, openers repeat *less* than words drawn from their own page. That is the opposite of an amount list (hapax 0.68 against 0.48, z +9.9; the account lists have hapax 0.03).

## The project owner's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]

## What was done

| Step | Result |
|---|---|
| Paragraphs (`voynich_running` 10b + ZL raw first lines) | 741, including one 10b block with `par = None` on f68r1 |
| Located on the full-resolution page images by eye (8 agents, grid sheets, zoom helper) | **714** (523 high, 179 medium, 12 low confidence) |
| Not locatable | 27 ring or rotated texts: f67r2 13, f67v2 4, fRos 3, f86v5 3, f68v3 2, f86v4 1, f68r1 1 |
| Crops | x−2p to x+14p, y−5.5p to y+1.2p from the original scans, plus a 3x magnified opener panel and an x-height ruler (median height of small glyphs on the baseline) |
| Primary eye labels | 714 crops, blind order, neutral IDs, no page/section/hand shown |
| Labels usable | 708 (6 "wrong place") |
| Gallows openers in the tests | 623 |
| Blind second labeller | random 20%, 143 crops |

**Labelling passes.**
- **v1 (discarded):** small crops, sonnet agents. A1 reported setting the fine labels by rule. Fine-label kappa was 0.15 to 0.38, and AT, BW and QBR were always "none". The agreement table is kept in `results93/kappa_v1_discarded.json`. No test was run on v1.
- **v2 (used):** magnified panels, opus agents, explicit no-default rule.

**Opener letter.** It is taken from the eye form. The 10b units `pch`/`tch`/`kch`/`fch` were split into gallows + `ch` (as in round 28) for the text-side opener: p 338, t 190, k 102, f 35, cph 4, none 72. A bug that left these unsplit was caught and fixed before any result was read.

## Reliability (blind second labeller, n = 143, gate kappa ≥ 0.60 / Spearman ≥ 0.70)

Gate passed:

| Label | Agreement |
|---|---|
| form F | kappa 0.89 |
| legs | kappa 1.00 |
| roof R | kappa 0.88 |
| roof end | kappa 0.78 |
| roof end over a gallows | kappa 0.86 |
| top-right quadrant | kappa 0.82 |
| roof length | Spearman 0.90 |
| glyphs under roof | Spearman 0.90 |
| words under roof | Spearman 0.88 |
| head loops | Spearman 0.76 |

Gate failed (reported, not tested):

| Label | kappa |
|---|---|
| left element | 0.34 |
| attached element | 0.33 |
| bars | 0.18 |
| bowl | 0.00 |
| plume | 0.00 |
| 8-like head | −0.01 |
| top-left quadrant | 0.52 |
| bottom-right quadrant | 0.16 |
| bottom-left quadrant | 0.10 |

Most of the failed labels are rare: raw agreement on them is 0.94 to 0.99, but kappa is low. Both labellers are agent sessions of one model family, so kappa measures consistency, not human agreement (deviation 4).

## Catalogue (eye form, wrong-place excluded)

| Form | n | Roofed | Median roof (x-heights) | Roof ends in curl | Roof end over a gallows | Bowl | Attached element |
|---|---|---|---|---|---|---|---|
| p | 312 | 163 | 5.3 | 142 | 2 | 11 | 3 |
| t | 161 | 0 | - | - | - | 0 | 1 |
| k | 85 | 0 | - | - | - | 0 | 2 |
| not gallows | 83 | 0 | - | - | - | 0 | 0 |
| f | 44 | 19 | 6.0 | 16 | 0 | 2 | 0 |
| split bench | 13 | 11 | 9.0 | 7 | 8 | 1 | 4 (3 half t at the roof end) |
| bench | 5 | 2 | 9.8 | 2 | 0 | 1 | 0 |
| other gallows | 3 | 3 | 10.6 | 2 | 0 | 1 | 2 |
| unreadable | 2 | | | | | | |

**Roofed p/f by section:**

| Section | Roofed / total |
|---|---|
| stars | 96 / 164 |
| biological | 37 / 48 |
| text-only | 13 / 20 |
| herbal | 30 / 107 |
| pharmaceutical | 2 / 13 |
| cosmological | 4 / 4 |

**Roofed p/f by hand:**

| Hand | Roofed / total |
|---|---|
| 1 | 29 / 91 |
| 2 | 54 / 89 |
| 3 | 96 / 160 |
| 5 | 3 / 10 |

**Reference openers** (coordinator's sheet), as labelled:
- f7v.1 p roof 6, curl;
- f9v.1 f roof 7, curl;
- f20v.1 f roof 12, curl, over 6 glyphs and 2 words;
- f23v.1 p roof 3, curl;
- f6r.1 p with the 8-like head;
- f13v.p2 flag-like f with no roof;
- f15v.1 and f16r.1 not roofed.

## Step 3: opener outcomes against section, hand and text (within form; Holm over 27 gated-in tests)

| Outcome × predictor | n | Observed | Null mean | z | p | Holm p | Planted link detected |
|---|---|---|---|---|---|---|---|
| roof present × section | 623 | 0.230 | 0.128 | +3.92 | 0.0005 | **0.013** | 0.30 |
| roof present × hand | 623 | 0.176 | 0.114 | +2.35 | 0.0075 | 0.195 | 0.41 |
| roof present × paragraph lines | 385 | −0.033 | −0.001 | −0.53 | 0.60 | 1 | 0.54 |
| roof present × paragraph words | 385 | −0.037 | 0.002 | −0.66 | 0.51 | 1 | 0.58 |
| roof present × first paragraph on page | 385 | −0.150 | 0.000 | −2.26 | 0.028 | 0.70 | 1.00 |
| roof present × same stripped heading word | 623 | 0.710 | 0.667 | +1.91 | 0.045 | 1 | 1.00 |
| roof present × next line starts with gallows | 385 | 0.037 | 0.000 | +0.57 | 0.71 | 1 | 1.00 |
| roof present × first-word length | 385 | −0.053 | −0.002 | −0.87 | 0.39 | 1 | 1.00 |
| roof present × first-line words | 385 | 0.038 | −0.001 | +0.60 | 0.55 | 1 | 0.91 |
| roof length × any predictor (9 tests) | 141-198 | | | −0.84 to +0.85 | ≥ 0.31 | 1 | 0.005 to 0.37 (underpowered) |
| roof-end curl × any predictor (9 tests) | 141-198 | | | −0.74 to +1.13 | ≥ 0.20 | 1 | 0 to 0.56 (underpowered) |

**What the nulls were.**
- Section and hand: page labels permuted among pages.
- Text predictors: outcome permuted within page × form (pages with ≥ 2 such openers).
- Heading word: within bifolium × form.
- 1,999 permutations each.

Left element and attached element (outcomes O3, O4) failed the gate; their 18 tests are descriptive only, and none has p < 0.05.

**Controls.**
- Text negative controls: Bede, Dante, substitution Latin, Timm and within-page shuffled Voynich laid on the 10b skeleton, with heading word, next-line start and first-word length recomputed. **0 Holm hits** in each. Paragraph length and page position are skeleton properties, identical on every laid control.
- Null-label control: labels permuted within page, 30 seeds, **0 seeds with any Holm hit**.

Roof against the next word's first glyph (round 17's question) is not retested. Here, in the larger population, roofed p openers end above a following gallows 2 times in 163. Their median span is 1 word.

## Step 4: composite sign or decoration

- **Attached elements:** 12 of 708.
- **Configurations** (form, element, placement, roof):
  - split / half t / at roof end / roofed: 3, on f8r, f56r, f95v1;
  - every other configuration: 1 or 2.
- Concentration against independent attributes: top share p 0.02. But the commonest configuration has 3 < 5 occurrences, so the verdict is **free decoration**. AT also failed its gate.
- **Split benches**, the known fixed construction: 13 openers, 13 pages. 11 are roofed, with a median bar of 9 x-heights. 8 of 13 bars end over a gallows piece, which is the right half of the split. Their commonest configuration covers 54%.
- **The split bench is the one recurring composite opener.** It is the same construction round 35 found under @132/@216 + @133/@196 (81-100% on paragraph first lines).
- Text side (`results93/composite_text.json`):
  - G1a left pieces: 10 are paragraph-initial words, 1 elsewhere on a first line.
  - G1b right pieces: 6 in paragraph-initial words, 7 elsewhere on first lines, 3 elsewhere in the text.
  - Two plain gallows adjacent in one word: 2 cases, both outside first lines.

## Step 5: counting or tally (parts vector; descriptive, since 5 of its 10 slots failed the gate)

| Test | Observed | Null | z | p | Holm p |
|---|---|---|---|---|---|
| (a) slot mutual information | 4.31 | 2.04 | +51.1 | 0.0005 | 0.003 |
| (b) complexity × order within page | 0.094 | 0.000 | +1.99 | 0.050 | 0.25 |
| (b) autocorrelation along the book (lags 1-12) | 0.122 | 0.103 | +0.92 | 0.17 | 0.52 |
| (b) runs along the book | −172 | −168.2 | −0.54 | 0.74 | 1 |
| (c) one-part steps, consecutive within page | 0.169 | 0.153 | +1.28 | 0.12 | 0.47 |
| (c) one-part steps, across page boundaries | 0.133 | 0.179 | −1.97 | 0.98 | 1 |

**Method check FAILED → "not interpretable":**
- The Cistercian book built from reachable digits is caught by the within-page step 72% of the time (needs 80%).
- The random decorative book is falsely flagged 8.5% within page and 12% across pages (must be ≤ 5%).
- The first-preregistered Cistercian control, in free digit space, is caught 100% / 99.5%.

**Descriptively:**
- The parts are highly co-determined. That fits a fixed inventory, as in step 4 and round 62.
- Complexity counts (parts beyond the base form): 0: 66, 1: 96, 2: 223, 3: 75, 4: 139, 5: 22, 6: 2.

## 93b: Cistercian readings (M1 box, M2 triangle, M3 strict)

**Reachable values.**
- M1: thousands 0/1/2, hundreds 0/2/9, tens 0/1/3/4/5/7/9, units 0/1/3/5/7/9. That is 378 numbers.
- M2: 270 numbers. M3: 378 numbers.
- **1399 is not writable** under any mapping.
- The year-band test (1300-1500) is untestable by construction: the observed share is 0 (deviation 1).

| Mapping | Book order Spearman (z, p) | Order within section (z, p) | Codebook ±1 step within page (z, p) |
|---|---|---|---|
| M1 | 0.118 vs 0.109 (+1.01, 0.33; Holm 0.66) | 0.078 vs 0.039 (+1.44, 0.15; Holm 0.45) | 0.063 vs 0.066 (−0.30, 0.66) |
| M2 | +0.76, 0.47 | +1.17, 0.25 | −0.24, 0.63 |
| M3 | +1.03, 0.32 | +1.46, 0.14 | −0.27, 0.65 |

- **Positive control** (reachable readings increasing through the book, 0.15 noise inside the reachable set): order tests caught 100%; ±1 step caught 71% (underpowered).
- **Random decorative book:** flagged 3.5-7.5%.
- **Commonest M1 readings:** 59 (172 openers: pointed left loop + round right loop, the ordinary p/t head), 9 (75), 99 (70), 57 (58), 97 (38); 42 distinct.
- **The project owner's composite:** no opener was labelled as that class, so it has no reading. The split benches read like ordinary roofed heads.

**Verdict: no numeral structure detected under the three fixed mappings and this codebook.** QTL, QBR and QBL failed the gate, so this family is descriptive.

## 93c: does an opener number match a counted property? (5 numbers × 12 properties × exact/Spearman = 120)

- **0 Holm-significant.** The smallest raw p is 0.023 (M2 reading × paragraph index on page, Spearman). Only 6 of 240 raw p-values fall below 0.05, fewer than chance.
- **Encoded-book controls:** word count through M1 reachable digits caught 100%; paragraph index through loops caught 100%.
- **Random book:** flagged 3% (exact) / 4% (Spearman).
- 96 of the 120 rest on gated-out labels. The loop count (N4) is the gated-in number; none of its 24 comparisons survives.

## 93d: referent-free amount signatures, version A (gallows shape; 11 comparisons)

| Signature | M1 observed vs null (z) | Holm p | Sign-alphabet comparators fire (forms / Latin initials) | Specific? |
|---|---|---|---|---|
| S1 roundness | 0 vs 0 | 1 | 18% / 26% | no |
| S2 leading digit (closeness to Benford) | −0.128 vs −0.120 (−6.0) | 1 | 22% / 26% | no |
| S5 repetition (top-5 share) | 0.663 vs 0.612 (+5.9) | **0.005** | 100% / 100% | **no** |
| S4a few signs follow the opener | 0.819 vs 0.793 (+1.8) | 0.26 | 85% / 81% (random book 79%) | no |
| S4b following sign depends on reading | 0.288 vs 0.175 (+7.0) | **0.005** | 100% / 9% | **no** |

- **Account controls** (tariff 1550 + TCP tables, 270 amounts, reachable digits, unit d/s/li by magnitude), share of simulations flagged:

  | Account control | S1 | S2 | S5 | S4a | S4b |
  |---|---|---|---|---|---|
  | exact | 0 | 0 | 1.0 | 1.0 | 1.0 |
  | rounded | 1.0 | 0.99 | 1.0 | 1.0 | 1.0 |

- Slot independence fails (p 0.0005).
- **Verdict: no referent-free number signature under the three fixed mappings and this codebook.** S5 and S4b fire on Voynich exactly as they fire on a plain alphabet of whole signs (review 3's point, deviation 2).

## 93e: version B, the opener word as the number token (28 comparisons)

| Test | Observed | Null | z | Holm p |
|---|---|---|---|---|
| hapax share of opener words (vs words drawn from the same page) | 0.676 | 0.477 | +9.95 | 0.014 |
| top-5 share | 0.057 | 0.083 | −3.27 | 0.036 |
| ending concentration (vs body words, same gallows) | 0.742 | 0.804 | −4.22 | 1 |
| adjacent-position MI, minus (vs body words, same gallows and length) | −0.742 | −0.934 | +7.58 | 0.014 |
| identical opener words share scan position (K8) / folio (K7) / running number (K5) | | | +3.4 to +3.5 | 0.014-0.036 |

**Reference: account-list amounts** have hapax 0.027 and top-5 0.42.

**Text controls (paragraph first words on the 10b skeleton):**
- Latin z −0.6, Italian +1.8, substitution Latin −0.5, Timm −0.1, shuffled Voynich +0.3.
- None significant. The repetition contrast is specific to Voynich openers.

**Verdict: no amount-like signature in opener words.** Openers repeat **less** than words from their own page, the opposite of an amount list. This is round 91's "set apart" result again, and it answers the project owner's question about opener uniqueness: about two thirds of opener words occur once among openers.

Identical opener words sit near each other in the book (same folio region). That is locality, the same thing round 91 attributed to local vocabulary. It is not a count. The lower adjacent-position MI has no text comparator here and is confounded by the openers' rarity, so it is not read.

## Multiplicity

| Family | Comparisons | Holm-significant within family |
|---|---|---|
| step 3 | 27 | roof × section |
| step 5 | 6 | slot MI |
| 93b | 3 | none |
| 93c | 120 | none |
| 93d | 11 | S5 (M1, M2, M3), S4b; all non-specific |
| 93e | 28 | hapax, top-5, adjacent MI, 6 locality pairs |

- **Total: 195 comparisons.** The plan said 209; step 3 has 27 gated-in tests, not 45.
- **Holm over all 195:** nothing survives. The smallest attainable permutation p (0.0005, from 1,999 permutations) is above the first Holm threshold (0.00026), so this correction cannot reject by construction.
- **Holm over the 79 gated-in comparisons:** roof × section, opener-word hapax, adjacent MI, and identical-opener × scan position.

Families or pairs gated out because a label failed:
- step 5 (LE, BR, AT, BW, PL);
- 93b and 93d (QTL, QBR, QBL);
- 96 of the 93c pairs.

## Deviations (all in `PREREG93f`, merged before any statistic)

1. **Unreachable digits.** The year band was dropped as untestable. The ±1 step now uses codebook adjacency. All digit-space controls were rebuilt from reachable values, and the original controls are reported as "first preregistered".
2. **Sign-alphabet comparators** were added for 93d, and the 93d verdict now requires slot independence.
3. **Holm** is reported within each family and overall.
4. **Labellers** are agent sessions. The v1 labelling pass was discarded.

**Not in a prereg; disclosed:**
- The 93e verdict code first ignored direction. It was corrected to the preregistered sense (amount-like = more repetition) before the report.
- The `pch`/`tch` opener split was fixed before any result was read.
- The 200-simulation controls use 49 inner permutations with normal-approximation p (step 5 slot MI, 93d signatures).

## Limits

- **Eye labels are by agents**, not people. Nine labels failed the gate, which removed the attachment, left-element and quadrant-based tests from the inferential family.
- The **primary labeller saw the first line's transcription**. That could couple labels to the word-based predictors (heading word, first-word length). Those tests are null anyway.
- **27 paragraphs (ring and rotated text) could not be located.** Locations are by eye from grid sheets, with errors of about 30-50 px.
- **Roof length is in x-heights** estimated per crop (median small-glyph height). Roof-length and roof-end tests are underpowered at the observed counts (141-198 roofed openers, few pages with two roofed openers of one form).
- **The project owner's own crop could not be located** on any page image.
- **The numeral tests show only that these three hand-made mappings show nothing.** Other mappings are untested (review 3). The parts vocabulary cannot write most Cistercian digits.
- **No stroke tracer** is on main, so there is no instrument independent of the eye labels.
- Text controls do not apply to image measurements, beyond the predictors recomputed on laid corpora.

No meanings are assigned.

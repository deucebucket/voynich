> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 42: scribe habits and relative chronology of the five scribes (issue #202)

Preregistration: `scripts42/PREREG42_SCRIBES.md` (PR #221, merged before any measurement). Scripts `scripts42/420-425`, outputs `results42/`. CPU only.

## Verdict

- **Habits with section held fixed: underpowered, so no habit is claimed.** In the one cell where section and Currier language are both held (herbal B: hands 2, 3, 5), no feature reaches Holm p < 0.01. The planted-habit positive control fails there too: 15% `ch`→`sh` plus 30% `ckh`→`cth` on the 6 hand-3 pages (535 words) was found in 0 of 20 seeds. Herbal B is too small to show a scribe habit of that size. The large differences between hand 1 and the B hands inside herbal (ckh share 0.29 vs 0.66, words per line 6.6 vs 9.2, and others) cannot be credited to the scribe. Hand and Currier language are confounded there, and a section change *inside* hand 1 (pharmaceutical vs herbal A) moves the same features by the same amount (ckh 0.65 vs 0.29, words per line 10.4 vs 6.6).
- **Relative chronology by seriation: uninformative.** The planted-drift positive control fails (median |Kendall tau| 0.4 on S_letter and 0.7 on S_full against the required 0.8; stable in 2% and 18% of runs). The pipeline only recovers a planted order when one end of the drift has at least 40% of the planted glyphs converted (exploratory sweep). The Voynich order 3-5-2-1-4 is not stable (support 0.44). Bede laid on the same page skeleton gives almost the same shape (3-5-1-2-4, support 0.40). The order therefore mostly reflects which hands have few pages (4 and 5 at the noisy ends), not a gradient.
- **Currier A → B as a candidate order:** the preregistered rule gives "inconsistent" (hand 1 is at an end in only 12% of bootstrap orders, and the two Currier A pages of hand 3 are no closer to hand 1 than its B pages are, p 0.22). Because this rests on the seriation that failed its positive control, it is reported as **uninformative**, not as evidence against A → B.
- **Ink: no scribe difference.** Of four photo measures only ink lightness L* and ink chroma pass the split-half reliability gate (r 0.69 and 0.58). Neither differs between scribes in any section-matched contrast (smallest Holm p 0.08).
- **Codicology: the clearest result. Each bifolium was written by one scribe.** All 50 bifolia whose two leaves both carry a hand have the same hand on both leaves; the within-quire permutation null expects 38.8 (p 0.0001; mixed quires alone 20 of 20 vs 8.7). Positive control (hands planted per bifolium): 99% pass; negative (per leaf): 1%. There is one exception, and it falls *inside a leaf*: f57r is hand 5 and f57v (the ring page) is hand 1 (quire H, outer bifolium). Six quires (D, E, F, G, H, Q) mix scribes, always as whole bifolia.

No absolute date is given beyond the radiocarbon range of the vellum (1404-1438), which dates the parchment, not the writing. No meaning is assigned to any glyph.

## The project owner's words (verbatim, issue #202)

> [project hypothesis, see Research Questions in the ledger]

## Data

Corpus 10b running text (`voynich_running`), hands 1-5 as in ZL `$H` (Davis's assignment); f115r (hand unassigned) dropped. v101 codes: `results28/v101_pairs.json` (9,970 paired running-text gallows). Codicology: ZL page headers `$Q $B $F $H`. Ink: 182 single-page photographs (round-24 library mirror, `paintlib24.classify` unchanged). Page counts by cell: hand 1 herbal A 95, pharmaceutical 16, text 1; hand 2 herbal B 20, biological 19, cosmological 3, text 4; hand 3 herbal B 6, stars A 2, stars B 22; hand 4 cosmological 5 (incl. the Rosettes), astronomical 5; hand 5 herbal B 6, text 1.

## Part 1: habits

### Controls first

| control | result | required |
|---|---|---|
| Bede / encrypted Bede / Italian prose, omnibus HB, HAB | p 0.41 / 0.41 / 0.57 (HB); 0.97 / 0.97 / 0.31 (HAB) | no pass: met |
| Timm fake, omnibus HB, HAB | **p 0.0067** (HB), 0.020 (HAB) | a pass means the page-permutation null is liberal under local self-copying |
| Negative: Voynich shuffled across the pages of the cell, 20 seeds | 0 of 120 tests pass | ≤ 10%: met |
| Positive: same shuffle + 15% ch→sh, 30% ckh→cth on hand-3 HB pages, 20 seeds | omnibus 0/20; sh and ckh Holm p < 0.01 in 0-15% of seeds | ≥ 80%: **failed** |
| Positive in Bede: 15% u→v on hand-3 HB pages | 20/20 | ≥ 80%: met |

The pipeline works when the planted change is easy to see (a new letter in Bede). It cannot see a realistic habit on the 6 hand-3 and 6 hand-5 herbal-B pages. Timm passing the HB omnibus shows that neighbouring pages resembling each other (any text written in sequence) is enough to separate page groups. So the Voynich HB omnibus (z 4.4, p 0.0018) is not read as a scribe effect either.

### Contrasts (smallest Holm-adjusted p of 22 features, 10,000 page permutations)

| contrast | what is held | smallest Holm p | features with raw p < 0.05 (a vs b) |
|---|---|---|---|
| HB 2 vs 3 | section + language | 0.28 | qo 21.6 vs 30.0, wl 4.12 vs 4.36, v101 k→W 0.004 vs 0.031 |
| HB 2 vs 5 | section + language | 0.14 | wl 4.12 vs 4.49 |
| HB 3 vs 5 | section + language | 0.50 | g 0 vs 1.9 per 1,000 |
| HAB 1 vs B hands | section only (hand = language) | **0.002** | ckh 0.29 vs 0.66, lfm 0.13 vs 0.25, wl 3.85 vs 4.22, wpl 6.6 vs 9.2 (Holm < 0.01); v101 p→j 0.37 vs 0.66, f→u 0.31 vs 0.67 (Holm 0.03, 0.09) |
| S3 hand 3 stars A vs B | scribe | 0.15 | m 14.3 vs 6.5, @ 2.1 vs 0.6, p→j 0.59 vs 0.24 |
| C24 hand 2 vs 4, cosmological | section | 0.71 | qo 36 vs 14 (underpowered: 8 pages) |
| P1 hand 1 pharma vs herbal A | **scribe** | **0.002** | ckh 0.65 vs 0.29, kt 0.82 vs 0.63, wl 4.30 vs 3.85, wpl 10.4 vs 6.6 |

### Habits table per scribe, by cell (pooled; rates per 1,000 units, others shares)

| hand | cell | pages | words | qo | sh | ckh | p/f-bench | k/(k+t) | x | g | @ | lf m/g | wl | w/line | v101 f→u | p→j | k→W |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | herbal A | 95 | 8,029 | 22.9 | .31 | .29 | .14 | .63 | 0 | 1.8 | 2.9 | .13 | 3.85 | 6.6 | .31 | .37 | .002 |
| 1 | pharmaceutical | 16 | 2,339 | 28.1 | .30 | .65 | .12 | .82 | 0 | 0.8 | 1.8 | .16 | 4.30 | 10.4 | .50 | .50 | .008 |
| 2 | herbal B | 20 | 2,361 | 21.6 | .32 | .69 | .10 | .74 | 0.5 | 0.9 | 1.6 | .24 | 4.12 | 9.3 | .66 | .67 | .004 |
| 2 | biological | 19 | 6,259 | 57.5 | .47 | .62 | .07 | .72 | 0 | 0.3 | 1.0 | .08 | 4.25 | 8.4 | .40 | .29 | .010 |
| 2 | cosmological | 3 | 438 | 36.4 | .44 | .73 | .15 | .50 | 0 | 0.5 | 3.6 | .29 | 4.46 | 7.0 | .33 | .85 | .024 |
| 2 | text only | 4 | 1,788 | 36.5 | .45 | .53 | .22 | .61 | 0 | 0.7 | 0.8 | .25 | 4.24 | 10.8 | .25 | .51 | 0 |
| 3 | herbal B | 6 | 535 | 30.0 | .36 | .58 | .10 | .67 | 0.4 | 0 | 0.9 | .20 | 4.36 | 8.8 | .67 | .71 | .031 |
| 3 | stars A | 2 | 753 | 30.7 | .36 | .76 | .16 | .65 | 0 | 0.9 | 2.1 | .30 | 4.37 | 9.4 | .75 | .59 | .007 |
| 3 | stars B | 22 | 10,429 | 36.5 | .31 | .64 | .13 | .68 | 0.3 | 0.4 | 0.6 | .25 | 4.55 | 10.0 | .22 | .24 | .012 |
| 4 | cosmological | 5 | 265 | 14.0 | .41 | .36 | .08 | .51 | 0 | 3.7 | 1.9 | .27 | 4.05 | 6.0 | (n 4) | (n 15) | 0 |
| 4 | astronomical | 5 | 279 | 13.8 | .31 | .42 | .14 | .71 | 0 | 2.4 | 0 | .16 | 4.42 | 5.0 | | | .021 |
| 5 | herbal B | 6 | 580 | 20.8 | .35 | .58 | .14 | .65 | 0 | 1.9 | 0.8 | .34 | 4.49 | 9.4 | .75 | .64 | .023 |

Full values (all 22 features, denominators) are in `results42/habits_voynich.json` → `habits_table`. Within herbal B the three B hands look alike on every feature. The visible differences between scribes run along section lines (qo and sh in biological, ckh and words per line in pharmaceutical vs herbal A) and therefore cannot be credited to the scribe.

### "Strangeness" per scribe (all loci, `results42/strangeness.json`, descriptive)

- **Hand 1:** the most rare codes (136 @/`'` tokens, 3.1 per 1,000 units, 54 distinct @-codes). Every `v` in the book (15, on 2 pages) and 13 of the 15 `b` (12 pages) are hand 1. @170, @171, @140 and @172 occur only here.
- **Hand 2:** few rare codes (1.2 per 1,000; 21 distinct, mostly once each: @176, @166 ...). No unit is over-used 3x.
- **Hand 3:** the fewest (0.7 per 1,000; 15 distinct codes, each used once).
- **Hand 4:** 2.0 per 1,000, including the run @231-@234 on f68r2. 5 of the book's 9 `z` (4 pages); `g` at 2.4-3.7 per 1,000 against about 1 elsewhere (labels and short text).
- **Hand 5:** 4 distinct codes (@195 once). `x` 5 times on one page, `f` at 3x the book rate (18, on 5 pages).

All five scribes use the common glyph set. Apart from the rare-code tails, nothing is specific to one scribe once section is taken into account.

## Part 2: relative chronology

### 2a. Seriation of scribes

Feature inclusion rule (every hand needs denominator ≥ 20): the v101 f, p, cph and cfh variants drop out because hand 4 has 4 `f` and 15 `p`, and hand 5 has 15 `f`. S_letter therefore keeps ckh, p/f-bench, x, v, g, @ and v101 k→W.

| run | order | support | adjacencies in order | stable |
|---|---|---|---|---|
| S_letter, hand + section (M1) | 3-5-2-1-4 | 0.44 | .63 .85 .59 .81 | no |
| S_full M1 | 3-5-2-1-4 | 0.55 | .83 .87 .67 .80 | no |
| S_letter M2 (+ Currier) | 3-5-2-1-4 | 0.27 | .54 .88 .34 .89 | no |
| S_letter, 4 hands without hand 4 (deviation D3; keeps v101 p→j) | 1-2-5-3 | 0.51 | .60 .89 .61 | no |
| S_gen (top-15 unit shares) | 4-1-3-2-5 | 0.58 | .75 .78 .98 .81 | no |
| Bede on skeleton, S_gen | 3-5-1-2-4 | 0.40 | .62 .78 .86 .61 | no |
| Italian prose, S_gen | 4-3-1-2-5 | 0.25 | | no |
| Timm, S_gen | 3-1-2-5-4 | 0.48 | | no |

Controls (50 runs each, 200 bootstrap replicates per run):

| synthetic | median abs(tau) | stable | required |
|---|---|---|---|
| planted drift, delta 0.05 (20% at far end), S_letter | 0.4 | 2% | tau ≥ 0.8, stable ≥ 80%: **failed** |
| same, S_full | 0.7 | 18% | **failed** |
| no drift, S_letter / S_full | 0.2 / 0.4 | 0% / 0% | stable ≤ 20%: met |
| exploratory sweep (`425_sensitivity.py`), S_full, 40% / 60% / 80% at far end | 1.0 / 1.0 / 1.0 | 65% / 70% / 85% | |
| exploratory sweep, S_letter, 40% / 60% / 80% | 0.6 / 0.6 / 0.8 | 15% / 15% / 5% | |

Reading: the method finds a planted order only when one end of the drift has at least 40% of the planted glyphs converted (S_full). Even then the order is often not "stable" by the preregistered definition until about 80%. The Voynich runs are never stable. With hands 4 and 5 having 10 and 7 pages, the noise of those two hands decides the ends of the order: hand 4 is at an end in 98% of Voynich bootstraps and in most no-drift synthetic runs, and Bede gives nearly the same order. **No order of the scribes is reported as an order.**

### 2a'. Seriation of quires

Spectral order J-O-Q-I-N-G-H-F-T-M-S-E-D-B-C-A (bootstrap |tau| with this order: median 0.28). The planted-drift quire positive control fails (median |tau| 0.13 against 0.8), so the order is uninformative. It correlates with the bound order (|tau| 0.52) and groups the herbal-A quires together (A-B-C-D-E), which is what section and Currier composition alone would produce (hand changes along the order 0.91 quantile of random).

### 2b. Shared-variant adoption (exploratory)

The order behind this test is uninformative (2a), so these trends are descriptive only. Along the leave-one-out order 3-5-2-1-4, ckh share (rho −0.64, p 0.0001), x (−0.36, p 0.005) and v101 k→W (−0.53, p 0.009) trend with position, under a null that permutes hand labels among pages within each section. That is the hand 1 vs B contrast seen again, not a variant spreading between scribes. The v101 f and p variants are too sparse per page for this test. Which hands use a variant at all: `v` only hand 1, `b` almost only hand 1, `z` mostly hand 4. No variant is "absent in one scribe and spreading".

### 2c. Ink (photographs)

| measure | split-half r | used |
|---|---|---|
| ink lightness L* | 0.69 | yes |
| ink chroma (vs vellum) | 0.58 | yes |
| darkness dL (vs local vellum) | 0.42 | no |
| ink hue | 0.39 | no |

Per hand (mean of page medians, all sections): L* 40.7 / 40.5 / 41.2 / 38.1 / 40.3, chroma 7.4 / 5.0 / 4.8 / 5.7 / 5.3 for hands 1-5. In herbal B: L* 42.0 (hand 2), 40.3 (3, 2 pages), 40.1 (5); chroma 6.3 / 7.4 / 5.7. No section-matched contrast reaches Holm p < 0.01 (HB 2 vs 5 L* raw p 0.02, Holm 0.08; HAB chroma raw 0.02, Holm 0.08). Chroma is lowest on biological (3.7) and stars (4.3) pages, which is a section effect: those pages are painted differently and photographed against different vellum.

Photo limits: one imaging campaign, white balance per image; the ink class includes drawing outlines and labels as well as text; the ink threshold (dL < −28) truncates the darkness distribution; iron-gall fading and possible later retouching (Stolfi's untested hypothesis) change ink colour after writing; hair and flesh sides are not known; foldout composites (most hand-4 pages) were skipped, leaving 8 hand-4 pages.

### 2d. Codicology

From the ZL headers (`results42/codicology.json`):

- **Scribes worked by bifolium.** Both leaves had the same hand in 50 of 50 bifolia (null 38.8, p 0.0001); in the mixed quires 20 of 20 (null 8.7, p 0.0001). Controls: hands planted per bifolium are detected in 99% of runs; hands assigned per leaf in 1%.
- **Mixed quires** (bound order, outermost bifolium first): D 1 / **2** / 1 / 1; E **2 / 2** / 1 / 1; F **5** / 1 / **2** / 1; G 1 / **2** / 1 / 1; H **5 (f57r) + 1 (f57v)** / **3**; Q 1 / **3**. In the herbal quires D-G, hand 1 holds most bifolia, and hand 2 holds whole bifolia among them (E: the outer two; D and G: the second; F: the third), with hand 5 on the outer bifolium of F. This is the "who fills gaps" pattern: B-language bifolia nested among hand-1 bifolia. It does not show which came first. Hand 2 may have filled bifolia that hand 1 left blank, or the quires may have been gathered from finished bifolia written separately. The bound order is not the original order, so outer and inner positions are not those of the first binding either.
- **One leaf has two scribes:** f57r (hand 5) and f57v (hand 1, the ring-of-symbols page), outer bifolium of quire H with f66 (hand 5). Hand 1 wrote on a leaf of a hand-5 bifolium, or the reverse: one scribe wrote a page on a sheet another scribe was using. Which page came first cannot be read from the transcription.
- Pure quires: A, B, C, O, S hand 1; I, J, K, L hand 4; M, N hand 2 (N includes the Rosettes, coded hand 4 in the corpus metadata); T hand 3 (f115r unassigned).

### 2e. Currier A → B

Hand 1 at an end: 12% of bootstrap orders; hands 1 and 3 adjacent: 10%. The best order with 1 at an end and 3 next to it (1-3-5-2-4) is 13% longer than the best order and is optimal in 3.6% of bootstraps. Hand-3 stars A pages vs B pages, distance to hand 1 in letterform features: 1.54 vs 1.55 (p 0.22, 276 splits). By the rule this is "inconsistent", but since 2a failed its positive control, A → B is neither supported nor refuted here.

## Deviations

- **D1.** The prereg text said S_full has "20" features; its table expands to 22 (x, v, g, m are four features, and wlsd is listed). All 22 were used, and Holm runs over 22.
- **D2.** The 20-seed negative and positive Part-1 controls use 2,000 permutations per test instead of 10,000 (smallest p 0.0005, far below 0.01). The Voynich and standard-control tests use 10,000.
- **D3.** Added: a four-hand seriation without hand 4, which keeps v101 p→j. Not stable (support 0.51). Reported, not gated.
- **D4.** Added: the drift-strength sweep `425_sensitivity.py` (exploratory, not preregistered).
- **D5.** The Rosettes page (corpus id `fRos`, hand 4 in corpus metadata) has no ZL header of its own and is mapped to quire N.
- **D6.** In 2b, v101 f/cph/cfh features have too few pages with denominator ≥ 5, and the trend test was not run for them.

## Limits

- Hand assignments are Davis's scribe attribution as coded in ZL `$H`; any error there propagates.
- Each scribe mostly wrote one or two sections. Only herbal B holds section and language fixed for several scribes, and it has 6 pages each for hands 3 and 5: too few to see a habit of realistic size (positive control).
- v101 codes are one transcriber's reading (Glen Claston), paired on 66% of lines; the variant can be his habit as well as the scribe's.
- Seriation gives at most an order of least change with no direction. A stable order of scribes who simply differ would still not be a time order.
- No absolute date beyond the vellum radiocarbon range 1404-1438 (parchment, not writing).

## Files

`scripts42/common42.py`, `420_habits.py`, `421_seriation.py`, `422_ink.py`, `423_codicology.py`, `424_verdict.py`, `425_sensitivity.py` (exploratory); `results42/*.json`, logs `results42/log_42*.txt`.
